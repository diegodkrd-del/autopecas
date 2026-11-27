"""
Serviços de Negócio B2B:
1. Importador nativo de Planilhas CSV (Excel PT-BR `;` ou `,`) e arquivos `.xlsx` (via stdlib zipfile+XML, zero dependências externas).
2. Motor de Herança Inteligente de Peças entre Anos/Versões (clonagem individual ou em lote para novos anos).
3. Adaptador / Conector Padrão TecDoc (TecAlliance K-Type) & Catálogo Fraga.
4. Sincronizador Anual Incremental de Veículos (API Oficial FIPE v2 / BrasilAPI) preservando 100% dos vínculos.
"""
import csv
import io
import json
import sqlite3
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

from build_database import (
    BRAND_CLEAN_NAMES,
    detect_body_category,
    extract_family_name,
    parse_tech_from_name,
    rebuild_fts_index,
    slugify,
)


# ============================================================================
# 1. LEITOR UNIVERSAL CSV & EXCEL (.XLSX) SEM DEPENDÊNCIAS EXTERNAS
# ============================================================================

def parse_xlsx_bytes(data: bytes) -> list[dict[str, str]]:
    """Lê a primeira aba de um arquivo Excel .xlsx usando apenas bibliotecas nativas do Python."""
    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss.findall("main:si", ns):
                texts = [t.text or "" for t in si.findall(".//main:t", ns)]
                shared_strings.append("".join(texts))

        sheet_name = next(
            (n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")),
            None,
        )
        if not sheet_name:
            return []

        root_ws = ET.fromstring(zf.read(sheet_name))
        rows_raw: list[list[str]] = []
        for row_el in root_ws.findall(".//main:sheetData/main:row", ns):
            vals: list[str] = []
            for cell in row_el.findall("main:c", ns):
                c_type = cell.attrib.get("t", "")
                v_el = cell.find("main:v", ns)
                inline_el = cell.find(".//main:t", ns)
                raw_val = ""
                if c_type == "s" and v_el is not None and v_el.text is not None:
                    idx = int(v_el.text)
                    raw_val = shared_strings[idx] if 0 <= idx < len(shared_strings) else ""
                elif inline_el is not None and inline_el.text is not None:
                    raw_val = inline_el.text
                elif v_el is not None and v_el.text is not None:
                    raw_val = v_el.text
                vals.append(raw_val.strip())
            if any(vals):
                rows_raw.append(vals)

        if len(rows_raw) < 2:
            return []
        headers = [h.strip().lower() for h in rows_raw[0]]
        result = []
        for r in rows_raw[1:]:
            row_dict = {headers[i]: (r[i] if i < len(r) else "") for i in range(len(headers))}
            result.append(row_dict)
        return result


def parse_csv_bytes(data: bytes) -> list[dict[str, str]]:
    """Suporta UTF-8 (com/sem BOM) e Latin-1/CP1252 (padrão Excel Brasil), separador ';' ou ','."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")

    sample = text[:4096]
    delimiter = ";" if sample.count(";") >= sample.count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    out = []
    for row in reader:
        clean_row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k}
        if any(clean_row.values()):
            out.append(clean_row)
    return out


def import_parts_spreadsheet(conn: sqlite3.Connection, filename: str, file_bytes: bytes) -> dict[str, Any]:
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO sync_logs (sync_type, status, summary) VALUES ('CSV_PARTS_IMPORT', 'RUNNING', ?)",
        (f"Importando planilha: {filename}",),
    )
    log_id = cur.lastrowid

    rows = parse_xlsx_bytes(file_bytes) if filename.lower().endswith(".xlsx") else parse_csv_bytes(file_bytes)

    parts_added = 0
    apps_added = 0
    cross_added = 0
    skipped = 0

    for row in rows:
        sku = row.get("sku") or row.get("distributor_sku") or row.get("codigo_interno")
        name = row.get("nome") or row.get("name") or row.get("descricao")
        subcat_key = row.get("subcategoria") or row.get("subcategory_code") or row.get("grupo") or "REV-01"
        mfr_brand = row.get("fabricante") or row.get("marca_peca") or row.get("manufacturer_brand") or "Genérico"
        mfr_code = row.get("codigo_fabricante") or row.get("manufacturer_code") or sku
        oem_code = row.get("oem") or row.get("codigo_oem") or row.get("codigo_original") or ""
        unit = (row.get("unidade") or row.get("unit") or "UN").upper()
        price_str = (row.get("preco") or row.get("valor") or "0").replace("R$", "").replace(",", ".").strip()
        stock_str = (row.get("estoque") or row.get("stock") or "0").strip()
        tecdoc_id = row.get("tecdoc_id") or row.get("tecdoc_article_id") or None
        fraga_id = row.get("fraga_id") or row.get("fraga_part_id") or None

        if not sku or not name:
            skipped += 1
            continue

        try:
            price = float(price_str) if price_str else None
        except ValueError:
            price = None
        try:
            stock = int(float(stock_str)) if stock_str else 0
        except ValueError:
            stock = 0

        sc_row = cur.execute(
            "SELECT id FROM part_subcategories WHERE UPPER(code) = UPPER(?) OR LOWER(slug) = LOWER(?) OR LOWER(name) LIKE ?",
            (subcat_key, subcat_key, f"%{subcat_key.lower()}%"),
        ).fetchone()
        sc_id = sc_row[0] if sc_row else cur.execute("SELECT id FROM part_subcategories LIMIT 1").fetchone()[0]

        cur.execute(
            """
            INSERT INTO parts (
                subcategory_id, distributor_sku, name, manufacturer_brand, manufacturer_code,
                oem_code, unit, wholesale_price_brl, stock_qty, tecdoc_article_id, fraga_part_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(distributor_sku) DO UPDATE SET
                subcategory_id=excluded.subcategory_id,
                name=excluded.name,
                manufacturer_brand=excluded.manufacturer_brand,
                manufacturer_code=excluded.manufacturer_code,
                oem_code=excluded.oem_code,
                wholesale_price_brl=COALESCE(excluded.wholesale_price_brl, parts.wholesale_price_brl),
                stock_qty=excluded.stock_qty,
                tecdoc_article_id=COALESCE(excluded.tecdoc_article_id, parts.tecdoc_article_id),
                fraga_part_id=COALESCE(excluded.fraga_part_id, parts.fraga_part_id),
                updated_at=datetime('now')
            """,
            (sc_id, sku, name, mfr_brand, mfr_code, oem_code, unit, price, stock, tecdoc_id, fraga_id),
        )
        part_id = cur.execute("SELECT id FROM parts WHERE distributor_sku = ?", (sku,)).fetchone()[0]
        parts_added += 1

        if oem_code:
            cur.execute(
                "INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code) VALUES (?, 'OEM', 'Original Montadora', ?)",
                (part_id, oem_code),
            )

        # Cross-references separadas por '|' ex: "Cobreq:N-254|Fras-le:PD/86"
        equivalentes = row.get("equivalentes") or row.get("cross_refs") or ""
        for eq in equivalentes.split("|"):
            eq = eq.strip()
            if ":" in eq:
                eb, ec = eq.split(":", 1)
                cur.execute(
                    "INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code) VALUES (?, 'EQUIVALENT', ?, ?)",
                    (part_id, eb.strip(), ec.strip()),
                )
                cross_added += 1

        # Vínculo automático por Marca + Modelo/Família + Ano Inicial/Final
        v_marca = row.get("montadora") or row.get("marca_veiculo") or ""
        v_modelo = row.get("modelo_veiculo") or row.get("familia") or ""
        ano_ini = int(row.get("ano_inicio") or row.get("ano_de") or 2000)
        ano_fim = int(row.get("ano_fim") or row.get("ano_ate") or 2030)
        pos = row.get("posicao") or "Padrão"
        obs = row.get("obs_aplicacao") or row.get("observacoes") or ""

        if v_marca and v_modelo:
            cur.execute(
                """
                INSERT OR IGNORE INTO part_applications (part_id, vehicle_version_id, position, application_notes, verified, source)
                SELECT ?, vv.id, ?, ?, 1, 'CSV_IMPORT'
                FROM vehicle_versions vv
                JOIN brands b ON b.id = vv.brand_id
                JOIN model_families mf ON mf.id = vv.family_id
                WHERE (LOWER(b.display_name) LIKE ? OR LOWER(b.name) LIKE ?)
                  AND (LOWER(mf.name) = LOWER(?) OR LOWER(vv.raw_model_name) LIKE ?)
                  AND vv.model_year BETWEEN ? AND ?
                """,
                (part_id, pos, obs, f"%{v_marca.lower()}%", f"%{v_marca.lower()}%", v_modelo, f"%{v_modelo.lower()}%", ano_ini, ano_fim),
            )
            apps_added += cur.rowcount if cur.rowcount > 0 else 0

    rebuild_fts_index(conn)
    summary = f"Planilha '{filename}': {parts_added} SKUs processados, {apps_added} aplicações vinculadas, {cross_added} equivalências ({skipped} linhas ignoradas)."
    cur.execute(
        """
        UPDATE sync_logs
        SET finished_at=datetime('now'), parts_added=?, applications_added=?, status='SUCCESS', summary=?
        WHERE id=?
        """,
        (parts_added, apps_added, summary, log_id),
    )
    conn.commit()
    return {
        "parts_processed": parts_added,
        "applications_linked": apps_added,
        "cross_refs_added": cross_added,
        "skipped_rows": skipped,
        "summary": summary,
    }


SAMPLE_CSV_TEMPLATE = """sku;nome;subcategoria;fabricante;codigo_fabricante;codigo_oem;unidade;preco;estoque;equivalentes;montadora;modelo_veiculo;ano_inicio;ano_fim;posicao;obs_aplicacao;tecdoc_id;fraga_id
DST-SUS-901;Amortecedor Traseiro Turbogas VW Polo / Virtus / Nivus / T-Cross;SUS-02;Cofap;GB48312;2QB513049C;UN;298.90;45;Nakata:HG41302|Monroe:379012;Volkswagen;Polo;2018;2026;Traseiro Esq/Dir;Plataforma MQB todos;TD-GB48312;FRG-12901
DST-ARR-902;Valvula Termostatica Completa c/ Carcaca e Sensor Chevrolet Onix / Tracker Turbo;ARR-02;Mahle Metal Leve;TI49290;25201445;UN;219.00;32;Wahler:412092|Valclei:VC492;Chevrolet;Onix;2020;2026;Cabecote;Motores 1.0 e 1.2 CSS Prime 3cc;TD-TI49290;FRG-72044
DST-FRE-903;Jogo Pastilhas Dianteiras Hyundai HB20 / HB20S 1.0 e 1.6;FRE-01;Cobreq;N-1378;581011SA00;JOGO;99.90;110;Fras-le:PD/1315|Bosch:0986BB0918;Hyundai;HB20;2013;2026;Dianteiro;Sistema Mando disco ventilado;TD-N1378;FRG-45390
"""


# ============================================================================
# 2. HERANÇA INTELIGENTE DE PEÇAS ENTRE ANOS / VERSÕES
# ============================================================================

def inherit_parts_between_versions(
    conn: sqlite3.Connection,
    source_version_id: int,
    target_version_id: int,
) -> dict[str, Any]:
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO part_applications (
            part_id, vehicle_version_id, position, application_notes, verified, inherited_from_version_id, source
        )
        SELECT
            pa.part_id,
            ?,
            pa.position,
            pa.application_notes,
            0,
            pa.vehicle_version_id,
            'YEAR_INHERITANCE'
        FROM part_applications pa
        WHERE pa.vehicle_version_id = ?
        """,
        (target_version_id, source_version_id),
    )
    copied = cur.rowcount if cur.rowcount > 0 else 0
    cur.execute(
        """
        INSERT INTO sync_logs (sync_type, finished_at, applications_added, status, summary)
        VALUES ('YEAR_INHERITANCE', datetime('now'), ?, 'SUCCESS', ?)
        """,
        (copied, f"Clonadas {copied} aplicações da versão ID {source_version_id} para versão ID {target_version_id}."),
    )
    conn.commit()
    return {"copied_applications": copied, "source_version_id": source_version_id, "target_version_id": target_version_id}


def auto_inherit_family_new_years(conn: sqlite3.Connection, family_id: int) -> dict[str, Any]:
    """
    Para uma família (ex: Strada, Gol, Onix), propaga automaticamente as peças das versões
    de mesmo código FIPE (ou mesma motorização) do ano anterior para os anos seguintes sem peças.
    """
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO part_applications (
            part_id, vehicle_version_id, position, application_notes, verified, inherited_from_version_id, source
        )
        SELECT
            pa.part_id,
            target_vv.id,
            pa.position,
            pa.application_notes,
            0,
            src_vv.id,
            'YEAR_INHERITANCE'
        FROM vehicle_versions target_vv
        JOIN vehicle_versions src_vv
          ON src_vv.family_id = target_vv.family_id
         AND src_vv.fipe_code = target_vv.fipe_code
         AND src_vv.fuel = target_vv.fuel
         AND src_vv.model_year = target_vv.model_year - 1
        JOIN part_applications pa ON pa.vehicle_version_id = src_vv.id
        WHERE target_vv.family_id = ?
        """,
        (family_id,),
    )
    copied = cur.rowcount if cur.rowcount > 0 else 0
    conn.commit()
    return {"copied_applications": copied, "family_id": family_id}


# ============================================================================
# 3. CONECTOR / ADAPTADOR PADRÃO TECDOC (K-TYPE) & CATÁLOGO FRAGA
# ============================================================================

def import_tecdoc_fraga_json(conn: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    """
    Adaptador plugável para carga JSON no padrão de intercâmbio TecAlliance (TecDoc) / Fraga Master:
    Aceita lista `articles` com `tecdoc_article_id`, `fraga_part_id`, `generic_article_id`,
    `oem_numbers`, `cross_references` e `linkages` (por `tecdoc_ktype`, `fraga_vehicle_id` ou `fipe_code`).
    """
    cur = conn.cursor()
    articles = payload.get("articles", [])
    p_count = 0
    app_count = 0

    for art in articles:
        sku = art.get("distributor_sku") or f"TD-{art.get('tecdoc_article_id') or art.get('manufacturer_code')}"
        gen_id = str(art.get("tecdoc_generic_article_id") or "")
        frg_grp = str(art.get("fraga_group_code") or "")
        sc = cur.execute(
            "SELECT id FROM part_subcategories WHERE tecdoc_generic_article_id = ? OR fraga_group_code = ? LIMIT 1",
            (gen_id, frg_grp),
        ).fetchone()
        sc_id = sc[0] if sc else cur.execute("SELECT id FROM part_subcategories LIMIT 1").fetchone()[0]

        cur.execute(
            """
            INSERT INTO parts (
                subcategory_id, distributor_sku, name, manufacturer_brand, manufacturer_code,
                oem_code, ean_gtin, unit, specs_json, wholesale_price_brl, stock_qty,
                tecdoc_article_id, fraga_part_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(distributor_sku) DO UPDATE SET
                tecdoc_article_id=COALESCE(excluded.tecdoc_article_id, parts.tecdoc_article_id),
                fraga_part_id=COALESCE(excluded.fraga_part_id, parts.fraga_part_id),
                oem_code=CASE WHEN excluded.oem_code != '' THEN excluded.oem_code ELSE parts.oem_code END,
                updated_at=datetime('now')
            """,
            (
                sc_id,
                sku,
                art.get("name", "Artigo Integrado TecDoc/Fraga"),
                art.get("brand", "Aftermarket"),
                art.get("manufacturer_code", sku),
                art.get("oem_code", ""),
                art.get("ean_gtin", ""),
                art.get("unit", "UN"),
                json.dumps(art.get("specs", {}), ensure_ascii=False),
                art.get("price"),
                art.get("stock", 0),
                art.get("tecdoc_article_id"),
                art.get("fraga_part_id"),
            ),
        )
        part_id = cur.execute("SELECT id FROM parts WHERE distributor_sku = ?", (sku,)).fetchone()[0]
        p_count += 1

        for cr in art.get("cross_references", []):
            cur.execute(
                "INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code) VALUES (?, ?, ?, ?)",
                (part_id, cr.get("type", "TECDOC"), cr.get("brand", ""), cr.get("code", "")),
            )

        for lk in art.get("linkages", []):
            ktype = lk.get("tecdoc_ktype")
            fraga_vid = lk.get("fraga_vehicle_id")
            fipe = lk.get("fipe_code")
            yr_from = int(lk.get("year_from", 2000))
            yr_to = int(lk.get("year_to", 2030))
            pos = lk.get("position", "Padrão")
            notes = lk.get("notes", "Sincronizado via Conector TecDoc/Fraga")

            if ktype or fraga_vid or fipe:
                cur.execute(
                    """
                    INSERT OR IGNORE INTO part_applications (part_id, vehicle_version_id, position, application_notes, verified, source)
                    SELECT ?, id, ?, ?, 1, 'TECDOC_SYNC'
                    FROM vehicle_versions
                    WHERE (
                        (? IS NOT NULL AND tecdoc_ktype = ?)
                        OR (? IS NOT NULL AND fraga_vehicle_id = ?)
                        OR (? IS NOT NULL AND fipe_code = ?)
                    )
                    AND model_year BETWEEN ? AND ?
                    """,
                    (part_id, pos, notes, ktype, ktype, fraga_vid, fraga_vid, fipe, fipe, yr_from, yr_to),
                )
                app_count += cur.rowcount if cur.rowcount > 0 else 0

    rebuild_fts_index(conn)
    cur.execute(
        """
        INSERT INTO sync_logs (sync_type, finished_at, parts_added, applications_added, status, summary)
        VALUES ('TECDOC_FRAGA_IMPORT', datetime('now'), ?, ?, 'SUCCESS', ?)
        """,
        (p_count, app_count, f"Conector TecDoc/Fraga: {p_count} artigos e {app_count} aplicações processadas."),
    )
    conn.commit()
    return {"articles_processed": p_count, "applications_linked": app_count}


# ============================================================================
# 4. SINCRONIZADOR ANUAL DE VEÍCULOS (FIPE API v2 / BRASILAPI)
# ============================================================================

def run_annual_vehicle_sync(conn: sqlite3.Connection, brand_id: int | None = None, api_token: str = "") -> dict[str, Any]:
    """
    Atualizador Anual Incremental ("1-Click Sync"):
    Consulta a API pública FipeAPI v2 (fipe.parallelum.com.br) para verificar novas marcas,
    novos modelos e novos anos-modelo (>= 2000) e aplica UPSERT sem apagar vínculos existentes.
    Pode sincronizar uma montadora específica ou o lote de marcas principais.
    """
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO sync_logs (sync_type, status, summary) VALUES ('ANNUAL_VEHICLE_SYNC', 'RUNNING', 'Consultando API FIPE para novos anos/modelos...')"
    )
    log_id = cur.lastrowid
    conn.commit()

    headers = {"User-Agent": "AutoEncyclo-B2B-AnnualSync/1.0", "Accept": "application/json"}
    if api_token:
        headers["X-Subscription-Token"] = api_token

    def get_json(url: str) -> Any:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))

    brands_added = 0
    vehicles_added = 0
    vehicles_checked = 0

    try:
        # 1. Sincronizar lista de marcas
        remote_brands = get_json("https://fipe.parallelum.com.br/api/v2/cars/brands")
        for rb in remote_brands:
            b_code = str(rb["code"])
            b_name = rb["name"].strip()
            exists = cur.execute("SELECT id FROM brands WHERE fipe_code = ? AND vehicle_type = 'cars'", (b_code,)).fetchone()
            if not exists:
                key = b_name.lower()
                disp, abbr, country, pop, td, fr = BRAND_CLEAN_NAMES.get(
                    key, (b_name, b_name[:4].upper(), "", 0, None, None)
                )
                cur.execute(
                    """
                    INSERT INTO brands (fipe_code, vehicle_type, slug, name, display_name, logo_abbr, country, is_popular, tecdoc_mfr_id, fraga_brand_code)
                    VALUES (?, 'cars', ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (b_code, slugify(disp), b_name, disp, abbr, country, pop, td, fr),
                )
                brands_added += 1

        # 2. Se brand_id informado, sincroniza modelos recém-lançados daquela marca
        target_brands = []
        if brand_id:
            row_b = cur.execute("SELECT id, fipe_code, display_name FROM brands WHERE id = ?", (brand_id,)).fetchone()
            if row_b:
                target_brands.append(row_b)

        for tb_id, tb_fipe_code, tb_disp in target_brands:
            remote_models = get_json(f"https://fipe.parallelum.com.br/api/v2/cars/brands/{tb_fipe_code}/models")
            existing_model_ids = {
                r[0]
                for r in cur.execute("SELECT DISTINCT fipe_model_id FROM vehicle_versions WHERE brand_id = ?", (tb_id,)).fetchall()
            }
            # Verificar modelos ainda inéditos no banco local (novos lançamentos do ano!)
            new_models = [m for m in remote_models if str(m["code"]) not in existing_model_ids][:25]
            for nm in new_models:
                m_code = str(nm["code"])
                raw_name = nm["name"].strip()
                years_list = get_json(f"https://fipe.parallelum.com.br/api/v2/cars/brands/{tb_fipe_code}/models/{m_code}/years")
                for y_item in years_list:
                    y_code = y_item["code"]  # Ex: "2026-1" ou "32000-1" (Zero KM)
                    yr_part = y_code.split("-")[0]
                    yr_num = int(yr_part) if yr_part.isdigit() else 0
                    if yr_num == 32000:
                        continue
                    if yr_num < 2000 or yr_num > 2035:
                        continue

                    vehicles_checked += 1
                    detail = get_json(
                        f"https://fipe.parallelum.com.br/api/v2/cars/brands/{tb_fipe_code}/models/{m_code}/years/{y_code}"
                    )
                    cf = detail.get("codeFipe", "").strip()
                    fuel = detail.get("fuel", "Flex")
                    price_raw = str(detail.get("price", "")).replace("R$", "").replace(".", "").replace(",", ".").strip()
                    price_val = float(price_raw) if price_raw.replace(".", "", 1).isdigit() else None

                    tokens = raw_name.split()
                    p1 = tokens[0] if tokens else raw_name
                    p2 = f"{tokens[0]} {tokens[1]}" if len(tokens) >= 2 else ""
                    fam_name = extract_family_name(raw_name, p1, p2)
                    fam_slug = slugify(fam_name)
                    body_cat = detect_body_category(raw_name, fam_name)

                    cur.execute(
                        """
                        INSERT INTO model_families (brand_id, slug, name, body_category)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(brand_id, slug) DO UPDATE SET updated_at = datetime('now')
                        """,
                        (tb_id, fam_slug, fam_name, body_cat),
                    )
                    fam_id = cur.execute(
                        "SELECT id FROM model_families WHERE brand_id = ? AND slug = ?", (tb_id, fam_slug)
                    ).fetchone()[0]

                    parsed = parse_tech_from_name(raw_name, fuel, None)
                    ver_name = raw_name[len(fam_name):].strip() if raw_name.lower().startswith(fam_name.lower() + " ") else raw_name

                    cur.execute(
                        """
                        INSERT OR IGNORE INTO vehicle_versions (
                            brand_id, family_id, fipe_code, fipe_model_id, raw_model_name, version_name,
                            model_year, fuel, displacement, valves, aspiration, engine_family,
                            power_hp, transmission, body_type, fipe_price_brl, reference_month,
                            source, sync_batch_year
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ANNUAL_API_SYNC', ?)
                        """,
                        (
                            tb_id,
                            fam_id,
                            cf,
                            m_code,
                            raw_name,
                            ver_name or "Padrão",
                            yr_num,
                            parsed["fuel"],
                            parsed["displacement"],
                            parsed["valves"],
                            parsed["aspiration"],
                            parsed["engine_family"],
                            parsed["power_hp"],
                            parsed["transmission"],
                            body_cat,
                            price_val,
                            detail.get("referenceMonth", ""),
                            yr_num,
                        ),
                    )
                    if cur.rowcount > 0:
                        vehicles_added += 1

            # Atualizar contadores da família
            cur.execute(
                """
                UPDATE model_families
                SET min_year = (SELECT MIN(model_year) FROM vehicle_versions WHERE family_id = model_families.id),
                    max_year = (SELECT MAX(model_year) FROM vehicle_versions WHERE family_id = model_families.id),
                    versions_count = (SELECT COUNT(*) FROM vehicle_versions WHERE family_id = model_families.id)
                WHERE brand_id = ?
                """,
                (tb_id,),
            )

        if brands_added or vehicles_added:
            rebuild_fts_index(conn)

        summary = (
            f"Sincronização FIPE concluída: {brands_added} novas marcas e {vehicles_added} novas versões/anos adicionados "
            f"({vehicles_checked} registros remotos inspecionados)."
        )
        cur.execute(
            """
            UPDATE sync_logs
            SET finished_at=datetime('now'), vehicles_added=?, status='SUCCESS', summary=?
            WHERE id=?
            """,
            (vehicles_added, summary, log_id),
        )
        conn.commit()
        return {
            "status": "ok",
            "brands_added": brands_added,
            "vehicles_added": vehicles_added,
            "summary": summary,
        }

    except (urllib.error.URLError, TimeoutError, Exception) as exc:
        msg = f"Aviso de rede na consulta externa ({exc}). O banco local (2000–2027) permanece 100% íntegro e operacional."
        cur.execute(
            "UPDATE sync_logs SET finished_at=datetime('now'), status='OFFLINE_SKIPPED', summary=? WHERE id=?",
            (msg, log_id),
        )
        conn.commit()
        return {"status": "offline", "brands_added": 0, "vehicles_added": 0, "summary": msg}
