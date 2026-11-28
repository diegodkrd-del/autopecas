"""
Módulo Fase A — WMS de Prateleiras (Endereçamento Físico Fácil Acesso) +
Leitor Offline de XML de NF-e dos Fornecedores (Padrão SEFAZ v4.00) +
Cálculo de Custo Efetivo (Produto + ICMS-ST + IPI + Frete - Desconto) +
Memória De-Para de Fornecedor e Fila Outbox (pronta para Olist ERP e Google Sheets).
"""
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from typing import Any


WMS_SCHEMA_SQL = """
-- 11. MAPA FÍSICO DE PRATELEIRAS / ENDEREÇAMENTO WMS DA LOJA
CREATE TABLE IF NOT EXISTS shelf_locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,           -- Ex: A-01-N2-B01
    aisle TEXT NOT NULL,                 -- Ex: A (Balcão/Giro Rápido), B (Suspensão/Freio), G (Gaveteiro)
    aisle_label TEXT NOT NULL DEFAULT '',
    rack TEXT NOT NULL,                  -- Estante / Módulo: 01, 02...
    level TEXT NOT NULL,                 -- N1 (Chão/Pesado), N2 (Olhos/Ouro), N3 (Médio), N4 (Topo)
    bin_box TEXT NOT NULL DEFAULT '01',  -- Divisória / Box / Gaveta
    zone_type TEXT NOT NULL DEFAULT 'STANDARD', -- FAST_MOVING | HEAVY_FLOOR | SMALL_DRAWER | STANDARD
    max_weight_kg REAL DEFAULT 50.0,
    notes TEXT DEFAULT '',
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_shelf_zone ON shelf_locations(zone_type, aisle, rack, level);

-- 12. MEMÓRIA DE-PARA AUTOMÁTICA (CNPJ Fornecedor + Código Fornecedor -> Peça Interna & Prateleira)
CREATE TABLE IF NOT EXISTS supplier_product_map (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_cnpj TEXT NOT NULL,
    supplier_prod_code TEXT NOT NULL,
    barcode_ean TEXT DEFAULT '',
    part_id INTEGER NOT NULL REFERENCES parts(id) ON DELETE CASCADE,
    conversion_factor REAL NOT NULL DEFAULT 1.0, -- Ex: 1 CX = 4 UN ou 10 UN
    default_shelf_id INTEGER DEFAULT NULL REFERENCES shelf_locations(id) ON DELETE SET NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(supplier_cnpj, supplier_prod_code)
);

-- 13. NOTAS FISCAIS DE ENTRADA (XML SEFAZ EMITIDO PELOS FORNECEDORES)
CREATE TABLE IF NOT EXISTS nfe_imports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    access_key TEXT NOT NULL UNIQUE, -- Chave de 44 dígitos SEFAZ (evita duplicidade!)
    nfe_number TEXT NOT NULL,
    series TEXT NOT NULL DEFAULT '1',
    issue_date TEXT NOT NULL,
    supplier_cnpj TEXT NOT NULL,
    supplier_name TEXT NOT NULL,
    supplier_uf TEXT DEFAULT '',
    nat_op TEXT DEFAULT '',
    total_products REAL NOT NULL DEFAULT 0,
    total_icms_st REAL NOT NULL DEFAULT 0,
    total_ipi REAL NOT NULL DEFAULT 0,
    total_freight REAL NOT NULL DEFAULT 0,
    total_discount REAL NOT NULL DEFAULT 0,
    total_nfe REAL NOT NULL DEFAULT 0,
    installments_json TEXT NOT NULL DEFAULT '[]', -- Duplicatas/Boletos p/ Contas a Pagar & Planilha Contábil
    status TEXT NOT NULL DEFAULT 'PENDING_PUTAWAY', -- PENDING_PUTAWAY | STOCKED
    imported_at TEXT NOT NULL DEFAULT (datetime('now')),
    stocked_at TEXT DEFAULT NULL
);

-- 14. ITENS DA NOTA FISCAL DE ENTRADA & ROMANEIO DE GUARDA NAS PRATELEIRAS
CREATE TABLE IF NOT EXISTS nfe_import_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nfe_id INTEGER NOT NULL REFERENCES nfe_imports(id) ON DELETE CASCADE,
    item_num INTEGER NOT NULL,
    supplier_prod_code TEXT NOT NULL,
    barcode_ean TEXT DEFAULT '',
    supplier_desc TEXT NOT NULL,
    ncm TEXT DEFAULT '',
    cfop TEXT DEFAULT '',
    uom TEXT NOT NULL DEFAULT 'UN',
    qty_billed REAL NOT NULL DEFAULT 1,
    conversion_factor REAL NOT NULL DEFAULT 1,
    qty_to_stock INTEGER NOT NULL DEFAULT 1,
    unit_cost_billed REAL NOT NULL DEFAULT 0,
    icms_st_val REAL NOT NULL DEFAULT 0,
    ipi_val REAL NOT NULL DEFAULT 0,
    freight_val REAL NOT NULL DEFAULT 0,
    discount_val REAL NOT NULL DEFAULT 0,
    effective_unit_cost REAL NOT NULL DEFAULT 0,
    suggested_margin_pct REAL NOT NULL DEFAULT 45.0,
    suggested_sale_price REAL NOT NULL DEFAULT 0,
    mapped_part_id INTEGER DEFAULT NULL REFERENCES parts(id) ON DELETE SET NULL,
    subcategory_id INTEGER DEFAULT NULL REFERENCES part_subcategories(id) ON DELETE SET NULL,
    assigned_shelf_id INTEGER DEFAULT NULL REFERENCES shelf_locations(id) ON DELETE SET NULL,
    suggestion_reason TEXT DEFAULT '',
    putaway_status TEXT NOT NULL DEFAULT 'PENDING'
);

-- 15. MOVIMENTAÇÕES AUDITÁVEIS DE ESTOQUE LOCAL (ENTRADA NF-e, VENDA PDV, AJUSTE, OLIST)
CREATE TABLE IF NOT EXISTS stock_movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_id INTEGER NOT NULL REFERENCES parts(id) ON DELETE CASCADE,
    shelf_id INTEGER DEFAULT NULL REFERENCES shelf_locations(id) ON DELETE SET NULL,
    movement_type TEXT NOT NULL, -- NFE_ENTRY | PDV_SALE | MANUAL_ADJUST | OLIST_SYNC
    qty_delta INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    unit_cost REAL DEFAULT NULL,
    unit_price REAL DEFAULT NULL,
    reference_doc TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 16. FILA RESILIENTE OFFLINE-FIRST (OUTBOX PARA OLIST ERP, GOOGLE SHEETS E E-COMMERCE)
CREATE TABLE IF NOT EXISTS sync_outbox_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_system TEXT NOT NULL, -- OLIST_ERP | GOOGLE_SHEETS_STOCK | GOOGLE_SHEETS_ACCOUNTING | ECOMMERCE
    event_type TEXT NOT NULL,    -- NFE_STOCKED | STOCK_CHANGED | SALE_CREATED
    payload_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | SENT | ERROR
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    synced_at TEXT DEFAULT NULL
);
"""


DEFAULT_SHELVES = [
    # Corredor A — Frente de Balcão (Giro Rápido / Revisão)
    ("A-01-N2-B01", "A", "Frente Balcão • Giro Rápido", "01", "N2", "B01", "FAST_MOVING", 35.0, "Filtros de Óleo Linha Leve (Altura dos Olhos)"),
    ("A-01-N2-B02", "A", "Frente Balcão • Giro Rápido", "01", "N2", "B02", "FAST_MOVING", 35.0, "Filtros de Ar e Cabine"),
    ("A-01-N3-B01", "A", "Frente Balcão • Giro Rápido", "01", "N3", "B01", "FAST_MOVING", 30.0, "Filtros de Combustível e Separadores"),
    ("A-02-N1-B01", "A", "Frente Balcão • Lubrificantes", "02", "N1", "B01", "HEAVY_FLOOR", 120.0, "Caixas de Óleo Motor 5W30 / 0W20 / Aditivos"),
    ("A-02-N2-B01", "A", "Frente Balcão • Giro Rápido", "02", "N2", "B01", "FAST_MOVING", 40.0, "Pastilhas de Freio Campeãs (Gol, Onix, Strada, HB20)"),
    # Corredor B — Suspensão, Direção & Freios
    ("B-01-N1-B01", "B", "Suspensão & Freios Pesados", "01", "N1", "B01", "HEAVY_FLOOR", 150.0, "Discos e Tambores de Freio (Base Reforçada)"),
    ("B-01-N2-B01", "B", "Suspensão & Direção", "01", "N2", "B01", "STANDARD", 50.0, "Amortecedores Dianteiros e Traseiros"),
    ("B-01-N3-B01", "B", "Suspensão & Direção", "01", "N3", "B01", "STANDARD", 40.0, "Pivôs, Terminais, Bieletas e Axiais"),
    ("B-02-N2-B01", "B", "Suspensão & Direção", "02", "N2", "B01", "STANDARD", 45.0, "Bandejas, Kits Batente e Coxins"),
    # Corredor C — Motor, Arrefecimento & Embreagem
    ("C-01-N1-B01", "C", "Transmissão & Embreagem", "01", "N1", "B01", "HEAVY_FLOOR", 120.0, "Kits de Embreagem, Volantes e Homocinéticas"),
    ("C-01-N2-B01", "C", "Motor & Distribuição", "01", "N2", "B01", "STANDARD", 40.0, "Kits Correia Dentada, Tensores e Correias Poly-V"),
    ("C-01-N3-B01", "C", "Arrefecimento", "01", "N3", "B01", "STANDARD", 35.0, "Bombas D'Água, Válvulas Termostáticas e Reservatórios"),
    # Gaveteiro G — Balcão Interno (Ignição, Injeção, Sensores & Miudezas)
    ("G-01-N2-G01", "G", "Gaveteiro Balcão • Ignição", "01", "N2", "G01", "SMALL_DRAWER", 15.0, "Velas de Ignição, Bobinas e Cabos"),
    ("G-01-N2-G02", "G", "Gaveteiro Balcão • Injeção", "01", "N2", "G02", "SMALL_DRAWER", 15.0, "Refis Bomba Combustível, Bicos, Sondas e Sensores"),
    ("G-01-N3-G03", "G", "Gaveteiro Balcão • Motos", "01", "N3", "G03", "SMALL_DRAWER", 25.0, "Pastilhas e Kits Relação Motos (CG / Fazer / Bros)"),
    # Pátio P — Baterias & Linha Pesada Caminhões
    ("P-01-N1-B01", "P", "Pátio Pesados & Baterias", "01", "N1", "B01", "HEAVY_FLOOR", 300.0, "Pallet Baterias Automotivas 60Ah / EFB / Pesadas"),
    ("P-02-N1-B01", "P", "Pátio Linha Pesada Diesel", "02", "N1", "B01", "HEAVY_FLOOR", 250.0, "Lonas de Freio Pneumático, Cuícas e Filtros Racor"),
]


def ensure_wms_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(WMS_SCHEMA_SQL)
    cur = conn.cursor()

    # Adicionar colunas de WMS/Fiscal na tabela `parts` de forma idempotente caso ainda não existam
    existing_cols = {r[1] for r in cur.execute("PRAGMA table_info(parts)").fetchall()}
    alter_stmts = [
        ("shelf_location_id", "ALTER TABLE parts ADD COLUMN shelf_location_id INTEGER DEFAULT NULL REFERENCES shelf_locations(id)"),
        ("cost_price_brl", "ALTER TABLE parts ADD COLUMN cost_price_brl REAL DEFAULT NULL"),
        ("min_stock", "ALTER TABLE parts ADD COLUMN min_stock INTEGER NOT NULL DEFAULT 5"),
        ("ncm_code", "ALTER TABLE parts ADD COLUMN ncm_code TEXT DEFAULT ''"),
    ]
    for col_name, sql in alter_stmts:
        if col_name not in existing_cols:
            cur.execute(sql)

    # Semear prateleiras padrão caso a loja ainda esteja zerada
    cnt = cur.execute("SELECT COUNT(*) FROM shelf_locations").fetchone()[0]
    if cnt == 0:
        cur.executemany(
            """
            INSERT INTO shelf_locations (code, aisle, aisle_label, rack, level, bin_box, zone_type, max_weight_kg, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            DEFAULT_SHELVES,
        )

    # Endereçar automaticamente peças existentes que ainda estejam sem prateleira definida
    unassigned = cur.execute(
        """
        SELECT p.id, p.name, sc.code AS subcat_code
        FROM parts p
        JOIN part_subcategories sc ON sc.id = p.subcategory_id
        WHERE p.shelf_location_id IS NULL
        """
    ).fetchall()
    for pid, pname, sc_code in unassigned:
        shelf_id, _ = suggest_shelf_for_description(conn, pname, sc_code)
        if shelf_id:
            cur.execute(
                "UPDATE parts SET shelf_location_id = ?, cost_price_brl = COALESCE(cost_price_brl, ROUND(wholesale_price_brl * 0.62, 2)) WHERE id = ?",
                (shelf_id, pid),
            )

    conn.commit()


def suggest_shelf_for_description(conn: sqlite3.Connection, desc: str, subcat_code: str = "") -> tuple[int | None, str]:
    """Motor ergonômico de sugestão de prateleira baseado em peso, giro (Curva ABC) e família da peça."""
    up = (desc or "").upper()
    sc = (subcat_code or "").upper()
    cur = conn.cursor()

    def find_shelf(code_prefix: str) -> int | None:
        r = cur.execute("SELECT id FROM shelf_locations WHERE code LIKE ? AND active = 1 ORDER BY code LIMIT 1", (f"{code_prefix}%",)).fetchone()
        return r[0] if r else None

    if "BATERIA" in up or sc == "ELE-01":
        return find_shelf("P-01-N1"), "Item pesado corrosivo → Pátio Nível 1 (Chão/Pallet)"
    if any(k in up for k in ("RACOR", "LONA ", "PNEUMATIC", "CAMINHAO", "PESADA")) or sc.startswith("PES"):
        return find_shelf("P-02-N1"), "Linha Pesada Diesel → Pátio Nível 1"
    if any(k in up for k in ("KIT RELACAO", "COROA", "PINHAO", "MOTO ")) or sc == "TRN-10":
        return find_shelf("G-01-N3"), "Linha Motos Giro Rápido → Gaveteiro Balcão G03"
    if any(k in up for k in ("DISCO DE FREIO", "DISCO FREIO", "TAMBOR")):
        return find_shelf("B-01-N1"), "Peça metálica pesada → Estante B Nível 1 (Base Reforçada)"
    if any(k in up for k in ("KIT DE EMBREAGEM", "KIT EMBREAGEM", "VOLANTE", "HOMOCINETICA")):
        return find_shelf("C-01-N1"), "Conjunto pesado transmissão → Corredor C Nível 1"
    if any(k in up for k in ("OLEO ", "LUBRIFICANTE", "5W30", "0W20", "15W40", "ADITIVO")):
        return find_shelf("A-02-N1"), "Caixas líquidas alto giro → Frente Balcão Nível 1"
    if "FILTRO" in up and ("OLEO" in up or "ÓLEO" in up):
        return find_shelf("A-01-N2-B01"), "Campeão de vendas (Curva A) → Frente Balcão Altura dos Olhos"
    if "FILTRO" in up and ("AR" in up or "CABINE" in up):
        return find_shelf("A-01-N2-B02"), "Alto giro revisão → Frente Balcão Nível 2"
    if "FILTRO" in up:
        return find_shelf("A-01-N3"), "Filtro linha combustível → Frente Balcão Nível 3"
    if "PASTILHA" in up:
        return find_shelf("A-02-N2"), "Campeão de vendas freio → Frente Balcão Altura dos Olhos"
    if any(k in up for k in ("VELA", "BOBINA", "CABO DE VELA")):
        return find_shelf("G-01-N2-G01"), "Miudeza alto valor ignição → Gaveteiro Balcão G01"
    if any(k in up for k in ("SENSOR", "SONDA", "BICO", "BOMBA ELETRICA", "REFIL BOMBA", "LAMPADA", "RELE")):
        return find_shelf("G-01-N2-G02"), "Componente elétrico/injeção → Gaveteiro Protegido G02"
    if "AMORTECEDOR" in up:
        return find_shelf("B-01-N2"), "Suspensão médio porte → Corredor B Nível 2"
    if any(k in up for k in ("PIVO", "PIVÔ", "TERMINAL", "BIELETA", "AXIAL", "BANDEJA", "BUCHA")):
        return find_shelf("B-01-N3"), "Articulação direção/suspensão → Corredor B Nível 3"
    if any(k in up for k in ("CORREIA", "TENSOR")):
        return find_shelf("C-01-N2"), "Distribuição motor → Corredor C Nível 2"
    if any(k in up for k in ("BOMBA D", "VALVULA TERMOSTATICA", "VÁLVULA TERMOSTÁTICA", "RADIADOR")):
        return find_shelf("C-01-N3"), "Sistema arrefecimento → Corredor C Nível 3"

    fallback = cur.execute("SELECT id FROM shelf_locations WHERE active = 1 ORDER BY id LIMIT 1").fetchone()
    return (fallback[0] if fallback else None), "Endereçamento padrão disponível"


def suggest_subcategory_id(conn: sqlite3.Connection, desc: str) -> int:
    up = (desc or "").upper()
    cur = conn.cursor()
    keyword_to_code = [
        ("FILTRO DE OLEO", "REV-01"), ("FILTRO OLEO", "REV-01"), ("FILTRO ÓLEO", "REV-01"),
        ("FILTRO DE AR", "REV-02"), ("FILTRO AR", "REV-02"),
        ("FILTRO COMB", "REV-03"), ("RACOR", "REV-03"),
        ("FILTRO CABINE", "REV-04"),
        ("OLEO ", "REV-05"), ("5W30", "REV-05"),
        ("PASTILHA", "FRE-01"),
        ("DISCO DE FREIO", "FRE-03"), ("DISCO FREIO", "FRE-03"),
        ("LONA", "FRE-05"), ("TAMBOR", "FRE-05"),
        ("AMORTECEDOR DIANT", "SUS-01"),
        ("AMORTECEDOR TRAS", "SUS-02"),
        ("AMORTECEDOR", "SUS-01"),
        ("PIVO", "SUS-06"), ("PIVÔ", "SUS-06"),
        ("BIELETA", "SUS-07"),
        ("TERMINAL", "SUS-10"),
        ("CORREIA DENTADA", "MOT-01"),
        ("VELA", "CMB-01"),
        ("BOBINA", "CMB-02"),
        ("BOMBA COMB", "CMB-04"), ("REFIL BOMBA", "CMB-04"),
        ("SONDA", "CMB-07"),
        ("BOMBA D", "ARR-01"),
        ("TERMOSTATICA", "ARR-02"), ("TERMOSTÁTICA", "ARR-02"),
        ("EMBREAGEM", "TRN-01"),
        ("RELACAO", "TRN-10"), ("RELAÇÃO", "TRN-10"),
        ("BATERIA", "ELE-01"),
        ("SENSOR ROTACAO", "ELE-04"), ("SENSOR ROTAÇÃO", "ELE-04"),
    ]
    for kw, code in keyword_to_code:
        if kw in up:
            row = cur.execute("SELECT id FROM part_subcategories WHERE code = ?", (code,)).fetchone()
            if row:
                return row[0]
    return cur.execute("SELECT id FROM part_subcategories LIMIT 1").fetchone()[0]


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _child_text(el: ET.Element | None, name: str, default: str = "") -> str:
    if el is None:
        return default
    for child in el:
        if _strip_ns(child.tag) == name:
            return (child.text or "").strip()
    return default


def _find_first(root: ET.Element, name: str) -> ET.Element | None:
    for el in root.iter():
        if _strip_ns(el.tag) == name:
            return el
    return None


def parse_and_stage_nfe_xml(conn: sqlite3.Connection, xml_bytes: bytes) -> dict[str, Any]:
    """
    Faz a leitura offline completa de um arquivo XML de NF-e padrão SEFAZ (v3.10 / v4.00),
    identifica automaticamente produtos já conhecidos (por De-Para CNPJ+cProd, EAN ou Código Fabricante),
    calcula o Custo Efetivo Real (Produto + ICMS-ST + IPI + Frete - Desconto) e sugere a Prateleira Ideal!
    """
    ensure_wms_schema(conn)
    try:
        xml_str = xml_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        xml_str = xml_bytes.decode("latin-1", errors="replace")

    root = ET.fromstring(xml_str)
    inf_nfe = _find_first(root, "infNFe")
    if inf_nfe is None:
        raise ValueError("Arquivo XML inválido: tag <infNFe> padrão SEFAZ não encontrada.")

    raw_id = inf_nfe.attrib.get("Id", "")
    access_key = re.sub(r"\D", "", raw_id)[:44]
    if len(access_key) < 44:
        ch_el = _find_first(root, "chNFe")
        access_key = (ch_el.text or "").strip() if ch_el is not None else f"NFE-{hash(xml_str) & 0xFFFFFFFF:08X}"

    cur = conn.cursor()
    existing = cur.execute("SELECT id, status FROM nfe_imports WHERE access_key = ?", (access_key,)).fetchone()
    if existing:
        return get_staged_nfe_detail(conn, existing[0], already_existed=True)

    ide = _find_first(inf_nfe, "ide")
    emit = _find_first(inf_nfe, "emit")
    ender_emit = _find_first(emit, "enderEmit") if emit is not None else None
    icms_tot = _find_first(inf_nfe, "ICMSTot")

    nfe_number = _child_text(ide, "nNF", "0")
    series = _child_text(ide, "serie", "1")
    issue_date = (_child_text(ide, "dhEmi") or _child_text(ide, "dEmi") or "")[:10]
    nat_op = _child_text(ide, "natOp", "Compra p/ Comercialização")
    supplier_cnpj = _child_text(emit, "CNPJ") or _child_text(emit, "CPF")
    supplier_name = _child_text(emit, "xFant") or _child_text(emit, "xNome", "Fornecedor")
    supplier_uf = _child_text(ender_emit, "UF", "")

    total_products = float(_child_text(icms_tot, "vProd", "0") or 0)
    total_icms_st = float(_child_text(icms_tot, "vST", "0") or 0)
    total_ipi = float(_child_text(icms_tot, "vIPI", "0") or 0)
    total_freight = float(_child_text(icms_tot, "vFrete", "0") or 0)
    total_discount = float(_child_text(icms_tot, "vDesc", "0") or 0)
    total_nfe = float(_child_text(icms_tot, "vNF", "0") or 0)

    # Duplicatas / Boletos (<cobr><dup>) para alimentar Financeiro & Planilha Contábil Google Sheets!
    installments = []
    for el in inf_nfe.iter():
        if _strip_ns(el.tag) == "dup":
            installments.append(
                {
                    "number": _child_text(el, "nDup"),
                    "due_date": _child_text(el, "dVenc"),
                    "amount": float(_child_text(el, "vDup", "0") or 0),
                }
            )

    cur.execute(
        """
        INSERT INTO nfe_imports (
            access_key, nfe_number, series, issue_date, supplier_cnpj, supplier_name, supplier_uf,
            nat_op, total_products, total_icms_st, total_ipi, total_freight, total_discount,
            total_nfe, installments_json, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING_PUTAWAY')
        """,
        (
            access_key,
            nfe_number,
            series,
            issue_date,
            supplier_cnpj,
            supplier_name,
            supplier_uf,
            nat_op,
            total_products,
            total_icms_st,
            total_ipi,
            total_freight,
            total_discount,
            total_nfe,
            json.dumps(installments, ensure_ascii=False),
        ),
    )
    nfe_id = cur.lastrowid

    # Extrair cada <det nItem="..."> da NF-e
    for el in inf_nfe:
        if _strip_ns(el.tag) != "det":
            continue
        item_num = int(el.attrib.get("nItem", "1") or 1)
        prod = _find_first(el, "prod")
        imposto = _find_first(el, "imposto")

        c_prod = _child_text(prod, "cProd")
        c_ean = _child_text(prod, "cEAN")
        if c_ean in ("SEM GTIN", "0", ""):
            c_ean = ""
        x_prod = _child_text(prod, "xProd")
        ncm = _child_text(prod, "NCM")
        cfop = _child_text(prod, "CFOP")
        uom = _child_text(prod, "uCom", "UN").upper()
        q_com = float(_child_text(prod, "qCom", "1") or 1)
        v_un = float(_child_text(prod, "vUnCom", "0") or 0)
        v_prod = float(_child_text(prod, "vProd", "0") or 0)
        v_frete = float(_child_text(prod, "vFrete", "0") or 0)
        v_desc = float(_child_text(prod, "vDesc", "0") or 0)

        # Extrair ICMS-ST e IPI do item
        v_st = 0.0
        v_ipi = 0.0
        if imposto is not None:
            for sub in imposto.iter():
                sname = _strip_ns(sub.tag)
                if sname == "vICMSST" and sub.text:
                    v_st += float(sub.text)
                elif sname == "vIPI" and sub.text:
                    v_ipi += float(sub.text)

        # Verificar se já existe memória De-Para desse fornecedor ou match por EAN / Código Fabricante
        mapped_part_id = None
        conv_factor = 1.0
        assigned_shelf_id = None
        reason = ""

        # Detectar caixa com múltiplas unidades ex: "CX C/ 4" ou "JG 4" se uom == CX
        m_cx = re.search(r"\bCX\s*(?:C/?\s*)?(\d+)\b", x_prod.upper())
        if uom.startswith("CX") and m_cx:
            conv_factor = float(m_cx.group(1))

        map_row = cur.execute(
            "SELECT part_id, conversion_factor, default_shelf_id FROM supplier_product_map WHERE supplier_cnpj = ? AND supplier_prod_code = ?",
            (supplier_cnpj, c_prod),
        ).fetchone()

        if map_row:
            mapped_part_id, conv_factor, assigned_shelf_id = map_row[0], map_row[1], map_row[2]
            reason = "Reconhecido automaticamente pelo histórico deste fornecedor (De-Para)"
        else:
            # Tentar casar por EAN ou Código do Fabricante no catálogo existente
            part_match = cur.execute(
                """
                SELECT id, shelf_location_id FROM parts
                WHERE (? != '' AND ean_gtin = ?)
                   OR UPPER(manufacturer_code) = UPPER(?)
                   OR UPPER(distributor_sku) = UPPER(?)
                LIMIT 1
                """,
                (c_ean, c_ean, c_prod, c_prod),
            ).fetchone()
            if part_match:
                mapped_part_id = part_match[0]
                assigned_shelf_id = part_match[1]
                reason = "Vinculado automaticamente pelo Código do Fabricante / EAN"

        subcat_id = suggest_subcategory_id(conn, x_prod)
        if not assigned_shelf_id:
            sc_code_row = cur.execute("SELECT code FROM part_subcategories WHERE id = ?", (subcat_id,)).fetchone()
            assigned_shelf_id, reason = suggest_shelf_for_description(conn, x_prod, sc_code_row[0] if sc_code_row else "")

        qty_to_stock = max(1, int(round(q_com * conv_factor)))
        total_item_effective = v_prod + v_st + v_ipi + v_frete - v_desc
        effective_unit_cost = round(total_item_effective / qty_to_stock, 2)
        suggested_margin = 48.0
        suggested_sale = round(effective_unit_cost * (1.0 + suggested_margin / 100.0), 2)

        cur.execute(
            """
            INSERT INTO nfe_import_items (
                nfe_id, item_num, supplier_prod_code, barcode_ean, supplier_desc, ncm, cfop,
                uom, qty_billed, conversion_factor, qty_to_stock, unit_cost_billed,
                icms_st_val, ipi_val, freight_val, discount_val, effective_unit_cost,
                suggested_margin_pct, suggested_sale_price, mapped_part_id, subcategory_id,
                assigned_shelf_id, suggestion_reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nfe_id,
                item_num,
                c_prod,
                c_ean,
                x_prod,
                ncm,
                cfop,
                uom,
                q_com,
                conv_factor,
                qty_to_stock,
                v_un,
                v_st,
                v_ipi,
                v_frete,
                v_desc,
                effective_unit_cost,
                suggested_margin,
                suggested_sale,
                mapped_part_id,
                subcat_id,
                assigned_shelf_id,
                reason,
            ),
        )

    conn.commit()
    return get_staged_nfe_detail(conn, nfe_id, already_existed=False)


def get_staged_nfe_detail(conn: sqlite3.Connection, nfe_id: int, already_existed: bool = False) -> dict[str, Any]:
    ensure_wms_schema(conn)
    nfe = conn.execute("SELECT * FROM nfe_imports WHERE id = ?", (nfe_id,)).fetchone()
    if not nfe:
        raise ValueError("NF-e não encontrada.")
    nfe_dict = dict(nfe)
    nfe_dict["installments"] = json.loads(nfe_dict.pop("installments_json") or "[]")
    nfe_dict["already_existed"] = already_existed

    items = [
        dict(r)
        for r in conn.execute(
            """
            SELECT
                ni.*,
                p.distributor_sku AS mapped_sku,
                p.name AS mapped_part_name,
                sl.code AS shelf_code,
                sl.aisle_label AS shelf_aisle_label,
                sc.code AS subcategory_code,
                sc.name AS subcategory_name
            FROM nfe_import_items ni
            LEFT JOIN parts p ON p.id = ni.mapped_part_id
            LEFT JOIN shelf_locations sl ON sl.id = ni.assigned_shelf_id
            LEFT JOIN part_subcategories sc ON sc.id = ni.subcategory_id
            WHERE ni.nfe_id = ?
            ORDER BY ni.item_num ASC
            """,
            (nfe_id,),
        ).fetchall()
    ]
    nfe_dict["items"] = items
    return nfe_dict


def confirm_nfe_putaway_and_stock(conn: sqlite3.Connection, nfe_id: int, item_overrides: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Efetiva a entrada física da NF-e no estoque local:
    1. Cria automaticamente novos SKUs caso o item seja inédito na loja (ou atualiza custo/preço/saldo/prateleira de SKUs existentes).
    2. Grava a Memória De-Para (`supplier_product_map`) para que futuras notas do mesmo fornecedor sejam 100% automáticas.
    3. Registra o kardex em `stock_movements` e enfileira os eventos na `sync_outbox_queue` (para Olist ERP, Google Sheets Estoque e Google Sheets Contabilidade).
    4. Retorna o Romaneio de Guarda ordenado por Corredor -> Estante -> Nível -> Box!
    """
    ensure_wms_schema(conn)
    cur = conn.cursor()
    nfe = cur.execute("SELECT * FROM nfe_imports WHERE id = ?", (nfe_id,)).fetchone()
    if not nfe:
        raise ValueError("NF-e não encontrada.")
    if nfe["status"] == "STOCKED":
        return {"already_stocked": True, "nfe": get_staged_nfe_detail(conn, nfe_id)}

    overrides_by_id = {int(ov["item_id"]): ov for ov in (item_overrides or []) if ov.get("item_id")}
    items = cur.execute("SELECT * FROM nfe_import_items WHERE nfe_id = ? ORDER BY item_num ASC", (nfe_id,)).fetchall()

    stocked_items_count = 0
    total_units_added = 0

    for it in items:
        ov = overrides_by_id.get(it["id"], {})
        shelf_id = int(ov.get("assigned_shelf_id") or it["assigned_shelf_id"] or 0) or None
        conv_factor = float(ov.get("conversion_factor") or it["conversion_factor"] or 1.0)
        qty_to_stock = max(1, int(round(it["qty_billed"] * conv_factor)))
        sale_price = float(ov.get("suggested_sale_price") or it["suggested_sale_price"] or 0)
        subcat_id = int(ov.get("subcategory_id") or it["subcategory_id"] or 1)

        total_item_cost = it["qty_billed"] * it["unit_cost_billed"] + it["icms_st_val"] + it["ipi_val"] + it["freight_val"] - it["discount_val"]
        eff_cost = round(total_item_cost / qty_to_stock, 2)

        part_id = it["mapped_part_id"]
        if part_id:
            # Atualizar saldo, custo médio ponderado simples, EAN, NCM e prateleira
            old_row = cur.execute("SELECT stock_qty, cost_price_brl FROM parts WHERE id = ?", (part_id,)).fetchone()
            old_qty = max(0, old_row[0] or 0)
            old_cost = old_row[1] or eff_cost
            new_qty = old_qty + qty_to_stock
            avg_cost = round(((old_qty * old_cost) + (qty_to_stock * eff_cost)) / max(1, new_qty), 2)

            cur.execute(
                """
                UPDATE parts
                SET stock_qty = ?,
                    cost_price_brl = ?,
                    wholesale_price_brl = CASE WHEN ? > 0 THEN ? ELSE wholesale_price_brl END,
                    shelf_location_id = COALESCE(?, shelf_location_id),
                    ean_gtin = CASE WHEN ? != '' THEN ? ELSE ean_gtin END,
                    ncm_code = CASE WHEN ? != '' THEN ? ELSE ncm_code END,
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (
                    new_qty,
                    avg_cost,
                    sale_price,
                    sale_price,
                    shelf_id,
                    it["barcode_ean"],
                    it["barcode_ean"],
                    it["ncm"],
                    it["ncm"],
                    part_id,
                ),
            )
            balance_after = new_qty
        else:
            # Criar novo SKU no estoque da loja automaticamente!
            clean_code = re.sub(r"[^A-Z0-9-]", "", it["supplier_prod_code"].upper())[:14] or f"NF{nfe['nfe_number']}-{it['item_num']}"
            sku = f"LJ-{clean_code}"
            # Garantir unicidade do SKU
            suffix = 1
            base_sku = sku
            while cur.execute("SELECT 1 FROM parts WHERE distributor_sku = ?", (sku,)).fetchone():
                suffix += 1
                sku = f"{base_sku}-{suffix}"

            # Extrair provável marca do início ou fim da descrição se houver
            mfr_brand = nfe["supplier_name"].split()[0].title()
            for known_b in ("Bosch", "Cofap", "Nakata", "Mahle", "Mann", "Tecfil", "Cobreq", "Fras-le", "Fremax", "NGK", "Moura", "Heliar", "SKF", "Valeo", "LuK", "Sachs", "Delphi", "Urba", "Sabó", "Continental"):
                if known_b.upper() in it["supplier_desc"].upper():
                    mfr_brand = known_b
                    break

            cur.execute(
                """
                INSERT INTO parts (
                    subcategory_id, distributor_sku, name, manufacturer_brand, manufacturer_code,
                    ean_gtin, ncm_code, unit, cost_price_brl, wholesale_price_brl, stock_qty, shelf_location_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 'UN', ?, ?, ?, ?)
                """,
                (
                    subcat_id,
                    sku,
                    it["supplier_desc"],
                    mfr_brand,
                    it["supplier_prod_code"],
                    it["barcode_ean"],
                    it["ncm"],
                    eff_cost,
                    sale_price,
                    qty_to_stock,
                    shelf_id,
                ),
            )
            part_id = cur.lastrowid
            balance_after = qty_to_stock

        # Atualizar linha da NF-e
        cur.execute(
            """
            UPDATE nfe_import_items
            SET mapped_part_id = ?, assigned_shelf_id = ?, conversion_factor = ?,
                qty_to_stock = ?, effective_unit_cost = ?, suggested_sale_price = ?,
                putaway_status = 'CONFIRMED'
            WHERE id = ?
            """,
            (part_id, shelf_id, conv_factor, qty_to_stock, eff_cost, sale_price, it["id"]),
        )

        # Salvar memória De-Para do fornecedor
        cur.execute(
            """
            INSERT INTO supplier_product_map (supplier_cnpj, supplier_prod_code, barcode_ean, part_id, conversion_factor, default_shelf_id)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(supplier_cnpj, supplier_prod_code) DO UPDATE SET
                part_id = excluded.part_id,
                conversion_factor = excluded.conversion_factor,
                default_shelf_id = excluded.default_shelf_id,
                updated_at = datetime('now')
            """,
            (nfe["supplier_cnpj"], it["supplier_prod_code"], it["barcode_ean"], part_id, conv_factor, shelf_id),
        )

        # Kardex local
        cur.execute(
            """
            INSERT INTO stock_movements (part_id, shelf_id, movement_type, qty_delta, balance_after, unit_cost, unit_price, reference_doc)
            VALUES (?, ?, 'NFE_ENTRY', ?, ?, ?, ?, ?)
            """,
            (part_id, shelf_id, qty_to_stock, balance_after, eff_cost, sale_price, f"NF-e {nfe['nfe_number']} ({nfe['supplier_name']})"),
        )

        stocked_items_count += 1
        total_units_added += qty_to_stock

    cur.execute(
        "UPDATE nfe_imports SET status = 'STOCKED', stocked_at = datetime('now') WHERE id = ?",
        (nfe_id,),
    )

    # Enfileirar na Outbox Offline-First para Olist ERP, Google Sheets Estoque e Google Sheets Contabilidade!
    outbox_payload = json.dumps(
        {
            "nfe_id": nfe_id,
            "nfe_number": nfe["nfe_number"],
            "access_key": nfe["access_key"],
            "supplier_cnpj": nfe["supplier_cnpj"],
            "supplier_name": nfe["supplier_name"],
            "issue_date": nfe["issue_date"],
            "total_nfe": nfe["total_nfe"],
            "total_icms_st": nfe["total_icms_st"],
            "total_ipi": nfe["total_ipi"],
            "items_count": stocked_items_count,
            "units_added": total_units_added,
        },
        ensure_ascii=False,
    )
    for target in ("OLIST_ERP", "GOOGLE_SHEETS_STOCK", "GOOGLE_SHEETS_ACCOUNTING", "ECOMMERCE"):
        cur.execute(
            "INSERT INTO sync_outbox_queue (target_system, event_type, payload_json) VALUES (?, 'NFE_STOCKED', ?)",
            (target, outbox_payload),
        )

    conn.commit()
    detail = get_staged_nfe_detail(conn, nfe_id)
    # Ordenar romaneio de guarda fisicamente por endereço de prateleira para o estoquista não andar em zigue-zague!
    putaway_route = sorted(detail["items"], key=lambda x: x.get("shelf_code") or "ZZZ")
    return {
        "ok": True,
        "stocked_items": stocked_items_count,
        "total_units_added": total_units_added,
        "nfe": detail,
        "putaway_route": putaway_route,
    }


SAMPLE_SUPPLIER_NFE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<nfeProc xmlns="http://www.portalfiscal.inf.br/nfe" versao="4.00">
  <NFe>
    <infNFe Id="NFe35261144990112000188550010000948211849201934" versao="4.00">
      <ide>
        <cUF>35</cUF>
        <natOp>VENDA DE MERCADORIA SUJEITA A ST</natOp>
        <mod>55</mod>
        <serie>1</serie>
        <nNF>94821</nNF>
        <dhEmi>2026-11-28T08:15:00-03:00</dhEmi>
      </ide>
      <emit>
        <CNPJ>44990112000188</CNPJ>
        <xNome>PELLEGRINO &amp; NACIONAL DISTRIBUIDORA DE AUTOPECAS LTDA</xNome>
        <xFant>NACIONAL AUTOPECAS ATACADO</xFant>
        <enderEmit>
          <xMun>SAO PAULO</xMun>
          <UF>SP</UF>
        </enderEmit>
      </emit>
      <det nItem="1">
        <prod>
          <cProd>OC504</cProd>
          <cEAN>7892415460504</cEAN>
          <xProd>FILTRO DE OLEO MOTOR FIAT FIRE / FIREFLY MAHLE OC504</xProd>
          <NCM>84212300</NCM>
          <CFOP>5405</CFOP>
          <uCom>UN</uCom>
          <qCom>24.0000</qCom>
          <vUnCom>14.2000</vUnCom>
          <vProd>340.80</vProd>
          <vFrete>8.00</vFrete>
        </prod>
        <imposto>
          <ICMS><ICMS10><vICMSST>28.40</vICMSST></ICMS10></ICMS>
          <IPI><IPITrib><vIPI>11.20</vIPI></IPITrib></IPI>
        </imposto>
      </det>
      <det nItem="2">
        <prod>
          <cProd>0986BB0895</cProd>
          <cEAN>4047024891203</cEAN>
          <xProd>JOGO PASTILHA FREIO DIANTEIRA VW GOL G5 G6 FOX BOSCH</xProd>
          <NCM>87083019</NCM>
          <CFOP>5405</CFOP>
          <uCom>JOGO</uCom>
          <qCom>10.0000</qCom>
          <vUnCom>54.5000</vUnCom>
          <vProd>545.00</vProd>
          <vFrete>12.00</vFrete>
        </prod>
        <imposto>
          <ICMS><ICMS10><vICMSST>44.00</vICMSST></ICMS10></ICMS>
          <IPI><IPITrib><vIPI>18.00</vIPI></IPITrib></IPI>
        </imposto>
      </det>
      <det nItem="3">
        <prod>
          <cProd>BD5602</cProd>
          <cEAN>7893233056028</cEAN>
          <xProd>PAR DISCO DE FREIO VENTILADO 256MM VW GOL SAVEIRO FREMAX</xProd>
          <NCM>87083090</NCM>
          <CFOP>5405</CFOP>
          <uCom>PAR</uCom>
          <qCom>6.0000</qCom>
          <vUnCom>145.0000</vUnCom>
          <vProd>870.00</vProd>
          <vFrete>25.00</vFrete>
        </prod>
        <imposto>
          <ICMS><ICMS10><vICMSST>72.00</vICMSST></ICMS10></ICMS>
          <IPI><IPITrib><vIPI>26.10</vIPI></IPITrib></IPI>
        </imposto>
      </det>
      <det nItem="4">
        <prod>
          <cProd>0261210147</cProd>
          <cEAN>4047023049124</cEAN>
          <xProd>SENSOR ROTACAO MOTOR VW EA111 GOL FOX VOYAGE BOSCH</xProd>
          <NCM>90328982</NCM>
          <CFOP>5405</CFOP>
          <uCom>UN</uCom>
          <qCom>8.0000</qCom>
          <vUnCom>68.0000</vUnCom>
          <vProd>544.00</vProd>
          <vFrete>5.00</vFrete>
        </prod>
        <imposto>
          <ICMS><ICMS10><vICMSST>39.20</vICMSST></ICMS10></ICMS>
          <IPI><IPITrib><vIPI>16.00</vIPI></IPITrib></IPI>
        </imposto>
      </det>
      <det nItem="5">
        <prod>
          <cProd>M60GD</cProd>
          <cEAN>7897109100604</cEAN>
          <xProd>BATERIA AUTOMOTIVA MOURA 60AH SELADA M60GD</xProd>
          <NCM>85071090</NCM>
          <CFOP>5405</CFOP>
          <uCom>UN</uCom>
          <qCom>5.0000</qCom>
          <vUnCom>285.0000</vUnCom>
          <vProd>1425.00</vProd>
          <vFrete>30.00</vFrete>
        </prod>
        <imposto>
          <ICMS><ICMS10><vICMSST>115.00</vICMSST></ICMS10></ICMS>
          <IPI><IPITrib><vIPI>42.75</vIPI></IPITrib></IPI>
        </imposto>
      </det>
      <total>
        <ICMSTot>
          <vProd>3724.80</vProd>
          <vFrete>80.00</vFrete>
          <vDesc>0.00</vDesc>
          <vST>298.60</vST>
          <vIPI>114.05</vIPI>
          <vNF>4217.45</vNF>
        </ICMSTot>
      </total>
      <cobr>
        <dup>
          <nDup>001</nDup>
          <dVenc>2026-12-28</dVenc>
          <vDup>2108.73</vDup>
        </dup>
        <dup>
          <nDup>002</nDup>
          <dVenc>2027-01-28</dVenc>
          <vDup>2108.72</vDup>
        </dup>
      </cobr>
    </infNFe>
  </NFe>
</nfeProc>
"""
