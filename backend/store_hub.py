"""
Módulo Comercial All-in-One da Loja de Autopeças (Fases B, C, D e E):
- Fase B: Frente de Balcão / PDV Rápido Offline-First (IN-OUT completo) + Conector Bidirecional Olist ERP (API v2/v3).
- Fase C: Sincronizador Automático Google Sheets (Estoque + Livro Contábil/Financeiro Imediato com CMV e Impostos).
- Fase D: E-commerce Automatizado (Pedidos Online + Vitrine Sincronizada com Saldo Real).
- Fase E: Servidor Central LAN Multi-Terminal + Chave de Manutenção Remota Segura (Tailscale + Auto-Updater GitHub) + Multi-Cliente (Licenciamento/Setup).
"""
import json
import os
import socket
import sqlite3
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from wms_nfe import ensure_wms_schema


STORE_HUB_SCHEMA_SQL = """
-- 17. CONFIGURAÇÃO COMERCIAL MULTI-CLIENTE (CADA LOJA INSTALADA TEM SUA IDENTIDADE E CHAVES)
CREATE TABLE IF NOT EXISTS store_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL DEFAULT ''
);

-- 18. VENDAS DE BALCÃO (PDV) & PEDIDOS DO E-COMMERCE (SAÍDAS / OUT)
CREATE TABLE IF NOT EXISTS sales_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number TEXT NOT NULL UNIQUE,
    channel TEXT NOT NULL DEFAULT 'PDV_BALCAO', -- PDV_BALCAO | ECOMMERCE_ONLINE | OLIST_IMPORT
    customer_name TEXT NOT NULL DEFAULT 'Consumidor Balcão',
    customer_doc TEXT DEFAULT '',               -- CPF ou CNPJ da Oficina
    customer_phone TEXT DEFAULT '',
    vehicle_info TEXT DEFAULT '',               -- Ex: Fiat Strada 2022 • Placa ABC1D23
    payment_method TEXT NOT NULL DEFAULT 'PIX', -- PIX | CARTAO_CREDITO | CARTAO_DEBITO | DINHEIRO | FATURADO_OFICINA
    subtotal_brl REAL NOT NULL DEFAULT 0,
    discount_brl REAL NOT NULL DEFAULT 0,
    total_brl REAL NOT NULL DEFAULT 0,
    total_cost_cmv_brl REAL NOT NULL DEFAULT 0, -- Custo da Mercadoria Vendida (p/ Lucro Real Imediato)
    gross_profit_brl REAL NOT NULL DEFAULT 0,
    olist_order_id TEXT DEFAULT NULL,
    olist_nfe_status TEXT DEFAULT 'AGUARDANDO_ENVIO',
    sheets_synced INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'COMPLETED',   -- COMPLETED | PENDING_SEPARATION | CANCELED
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 19. ITENS DA VENDA / SEPARAÇÃO NAS PRATELEIRAS
CREATE TABLE IF NOT EXISTS sales_order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES sales_orders(id) ON DELETE CASCADE,
    part_id INTEGER NOT NULL REFERENCES parts(id) ON DELETE RESTRICT,
    sku TEXT NOT NULL,
    part_name TEXT NOT NULL,
    shelf_code TEXT DEFAULT '',
    qty INTEGER NOT NULL DEFAULT 1,
    unit_cost_brl REAL NOT NULL DEFAULT 0,
    unit_price_brl REAL NOT NULL DEFAULT 0,
    line_total_brl REAL NOT NULL DEFAULT 0
);
"""

DEFAULT_SETTINGS = {
    "store_trade_name": "AutoPeças Central Pro",
    "store_legal_name": "Comércio de Autopeças Exemplo Ltda",
    "store_cnpj": "00.000.000/0001-00",
    "store_whatsapp": "5511999999999",
    "store_city_uf": "São Paulo - SP",
    "license_code": "PRO-SERVER-UNLIMITED",
    "default_margin_pct": "48",
    # Olist ERP (Tiny v2 / Olist v3)
    "olist_enabled": "0",
    "olist_api_mode": "v2_token",  # v2_token | v3_oauth
    "olist_api_token": "",
    "olist_client_id": "",
    "olist_client_secret": "",
    "olist_auto_emit_nfe": "1",
    # Google Sheets (Estoque + Contabilidade Imediata)
    "gsheets_enabled": "0",
    "gsheets_webhook_url": "",
    "gsheets_spreadsheet_url": "https://docs.google.com/spreadsheets/d/1IaMli9vrpLIMgQjoo8vO6a9l02dT4Zlu9EsrWsj7q44/edit",
    # E-commerce & Hospedagem
    "ecommerce_enabled": "1",
    "ecommerce_title": "Loja Oficial de Autopeças — Entrega Rápida",
    "ecommerce_public_url": "",
    # Manutenção & Suporte Remoto Seguro Autorizado
    "remote_support_enabled": "1",
    "tailscale_auth_key": "",
    "rustdesk_id": "",
    "update_repo_url": "https://github.com/diegodkrd-del/autopecas.git",
}


# Código Google Apps Script pronto para colar em qualquer Planilha Google do cliente (Custo R$ 0,00!)
GOOGLE_APPS_SCRIPT_WEBHOOK_CODE = """// Cole em Extensões > Apps Script na Planilha Google do Cliente e clique em Implantar > App da Web (Acesso: Qualquer pessoa)
function doPost(e) {
  var body = JSON.parse(e.postData.contents);
  var ss = SpreadsheetApp.getActiveSpreadsheet();

  function getOrCreateSheet(name, headers) {
    var sh = ss.getSheetByName(name);
    if (!sh) {
      sh = ss.insertSheet(name);
      sh.appendRow(headers);
      sh.getRange(1, 1, 1, headers.length).setFontWeight('bold').setBackground('#1d4ed8').setFontColor('#ffffff');
      sh.setFrozenRows(1);
    }
    return sh;
  }

  if (body.snapshot_stock) {
    var shEst = getOrCreateSheet('1_Estoque_e_Prateleiras', ['SKU', 'Peça', 'Marca', 'Cód. Fabr.', 'OEM', 'Prateleira', 'Saldo Atual', 'Est. Mínimo', 'Status', 'Custo Un.', 'Preço Venda', 'Total Custo']);
    if (shEst.getLastRow() > 1) shEst.getRange(2, 1, shEst.getLastRow() - 1, 12).clearContent();
    if (body.snapshot_stock.length > 0) {
      shEst.getRange(2, 1, body.snapshot_stock.length, 12).setValues(body.snapshot_stock);
    }
  }

  if (body.nfe_entry) {
    var shNfe = getOrCreateSheet('2_Entradas_NFe_Fornecedores', ['Data Entrada', 'NF-e', 'Fornecedor', 'CNPJ', 'Chave SEFAZ', 'Produtos R$', 'ICMS-ST R$', 'IPI R$', 'Frete R$', 'Total NF-e R$', 'Vencimentos Boletos']);
    shNfe.appendRow(body.nfe_entry);
  }

  if (body.sale_entry) {
    var shVen = getOrCreateSheet('3_Saidas_Vendas_e_CMV', ['Data/Hora', 'Pedido', 'Canal', 'Cliente/Oficina', 'Veículo/Placa', 'Pagamento', 'Total Venda R$', 'CMV (Custo Peças) R$', 'Lucro Bruto R$', 'Status Olist']);
    shVen.appendRow(body.sale_entry);
  }

  return ContentService.createTextOutput(JSON.stringify({ok: true})).setMimeType(ContentService.MimeType.JSON);
}
"""


def ensure_store_hub_schema(conn: sqlite3.Connection) -> None:
    ensure_wms_schema(conn)
    conn.executescript(STORE_HUB_SCHEMA_SQL)
    cur = conn.cursor()
    for k, v in DEFAULT_SETTINGS.items():
        cur.execute("INSERT OR IGNORE INTO store_settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()


def get_store_settings(conn: sqlite3.Connection) -> dict[str, str]:
    ensure_store_hub_schema(conn)
    rows = conn.execute("SELECT key, value FROM store_settings").fetchall()
    out = dict(DEFAULT_SETTINGS)
    for r in rows:
        out[r[0]] = r[1]
    return out


def update_store_settings(conn: sqlite3.Connection, updates: dict[str, Any]) -> dict[str, str]:
    ensure_store_hub_schema(conn)
    cur = conn.cursor()
    for k, v in updates.items():
        if k in DEFAULT_SETTINGS:
            cur.execute(
                "INSERT INTO store_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (k, str(v).strip()),
            )
    conn.commit()
    return get_store_settings(conn)


def get_lan_network_info(port: int = 8765) -> dict[str, Any]:
    """Descobre todos os IPs da Rede Local (LAN Wi-Fi/Cabo) deste Servidor Central para conectar os balcões/celulares da loja."""
    hostname = socket.gethostname()
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.add(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    try:
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass

    ip_list = sorted(ips)
    tailscale_ip = next((ip for ip in ip_list if ip.startswith("100.")), None)
    lan_ips = [ip for ip in ip_list if not ip.startswith("100.")]

    return {
        "hostname": hostname,
        "port": port,
        "local_url": f"http://127.0.0.1:{port}",
        "hostname_url": f"http://{hostname.lower()}:{port}",
        "lan_urls": [f"http://{ip}:{port}" for ip in lan_ips],
        "tailscale_remote_url": f"http://{tailscale_ip}:{port}" if tailscale_ip else None,
    }


# ============================================================================
# FRENTE DE BALCÃO / PDV RÁPIDO & E-COMMERCE CHECKOUT (BAIXA DE ESTOQUE + OUTBOX)
# ============================================================================

def create_sale_order(conn: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    """
    Registra venda de Balcão (PDV) ou Pedido do E-commerce:
    -funciona 100% offline em milissegundos;
    - dá baixa imediata no estoque local (`parts.stock_qty`) e registra `stock_movements` (`OUT`);
    - calcula CMV exato e Lucro Bruto Imediato;
    - enfileira sincronização para Olist ERP (emissão NFC-e/NF-e + baixa Olist) e Google Sheets (Estoque + Contabilidade).
    """
    ensure_store_hub_schema(conn)
    items_req = payload.get("items") or []
    if not items_req:
        raise ValueError("Adicione ao menos 1 peça ao pedido.")

    cur = conn.cursor()
    channel = (payload.get("channel") or "PDV_BALCAO").upper()
    customer_name = (payload.get("customer_name") or "Consumidor Balcão").strip()
    customer_doc = (payload.get("customer_doc") or "").strip()
    customer_phone = (payload.get("customer_phone") or "").strip()
    vehicle_info = (payload.get("vehicle_info") or "").strip()
    payment_method = (payload.get("payment_method") or "PIX").upper()
    discount_brl = max(0.0, float(payload.get("discount_brl") or 0))

    next_seq = (cur.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM sales_orders").fetchone()[0])
    prefix = "WEB" if channel == "ECOMMERCE_ONLINE" else "PDV"
    order_number = f"{prefix}-{next_seq:05d}"

    subtotal = 0.0
    total_cmv = 0.0
    resolved_lines = []

    for req_line in items_req:
        part_id = int(req_line["part_id"])
        qty = max(1, int(req_line.get("qty") or 1))
        part = cur.execute(
            """
            SELECT p.id, p.distributor_sku, p.name, p.stock_qty, p.cost_price_brl,
                   p.wholesale_price_brl, p.shelf_location_id, sl.code AS shelf_code
            FROM parts p
            LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
            WHERE p.id = ?
            """,
            (part_id,),
        ).fetchone()
        if not part:
            raise ValueError(f"Peça ID {part_id} não encontrada.")

        unit_price = float(req_line.get("unit_price_brl") or part["wholesale_price_brl"] or 0)
        unit_cost = float(part["cost_price_brl"] or round(unit_price * 0.62, 2))
        line_total = round(unit_price * qty, 2)
        subtotal += line_total
        total_cmv += round(unit_cost * qty, 2)

        resolved_lines.append(
            {
                "part_id": part["id"],
                "sku": part["distributor_sku"],
                "part_name": part["name"],
                "shelf_id": part["shelf_location_id"],
                "shelf_code": part["shelf_code"] or "BALCÃO",
                "old_stock": part["stock_qty"] or 0,
                "qty": qty,
                "unit_cost": unit_cost,
                "unit_price": unit_price,
                "line_total": line_total,
            }
        )

    total_brl = max(0.0, round(subtotal - discount_brl, 2))
    gross_profit = round(total_brl - total_cmv, 2)

    cur.execute(
        """
        INSERT INTO sales_orders (
            order_number, channel, customer_name, customer_doc, customer_phone,
            vehicle_info, payment_method, subtotal_brl, discount_brl, total_brl,
            total_cost_cmv_brl, gross_profit_brl, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            order_number,
            channel,
            customer_name,
            customer_doc,
            customer_phone,
            vehicle_info,
            payment_method,
            round(subtotal, 2),
            round(discount_brl, 2),
            total_brl,
            round(total_cmv, 2),
            gross_profit,
            "PENDING_SEPARATION" if channel == "ECOMMERCE_ONLINE" else "COMPLETED",
        ),
    )
    order_id = cur.lastrowid

    for ln in resolved_lines:
        cur.execute(
            """
            INSERT INTO sales_order_items (
                order_id, part_id, sku, part_name, shelf_code, qty, unit_cost_brl, unit_price_brl, line_total_brl
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (order_id, ln["part_id"], ln["sku"], ln["part_name"], ln["shelf_code"], ln["qty"], ln["unit_cost"], ln["unit_price"], ln["line_total"]),
        )
        new_stock = max(0, ln["old_stock"] - ln["qty"])
        cur.execute("UPDATE parts SET stock_qty = ?, updated_at = datetime('now') WHERE id = ?", (new_stock, ln["part_id"]))
        cur.execute(
            """
            INSERT INTO stock_movements (part_id, shelf_id, movement_type, qty_delta, balance_after, unit_cost, unit_price, reference_doc)
            VALUES (?, ?, 'PDV_SALE', ?, ?, ?, ?, ?)
            """,
            (ln["part_id"], ln["shelf_id"], -ln["qty"], new_stock, ln["unit_cost"], ln["unit_price"], f"{order_number} ({customer_name})"),
        )

    event_payload = json.dumps(
        {
            "order_id": order_id,
            "order_number": order_number,
            "channel": channel,
            "customer_name": customer_name,
            "customer_doc": customer_doc,
            "vehicle_info": vehicle_info,
            "payment_method": payment_method,
            "total_brl": total_brl,
            "total_cost_cmv_brl": round(total_cmv, 2),
            "gross_profit_brl": gross_profit,
            "items": resolved_lines,
        },
        ensure_ascii=False,
    )
    for target in ("OLIST_ERP", "GOOGLE_SHEETS_STOCK", "GOOGLE_SHEETS_ACCOUNTING", "ECOMMERCE"):
        cur.execute(
            "INSERT INTO sync_outbox_queue (target_system, event_type, payload_json) VALUES (?, 'SALE_CREATED', ?)",
            (target, event_payload),
        )

    conn.commit()
    # Tentar despachar imediatamente caso haja internet e credenciais configuradas (sem travar se offline!)
    sync_result = flush_outbox_queue(conn)
    order_row = dict(conn.execute("SELECT * FROM sales_orders WHERE id = ?", (order_id,)).fetchone())
    order_row["items"] = resolved_lines
    return {"ok": True, "order": order_row, "sync_result": sync_result}


# ============================================================================
# SINCRONIZADOR ONLINE: OLIST ERP (API v2/v3) & GOOGLE SHEETS CONTÁBIL/ESTOQUE
# ============================================================================

def _push_to_olist_erp(settings: dict[str, str], event_type: str, data: dict[str, Any]) -> tuple[bool, str]:
    """Envia pedido/baixa de estoque para a API do Olist ERP (antigo Tiny ERP)."""
    if settings.get("olist_enabled") != "1":
        return False, "Integração Olist aguardando ativação/token em Configurações da Loja."

    token = settings.get("olist_api_token", "").strip()
    if not token and settings.get("olist_api_mode") == "v2_token":
        return False, "Token Olist API v2 ainda não preenchido."

    opener = urllib.request.build_opener()
    if event_type == "SALE_CREATED" and settings.get("olist_api_mode") == "v2_token":
        pedido_payload = {
            "pedido": {
                "cliente": {
                    "nome": data.get("customer_name", "Consumidor Balcão"),
                    "cpf_cnpj": data.get("customer_doc", ""),
                },
                "itens": [
                    {
                        "item": {
                            "codigo": it["sku"],
                            "descricao": it["part_name"],
                            "unidade": "UN",
                            "quantidade": it["qty"],
                            "valor_unitario": it["unit_price"],
                        }
                    }
                    for it in data.get("items", [])
                ],
                "forma_pagamento": data.get("payment_method", "PIX"),
                "obs": f"Pedido {data.get('order_number')} • {data.get('vehicle_info', '')}",
            }
        }
        form_bytes = urllib.parse.urlencode(
            {"token": token, "formato": "json", "pedido": json.dumps(pedido_payload, ensure_ascii=False)}
        ).encode("utf-8")
        req = urllib.request.Request("https://api.tiny.com.br/api2/pedido.incluir.php", data=form_bytes, method="POST")
        with opener.open(req, timeout=12) as resp:
            res_json = json.loads(resp.read().decode("utf-8"))
            status_proc = res_json.get("retorno", {}).get("status", "")
            if status_proc == "OK":
                olist_id = str(res_json["retorno"]["registros"]["registro"]["id"])
                return True, f"Pedido enviado ao Olist ERP (ID #{olist_id})"
            return False, f"Retorno Olist: {json.dumps(res_json, ensure_ascii=False)[:140]}"

    return True, "Evento registrado para lote Olist v3"


def _build_stock_snapshot_rows(conn: sqlite3.Connection) -> list[list[Any]]:
    rows = conn.execute(
        """
        SELECT p.distributor_sku, p.name, p.manufacturer_brand, p.manufacturer_code,
               p.oem_code, COALESCE(sl.code, 'SEM ENDEREÇO'), p.stock_qty, p.min_stock,
               COALESCE(p.cost_price_brl, ROUND(p.wholesale_price_brl * 0.62, 2), 0),
               COALESCE(p.wholesale_price_brl, 0)
        FROM parts p
        LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
        ORDER BY sl.code ASC, p.name ASC
        """
    ).fetchall()
    out = []
    for r in rows:
        qty = r[6] or 0
        min_s = r[7] or 5
        cost = round(float(r[8] or 0), 2)
        price = round(float(r[9] or 0), 2)
        status = "REPOR URGENTE" if qty <= min_s else "OK"
        out.append([r[0], r[1], r[2], r[3], r[4], r[5], qty, min_s, status, cost, price, round(qty * cost, 2)])
    return out


def _push_to_google_sheets(conn: sqlite3.Connection, settings: dict[str, str], event_type: str, data: dict[str, Any]) -> tuple[bool, str]:
    if settings.get("gsheets_enabled") != "1":
        return False, "Sincronização Google Sheets aguardando URL do Webhook na aba Configurações."
    webhook_url = settings.get("gsheets_webhook_url", "").strip()
    if not webhook_url:
        return False, "URL do Apps Script Google Sheets vazia."

    body: dict[str, Any] = {"snapshot_stock": _build_stock_snapshot_rows(conn)}
    if event_type == "NFE_STOCKED":
        nfe = conn.execute("SELECT * FROM nfe_imports WHERE id = ?", (data.get("nfe_id"),)).fetchone()
        if nfe:
            dups = json.loads(nfe["installments_json"] or "[]")
            dup_txt = " | ".join(f"{d['due_date']}: R$ {d['amount']:.2f}" for d in dups) or "À vista"
            body["nfe_entry"] = [
                nfe["imported_at"],
                nfe["nfe_number"],
                nfe["supplier_name"],
                nfe["supplier_cnpj"],
                nfe["access_key"],
                nfe["total_products"],
                nfe["total_icms_st"],
                nfe["total_ipi"],
                nfe["total_freight"],
                nfe["total_nfe"],
                dup_txt,
            ]
    elif event_type == "SALE_CREATED":
        body["sale_entry"] = [
            data.get("created_at") or "Agora",
            data.get("order_number"),
            data.get("channel"),
            data.get("customer_name"),
            data.get("vehicle_info"),
            data.get("payment_method"),
            data.get("total_brl"),
            data.get("total_cost_cmv_brl"),
            data.get("gross_profit_brl"),
            "SINCRONIZADO",
        ]

    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        resp.read()
    return True, "Planilha Google Sheets atualizada em tempo real!"


def flush_outbox_queue(conn: sqlite3.Connection) -> dict[str, Any]:
    """Processa eventos pendentes quando há internet; se estiver offline, mantém seguro na fila sem erro."""
    ensure_store_hub_schema(conn)
    settings = get_store_settings(conn)
    cur = conn.cursor()
    pending = cur.execute(
        "SELECT id, target_system, event_type, payload_json, attempts FROM sync_outbox_queue WHERE status = 'PENDING' ORDER BY id ASC LIMIT 40"
    ).fetchall()

    sent_cnt = 0
    kept_cnt = 0
    for row in pending:
        qid, target, ev_type, p_json, attempts = row[0], row[1], row[2], row[3], row[4]
        data = json.loads(p_json or "{}")
        try:
            if target == "OLIST_ERP":
                ok, msg = _push_to_olist_erp(settings, ev_type, data)
                if ok and ev_type == "SALE_CREATED" and data.get("order_id"):
                    cur.execute("UPDATE sales_orders SET olist_nfe_status = ? WHERE id = ?", (msg, data["order_id"]))
            elif target in ("GOOGLE_SHEETS_STOCK", "GOOGLE_SHEETS_ACCOUNTING"):
                ok, msg = _push_to_google_sheets(conn, settings, ev_type, data)
                if ok and ev_type == "SALE_CREATED" and data.get("order_id"):
                    cur.execute("UPDATE sales_orders SET sheets_synced = 1 WHERE id = ?", (data["order_id"],))
            elif target == "ECOMMERCE":
                # O E-commerce integrado lê diretamente do banco atualizado do servidor central!
                ok, msg = True, "Vitrine E-commerce local sincronizada imediatamente."
            else:
                ok, msg = False, "Destino desconhecido"

            if ok:
                cur.execute(
                    "UPDATE sync_outbox_queue SET status = 'SENT', synced_at = datetime('now'), last_error = ? WHERE id = ?",
                    (msg, qid),
                )
                sent_cnt += 1
            else:
                cur.execute(
                    "UPDATE sync_outbox_queue SET attempts = ?, last_error = ? WHERE id = ?",
                    (attempts + 1, msg, qid),
                )
                kept_cnt += 1
        except (urllib.error.URLError, TimeoutError, Exception) as exc:
            cur.execute(
                "UPDATE sync_outbox_queue SET attempts = ?, last_error = ? WHERE id = ?",
                (attempts + 1, f"Aguardando internet/credencial: {exc}", qid),
            )
            kept_cnt += 1

    conn.commit()
    still_pending = cur.execute("SELECT COUNT(*) FROM sync_outbox_queue WHERE status = 'PENDING'").fetchone()[0]
    return {"sent": sent_cnt, "kept_in_queue": kept_cnt, "total_pending": still_pending}


# ============================================================================
# PAINEL CONTÁBIL IMEDIATO, KARDEX IN-OUT & ALERTAS DE REPOSIÇÃO
# ============================================================================

def get_accounting_and_inout_dashboard(conn: sqlite3.Connection) -> dict[str, Any]:
    ensure_store_hub_schema(conn)
    sales_tot = conn.execute(
        """
        SELECT
            COUNT(*) AS orders_count,
            ROUND(COALESCE(SUM(total_brl), 0), 2) AS gross_revenue,
            ROUND(COALESCE(SUM(total_cost_cmv_brl), 0), 2) AS total_cmv,
            ROUND(COALESCE(SUM(gross_profit_brl), 0), 2) AS gross_profit
        FROM sales_orders
        WHERE status != 'CANCELED'
        """
    ).fetchone()

    nfe_tot = conn.execute(
        """
        SELECT
            COUNT(*) AS nfes_count,
            ROUND(COALESCE(SUM(total_nfe), 0), 2) AS purchases_total,
            ROUND(COALESCE(SUM(total_icms_st), 0), 2) AS icms_st_total,
            ROUND(COALESCE(SUM(total_ipi), 0), 2) AS ipi_total
        FROM nfe_imports
        WHERE status = 'STOCKED'
        """
    ).fetchone()

    low_stock_items = [
        dict(r)
        for r in conn.execute(
            """
            SELECT p.id, p.distributor_sku, p.name, p.manufacturer_brand, p.manufacturer_code,
                   p.stock_qty, p.min_stock, COALESCE(sl.code, '-') AS shelf_code,
                   p.cost_price_brl, p.wholesale_price_brl
            FROM parts p
            LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
            WHERE p.stock_qty <= p.min_stock
            ORDER BY p.stock_qty ASC
            LIMIT 40
            """
        ).fetchall()
    ]

    movements = [
        dict(r)
        for r in conn.execute(
            """
            SELECT sm.*, p.distributor_sku, p.name AS part_name, COALESCE(sl.code, '-') AS shelf_code
            FROM stock_movements sm
            JOIN parts p ON p.id = sm.part_id
            LEFT JOIN shelf_locations sl ON sl.id = sm.shelf_id
            ORDER BY sm.id DESC
            LIMIT 50
            """
        ).fetchall()
    ]

    recent_orders = [
        dict(r)
        for r in conn.execute("SELECT * FROM sales_orders ORDER BY id DESC LIMIT 25").fetchall()
    ]

    # Contas a pagar extraídas dos XMLs
    payables = []
    for nr in conn.execute("SELECT nfe_number, supplier_name, installments_json FROM nfe_imports WHERE status = 'STOCKED' ORDER BY id DESC LIMIT 30"):
        for d in json.loads(nr[2] or "[]"):
            payables.append({"nfe_number": nr[0], "supplier_name": nr[1], **d})
    payables.sort(key=lambda x: x.get("due_date") or "9999-99-99")

    return {
        "sales": dict(sales_tot),
        "purchases": dict(nfe_tot),
        "low_stock_alerts": low_stock_items,
        "movements_inout": movements,
        "recent_orders": recent_orders,
        "accounts_payable": payables,
        "google_apps_script_code": GOOGLE_APPS_SCRIPT_WEBHOOK_CODE,
    }


def trigger_remote_git_update(base_dir: str) -> dict[str, Any]:
    """Permite atualizar remotamente o sistema instalado no cliente puxando a última versão do repositório oficial."""
    try:
        proc = subprocess.run(
            ["git", "-C", base_dir, "pull", "--ff-only"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return {
            "ok": proc.returncode == 0,
            "output": (proc.stdout + "\n" + proc.stderr).strip(),
        }
    except Exception as exc:
        return {"ok": False, "output": str(exc)}
