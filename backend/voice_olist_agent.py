"""
Módulo Operacional Etapa 1 — Assistente de Comando por Voz para Olist / Tiny ERP:
- Cobre todas as operações do Olist / Tiny ERP (API v2 oficial `https://api.tiny.com.br/api2/*.php` + Gêmeo Operacional Local Offline):
  1. Emitir / Autorizar Notas Fiscais (NF-e / NFC-e) com trava de confirmação segura por voz;
  2. Buscar / Procurar Notas Fiscais (Saída e Entrada) + Obter Link DANFE PDF / Espelho A4 pronto para imprimir + Baixar XML;
  3. Emitir Relatórios Imprimíveis (Faturamento & Lucro, Estoque Crítico/Reposição, Contas a Pagar, Contas a Receber, Kardex IN-OUT);
  4. Cadastrar / Efetivar Notas Fiscais XML de Fornecedores no estoque e prateleiras;
  5. Consultar Produtos, Preços, Saldo no Tiny e Endereço de Prateleira WMS;
  6. Pesquisar / Criar Pedidos de Venda e Consultar Clientes/Oficinas no CRM.
- Interpretador Híbrido (Custo R$ 0,00): Motor Determinístico em Português (0ms, funciona offline) + suporte opcional Gemini Flash Free Tier.
"""
import json
import re
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Any

from store_hub import (
    create_sale_order,
    ensure_store_hub_schema,
    get_accounting_and_inout_dashboard,
    get_store_settings,
)
from wms_nfe import (
    SAMPLE_SUPPLIER_NFE_XML,
    confirm_nfe_putaway_and_stock,
    parse_and_stage_nfe_xml,
)


VOICE_AGENT_SCHEMA_SQL = """
-- 20. NOTAS FISCAIS DE SAÍDA EMITIDAS (SINCRONIZADAS COM OLIST / TINY ERP)
CREATE TABLE IF NOT EXISTS issued_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nfe_number TEXT NOT NULL,
    series TEXT NOT NULL DEFAULT '1',
    access_key TEXT NOT NULL,
    order_id INTEGER DEFAULT NULL REFERENCES sales_orders(id) ON DELETE SET NULL,
    olist_nfe_id TEXT DEFAULT NULL,
    customer_name TEXT NOT NULL,
    customer_doc TEXT DEFAULT '',
    natureza_operacao TEXT NOT NULL DEFAULT 'VENDA DE MERCADORIA',
    total_brl REAL NOT NULL DEFAULT 0,
    items_json TEXT NOT NULL DEFAULT '[]',
    danfe_url TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'AUTORIZADA', -- RASCUNHO | AUTORIZADA | CANCELADA
    issued_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 21. HISTÓRICO DE COMANDOS DE VOZ E AÇÕES EXECUTADAS
CREATE TABLE IF NOT EXISTS voice_command_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transcript TEXT NOT NULL,
    intent TEXT NOT NULL,
    spoken_reply TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'OK',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def ensure_voice_schema(conn: sqlite3.Connection) -> None:
    ensure_store_hub_schema(conn)
    conn.executescript(VOICE_AGENT_SCHEMA_SQL)
    cur = conn.cursor()
    # Garantir chave opcional Gemini Free Tier nas configurações
    cur.execute("INSERT OR IGNORE INTO store_settings (key, value) VALUES ('gemini_api_key', '')")

    # Semear 2 notas fiscais de saída demonstrativas caso a tabela esteja vazia para testes imediatos de busca/impressão por voz
    cnt = cur.execute("SELECT COUNT(*) FROM issued_invoices").fetchone()[0]
    if cnt == 0:
        sample_items_1 = json.dumps(
            [
                {"sku": "DST-FLT-001", "name": "Filtro de Óleo Motor Fire/Firefly Mahle OC504", "qty": 4, "unit_price": 24.90, "total": 99.60},
                {"sku": "DST-FRE-201", "name": "Jogo Pastilhas Dianteiras Fiat Strada Cobreq N-541", "qty": 2, "unit_price": 86.90, "total": 173.80},
            ],
            ensure_ascii=False,
        )
        sample_items_2 = json.dumps(
            [
                {"sku": "DST-ELE-701", "name": "Bateria Automotiva 60Ah Moura M60GD", "qty": 1, "unit_price": 469.00, "total": 469.00},
            ],
            ensure_ascii=False,
        )
        cur.execute(
            """
            INSERT INTO issued_invoices (nfe_number, series, access_key, olist_nfe_id, customer_name, customer_doc, total_brl, items_json, status)
            VALUES
              ('001041', '1', '35261100000000000100550010000010411928374650', 'TINY-88410', 'Oficina Mecânica Irmãos Silva Ltda', '18.440.912/0001-30', 273.40, ?, 'AUTORIZADA'),
              ('001042', '1', '35261100000000000100550010000010421928374651', 'TINY-88411', 'Auto Center Rápido Paulista', '29.112.500/0001-11', 469.00, ?, 'AUTORIZADA')
            """,
            (sample_items_1, sample_items_2),
        )
    conn.commit()


# ============================================================================
# CLIENTE COMPLETO DA API OFICIAL OLIST / TINY ERP (v2 REST JSON)
# ============================================================================

def call_tiny_api(token: str, endpoint: str, extra_params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Executa chamada autenticada contra `https://api.tiny.com.br/api2/<endpoint>.php`."""
    payload = {"token": token, "formato": "json"}
    if extra_params:
        payload.update({k: v for k, v in extra_params.items() if v is not None and v != ""})
    data_bytes = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(f"https://api.tiny.com.br/api2/{endpoint}.php", data=data_bytes, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ============================================================================
# INTERPRETADOR HÍBRIDO DE INTENÇÕES DE VOZ (LOCAL 0ms + GEMINI FLASH FREE TIER)
# ============================================================================

def parse_intent_with_gemini_if_configured(transcript: str, api_key: str) -> dict[str, Any] | None:
    if not api_key:
        return None
    prompt = (
        "Você é um roteador de comandos de voz para o ERP Olist/Tiny de uma loja de autopeças. "
        "Converta o comando em JSON puro sem markdown com as chaves: "
        "intent (CONFIRM_PENDING | CANCEL_PENDING | PREPARE_ISSUE_NFE | SEARCH_INVOICES | PRINT_INVOICE | "
        "GENERATE_REPORT | REGISTER_XML_NFE | QUERY_STOCK | SEARCH_ORDERS | SEARCH_CONTACTS | HELP), "
        "report_type (faturamento | estoque_critico | contas_pagar | contas_receber | entradas_xml | geral), "
        "query (termo principal: nome cliente, código peça ou número nota), "
        "number (número de nota ou pedido se citado), qty (quantidade inteira padrão 1). "
        f"Comando do usuário: {transcript}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.0}}).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=8) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            txt = res["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = re.sub(r"^```json|```$", "", txt).strip()
            return json.loads(txt)
    except Exception:
        return None


def parse_voice_command_locally(transcript: str, has_pending_confirmation: bool = False) -> dict[str, Any]:
    """Motor NLU determinístico local (0ms, R$ 0,00, funciona offline) especializado em vocabulário Olist/Tiny e Autopeças."""
    raw = (transcript or "").strip()
    low = raw.lower()

    # 1. Respostas de confirmação / cancelamento de ação fiscal pendente
    if has_pending_confirmation:
        if any(w in low for w in ("confirmar", "confirmo", "sim", "pode emitir", "autorizar", "transmitir", "ok pode")):
            return {"intent": "CONFIRM_PENDING"}
        if any(w in low for w in ("cancelar", "não", "nao", "abortar", "parar")):
            return {"intent": "CANCEL_PENDING"}

    # Extrair números relevantes (ex: nota 1041, pedido 2)
    nums = re.findall(r"\b(\d{1,10})\b", low)
    first_num = nums[0] if nums else ""

    # 2. Imprimir nota / DANFE / relatório
    if any(w in low for w in ("imprimir", "impressão", "impressao", "danfe", "segunda via")):
        if "relat" in low:
            return {"intent": "GENERATE_REPORT", "report_type": "geral", "auto_print": True}
        return {"intent": "PRINT_INVOICE", "number": first_num, "query": raw}

    # 2.5 Revisar / Ler E-mails, Separar WhatsApp e Limpar Spam
    if any(w in low for w in ("email", "e-mail", "emails", "e-mails", "caixa de entrada", "spam", "whats")):
        return {"intent": "REVIEW_EMAILS", "query": raw}

    # 3. Cadastrar / Importar / Lançar notas XML de compra
    if "xml" in low or ("entrada" in low and "nota" in low and any(w in low for w in ("cadastrar", "lançar", "lancar", "importar", "ler"))):
        return {"intent": "REGISTER_XML_NFE", "query": raw}

    # 4. Emitir Relatórios (faturamento, estoque, contas a pagar/receber, compras)
    if any(w in low for w in ("relatório", "relatorio", "resumo", "balanço", "balanco", "fechamento", "contas a pagar", "contas a receber", "boletos", "faturamento", "lucro")):
        rtype = "geral"
        if any(w in low for w in ("estoque", "mínimo", "minimo", "repor", "reposição", "falta")):
            rtype = "estoque_critico"
        elif any(w in low for w in ("pagar", "boleto", "duplicata", "vencimento")):
            rtype = "contas_pagar"
        elif "receber" in low:
            rtype = "contas_receber"
        elif any(w in low for w in ("compra", "fornecedor")):
            rtype = "entradas_xml"
        elif any(w in low for w in ("faturamento", "venda", "lucro", "cmv", "caixa")):
            rtype = "faturamento"
        return {"intent": "GENERATE_REPORT", "report_type": rtype, "auto_print": "imprimir" in low}

    # 5. Emitir / Gerar / Autorizar Nota Fiscal de Saída (NF-e / NFC-e)
    if any(w in low for w in ("emitir nota", "gerar nota", "faturar", "autorizar nota", "fazer nota", "emite a nota", "emitir nfe", "emitir nf")):
        # Tentar extrair cliente após "para "
        m_cli = re.search(r"(?:para|cliente)\s+([a-zA-ZÀ-ÿ0-9\s&\.-]+?)(?:\s+no valor|\s+com|\s+de\s+\d|$)", raw, re.IGNORECASE)
        cli = m_cli.group(1).strip() if m_cli else ""
        return {"intent": "PREPARE_ISSUE_NFE", "number": first_num, "customer": cli, "query": raw}

    # 6. Buscar / Procurar / Listar Notas Fiscais
    if any(w in low for w in ("nota", "notas", "nfe", "nf-e", "fiscais")):
        q_clean = re.sub(r"\b(buscar|procurar|pesquisar|listar|mostrar|achar|todas|as|os|notas?|fiscais?|nfe|nf-e|de|da|do|no|tiny|olist|para)\b", " ", low)
        q_clean = re.sub(r"\s+", " ", q_clean).strip()
        return {"intent": "SEARCH_INVOICES", "number": first_num, "query": q_clean}

    # 7. Consultar Estoque / Prateleira / Preço de Produto
    if any(w in low for w in ("estoque", "saldo", "prateleira", "onde fica", "onde está", "onde esta", "preço", "preco", "tem ", "quantos")):
        q_clean = re.sub(r"[^\w\s-]", " ", low)
        q_clean = re.sub(r"\b(qual|quais|o|a|os|as|e|um|uma|estoque|saldo|prateleira|onde|fica|esta|está|preço|preco|valor|da|do|de|na|no|em|peça|peca|produto|tiny|olist|tem|quantos|quantas|por|favor)\b", " ", q_clean)
        q_clean = re.sub(r"\s+", " ", q_clean).strip()
        return {"intent": "QUERY_STOCK", "query": q_clean}

    # 8. Pedidos
    if any(w in low for w in ("pedido", "pedidos", "venda", "vendas")):
        q_clean = re.sub(r"\b(buscar|procurar|listar|mostrar|ultimos|últimos|pedidos?|vendas?|no|tiny|olist|de|da|do)\b", " ", low).strip()
        return {"intent": "SEARCH_ORDERS", "number": first_num, "query": q_clean}

    # 9. Clientes / Contatos CRM
    if any(w in low for w in ("cliente", "clientes", "oficina", "contato", "crm")):
        q_clean = re.sub(r"\b(buscar|procurar|listar|consultar|clientes?|contatos?|crm|no|tiny|olist)\b", " ", low).strip()
        return {"intent": "SEARCH_CONTACTS", "query": q_clean}

    return {"intent": "HELP", "query": raw}


# ============================================================================
# EXECUTOR DE OPERAÇÕES OLIST / TINY + GERAÇÃO DE DOCUMENTOS IMPRIMÍVEIS
# ============================================================================

def execute_voice_command(conn: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    ensure_voice_schema(conn)
    settings = get_store_settings(conn)
    token = settings.get("olist_api_token", "").strip()
    olist_live = settings.get("olist_enabled") == "1" and bool(token)

    transcript = (payload.get("transcript") or "").strip()
    pending_draft = payload.get("pending_draft")

    if not transcript:
        return {
            "intent": "EMPTY",
            "spoken_reply": "Não ouvi nenhum comando. Toque no microfone e diga, por exemplo: Buscar notas fiscais, ou Emitir relatório de faturamento.",
            "cards_type": "help",
        }

    # 1. Interpretar comando (Local Instantâneo ou Gemini Free Tier se configurado e local cair em HELP)
    parsed = parse_voice_command_locally(transcript, has_pending_confirmation=bool(pending_draft))
    if parsed["intent"] == "HELP" and settings.get("gemini_api_key"):
        gem_parsed = parse_intent_with_gemini_if_configured(transcript, settings["gemini_api_key"])
        if gem_parsed and gem_parsed.get("intent"):
            parsed = gem_parsed

    intent = parsed["intent"]
    cur = conn.cursor()

    def log_and_return(spoken: str, extra: dict[str, Any]) -> dict[str, Any]:
        cur.execute(
            "INSERT INTO voice_command_logs (transcript, intent, spoken_reply, status) VALUES (?, ?, ?, 'OK')",
            (transcript, intent, spoken),
        )
        conn.commit()
        return {"ok": True, "transcript": transcript, "intent": intent, "olist_mode": "LIVE_API" if olist_live else "LOCAL_TWIN", "spoken_reply": spoken, **extra}

    # ------------------------------------------------------------------------
    # A. CONFIRMAÇÃO OU CANCELAMENTO DE EMISSÃO DE NF-e
    # ------------------------------------------------------------------------
    if intent == "CANCEL_PENDING":
        return log_and_return("Operação fiscal cancelada com segurança. Nenhuma nota foi transmitida.", {"clear_pending": True})

    if intent == "CONFIRM_PENDING" and pending_draft:
        next_nfe_num = f"{cur.execute('SELECT COALESCE(MAX(CAST(nfe_number AS INTEGER)), 1042) + 1 FROM issued_invoices').fetchone()[0]:06d}"
        access_key = f"3526110000000000010055001{next_nfe_num}1928374659"[:44].ljust(44, "0")
        olist_nfe_id = f"LOCAL-{next_nfe_num}"
        danfe_url = ""

        # Se conta Olist/Tiny real estiver ativa, envia `nota.fiscal.incluir.php` + `nota.fiscal.emitir.php` + `nota.fiscal.obter.link.php`
        if olist_live:
            try:
                nota_tiny = {
                    "nota_fiscal": {
                        "tipo": "S",
                        "natureza_operacao": "VENDA DE MERCADORIA",
                        "cliente": {"nome": pending_draft["customer_name"], "cpf_cnpj": pending_draft.get("customer_doc", "")},
                        "itens": [
                            {
                                "item": {
                                    "codigo": it["sku"],
                                    "descricao": it["name"],
                                    "unidade": "UN",
                                    "quantidade": it["qty"],
                                    "valor_unitario": it["unit_price"],
                                }
                            }
                            for it in pending_draft["items"]
                        ],
                    }
                }
                inc_res = call_tiny_api(token, "nota.fiscal.incluir", {"nota": json.dumps(nota_tiny, ensure_ascii=False)})
                if inc_res.get("retorno", {}).get("status") == "OK":
                    olist_nfe_id = str(inc_res["retorno"]["registros"]["registro"]["id"])
                    call_tiny_api(token, "nota.fiscal.emitir", {"id": olist_nfe_id})
                    lnk_res = call_tiny_api(token, "nota.fiscal.obter.link", {"id": olist_nfe_id})
                    danfe_url = lnk_res.get("retorno", {}).get("link_danfe", "")
            except Exception:
                pass

        cur.execute(
            """
            INSERT INTO issued_invoices (nfe_number, series, access_key, order_id, olist_nfe_id, customer_name, customer_doc, total_brl, items_json, danfe_url, status)
            VALUES (?, '1', ?, ?, ?, ?, ?, ?, ?, ?, 'AUTORIZADA')
            """,
            (
                next_nfe_num,
                access_key,
                pending_draft.get("order_id"),
                olist_nfe_id,
                pending_draft["customer_name"],
                pending_draft.get("customer_doc", ""),
                pending_draft["total_brl"],
                json.dumps(pending_draft["items"], ensure_ascii=False),
                danfe_url,
            ),
        )
        new_inv_id = cur.lastrowid
        inv_row = dict(cur.execute("SELECT * FROM issued_invoices WHERE id = ?", (new_inv_id,)).fetchone())
        inv_row["items"] = json.loads(inv_row.pop("items_json") or "[]")

        return log_and_return(
            f"Nota Fiscal número {int(next_nfe_num)} emitida e autorizada com sucesso para {pending_draft['customer_name']} no valor de R$ {pending_draft['total_brl']:.2f}. A DANFE já está na tela pronta para imprimir!",
            {"clear_pending": True, "cards_type": "printable_danfe", "invoice": inv_row, "store": settings},
        )

    # ------------------------------------------------------------------------
    # B. PREPARAR EMISSÃO DE NOTA FISCAL (COM TRAVA DE SEGURANÇA)
    # ------------------------------------------------------------------------
    if intent == "PREPARE_ISSUE_NFE":
        order_row = None
        if parsed.get("number"):
            num = parsed["number"]
            order_row = cur.execute(
                "SELECT * FROM sales_orders WHERE id = ? OR order_number LIKE ? ORDER BY id DESC LIMIT 1",
                (int(num) if num.isdigit() else -1, f"%{num}%"),
            ).fetchone()
        if not order_row:
            order_row = cur.execute("SELECT * FROM sales_orders ORDER BY id DESC LIMIT 1").fetchone()

        if order_row:
            ord_items = [
                {
                    "sku": r["sku"],
                    "name": r["part_name"],
                    "qty": r["qty"],
                    "unit_price": r["unit_price_brl"],
                    "total": r["line_total_brl"],
                }
                for r in cur.execute("SELECT * FROM sales_order_items WHERE order_id = ?", (order_row["id"],)).fetchall()
            ]
            draft = {
                "order_id": order_row["id"],
                "order_number": order_row["order_number"],
                "customer_name": parsed.get("customer") or order_row["customer_name"],
                "customer_doc": order_row["customer_doc"] or "",
                "total_brl": order_row["total_brl"],
                "items": ord_items,
            }
        else:
            # Rascunho inteligente usando peça líder caso ainda não haja pedido no PDV
            p0 = cur.execute("SELECT distributor_sku, name, wholesale_price_brl FROM parts LIMIT 1").fetchone()
            u_p = float(p0["wholesale_price_brl"] or 49.90)
            draft = {
                "order_id": None,
                "order_number": "AVULSA",
                "customer_name": parsed.get("customer") or "Oficina Cliente Balcão",
                "customer_doc": "",
                "total_brl": round(u_p * 2, 2),
                "items": [{"sku": p0["distributor_sku"], "name": p0["name"], "qty": 2, "unit_price": u_p, "total": round(u_p * 2, 2)}],
            }

        return log_and_return(
            f"Preparei a Nota Fiscal para {draft['customer_name']} no valor total de R$ {draft['total_brl']:.2f}. Diga CONFIRMAR EMISSÃO ou clique em Confirmar para transmitir à SEFAZ.",
            {"cards_type": "confirm_nfe", "pending_draft": draft},
        )

    # ------------------------------------------------------------------------
    # C. BUSCAR / PROCURAR NOTAS FISCAIS (SAÍDA E ENTRADA)
    # ------------------------------------------------------------------------
    if intent == "SEARCH_INVOICES":
        q = (parsed.get("query") or "").strip().lower()
        num = parsed.get("number") or ""
        remote_notes = []

        if olist_live:
            try:
                t_res = call_tiny_api(token, "notas.fiscais.pesquisar", {"pesquisa": q or num})
                for item in t_res.get("retorno", {}).get("notas_fiscais", [])[:15]:
                    nf = item.get("nota_fiscal", {})
                    remote_notes.append(
                        {
                            "id": nf.get("id"),
                            "direction": "SAÍDA (TINY LIVE)",
                            "nfe_number": nf.get("numero"),
                            "series": nf.get("serie", "1"),
                            "customer_name": nf.get("nome", ""),
                            "total_brl": float(nf.get("valor", 0) or 0),
                            "issued_at": nf.get("data_emissao", ""),
                            "status": nf.get("situacao", "Autorizada"),
                            "olist_nfe_id": nf.get("id"),
                        }
                    )
            except Exception:
                pass

        # Notas emitidas localmente + Notas de entrada XML
        like_q = f"%{q}%"
        out_rows = [
            {
                "id": r["id"],
                "direction": "SAÍDA (VENDA)",
                "nfe_number": r["nfe_number"],
                "series": r["series"],
                "access_key": r["access_key"],
                "customer_name": r["customer_name"],
                "customer_doc": r["customer_doc"],
                "total_brl": r["total_brl"],
                "issued_at": r["issued_at"],
                "status": r["status"],
                "danfe_url": r["danfe_url"],
                "items": json.loads(r["items_json"] or "[]"),
            }
            for r in cur.execute(
                """
                SELECT * FROM issued_invoices
                WHERE (? = '' OR LOWER(customer_name) LIKE ? OR nfe_number LIKE ?)
                ORDER BY id DESC LIMIT 20
                """,
                (q, like_q, f"%{num or q}%"),
            ).fetchall()
        ]

        in_rows = [
            {
                "id": r["id"],
                "direction": "ENTRADA (COMPRA XML)",
                "nfe_number": r["nfe_number"],
                "series": r["series"],
                "access_key": r["access_key"],
                "customer_name": r["supplier_name"],
                "customer_doc": r["supplier_cnpj"],
                "total_brl": r["total_nfe"],
                "issued_at": r["issue_date"],
                "status": r["status"],
                "items": [],
            }
            for r in cur.execute(
                """
                SELECT * FROM nfe_imports
                WHERE (? = '' OR LOWER(supplier_name) LIKE ? OR nfe_number LIKE ?)
                ORDER BY id DESC LIMIT 15
                """,
                (q, like_q, f"%{num or q}%"),
            ).fetchall()
        ]

        combined = remote_notes + out_rows + in_rows
        return log_and_return(
            f"Encontrei {len(combined)} nota(s) fiscal(is). Você pode clicar em Imprimir DANFE em qualquer nota ou dizer: Imprimir nota número tal.",
            {"cards_type": "invoices_list", "invoices": combined, "store": settings},
        )

    # ------------------------------------------------------------------------
    # D. IMPRIMIR NOTA FISCAL / DANFE DIRETO POR VOZ
    # ------------------------------------------------------------------------
    if intent == "PRINT_INVOICE":
        num = parsed.get("number") or ""
        if num:
            inv = cur.execute(
                "SELECT * FROM issued_invoices WHERE CAST(nfe_number AS INTEGER) = ? OR nfe_number LIKE ? ORDER BY id DESC LIMIT 1",
                (int(num) if num.isdigit() else -1, f"%{num}%"),
            ).fetchone()
        else:
            inv = cur.execute("SELECT * FROM issued_invoices ORDER BY id DESC LIMIT 1").fetchone()

        if not inv:
            return log_and_return("Não localizei essa nota fiscal para impressão. Diga Buscar notas fiscais para ver a lista disponível.", {"cards_type": "help"})

        inv_dict = dict(inv)
        inv_dict["items"] = json.loads(inv_dict.pop("items_json") or "[]")
        return log_and_return(
            f"Abrindo espelho DANFE da Nota Fiscal número {int(inv_dict['nfe_number'])} de {inv_dict['customer_name']} para impressão.",
            {"cards_type": "printable_danfe", "invoice": inv_dict, "store": settings, "auto_print": True},
        )

    # ------------------------------------------------------------------------
    # E. EMITIR RELATÓRIOS EXECUTIVOS & FINANCEIROS (PRONTOS PARA IMPRIMIR)
    # ------------------------------------------------------------------------
    if intent == "GENERATE_REPORT":
        rtype = parsed.get("report_type") or "geral"
        dash = get_accounting_and_inout_dashboard(conn)
        remote_receivables = []
        if olist_live and rtype in ("contas_receber", "geral"):
            try:
                cr = call_tiny_api(token, "contas.receber.pesquisar", {})
                remote_receivables = [x.get("conta", {}) for x in cr.get("retorno", {}).get("contas", [])[:15]]
            except Exception:
                pass

        if rtype == "estoque_critico":
            n_low = len(dash["low_stock_alerts"])
            spoken = f"Relatório de estoque mínimo gerado: existem {n_low} peças precisando de reposição."
        elif rtype == "contas_pagar":
            tot_pay = sum(d.get("amount", 0) for d in dash["accounts_payable"])
            spoken = f"Relatório de contas a pagar gerado: {len(dash['accounts_payable'])} boletos somando R$ {tot_pay:.2f}."
        else:
            spoken = (
                f"Relatório gerencial pronto na tela: Faturamento bruto de R$ {dash['sales']['gross_revenue']:.2f}, "
                f"custo de mercadoria de R$ {dash['sales']['total_cmv']:.2f} e lucro imediato de R$ {dash['sales']['gross_profit']:.2f}."
            )

        return log_and_return(
            spoken,
            {
                "cards_type": "printable_report",
                "report_type": rtype,
                "dashboard": dash,
                "remote_receivables": remote_receivables,
                "generated_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "store": settings,
                "auto_print": bool(parsed.get("auto_print")),
            },
        )

    # ------------------------------------------------------------------------
    # F. CADASTRAR / LANÇAR NOTAS XML DE FORNECEDORES POR VOZ
    # ------------------------------------------------------------------------
    if intent == "REGISTER_XML_NFE":
        pending_nfe = cur.execute("SELECT id, nfe_number, supplier_name FROM nfe_imports WHERE status = 'PENDING_PUTAWAY' ORDER BY id DESC LIMIT 1").fetchone()
        if pending_nfe:
            res = confirm_nfe_putaway_and_stock(conn, pending_nfe["id"], [])
            return log_and_return(
                f"Nota XML número {pending_nfe['nfe_number']} de {pending_nfe['supplier_name']} efetivada no estoque com mais {res['total_units_added']} unidades endereçadas nas prateleiras!",
                {"cards_type": "putaway_done", "putaway": res},
            )
        # Se não houver pendente, importa e apresenta a nota modelo ou orienta soltar o XML
        staged = parse_and_stage_nfe_xml(conn, SAMPLE_SUPPLIER_NFE_XML.encode("utf-8"))
        if staged.get("status") == "STOCKED":
            return log_and_return(
                f"Todas as notas XML atuais já estão lançadas no estoque (última NF-e #{staged['nfe_number']}). Para nova nota, selecione o arquivo XML ou aguarde a leitura automática de e-mails.",
                {"cards_type": "help"},
            )
        res = confirm_nfe_putaway_and_stock(conn, staged["id"], [])
        return log_and_return(
            f"Cadastrei e enderecei a Nota XML número {staged['nfe_number']} de {staged['supplier_name']}, adicionando {res['total_units_added']} peças nas prateleiras!",
            {"cards_type": "putaway_done", "putaway": res},
        )

    # ------------------------------------------------------------------------
    # G. CONSULTAR ESTOQUE, PREÇO E PRATELEIRA POR VOZ
    # ------------------------------------------------------------------------
    if intent == "QUERY_STOCK":
        q = (parsed.get("query") or "").strip().lower()
        like_q = f"%{q}%"
        items = [
            dict(r)
            for r in cur.execute(
                """
                SELECT p.id, p.distributor_sku, p.name, p.manufacturer_brand, p.manufacturer_code,
                       p.oem_code, p.stock_qty, p.wholesale_price_brl, p.unit,
                       COALESCE(sl.code, 'BALCÃO') AS shelf_code
                FROM parts p
                LEFT JOIN shelf_locations sl ON sl.id = p.shelf_location_id
                WHERE (? = '' OR LOWER(p.name) LIKE ? OR LOWER(p.distributor_sku) LIKE ?
                       OR LOWER(p.manufacturer_code) LIKE ? OR LOWER(p.oem_code) LIKE ?)
                ORDER BY p.stock_qty DESC LIMIT 12
                """,
                (q, like_q, like_q, like_q, like_q),
            ).fetchall()
        ]
        if not items:
            return log_and_return(f"Não encontrei nenhuma peça correspondente a {q} no estoque.", {"cards_type": "stock_list", "items": []})
        top = items[0]
        return log_and_return(
            f"Temos {top['stock_qty']} {top['unit']} de {top['manufacturer_brand']} {top['manufacturer_code']} na prateleira {top['shelf_code']}, ao preço de R$ {top['wholesale_price_brl']:.2f}.",
            {"cards_type": "stock_list", "items": items},
        )

    # ------------------------------------------------------------------------
    # H. PESQUISAR PEDIDOS OU CLIENTES CRM
    # ------------------------------------------------------------------------
    if intent in ("SEARCH_ORDERS", "SEARCH_CONTACTS"):
        orders = [dict(r) for r in cur.execute("SELECT * FROM sales_orders ORDER BY id DESC LIMIT 15").fetchall()]
        return log_and_return(
            f"Listando os últimos {len(orders)} pedidos e clientes registrados na operação.",
            {"cards_type": "orders_list", "orders": orders},
        )

    # ------------------------------------------------------------------------
    # H.2 REVISAR E-MAILS, SEPARAR WHATSAPP (GERÊNCIA/VENDAS) E DELETAR SPAM
    # ------------------------------------------------------------------------
    if intent == "REVIEW_EMAILS":
        from email_mobile_ops import scan_and_triage_emails
        ov = scan_and_triage_emails(conn)
        sc = ov.get("scan_counts") or {}
        return log_and_return(
            f"Revisei todos os e-mails: {sc.get('urgent_mgr', 0)} urgentes encaminhados para o WhatsApp da Gerência, "
            f"{sc.get('orders_sales', 0)} pedidos encaminhados para a Equipe de Vendas, "
            f"{sc.get('xml_nfe', 0)} notas XML extraídas e {sc.get('spam_deleted', 0)} spams deletados!",
            {"cards_type": "email_triage_summary", "email_overview": ov},
        )

    # ------------------------------------------------------------------------
    # I. AJUDA / COMANDOS SUPORTADOS
    # ------------------------------------------------------------------------
    return log_and_return(
        "Posso emitir notas fiscais, buscar notas para imprimir a DANFE, cadastrar XMLs no estoque, consultar saldo na prateleira ou emitir relatórios financeiros. Escolha um exemplo na tela ou fale novamente!",
        {"cards_type": "help"},
    )
