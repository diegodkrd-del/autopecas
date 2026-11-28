"""
Servidor Web & API REST B2B de Alta Performance (AutoEncyclo)
Zero dependências externas obrigatórias (roda nativamente no Python 3.11+ com SQLite3 + FTS5 + ThreadingHTTPServer).
Serve tanto a API JSON `/api/*` quanto o Front-end Clean Bento Sandbox em `/`.
"""
import base64
import json
import mimetypes
import os
import re
import sqlite3
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from build_database import rebuild_fts_index
from services import (
    SAMPLE_CSV_TEMPLATE,
    auto_inherit_family_new_years,
    import_parts_spreadsheet,
    import_tecdoc_fraga_json,
    inherit_parts_between_versions,
    run_annual_vehicle_sync,
)
from wms_nfe import (
    SAMPLE_SUPPLIER_NFE_XML,
    confirm_nfe_putaway_and_stock,
    ensure_wms_schema,
    get_staged_nfe_detail,
    parse_and_stage_nfe_xml,
)
from store_hub import (
    create_sale_order,
    ensure_store_hub_schema,
    flush_outbox_queue,
    get_accounting_and_inout_dashboard,
    get_lan_network_info,
    get_store_settings,
    trigger_remote_git_update,
    update_store_settings,
)
from voice_olist_agent import ensure_voice_schema, execute_voice_command
from email_mobile_ops import (
    enqueue_mobile_to_pc_job,
    ensure_email_mobile_schema,
    get_email_and_followup_overview,
    poll_and_claim_pc_print_jobs,
    scan_and_triage_emails,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "autoencyclo.sqlite")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    ensure_email_mobile_schema(conn)
    return conn


class AutoEncycloHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        # Log limpo apenas para chamadas de erro ou mutação
        return

    def _send_json(self, data: dict | list, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, body: bytes, content_type: str, status: int = 200, extra_headers: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if path.startswith("/api/"):
            try:
                self.handle_api_get(path, qs)
            except Exception as exc:
                traceback.print_exc()
                self._send_json({"error": str(exc)}, status=500)
            return

        # Servir arquivos estáticos do Front-end
        rel = path.lstrip("/") or "index.html"
        safe_path = os.path.normpath(os.path.join(FRONTEND_DIR, rel))
        if not safe_path.startswith(FRONTEND_DIR) or not os.path.isfile(safe_path):
            safe_path = os.path.join(FRONTEND_DIR, "index.html")

        with open(safe_path, "rb") as f:
            content = f.read()
        ctype, _ = mimetypes.guess_type(safe_path)
        if safe_path.endswith(".js"):
            ctype = "application/javascript; charset=utf-8"
        elif safe_path.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        elif safe_path.endswith(".html"):
            ctype = "text/html; charset=utf-8"
        self._send_bytes(content, ctype or "application/octet-stream", extra_headers={"Cache-Control": "no-cache"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            self.handle_api_post(parsed.path)
        except Exception as exc:
            traceback.print_exc()
            self._send_json({"error": str(exc)}, status=500)

    # ------------------------------------------------------------------------
    # ROTAS GET DA API
    # ------------------------------------------------------------------------
    def handle_api_get(self, path: str, qs: dict[str, str]) -> None:
        conn = get_conn()
        try:
            if path == "/api/stats":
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

                self._send_json(
                    {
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
                )
                return

            if path == "/api/brands":
                q = (qs.get("q") or "").strip().lower()
                v_type = (qs.get("vehicle_type") or "").strip()
                sql = """
                    SELECT
                        b.id, b.fipe_code, b.vehicle_type, b.slug, b.name, b.display_name, b.logo_abbr,
                        b.country, b.is_popular, b.tecdoc_mfr_id, b.fraga_brand_code,
                        COUNT(DISTINCT mf.id) AS families_count,
                        COALESCE(SUM(mf.versions_count), 0) AS versions_count
                    FROM brands b
                    LEFT JOIN model_families mf ON mf.brand_id = b.id
                    WHERE (? = '' OR b.vehicle_type = ?)
                      AND (? = '' OR LOWER(b.display_name) LIKE ? OR LOWER(b.name) LIKE ?)
                    GROUP BY b.id
                    HAVING families_count > 0
                    ORDER BY b.is_popular DESC, b.display_name ASC
                """
                like_q = f"%{q}%"
                rows = [dict(r) for r in conn.execute(sql, (v_type, v_type, q, like_q, like_q)).fetchall()]
                self._send_json(rows)
                return

            m_fam = re.match(r"^/api/brands/(\d+)/families$", path)
            if m_fam:
                brand_id = int(m_fam.group(1))
                q = (qs.get("q") or "").strip().lower()
                cat = (qs.get("category") or "").strip()
                sql = """
                    SELECT
                        mf.id, mf.brand_id, mf.slug, mf.name, mf.body_category,
                        mf.min_year, mf.max_year, mf.versions_count
                    FROM model_families mf
                    WHERE mf.brand_id = ?
                      AND (? = '' OR LOWER(mf.name) LIKE ?)
                      AND (? = '' OR mf.body_category = ?)
                    ORDER BY mf.versions_count DESC, mf.name ASC
                """
                rows = [dict(r) for r in conn.execute(sql, (brand_id, q, f"%{q}%", cat, cat)).fetchall()]
                self._send_json(rows)
                return

            m_yrs = re.match(r"^/api/families/(\d+)/years$", path)
            if m_yrs:
                family_id = int(m_yrs.group(1))
                rows = conn.execute(
                    """
                    SELECT
                        vv.model_year,
                        COUNT(*) AS versions_count,
                        COUNT(DISTINCT pa.part_id) AS mapped_parts_count
                    FROM vehicle_versions vv
                    LEFT JOIN part_applications pa ON pa.vehicle_version_id = vv.id
                    WHERE vv.family_id = ?
                    GROUP BY vv.model_year
                    ORDER BY vv.model_year DESC
                    """,
                    (family_id,),
                ).fetchall()
                self._send_json([dict(r) for r in rows])
                return

            m_vers = re.match(r"^/api/families/(\d+)/versions$", path)
            if m_vers:
                family_id = int(m_vers.group(1))
                year_str = (qs.get("year") or "").strip()
                params: list = [family_id]
                yr_clause = ""
                if year_str.isdigit():
                    yr_clause = "AND vv.model_year = ?"
                    params.append(int(year_str))

                rows = conn.execute(
                    f"""
                    SELECT
                        vv.id, vv.brand_id, vv.family_id, vv.fipe_code, vv.raw_model_name,
                        vv.version_name, vv.model_year, vv.fuel, vv.displacement, vv.valves,
                        vv.aspiration, vv.engine_family, vv.power_hp, vv.transmission,
                        vv.body_type, vv.mechanical_specs_json, vv.fipe_price_brl, vv.reference_month,
                        COUNT(DISTINCT pa.part_id) AS mapped_parts_count
                    FROM vehicle_versions vv
                    LEFT JOIN part_applications pa ON pa.vehicle_version_id = vv.id
                    WHERE vv.family_id = ? {yr_clause}
                    GROUP BY vv.id
                    ORDER BY vv.model_year DESC, vv.displacement ASC, vv.version_name ASC
                    """,
                    params,
                ).fetchall()
                result = []
                for r in rows:
                    d = dict(r)
                    d["mechanical_specs"] = json.loads(d.pop("mechanical_specs_json") or "{}")
                    result.append(d)
                self._send_json(result)
                return

            m_tree = re.match(r"^/api/vehicles/(\d+)/tree$", path)
            if m_tree:
                version_id = int(m_tree.group(1))
                veh = conn.execute(
                    """
                    SELECT
                        vv.*, b.display_name AS brand_name, b.logo_abbr AS brand_abbr,
                        mf.name AS family_name, mf.body_category
                    FROM vehicle_versions vv
                    JOIN brands b ON b.id = vv.brand_id
                    JOIN model_families mf ON mf.id = vv.family_id
                    WHERE vv.id = ?
                    """,
                    (version_id,),
                ).fetchone()
                if not veh:
                    self._send_json({"error": "Veículo não encontrado"}, status=404)
                    return

                veh_dict = dict(veh)
                veh_dict["mechanical_specs"] = json.loads(veh_dict.pop("mechanical_specs_json") or "{}")

                # Buscar sistemas e todas as 88 subcategorias universais
                systems = [dict(r) for r in conn.execute("SELECT * FROM part_systems ORDER BY display_order ASC").fetchall()]
                subcats = [dict(r) for r in conn.execute("SELECT * FROM part_subcategories ORDER BY system_id, display_order ASC").fetchall()]

                # Buscar peças aplicadas neste veículo específico (incluindo endereço da prateleira WMS!)
                app_rows = conn.execute(
                    """
                    SELECT
                        pa.id AS application_id, pa.position, pa.application_notes, pa.verified, pa.source AS app_source,
                        p.id AS part_id, p.subcategory_id, p.distributor_sku, p.name,
                        p.manufacturer_brand, p.manufacturer_code, p.oem_code, p.unit,
                        p.specs_json, p.wholesale_price_brl, p.cost_price_brl, p.stock_qty,
                        p.tecdoc_article_id, p.fraga_part_id,
                        sl.code AS shelf_code, sl.aisle_label AS shelf_aisle_label
                    FROM part_applications pa
                    JOIN parts p ON p.id = pa.part_id
                    LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
                    WHERE pa.vehicle_version_id = ?
                    ORDER BY p.manufacturer_brand ASC, p.name ASC
                    """,
                    (version_id,),
                ).fetchall()

                part_ids = list({r["part_id"] for r in app_rows})
                cross_by_part: dict[int, list] = {}
                if part_ids:
                    placeholders = ",".join(["?"] * len(part_ids))
                    for cr in conn.execute(
                        f"SELECT part_id, ref_type, brand_name, ref_code FROM part_cross_refs WHERE part_id IN ({placeholders})",
                        part_ids,
                    ):
                        cross_by_part.setdefault(cr["part_id"], []).append(dict(cr))

                parts_by_subcat: dict[int, list] = {}
                for ar in app_rows:
                    ad = dict(ar)
                    ad["specs"] = json.loads(ad.pop("specs_json") or "{}")
                    ad["cross_refs"] = cross_by_part.get(ad["part_id"], [])
                    parts_by_subcat.setdefault(ad["subcategory_id"], []).append(ad)

                subcats_by_sys: dict[int, list] = {}
                for sc in subcats:
                    sc_parts = parts_by_subcat.get(sc["id"], [])
                    sc["parts"] = sc_parts
                    sc["parts_count"] = len(sc_parts)
                    subcats_by_sys.setdefault(sc["system_id"], []).append(sc)

                total_linked = 0
                for sy in systems:
                    sy_subcats = subcats_by_sys.get(sy["id"], [])
                    sy["subcategories"] = sy_subcats
                    sy["subcategories_count"] = len(sy_subcats)
                    sy["parts_count"] = sum(s["parts_count"] for s in sy_subcats)
                    sy["covered_subcategories"] = sum(1 for s in sy_subcats if s["parts_count"] > 0)
                    total_linked += sy["parts_count"]

                # Sugestões de versões irmãs (mesma família) que possuem peças para herança rápida
                donor_candidates = [
                    dict(r)
                    for r in conn.execute(
                        """
                        SELECT vv.id, vv.model_year, vv.version_name, vv.fuel, COUNT(pa.id) AS parts_count
                        FROM vehicle_versions vv
                        JOIN part_applications pa ON pa.vehicle_version_id = vv.id
                        WHERE vv.family_id = ? AND vv.id != ?
                        GROUP BY vv.id
                        HAVING parts_count > 0
                        ORDER BY ABS(vv.model_year - ?) ASC, parts_count DESC
                        LIMIT 8
                        """,
                        (veh_dict["family_id"], version_id, veh_dict["model_year"]),
                    ).fetchall()
                ]

                self._send_json(
                    {
                        "vehicle": veh_dict,
                        "total_linked_parts": total_linked,
                        "systems": systems,
                        "donor_candidates": donor_candidates,
                    }
                )
                return

            m_inter = re.match(r"^/api/parts/(\d+)/interchangeability$", path)
            if m_inter:
                part_id = int(m_inter.group(1))
                part = conn.execute(
                    """
                    SELECT p.*, sc.name AS subcategory_name, sc.code AS subcategory_code, sy.name AS system_name
                    FROM parts p
                    JOIN part_subcategories sc ON sc.id = p.subcategory_id
                    JOIN part_systems sy ON sy.id = sc.system_id
                    WHERE p.id = ?
                    """,
                    (part_id,),
                ).fetchone()
                if not part:
                    self._send_json({"error": "Peça não encontrada"}, status=404)
                    return

                p_dict = dict(part)
                p_dict["specs"] = json.loads(p_dict.pop("specs_json") or "{}")
                p_dict["cross_refs"] = [
                    dict(r)
                    for r in conn.execute(
                        "SELECT ref_type, brand_name, ref_code FROM part_cross_refs WHERE part_id = ? ORDER BY ref_type, brand_name",
                        (part_id,),
                    ).fetchall()
                ]

                compat_families = [
                    dict(r)
                    for r in conn.execute(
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
                        (part_id,),
                    ).fetchall()
                ]

                self._send_json({"part": p_dict, "compatible_families": compat_families})
                return

            if path == "/api/parts/catalog":
                subcat_id = qs.get("subcategory_id")
                q = (qs.get("q") or "").strip().lower()
                clauses = ["1=1"]
                params = []
                if subcat_id and subcat_id.isdigit():
                    clauses.append("p.subcategory_id = ?")
                    params.append(int(subcat_id))
                if q:
                    clauses.append(
                        "(LOWER(p.name) LIKE ? OR LOWER(p.distributor_sku) LIKE ? OR LOWER(p.oem_code) LIKE ? OR LOWER(p.manufacturer_code) LIKE ?)"
                    )
                    params.extend([f"%{q}%"] * 4)
                rows = conn.execute(
                    f"""
                    SELECT p.id, p.subcategory_id, p.distributor_sku, p.name, p.manufacturer_brand,
                           p.manufacturer_code, p.oem_code, p.unit, p.wholesale_price_brl, p.stock_qty,
                           sc.code AS subcategory_code, sc.name AS subcategory_name
                    FROM parts p
                    JOIN part_subcategories sc ON sc.id = p.subcategory_id
                    WHERE {' AND '.join(clauses)}
                    ORDER BY p.updated_at DESC, p.id DESC
                    LIMIT 60
                    """,
                    params,
                ).fetchall()
                self._send_json([dict(r) for r in rows])
                return

            if path == "/api/subcategories":
                rows = conn.execute(
                    """
                    SELECT sc.id, sc.code, sc.name, sy.name AS system_name
                    FROM part_subcategories sc
                    JOIN part_systems sy ON sy.id = sc.system_id
                    ORDER BY sy.display_order ASC, sc.display_order ASC
                    """
                ).fetchall()
                self._send_json([dict(r) for r in rows])
                return

            if path == "/api/search":
                raw_q = (qs.get("q") or "").strip()
                if len(raw_q) < 2:
                    self._send_json({"vehicles": [], "parts": []})
                    return

                tokens = [re.sub(r"[^\w]", "", t) for t in raw_q.split() if re.sub(r"[^\w]", "", t)]
                fts_query = " AND ".join(f"{t}*" for t in tokens) if tokens else ""

                vehicles = []
                parts = []

                if fts_query:
                    fts_rows = conn.execute(
                        """
                        SELECT entity_type, entity_id, title, subtitle
                        FROM global_search_fts
                        WHERE global_search_fts MATCH ?
                        LIMIT 24
                        """,
                        (fts_query,),
                    ).fetchall()

                    fam_ids = [int(r["entity_id"]) for r in fts_rows if r["entity_type"] == "vehicle_family"]
                    part_ids = [int(r["entity_id"]) for r in fts_rows if r["entity_type"] == "part"]

                    if fam_ids:
                        ph = ",".join(["?"] * len(fam_ids))
                        vehicles = [
                            dict(r)
                            for r in conn.execute(
                                f"""
                                SELECT mf.id AS family_id, mf.brand_id, b.display_name AS brand_name,
                                       mf.name AS family_name, mf.body_category, mf.min_year, mf.max_year, mf.versions_count
                                FROM model_families mf
                                JOIN brands b ON b.id = mf.brand_id
                                WHERE mf.id IN ({ph})
                                LIMIT 12
                                """,
                                fam_ids,
                            ).fetchall()
                        ]

                    if part_ids:
                        ph = ",".join(["?"] * len(part_ids))
                        parts = [
                            dict(r)
                            for r in conn.execute(
                                f"""
                                SELECT p.id AS part_id, p.distributor_sku, p.name, p.manufacturer_brand,
                                       p.manufacturer_code, p.oem_code, p.wholesale_price_brl, p.stock_qty,
                                       sc.name AS subcategory_name
                                FROM parts p
                                JOIN part_subcategories sc ON sc.id = p.subcategory_id
                                WHERE p.id IN ({ph})
                                LIMIT 12
                                """,
                                part_ids,
                            ).fetchall()
                        ]

                # Busca complementar direta por Código FIPE (ex: 001267-0) ou Código Cruzado Exato
                if "-" in raw_q or any(ch.isdigit() for ch in raw_q):
                    like_code = f"%{raw_q.upper()}%"
                    extra_parts = [
                        dict(r)
                        for r in conn.execute(
                            """
                            SELECT DISTINCT p.id AS part_id, p.distributor_sku, p.name, p.manufacturer_brand,
                                   p.manufacturer_code, p.oem_code, p.wholesale_price_brl, p.stock_qty,
                                   sc.name AS subcategory_name
                            FROM parts p
                            JOIN part_subcategories sc ON sc.id = p.subcategory_id
                            LEFT JOIN part_cross_refs cr ON cr.part_id = p.id
                            WHERE UPPER(p.oem_code) LIKE ? OR UPPER(p.manufacturer_code) LIKE ?
                               OR UPPER(p.distributor_sku) LIKE ? OR UPPER(cr.ref_code) LIKE ?
                            LIMIT 10
                            """,
                            (like_code, like_code, like_code, like_code),
                        ).fetchall()
                    ]
                    seen_p = {p["part_id"] for p in parts}
                    for ep in extra_parts:
                        if ep["part_id"] not in seen_p:
                            parts.append(ep)

                self._send_json({"vehicles": vehicles, "parts": parts})
                return

            if path == "/api/import/template.csv":
                csv_bytes = ("\ufeff" + SAMPLE_CSV_TEMPLATE).encode("utf-8")
                self._send_bytes(
                    csv_bytes,
                    "text/csv; charset=utf-8",
                    extra_headers={"Content-Disposition": 'attachment; filename="modelo_importacao_autopecas_b2b.csv"'},
                )
                return

            if path == "/api/sync/logs":
                rows = [
                    dict(r)
                    for r in conn.execute("SELECT * FROM sync_logs ORDER BY id DESC LIMIT 20").fetchall()
                ]
                self._send_json(rows)
                return

            # ----------------------------------------------------------------
            # ROTAS FASE A: WMS DE PRATELEIRAS & ENTRADA DE NF-e (XML SEFAZ)
            # ----------------------------------------------------------------
            if path == "/api/wms/shelves":
                shelves = [
                    dict(r)
                    for r in conn.execute(
                        """
                        SELECT
                            sl.*,
                            COUNT(p.id) AS skus_count,
                            COALESCE(SUM(p.stock_qty), 0) AS total_units,
                            ROUND(COALESCE(SUM(p.stock_qty * COALESCE(p.cost_price_brl, p.wholesale_price_brl * 0.62, 0)), 0), 2) AS stock_cost_value,
                            ROUND(COALESCE(SUM(p.stock_qty * COALESCE(p.wholesale_price_brl, 0)), 0), 2) AS stock_sale_value
                        FROM shelf_locations sl
                        LEFT JOIN parts p ON p.shelf_location_id = sl.id
                        WHERE sl.active = 1
                        GROUP BY sl.id
                        ORDER BY sl.aisle ASC, sl.rack ASC, sl.level ASC, sl.bin_box ASC
                        """
                    ).fetchall()
                ]
                parts_on_shelves = {}
                for pr in conn.execute(
                    """
                    SELECT p.id, p.shelf_location_id, p.distributor_sku, p.name, p.manufacturer_brand,
                           p.manufacturer_code, p.oem_code, p.ean_gtin, p.stock_qty, p.min_stock,
                           p.cost_price_brl, p.wholesale_price_brl, p.unit
                    FROM parts p
                    WHERE p.shelf_location_id IS NOT NULL
                    ORDER BY p.stock_qty ASC, p.name ASC
                    """
                ):
                    parts_on_shelves.setdefault(pr["shelf_location_id"], []).append(dict(pr))

                for sh in shelves:
                    sh["items"] = parts_on_shelves.get(sh["id"], [])
                    sh["low_stock_count"] = sum(1 for x in sh["items"] if x["stock_qty"] <= (x["min_stock"] or 5))

                outbox_pending = conn.execute("SELECT COUNT(*) FROM sync_outbox_queue WHERE status = 'PENDING'").fetchone()[0]
                self._send_json({"shelves": shelves, "outbox_pending": outbox_pending})
                return

            if path == "/api/wms/nfe/sample.xml":
                xml_b = SAMPLE_SUPPLIER_NFE_XML.encode("utf-8")
                self._send_bytes(
                    xml_b,
                    "application/xml; charset=utf-8",
                    extra_headers={"Content-Disposition": 'attachment; filename="nfe_fornecedor_exemplo_sefaz.xml"'},
                )
                return

            if path == "/api/wms/nfe":
                nfes = [
                    dict(r)
                    for r in conn.execute(
                        """
                        SELECT n.*,
                               (SELECT COUNT(*) FROM nfe_import_items ni WHERE ni.nfe_id = n.id) AS items_count,
                               (SELECT COALESCE(SUM(qty_to_stock), 0) FROM nfe_import_items ni WHERE ni.nfe_id = n.id) AS total_units
                        FROM nfe_imports n
                        ORDER BY n.id DESC
                        LIMIT 30
                        """
                    ).fetchall()
                ]
                for n in nfes:
                    n["installments"] = json.loads(n.pop("installments_json") or "[]")
                outbox_summary = [
                    dict(r)
                    for r in conn.execute(
                        "SELECT target_system, status, COUNT(*) AS cnt FROM sync_outbox_queue GROUP BY target_system, status"
                    ).fetchall()
                ]
                self._send_json({"nfes": nfes, "outbox_summary": outbox_summary})
                return

            m_nfe_det = re.match(r"^/api/wms/nfe/(\d+)$", path)
            if m_nfe_det:
                self._send_json(get_staged_nfe_detail(conn, int(m_nfe_det.group(1))))
                return

            # ----------------------------------------------------------------
            # ROTAS FASES B, C, D e E: PDV BALCÃO, CONTÁBIL/IN-OUT, E-COMMERCE & SERVIDOR CENTRAL
            # ----------------------------------------------------------------
            if path == "/api/hub/dashboard":
                dash = get_accounting_and_inout_dashboard(conn)
                dash["settings"] = get_store_settings(conn)
                dash["network"] = get_lan_network_info(int(os.environ.get("PORT", "8765")))
                dash["outbox_pending"] = conn.execute(
                    "SELECT COUNT(*) FROM sync_outbox_queue WHERE status = 'PENDING'"
                ).fetchone()[0]
                self._send_json(dash)
                return

            if path == "/api/hub/pos-products":
                q = (qs.get("q") or "").strip().lower()
                like_q = f"%{q}%"
                rows = [
                    dict(r)
                    for r in conn.execute(
                        """
                        SELECT p.id, p.distributor_sku, p.name, p.manufacturer_brand, p.manufacturer_code,
                               p.oem_code, p.ean_gtin, p.unit, p.stock_qty, p.min_stock,
                               p.cost_price_brl, p.wholesale_price_brl,
                               COALESCE(sl.code, 'BALCÃO') AS shelf_code,
                               COALESCE(sl.aisle_label, '') AS shelf_aisle_label,
                               sc.name AS subcategory_name
                        FROM parts p
                        JOIN part_subcategories sc ON sc.id = p.subcategory_id
                        LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
                        WHERE (? = '' OR LOWER(p.name) LIKE ? OR LOWER(p.distributor_sku) LIKE ?
                               OR LOWER(p.manufacturer_code) LIKE ? OR LOWER(p.oem_code) LIKE ?
                               OR p.ean_gtin = ?)
                        ORDER BY p.stock_qty DESC, p.name ASC
                        LIMIT 50
                        """,
                        (q, like_q, like_q, like_q, like_q, q),
                    ).fetchall()
                ]
                self._send_json(rows)
                return

            if path == "/api/ecommerce/catalog":
                settings = get_store_settings(conn)
                items = [
                    dict(r)
                    for r in conn.execute(
                        """
                        SELECT p.id, p.distributor_sku, p.name, p.manufacturer_brand, p.manufacturer_code,
                               p.oem_code, p.unit, p.stock_qty, p.wholesale_price_brl,
                               sc.name AS subcategory_name, sy.name AS system_name
                        FROM parts p
                        JOIN part_subcategories sc ON sc.id = p.subcategory_id
                        JOIN part_systems sy ON sy.id = sc.system_id
                        WHERE p.stock_qty > 0
                        ORDER BY p.stock_qty DESC, p.name ASC
                        """
                    ).fetchall()
                ]
                self._send_json(
                    {
                        "store_name": settings.get("ecommerce_title") or settings.get("store_trade_name"),
                        "whatsapp": settings.get("store_whatsapp"),
                        "city_uf": settings.get("store_city_uf"),
                        "items": items,
                    }
                )
                return

            if path == "/api/voice/history":
                logs = [
                    dict(r)
                    for r in conn.execute("SELECT * FROM voice_command_logs ORDER BY id DESC LIMIT 20").fetchall()
                ]
                invs = [
                    dict(r)
                    for r in conn.execute("SELECT * FROM issued_invoices ORDER BY id DESC LIMIT 10").fetchall()
                ]
                self._send_json({"logs": logs, "recent_invoices": invs})
                return

            if path == "/api/ops/emails":
                self._send_json(get_email_and_followup_overview(conn))
                return

            if path == "/api/ops/pc-print-poll":
                self._send_json({"jobs": poll_and_claim_pc_print_jobs(conn)})
                return

            self._send_json({"error": f"Endpoint não encontrado: {path}"}, status=404)
        finally:
            conn.close()

    # ------------------------------------------------------------------------
    # ROTAS POST DA API
    # ------------------------------------------------------------------------
    def handle_api_post(self, path: str) -> None:
        payload = self._read_json_body()
        conn = get_conn()
        try:
            if path == "/api/parts/create-and-link":
                sku = (payload.get("distributor_sku") or "").strip().upper()
                name = (payload.get("name") or "").strip()
                subcat_id = int(payload.get("subcategory_id") or 0)
                mfr_brand = (payload.get("manufacturer_brand") or "Aftermarket").strip()
                mfr_code = (payload.get("manufacturer_code") or sku).strip()
                oem_code = (payload.get("oem_code") or "").strip()
                unit = (payload.get("unit") or "UN").strip().upper()
                price = float(payload["wholesale_price_brl"]) if payload.get("wholesale_price_brl") not in (None, "") else None
                stock = int(payload.get("stock_qty") or 0)
                tecdoc_id = (payload.get("tecdoc_article_id") or "").strip() or None
                fraga_id = (payload.get("fraga_part_id") or "").strip() or None

                if not sku or not name or not subcat_id:
                    self._send_json({"error": "SKU, Nome da Peça e Subcategoria são obrigatórios."}, status=400)
                    return

                cur = conn.cursor()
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
                        updated_at=datetime('now')
                    """,
                    (subcat_id, sku, name, mfr_brand, mfr_code, oem_code, unit, price, stock, tecdoc_id, fraga_id),
                )
                part_id = cur.execute("SELECT id FROM parts WHERE distributor_sku = ?", (sku,)).fetchone()[0]

                if oem_code:
                    cur.execute(
                        "INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code) VALUES (?, 'OEM', 'Original Montadora', ?)",
                        (part_id, oem_code),
                    )

                cross_raw = (payload.get("cross_refs_text") or "").strip()
                for item in cross_raw.split("|"):
                    if ":" in item:
                        b_n, r_c = item.split(":", 1)
                        cur.execute(
                            "INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code) VALUES (?, 'EQUIVALENT', ?, ?)",
                            (part_id, b_n.strip(), r_c.strip()),
                        )

                version_id = payload.get("vehicle_version_id")
                apply_family_range = bool(payload.get("apply_family_year_range"))
                position = (payload.get("position") or "Padrão").strip()
                notes = (payload.get("application_notes") or "").strip()
                linked = 0

                if version_id:
                    if apply_family_range:
                        yr_from = int(payload.get("year_from") or 2000)
                        yr_to = int(payload.get("year_to") or 2030)
                        fam_row = cur.execute("SELECT family_id FROM vehicle_versions WHERE id = ?", (int(version_id),)).fetchone()
                        if fam_row:
                            cur.execute(
                                """
                                INSERT OR IGNORE INTO part_applications (part_id, vehicle_version_id, position, application_notes, verified, source)
                                SELECT ?, id, ?, ?, 1, 'MANUAL'
                                FROM vehicle_versions
                                WHERE family_id = ? AND model_year BETWEEN ? AND ?
                                """,
                                (part_id, position, notes, fam_row[0], yr_from, yr_to),
                            )
                            linked = cur.rowcount if cur.rowcount > 0 else 0
                    else:
                        cur.execute(
                            """
                            INSERT OR IGNORE INTO part_applications (part_id, vehicle_version_id, position, application_notes, verified, source)
                            VALUES (?, ?, ?, ?, 1, 'MANUAL')
                            """,
                            (part_id, int(version_id), position, notes),
                        )
                        linked = cur.rowcount if cur.rowcount > 0 else 0

                rebuild_fts_index(conn)
                conn.commit()
                self._send_json({"ok": True, "part_id": part_id, "linked_vehicles": linked})
                return

            if path == "/api/inherit":
                src_id = int(payload["source_version_id"])
                dst_id = int(payload["target_version_id"])
                res = inherit_parts_between_versions(conn, src_id, dst_id)
                self._send_json(res)
                return

            if path == "/api/inherit-family":
                family_id = int(payload["family_id"])
                res = auto_inherit_family_new_years(conn, family_id)
                self._send_json(res)
                return

            if path == "/api/import/spreadsheet":
                filename = payload.get("filename", "import.csv")
                b64_content = payload.get("content_base64", "")
                raw_bytes = base64.b64decode(b64_content)
                res = import_parts_spreadsheet(conn, filename, raw_bytes)
                self._send_json(res)
                return

            if path == "/api/import/tecdoc-fraga":
                res = import_tecdoc_fraga_json(conn, payload)
                self._send_json(res)
                return

            if path == "/api/sync/annual":
                brand_id = int(payload["brand_id"]) if payload.get("brand_id") else None
                token = (payload.get("api_token") or "").strip()
                res = run_annual_vehicle_sync(conn, brand_id=brand_id, api_token=token)
                self._send_json(res)
                return

            # ----------------------------------------------------------------
            # ROTAS POST FASE A: CADASTRO DE PRATELEIRAS & ENTRADA DE NF-e XML
            # ----------------------------------------------------------------
            if path == "/api/wms/shelves":
                aisle = (payload.get("aisle") or "A").strip().upper()
                aisle_label = (payload.get("aisle_label") or f"Corredor {aisle}").strip()
                zone_type = (payload.get("zone_type") or "STANDARD").strip().upper()
                notes = (payload.get("notes") or "").strip()
                cur = conn.cursor()

                created = 0
                if payload.get("batch_mode"):
                    racks_cnt = max(1, min(20, int(payload.get("racks_count") or 2)))
                    levels_cnt = max(1, min(6, int(payload.get("levels_count") or 3)))
                    bins_cnt = max(1, min(10, int(payload.get("bins_count") or 2)))
                    for r_i in range(1, racks_cnt + 1):
                        for l_i in range(1, levels_cnt + 1):
                            for b_i in range(1, bins_cnt + 1):
                                rack_s = f"{r_i:02d}"
                                level_s = f"N{l_i}"
                                bin_s = f"B{b_i:02d}"
                                code = f"{aisle}-{rack_s}-{level_s}-{bin_s}"
                                zt = "HEAVY_FLOOR" if l_i == 1 else zone_type
                                cur.execute(
                                    """
                                    INSERT OR IGNORE INTO shelf_locations (code, aisle, aisle_label, rack, level, bin_box, zone_type, notes)
                                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                                    """,
                                    (code, aisle, aisle_label, rack_s, level_s, bin_s, zt, notes),
                                )
                                created += cur.rowcount if cur.rowcount > 0 else 0
                else:
                    rack_s = (payload.get("rack") or "01").strip().zfill(2)
                    level_s = (payload.get("level") or "N2").strip().upper()
                    bin_s = (payload.get("bin_box") or "B01").strip().upper()
                    code = f"{aisle}-{rack_s}-{level_s}-{bin_s}"
                    cur.execute(
                        """
                        INSERT OR IGNORE INTO shelf_locations (code, aisle, aisle_label, rack, level, bin_box, zone_type, notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (code, aisle, aisle_label, rack_s, level_s, bin_s, zone_type, notes),
                    )
                    created = cur.rowcount if cur.rowcount > 0 else 0

                conn.commit()
                self._send_json({"ok": True, "shelves_created": created})
                return

            if path == "/api/wms/nfe/parse":
                if payload.get("use_sample"):
                    xml_bytes = SAMPLE_SUPPLIER_NFE_XML.encode("utf-8")
                elif payload.get("xml_base64"):
                    xml_bytes = base64.b64decode(payload["xml_base64"])
                elif payload.get("xml_text"):
                    xml_bytes = payload["xml_text"].encode("utf-8")
                else:
                    self._send_json({"error": "Envie um arquivo XML SEFAZ válido."}, status=400)
                    return

                staged = parse_and_stage_nfe_xml(conn, xml_bytes)
                self._send_json(staged)
                return

            m_confirm = re.match(r"^/api/wms/nfe/(\d+)/confirm$", path)
            if m_confirm:
                nfe_id = int(m_confirm.group(1))
                overrides = payload.get("items") or []
                res = confirm_nfe_putaway_and_stock(conn, nfe_id, overrides)
                rebuild_fts_index(conn)
                flush_outbox_queue(conn)
                self._send_json(res)
                return

            if path == "/api/hub/pos-checkout":
                res = create_sale_order(conn, payload)
                self._send_json(res)
                return

            if path == "/api/hub/settings":
                updated = update_store_settings(conn, payload)
                sync_res = flush_outbox_queue(conn)
                self._send_json({"ok": True, "settings": updated, "sync_result": sync_res})
                return

            if path == "/api/hub/flush-sync":
                self._send_json(flush_outbox_queue(conn))
                return

            if path == "/api/hub/remote-update":
                self._send_json(trigger_remote_git_update(BASE_DIR))
                return

            if path == "/api/voice/command":
                res = execute_voice_command(conn, payload)
                self._send_json(res)
                return

            if path == "/api/ops/emails/scan":
                self._send_json(scan_and_triage_emails(conn))
                return

            if path == "/api/ops/followup-done":
                eid = int(payload.get("email_id") or 0)
                if eid:
                    conn.execute("UPDATE processed_emails SET followup_done = 1 WHERE id = ?", (eid,))
                    conn.commit()
                self._send_json({"ok": True})
                return

            if path == "/api/ops/mobile-order":
                res = enqueue_mobile_to_pc_job(conn, BASE_DIR, payload)
                self._send_json(res)
                return

            self._send_json({"error": f"Rota POST desconhecida: {path}"}, status=404)
        finally:
            conn.close()


def run_server(host: str = "0.0.0.0", port: int = 8765) -> None:
    if not os.path.exists(DB_PATH):
        print("[AVISO] Banco não encontrado. Construindo automaticamente...")
        from build_database import build_database
        build_database()

    net = get_lan_network_info(port)
    server = ThreadingHTTPServer((host, port), AutoEncycloHandler)
    print(f"==================================================================")
    print(f" AUTOPEÇAS PRO SERVER — Servidor Central LAN & Offline-First")
    print(f" Acesso neste PC:       {net['local_url']}")
    for u in net["lan_urls"]:
        print(f" Acesso Balcões Wi-Fi:  {u}")
    if net["tailscale_remote_url"]:
        print(f" Acesso Remoto Seguro:  {net['tailscale_remote_url']}")
    print(f"==================================================================")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
        server.server_close()


if __name__ == "__main__":
    p = int(os.environ.get("PORT", "8765"))
    run_server(port=p)
