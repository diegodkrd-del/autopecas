"""
Compilador Estático para GitHub Pages (Custo R$ 0,00 / Serverless Client-Side):
Gera a pasta `docs/` pronta para publicação direta no GitHub Pages (`https://<user>.github.io/autopecas/`),
fatiando os 52.441 veículos (243 marcas, 2.400 modelos, 1981–2027), fichas mecânicas, 10 sistemas,
89 subcategorias, catálogo mestre de SKUs/OEMs e índice de busca instantânea em micro-arquivos JSON ultraleves.
"""
import json
import os
import shutil
import sqlite3
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "autoencyclo.sqlite")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
DATA_OUT_DIR = os.path.join(DOCS_DIR, "data")
BRANDS_OUT_DIR = os.path.join(DATA_OUT_DIR, "brands")


def build_static_site() -> None:
    t0 = time.time()
    if os.path.exists(DOCS_DIR):
        shutil.rmtree(DOCS_DIR)
    os.makedirs(BRANDS_OUT_DIR, exist_ok=True)

    # 1. Copiar arquivos estáticos do Front-end + criar .nojekyll
    for fname in ("index.html", "styles.css", "app.js"):
        shutil.copy2(os.path.join(FRONTEND_DIR, fname), os.path.join(DOCS_DIR, fname))

    with open(os.path.join(DOCS_DIR, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    # Copiar template CSV e XML exemplo SEFAZ para download/teste no modo estático
    from services import SAMPLE_CSV_TEMPLATE
    from wms_nfe import SAMPLE_SUPPLIER_NFE_XML, ensure_wms_schema

    with open(os.path.join(DATA_OUT_DIR, "template.csv"), "wb") as f:
        f.write(("\ufeff" + SAMPLE_CSV_TEMPLATE).encode("utf-8"))
    with open(os.path.join(DATA_OUT_DIR, "sample_nfe.xml"), "wb") as f:
        f.write(SAMPLE_SUPPLIER_NFE_XML.encode("utf-8"))

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    ensure_wms_schema(conn)

    # 2. Gerar stats.json
    brands_cnt = conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0]
    families_cnt = conn.execute("SELECT COUNT(*) FROM model_families").fetchone()[0]
    versions_cnt = conn.execute("SELECT COUNT(*) FROM vehicle_versions").fetchone()[0]
    yr_range = conn.execute("SELECT MIN(model_year), MAX(model_year) FROM vehicle_versions").fetchone()
    systems_cnt = conn.execute("SELECT COUNT(*) FROM part_systems").fetchone()[0]
    subcats_cnt = conn.execute("SELECT COUNT(*) FROM part_subcategories").fetchone()[0]
    parts_cnt = conn.execute("SELECT COUNT(*) FROM parts").fetchone()[0]
    apps_cnt = conn.execute("SELECT COUNT(*) FROM part_applications").fetchone()[0]
    last_sync = conn.execute(
        "SELECT sync_type, finished_at, status, summary FROM sync_logs ORDER BY id DESC LIMIT 1"
    ).fetchone()
    seg_rows = {
        r[0]: {"brands": r[1], "versions": r[2]}
        for r in conn.execute(
            """
            SELECT b.vehicle_type, COUNT(DISTINCT b.id), COUNT(vv.id)
            FROM brands b
            LEFT JOIN vehicle_versions vv ON vv.brand_id = b.id
            GROUP BY b.vehicle_type
            """
        ).fetchall()
    }

    stats_payload = {
        "mode": "github_pages_static",
        "brands": brands_cnt,
        "families": families_cnt,
        "vehicle_versions": versions_cnt,
        "min_year": yr_range[0],
        "max_year": yr_range[1],
        "systems": systems_cnt,
        "subcategories": subcats_cnt,
        "parts": parts_cnt,
        "applications": apps_cnt,
        "by_segment": seg_rows,
        "last_sync": dict(last_sync) if last_sync else None,
    }
    with open(os.path.join(DATA_OUT_DIR, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats_payload, f, ensure_ascii=False, separators=(",", ":"))

    # 3. Gerar brands.json
    brands_rows = [
        dict(r)
        for r in conn.execute(
            """
            SELECT
                b.id, b.fipe_code, b.vehicle_type, b.slug, b.name, b.display_name, b.logo_abbr,
                b.country, b.is_popular, b.tecdoc_mfr_id, b.fraga_brand_code,
                COUNT(DISTINCT mf.id) AS families_count,
                COALESCE(SUM(mf.versions_count), 0) AS versions_count
            FROM brands b
            LEFT JOIN model_families mf ON mf.brand_id = b.id
            GROUP BY b.id
            HAVING families_count > 0
            ORDER BY b.is_popular DESC, b.display_name ASC
            """
        ).fetchall()
    ]
    with open(os.path.join(DATA_OUT_DIR, "brands.json"), "w", encoding="utf-8") as f:
        json.dump(brands_rows, f, ensure_ascii=False, separators=(",", ":"))

    # 4. Gerar taxonomy.json (10 sistemas + 89 subcategorias + prateleiras WMS + peças mestras + cross-refs)
    systems = [dict(r) for r in conn.execute("SELECT * FROM part_systems ORDER BY display_order ASC").fetchall()]
    subcats = [dict(r) for r in conn.execute("SELECT * FROM part_subcategories ORDER BY system_id, display_order ASC").fetchall()]
    shelves = [dict(r) for r in conn.execute("SELECT * FROM shelf_locations WHERE active = 1 ORDER BY aisle, rack, level, bin_box").fetchall()]
    parts_list = []
    for p in conn.execute(
        """
        SELECT p.*, sc.name AS subcategory_name, sc.code AS subcategory_code, sy.name AS system_name,
               sl.code AS shelf_code, sl.aisle_label AS shelf_aisle_label
        FROM parts p
        JOIN part_subcategories sc ON sc.id = p.subcategory_id
        JOIN part_systems sy ON sy.id = sc.system_id
        LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
        ORDER BY p.id ASC
        """
    ).fetchall():
        pd = dict(p)
        pd["specs"] = json.loads(pd.pop("specs_json") or "{}")
        pd["cross_refs"] = [
            dict(cr)
            for cr in conn.execute(
                "SELECT ref_type, brand_name, ref_code FROM part_cross_refs WHERE part_id = ? ORDER BY ref_type, brand_name",
                (pd["id"],),
            ).fetchall()
        ]
        pd["compatible_families"] = [
            dict(cf)
            for cf in conn.execute(
                """
                SELECT
                    b.id AS brand_id, b.display_name AS brand_name,
                    mf.id AS family_id, mf.name AS family_name, mf.body_category,
                    MIN(vv.model_year) AS year_from,
                    MAX(vv.model_year) AS year_to,
                    COUNT(DISTINCT vv.id) AS versions_matched,
                    GROUP_CONCAT(DISTINCT vv.fuel) AS fuels,
                    MAX(pa.position) AS position,
                    MAX(pa.application_notes) AS notes
                FROM part_applications pa
                JOIN vehicle_versions vv ON vv.id = pa.vehicle_version_id
                JOIN brands b ON b.id = vv.brand_id
                JOIN model_families mf ON mf.id = vv.family_id
                WHERE pa.part_id = ?
                GROUP BY b.id, mf.id
                ORDER BY b.display_name ASC, mf.name ASC
                """,
                (pd["id"],),
            ).fetchall()
        ]
        parts_list.append(pd)

    with open(os.path.join(DATA_OUT_DIR, "taxonomy.json"), "w", encoding="utf-8") as f:
        json.dump(
            {"systems": systems, "subcategories": subcats, "shelves": shelves, "parts": parts_list},
            f,
            ensure_ascii=False,
            separators=(",", ":"),
        )

    # 5. Pré-mapear aplicações por vehicle_version_id para embutir leve nos micro-chunks de marcas
    apps_by_ver: dict[int, list] = {}
    for ar in conn.execute(
        "SELECT vehicle_version_id, part_id, position, application_notes FROM part_applications"
    ):
        apps_by_ver.setdefault(ar[0], []).append([ar[1], ar[2], ar[3]])

    # 6. Gerar micro-arquivos JSON por montadora (`docs/data/brands/<brand_id>.json`)
    print(f"[STATIC BUILD] Exportando {len(brands_rows)} montadoras e {versions_cnt:,} versões...")
    for b in brands_rows:
        bid = b["id"]
        fams = [
            dict(r)
            for r in conn.execute(
                """
                SELECT id, brand_id, slug, name, body_category, min_year, max_year, versions_count
                FROM model_families
                WHERE brand_id = ?
                ORDER BY versions_count DESC, name ASC
                """,
                (bid,),
            ).fetchall()
        ]

        # Formato tabular compacto para economizar ~75% de banda no GitHub Pages
        ver_tuples = []
        for v in conn.execute(
            """
            SELECT id, family_id, fipe_code, raw_model_name, version_name, model_year,
                   fuel, displacement, valves, aspiration, engine_family, power_hp,
                   transmission, body_type, mechanical_specs_json, fipe_price_brl, reference_month
            FROM vehicle_versions
            WHERE brand_id = ?
            ORDER BY model_year DESC, displacement ASC, version_name ASC
            """,
            (bid,),
        ):
            mech = json.loads(v["mechanical_specs_json"] or "{}")
            v_apps = apps_by_ver.get(v["id"], [])
            ver_tuples.append(
                [
                    v["id"],
                    v["family_id"],
                    v["fipe_code"],
                    v["raw_model_name"],
                    v["version_name"],
                    v["model_year"],
                    v["fuel"],
                    v["displacement"],
                    v["valves"],
                    v["aspiration"],
                    v["engine_family"],
                    v["power_hp"],
                    v["transmission"],
                    v["body_type"],
                    mech if mech else None,
                    v["fipe_price_brl"],
                    v["reference_month"],
                    v_apps if v_apps else None,
                ]
            )

        brand_chunk = {
            "brand": b,
            "families": fams,
            "versions": ver_tuples,
        }
        with open(os.path.join(BRANDS_OUT_DIR, f"{bid}.json"), "w", encoding="utf-8") as f:
            json.dump(brand_chunk, f, ensure_ascii=False, separators=(",", ":"))

    # 7. Gerar search_index.json (todas as 2.400 famílias para Omnibox Ctrl+K instantâneo)
    search_families = [
        [
            r["id"],
            r["brand_id"],
            r["brand_name"],
            r["name"],
            r["body_category"],
            r["min_year"],
            r["max_year"],
            r["versions_count"],
        ]
        for r in conn.execute(
            """
            SELECT mf.id, mf.brand_id, b.display_name AS brand_name, mf.name,
                   mf.body_category, mf.min_year, mf.max_year, mf.versions_count
            FROM model_families mf
            JOIN brands b ON b.id = mf.brand_id
            ORDER BY b.is_popular DESC, mf.versions_count DESC
            """
        ).fetchall()
    ]
    with open(os.path.join(DATA_OUT_DIR, "search_index.json"), "w", encoding="utf-8") as f:
        json.dump({"families": search_families}, f, ensure_ascii=False, separators=(",", ":"))

    conn.close()

    total_bytes = sum(
        os.path.getsize(os.path.join(dp, fn))
        for dp, _, fns in os.walk(DOCS_DIR)
        for fn in fns
    )
    print(f"[OK] Pasta estática `docs/` gerada em {time.time() - t0:.1f}s ({total_bytes / 1e6:.2f} MB totais)!")


if __name__ == "__main__":
    build_static_site()
