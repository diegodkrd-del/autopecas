/* ==========================================================================
   VozOlist PC — Lógica Dual-Mode (Servidor Local PC + Teste Online GitHub Pages)
   ========================================================================== */

const SAMPLE_XML_CLIENT = `<?xml version="1.0" encoding="UTF-8"?>
<nfeProc xmlns="http://www.portalfiscal.inf.br/nfe" versao="4.00">
  <NFe>
    <infNFe Id="NFe35261161186888000193550010000948211000948218" versao="4.00">
      <ide>
        <nNF>94821</nNF>
        <serie>1</serie>
      </ide>
      <emit>
        <CNPJ>61186888000193</CNPJ>
        <xNome>DISTRIBUIDORA NACIONAL DE AUTOPECAS LTDA</xNome>
      </emit>
      <det nItem="1">
        <prod>
          <cProd>OC504</cProd>
          <cEAN>7894766680504</cEAN>
          <xProd>FILTRO DE OLEO MAHLE METAL LEVE OC504 (ONIX / PRISMA / HB20)</xProd>
          <uCom>UN</uCom>
          <qCom>24.0000</qCom>
          <vUnCom>19.50</vUnCom>
        </prod>
      </det>
      <det nItem="2">
        <prod>
          <cProd>N-254</cProd>
          <cEAN>7893026702545</cEAN>
          <xProd>JOGO PASTILHA FREIO DIANT COBREQ N-254 (STRADA / ARGO / CRONOS)</xProd>
          <uCom>JG</uCom>
          <qCom>10.0000</qCom>
          <vUnCom>68.90</vUnCom>
        </prod>
      </det>
      <det nItem="3">
        <prod>
          <cProd>GP33208</cProd>
          <cEAN>7891579332080</cEAN>
          <xProd>AMORTECEDOR DIANTEIRO TURBOGAS COFAP GP33208 FIAT STRADA 2021+</xProd>
          <uCom>UN</uCom>
          <qCom>6.0000</qCom>
          <vUnCom>245.00</vUnCom>
        </prod>
      </det>
    </infNFe>
  </NFe>
</nfeProc>`;

const DEFAULT_DEMO_PRODUCTS = [
  { sku: "OC504", name: "Filtro de Óleo Mahle Metal Leve OC504 (Onix / Prisma / HB20)", unit: "UN", cost_price: 19.50, sale_price: 38.90, stock_qty: 18, localizacao: "Corredor 01 • Prateleira A • Gaveta 03" },
  { sku: "N-254", name: "Jogo de Pastilha de Freio Diant. Cobreq N-254 (Strada / Argo)", unit: "JG", cost_price: 68.90, sale_price: 129.90, stock_qty: 9, localizacao: "Corredor 02 • Prateleira B • Caixa 07" },
  { sku: "GP33208", name: "Amortecedor Dianteiro Turbogás Cofap GP33208 (Fiat Strada 2021+)", unit: "UN", cost_price: 245.00, sale_price: 439.00, stock_qty: 4, localizacao: "Corredor 03 • Prateleira C • Vão 02 (Pesados)" },
  { sku: "BKR6E", name: "Jogo 4 Velas de Ignição NGK BKR6E (Gol / Fox / Palio / Uno)", unit: "JG", cost_price: 44.00, sale_price: 89.90, stock_qty: 15, localizacao: "Corredor 01 • Prateleira B • Gaveta 11" },
  { sku: "M60GD", name: "Bateria Automotiva Moura 60Ah M60GD Selada 12V", unit: "UN", cost_price: 340.00, sale_price: 549.00, stock_qty: 7, localizacao: "Área Piso 01 • Palete Baterias B-01" },
  { sku: "ARL6079", name: "Filtro de Ar Motor Tecfil ARL6079 (Fiat Toro / Jeep Compass)", unit: "UN", cost_price: 28.00, sale_price: 59.90, stock_qty: 12, localizacao: "Corredor 01 • Prateleira A • Gaveta 08" }
];

const DEFAULT_DEMO_INVOICES = [
  {
    nfe_number: "001042",
    serie: "1",
    order_number: "450",
    customer_name: "OFICINA MECÂNICA IRMÃOS SILVA LTDA",
    customer_doc: "34.567.890/0001-12",
    customer_city: "Campinas - SP",
    access_key: "3526 1112 3456 7800 0190 5500 1000 0010 4210 0482 9104",
    issued_at: "29/11/2026 08:15",
    total_value: 1136.70,
    items: [
      { sku: "GP33208", name: "Amortecedor Dianteiro Turbogás Cofap GP33208 (Fiat Strada 2021+)", unit: "UN", qty: 2, unit_price: 439.00, subtotal: 878.00 },
      { sku: "N-254", name: "Jogo de Pastilha de Freio Diant. Cobreq N-254 (Strada / Argo)", unit: "JG", qty: 1, unit_price: 129.90, subtotal: 129.90 },
      { sku: "OC504", name: "Filtro de Óleo Mahle Metal Leve OC504 (Onix / Prisma / HB20)", unit: "UN", qty: 2, unit_price: 38.90, subtotal: 77.80 },
      { sku: "ARL6079", name: "Filtro de Ar Motor Tecfil ARL6079 (Fiat Toro / Jeep Compass)", unit: "UN", qty: 1, unit_price: 51.00, subtotal: 51.00 }
    ]
  },
  {
    nfe_number: "001041",
    serie: "1",
    order_number: "449",
    customer_name: "AUTO ELÉTRICA E MECÂNICA ESTRELA",
    customer_doc: "22.891.004/0001-55",
    customer_city: "Jundiaí - SP",
    access_key: "3526 1112 3456 7800 0190 5500 1000 0010 4110 0918 3321",
    issued_at: "29/11/2026 07:45",
    total_value: 1187.90,
    items: [
      { sku: "M60GD", name: "Bateria Automotiva Moura 60Ah M60GD Selada 12V", unit: "UN", qty: 2, unit_price: 549.00, subtotal: 1098.00 },
      { sku: "BKR6E", name: "Jogo 4 Velas de Ignição NGK BKR6E (Gol / Fox / Palio / Uno)", unit: "JG", qty: 1, unit_price: 89.90, subtotal: 89.90 }
    ]
  }
];

const appState = {
  isLocalServer: false,
  voiceReplyEnabled: true,
  isListening: false,
  recognition: null,
  products: [],
  invoices: [],
  currentXmlParsed: null,
  currentInvoiceDoc: null,
  settings: {
    store_name: "Autopeças Central Ltda",
    store_cnpj: "12.345.678/0001-90",
    has_olist_token: false
  }
};

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function fmtBRL(n) {
  return Number(n || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function speakPtBr(text) {
  const box = document.getElementById("spokenResponseBox");
  if (box) {
    box.innerHTML = `🤖 <strong>Assistente VozOlist:</strong> ${esc(text)}`;
  }
  if (!appState.voiceReplyEnabled || !("speechSynthesis" in window)) return;
  try {
    window.speechSynthesis.cancel();
    const ut = new SpeechSynthesisUtterance(text);
    ut.lang = "pt-BR";
    ut.rate = 1.04;
    window.speechSynthesis.speak(ut);
  } catch (_) {}
}

function loadBrowserStorageFallback() {
  try {
    const savedProds = localStorage.getItem("vozolist_products_v1");
    appState.products = savedProds ? JSON.parse(savedProds) : JSON.parse(JSON.stringify(DEFAULT_DEMO_PRODUCTS));

    const savedInvs = localStorage.getItem("vozolist_invoices_v1");
    appState.invoices = savedInvs ? JSON.parse(savedInvs) : JSON.parse(JSON.stringify(DEFAULT_DEMO_INVOICES));

    const savedCfg = localStorage.getItem("vozolist_settings_v1");
    if (savedCfg) {
      appState.settings = Object.assign(appState.settings, JSON.parse(savedCfg));
    }
  } catch (_) {
    appState.products = JSON.parse(JSON.stringify(DEFAULT_DEMO_PRODUCTS));
    appState.invoices = JSON.parse(JSON.stringify(DEFAULT_DEMO_INVOICES));
  }
}

function saveBrowserStorageFallback() {
  try {
    localStorage.setItem("vozolist_products_v1", JSON.stringify(appState.products));
    localStorage.setItem("vozolist_invoices_v1", JSON.stringify(appState.invoices));
    localStorage.setItem("vozolist_settings_v1", JSON.stringify(appState.settings));
  } catch (_) {}
}

function buildClientInvoiceDoc(query) {
  const q = String(query || "").replace(/[^\w-]/g, "").toLowerCase();
  let inv = appState.invoices[0];
  if (q) {
    const found = appState.invoices.find(
      (x) =>
        x.nfe_number.toLowerCase().includes(q) ||
        String(x.order_number).toLowerCase() === q ||
        x.customer_name.toLowerCase().includes(q)
    );
    if (found) inv = found;
  }
  const frontItems = inv.items.map((it) => {
    const prod = appState.products.find((p) => p.sku.toUpperCase() === it.sku.toUpperCase());
    return Object.assign({}, it, {
      localizacao: (prod && prod.localizacao) || it.localizacao || "Corredor 01 • Prateleira A"
    });
  });
  const backSorted = [...frontItems].sort((a, b) => String(a.localizacao).localeCompare(String(b.localizacao)));
  return {
    store_name: appState.settings.store_name || "Autopeças Central Ltda",
    store_cnpj: appState.settings.store_cnpj || "12.345.678/0001-90",
    nfe_number: inv.nfe_number,
    serie: inv.serie || "1",
    order_number: inv.order_number || "450",
    customer_name: inv.customer_name,
    customer_doc: inv.customer_doc,
    customer_city: inv.customer_city,
    access_key: inv.access_key,
    issued_at: inv.issued_at,
    total_value: inv.total_value,
    front_items: frontItems,
    back_picking_items: backSorted
  };
}

function parseXmlInBrowser(xmlText, filename = "NFe_94821_Distribuidora_Autopecas.xml") {
  const parser = new DOMParser();
  const doc = parser.parseFromString(xmlText, "text/xml");
  const getTag = (parent, name) => {
    const els = parent.getElementsByTagName(name);
    return els.length ? (els[0].textContent || "").trim() : "";
  };

  const nfeNumber = getTag(doc, "nNF") || "94821";
  const emitEl = doc.getElementsByTagName("emit")[0];
  const supplierName = emitEl ? getTag(emitEl, "xNome") : "Fornecedor Autopeças";
  const detList = Array.from(doc.getElementsByTagName("det"));

  const items = detList.map((det) => {
    const prodEl = det.getElementsByTagName("prod")[0] || det;
    const sku = getTag(prodEl, "cProd") || "SEM-COD";
    const name = getTag(prodEl, "xProd") || "Peça Automotiva";
    const unit = getTag(prodEl, "uCom") || "UN";
    const qty = parseFloat(getTag(prodEl, "qCom") || "0");
    const cost = parseFloat(getTag(prodEl, "vUnCom") || "0");
    const match = appState.products.find((p) => p.sku.toUpperCase() === sku.toUpperCase());
    const currentStock = match ? Number(match.stock_qty) : 0;
    const loc = match ? match.localizacao : "Corredor 01 • Recebimento Novo (Definir Prateleira)";

    return {
      sku,
      name,
      unit,
      qty_incoming: qty,
      unit_cost: cost,
      subtotal: +(qty * cost).toFixed(2),
      current_stock: currentStock,
      new_stock: currentStock + qty,
      localizacao: loc
    };
  });

  return {
    filename,
    nfe_number: nfeNumber,
    supplier_name: supplierName,
    total_value: items.reduce((acc, i) => acc + i.subtotal, 0),
    items_count: items.length,
    items
  };
}

/* ==========================================================================
   RENDERIZAÇÃO DOS COMPONENTES NA TELA BRANCA
   ========================================================================== */

function renderXmlTable(parsed) {
  appState.currentXmlParsed = parsed;
  const banner = document.getElementById("xmlSummaryBanner");
  const tbody = document.getElementById("xmlItemsTbody");

  if (!parsed || !parsed.items || !parsed.items.length) {
    banner.textContent = "";
    return;
  }

  banner.innerHTML = `📄 Nota XML Carregada: <strong>NF-e #${esc(parsed.nfe_number)}</strong> • Fornecedor: <strong>${esc(parsed.supplier_name)}</strong> • Total: <strong>${fmtBRL(parsed.total_value)}</strong> (${parsed.items.length} itens)`;

  tbody.innerHTML = parsed.items
    .map(
      (it, idx) => `
      <tr>
        <td><strong>${esc(it.sku)}</strong></td>
        <td>${esc(it.name)}</td>
        <td>${Number(it.current_stock)} ${esc(it.unit)}</td>
        <td style="color:#15803d; font-weight:800;">+${Number(it.qty_incoming)} ${esc(it.unit)}</td>
        <td><strong>${Number(it.current_stock) + Number(it.qty_incoming)} ${esc(it.unit)}</strong></td>
        <td>
          <input
            type="text"
            class="loc-input"
            data-xml-idx="${idx}"
            value="${esc(it.localizacao)}"
            title="Edite aqui se quiser atualizar a prateleira no Olist"
          />
        </td>
      </tr>
    `
    )
    .join("");

  tbody.querySelectorAll(".loc-input").forEach((inp) => {
    inp.addEventListener("input", (e) => {
      const i = Number(e.target.dataset.xmlIdx);
      if (appState.currentXmlParsed && appState.currentXmlParsed.items[i]) {
        appState.currentXmlParsed.items[i].localizacao = e.target.value;
      }
    });
  });
}

function renderInvoiceFrontAndBack(doc) {
  if (!doc) return;
  appState.currentInvoiceDoc = doc;

  document.getElementById("danfeStoreName").textContent = doc.store_name || "Autopeças Central Ltda";
  document.getElementById("danfeStoreCnpj").textContent = `CNPJ: ${doc.store_cnpj || "12.345.678/0001-90"}`;
  document.getElementById("danfeNumber").textContent = doc.nfe_number;
  document.getElementById("danfeSerie").textContent = doc.serie || "1";
  document.getElementById("danfeDate").textContent = doc.issued_at || "";
  document.getElementById("danfeAccessKey").textContent = doc.access_key || "";
  document.getElementById("danfeCustomer").textContent = doc.customer_name || "";
  document.getElementById("danfeCustomerDoc").textContent = doc.customer_doc || "";
  document.getElementById("danfeCustomerCity").textContent = doc.customer_city || "";
  document.getElementById("danfeOrderNum").textContent = doc.order_number || "-";
  document.getElementById("danfeTotalValue").textContent = fmtBRL(doc.total_value);

  const frontTbody = document.getElementById("danfeFrontItemsTbody");
  frontTbody.innerHTML = (doc.front_items || [])
    .map(
      (it) => `
      <tr>
        <td><strong>${esc(it.sku)}</strong></td>
        <td>${esc(it.name)}</td>
        <td>${Number(it.qty)} ${esc(it.unit || "UN")}</td>
        <td>${fmtBRL(it.unit_price)}</td>
        <td><strong>${fmtBRL(it.subtotal)}</strong></td>
      </tr>
    `
    )
    .join("");

  document.getElementById("backNfeNumber").textContent = doc.nfe_number;
  document.getElementById("backCustomerName").textContent = doc.customer_name || "";

  const backContainer = document.getElementById("backPickingListContainer");
  backContainer.innerHTML = (doc.back_picking_items || [])
    .map(
      (it) => `
      <div class="picking-card-row">
        <div class="picking-location-giant">📍 ${esc(it.localizacao || "Sem localização no Olist")}</div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
          <div>
            <span style="font-weight:800; font-size:15px;">[ &nbsp; ] SEPARAR ${Number(it.qty)} ${esc(it.unit || "UN")}</span>
            &nbsp;—&nbsp; <strong>Cód: ${esc(it.sku)}</strong>
            <div style="font-size:13.5px; color:#334155; margin-top:2px;">${esc(it.name)}</div>
          </div>
        </div>
      </div>
    `
    )
    .join("");
}

function renderQuickProductsList() {
  const q = (document.getElementById("quickSkuFilter").value || "").trim().toLowerCase();
  const box = document.getElementById("quickProductsList");
  const list = appState.products.filter(
    (p) =>
      !q ||
      p.sku.toLowerCase().includes(q) ||
      p.name.toLowerCase().includes(q) ||
      (p.localizacao || "").toLowerCase().includes(q)
  );

  if (!list.length) {
    box.innerHTML = `<div style="color:#64748b; padding:8px;">Nenhuma peça encontrada para "${esc(q)}".</div>`;
    return;
  }

  box.innerHTML = list
    .map(
      (p) => `
      <div style="padding:8px 6px; border-bottom:1px solid #f1f5f9;">
        <div style="display:flex; justify-content:space-between; font-weight:800;">
          <span>${esc(p.sku)}</span>
          <span style="color:#15803d;">Saldo: ${Number(p.stock_qty)} ${esc(p.unit || "UN")}</span>
        </div>
        <div style="font-size:12.5px; color:#334155;">${esc(p.name)}</div>
        <div style="font-size:12.5px; font-weight:700; color:#1d4ed8; margin-top:2px;">📍 ${esc(p.localizacao)}</div>
      </div>
    `
    )
    .join("");
}

/* ==========================================================================
   IMPRESSÃO FRENTE E COSTAS (DUPLEX AUTOMÁTICO OU IMPRESSORA COMUM 2 PASSOS)
   ========================================================================== */

function triggerSheetPrint(mode) {
  document.body.classList.remove("print-mode-both", "print-mode-front", "print-mode-back");
  if (mode === "front") {
    document.body.classList.add("print-mode-front");
    speakPtBr("Imprimindo a Frente com a DANFE da Nota Fiscal. Depois recoloque a folha virada na impressora e clique no Passo 2 para imprimir as costas.");
  } else if (mode === "back") {
    document.body.classList.add("print-mode-back");
    speakPtBr("Imprimindo nas costas da folha a localização das peças no estoque Olist.");
  } else {
    document.body.classList.add("print-mode-both");
    speakPtBr("Enviando Nota Fiscal com DANFE na frente e Mapa de Localização do Olist nas costas para a impressora.");
  }
  setTimeout(() => {
    window.print();
  }, 200);
}

/* ==========================================================================
   EXECUÇÃO DE AÇÕES NO PC (GOOGLE, CLAUDE, XML, NOTAS)
   ========================================================================== */

async function handleGoogleSearch(term, openTab = true) {
  const cleanTerm = (term || document.getElementById("googleQueryInput").value || "").trim();
  document.getElementById("googleQueryInput").value = cleanTerm;
  const url = `https://www.google.com/search?q=${encodeURIComponent(cleanTerm)}`;

  if (appState.isLocalServer) {
    await fetch("/api/pc/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action_type: "google_search", query: cleanTerm, auto_open_os: true })
    }).catch(() => {});
  } else if (openTab) {
    window.open(url, "_blank", "noopener");
  }
  speakPtBr(`Abrindo o Google e procurando por ${cleanTerm}.`);
}

async function handleClaudeTask(taskPrompt, openTab = true) {
  const promptText = (taskPrompt || document.getElementById("claudeTaskInput").value || "").trim();
  document.getElementById("claudeTaskInput").value = promptText;

  let copiedOk = false;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    try {
      await navigator.clipboard.writeText(promptText);
      copiedOk = true;
    } catch (_) {}
  }

  if (appState.isLocalServer) {
    const r = await fetch("/api/pc/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action_type: "claude_task", query: promptText, auto_open_os: true })
    })
      .then((x) => x.json())
      .catch(() => null);
    if (r && r.clipboard_copied_os) copiedOk = true;
  } else if (openTab) {
    window.open("https://claude.ai/new", "_blank", "noopener");
  }

  const fb = document.getElementById("claudeStatusFeedback");
  fb.classList.remove("hidden");
  fb.innerHTML = `✅ <strong>Tarefa copiada para a Área de Transferência${copiedOk ? "" : " (selecione abaixo se necessário)"}!</strong><br/>
    O Claude foi aberto: basta pressionar <strong>Ctrl + V</strong> e <strong>Enter</strong> na janela do Claude.<br/>
    <a href="https://claude.ai/new" target="_blank" rel="noopener" style="color:#1d4ed8; font-weight:700; display:inline-block; margin-top:4px;">↗ Clique aqui caso o bloqueador de pop-up tenha segurado a aba do Claude</a>`;

  speakPtBr("Tarefa copiada! Abri o Claude pronto para você colar com Control V e executar.");
}

async function confirmCurrentXmlStock() {
  if (!appState.currentXmlParsed) {
    const sample = parseXmlInBrowser(SAMPLE_XML_CLIENT);
    renderXmlTable(sample);
  }

  if (appState.isLocalServer) {
    const res = await fetch("/api/xml/confirm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ parsed_xml: appState.currentXmlParsed })
    }).then((r) => r.json());
    if (res.ok) {
      await refreshInitialState();
      speakPtBr(res.spoken_reply);
      return;
    }
  }

  // Fallback cliente (GitHub Pages / Simulador)
  appState.currentXmlParsed.items.forEach((it) => {
    const existing = appState.products.find((p) => p.sku.toUpperCase() === it.sku.toUpperCase());
    if (existing) {
      existing.stock_qty = Number(existing.stock_qty) + Number(it.qty_incoming);
      existing.localizacao = it.localizacao;
      it.current_stock = existing.stock_qty;
    } else {
      appState.products.push({
        sku: it.sku,
        name: it.name,
        unit: it.unit || "UN",
        cost_price: it.unit_cost,
        sale_price: +(it.unit_cost * 1.85).toFixed(2),
        stock_qty: Number(it.qty_incoming),
        localizacao: it.localizacao
      });
      it.current_stock = Number(it.qty_incoming);
    }
  });
  saveBrowserStorageFallback();
  renderXmlTable(appState.currentXmlParsed);
  renderQuickProductsList();
  renderInvoiceFrontAndBack(buildClientInvoiceDoc(appState.currentInvoiceDoc?.nfe_number));
  speakPtBr(`Estoque atualizado no Olist! As ${appState.currentXmlParsed.items.length} peças da nota ${appState.currentXmlParsed.nfe_number} foram somadas e suas localizações salvas.`);
}

/* ==========================================================================
   INTERPRETADOR DE VOZ UNIFICADO (SERVIDOR LOCAL OU NAVEGADOR ONLINE)
   ========================================================================== */

async function executeVoiceCommand(rawText) {
  const cmd = (rawText || "").trim();
  if (!cmd) return;
  document.getElementById("voiceTextInput").value = cmd;

  if (appState.isLocalServer) {
    const res = await fetch("/api/voice/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ command: cmd, auto_open_os: true })
    }).then((r) => r.json());

    if (res.parsed_xml) renderXmlTable(res.parsed_xml);
    if (res.invoice_doc) renderInvoiceFrontAndBack(res.invoice_doc);
    if (res.action_type === "xml_updated") await refreshInitialState();
    if (res.action_type === "claude_task") {
      document.getElementById("claudeTaskInput").value = res.task_prompt || cmd;
      const fb = document.getElementById("claudeStatusFeedback");
      fb.classList.remove("hidden");
      fb.innerHTML = `✅ <strong>Tarefa copiada e Claude aberto no computador!</strong> Basta colar com <code>Ctrl+V</code>.`;
    }
    if (res.action_type === "google_search") {
      document.getElementById("googleQueryInput").value = res.query || cmd;
    }
    if (res.action_type === "stock_lookup") {
      document.getElementById("quickSkuFilter").value = res.query || "";
      renderQuickProductsList();
    }
    if (res.ui_section) {
      document.getElementById(res.ui_section)?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    speakPtBr(res.spoken_reply || "Comando executado.");
    if (res.auto_trigger_print) {
      triggerSheetPrint(res.print_side || "both");
    }
    return;
  }

  // Modo Online (GitHub Pages) — Executa 100% no navegador
  const low = cmd.toLowerCase();

  if (low.includes("claude")) {
    const m = cmd.match(/claude(?:\s+e)?(?:\s+executar\s+tarefa|\s+fazer|\s+escrever|\s+pedir|\s+para)?[:\s,-]*(.*)$/i);
    const task = m && m[1] ? m[1].trim() : cmd;
    document.getElementById("sec-pc").scrollIntoView({ behavior: "smooth" });
    await handleClaudeTask(task, true);
    return;
  }

  if (low.includes("google") || low.startsWith("procurar ") || low.startsWith("pesquisar ")) {
    const m = cmd.match(/(?:procurar(?:\s+por)?|pesquisar(?:\s+por)?|buscar(?:\s+por)?|google)\s+(.*)$/i);
    let term = m && m[1] ? m[1].trim() : cmd;
    term = term.replace(/^(?:e\s+procurar|e\s+pesquisar|no\s+google)\s+/i, "").trim();
    document.getElementById("sec-pc").scrollIntoView({ behavior: "smooth" });
    await handleGoogleSearch(term, true);
    return;
  }

  if (low.includes("xml") || (low.includes("ler") && low.includes("nota")) || (low.includes("confirmar") && low.includes("estoque"))) {
    document.getElementById("sec-xml").scrollIntoView({ behavior: "smooth" });
    if (low.includes("confirmar") || low.includes("atualizar")) {
      await confirmCurrentXmlStock();
    } else {
      const parsed = parseXmlInBrowser(SAMPLE_XML_CLIENT);
      renderXmlTable(parsed);
      speakPtBr(`Nota XML ${parsed.nfe_number} de ${parsed.supplier_name} carregada com ${parsed.items.length} peças. Confira as localizações do Olist na tabela ou diga Confirmar Estoque.`);
    }
    return;
  }

  if (low.includes("emitir") && (low.includes("nota") || low.includes("nfe") || low.includes("nf-e"))) {
    const nums = cmd.match(/\d+/g);
    const orderNum = nums ? nums[0] : "455";
    const nextNum = String(1043 + appState.invoices.length).padStart(6, "0");
    const newInv = {
      nfe_number: nextNum,
      serie: "1",
      order_number: orderNum,
      customer_name: `CLIENTE PEDIDO #${orderNum} (AUTO CENTER BRASIL)`,
      customer_doc: "19.442.110/0001-88",
      customer_city: "São Paulo - SP",
      access_key: `3526 1112 3456 7800 0190 5500 1000 ${nextNum.slice(0, 4)} ${nextNum.slice(4)}10 0772 1901`,
      issued_at: new Date().toLocaleString("pt-BR"),
      total_value: 607.80,
      items: [
        { sku: "GP33208", name: "Amortecedor Dianteiro Turbogás Cofap GP33208 (Fiat Strada 2021+)", unit: "UN", qty: 1, unit_price: 439.00, subtotal: 439.00 },
        { sku: "N-254", name: "Jogo de Pastilha de Freio Diant. Cobreq N-254 (Strada / Argo)", unit: "JG", qty: 1, unit_price: 129.90, subtotal: 129.90 },
        { sku: "OC504", name: "Filtro de Óleo Mahle Metal Leve OC504 (Onix / Prisma / HB20)", unit: "UN", qty: 1, unit_price: 38.90, subtotal: 38.90 }
      ]
    };
    appState.invoices.unshift(newInv);
    saveBrowserStorageFallback();
    const doc = buildClientInvoiceDoc(nextNum);
    renderInvoiceFrontAndBack(doc);
    document.getElementById("sec-print").scrollIntoView({ behavior: "smooth" });
    speakPtBr(`Nota Fiscal ${nextNum} emitida para o pedido ${orderNum}! Na frente está a DANFE e nas costas já está o roteiro com a localização das peças no estoque do Olist.`);
    return;
  }

  if (low.includes("imprimir") || low.includes("nota") || low.includes("danfe") || low.includes("costas") || low.includes("verso")) {
    const nums = cmd.match(/\d+/g);
    const doc = buildClientInvoiceDoc(nums ? nums[0] : "");
    renderInvoiceFrontAndBack(doc);
    document.getElementById("sec-print").scrollIntoView({ behavior: "smooth" });
    if (low.includes("imprimir")) {
      const side = low.includes("frente") && !low.includes("verso") && !low.includes("costas")
        ? "front"
        : low.includes("costas") && !low.includes("nota")
        ? "back"
        : "both";
      triggerSheetPrint(side);
    } else {
      speakPtBr(`Exibindo a Nota Fiscal ${doc.nfe_number} com a DANFE na frente e as localizações do Olist nas costas da folha.`);
    }
    return;
  }

  if (low.includes("localização") || low.includes("localizacao") || low.includes("prateleira") || low.includes("estoque") || low.includes("peça") || low.includes("peca")) {
    const cleaned = cmd.replace(/[^\w\s-]/g, " ");
    const stop = new Set(["qual", "a", "o", "de", "do", "da", "no", "na", "e", "onde", "fica", "localizacao", "localização", "prateleira", "estoque", "peca", "peça", "olist", "saldo"]);
    const words = cleaned.split(/\s+/).filter((w) => w && !stop.has(w.toLowerCase()));
    const term = words.join(" ") || "OC504";
    document.getElementById("quickSkuFilter").value = term;
    renderQuickProductsList();
    document.getElementById("sec-pc").scrollIntoView({ behavior: "smooth" });
    const found = appState.products.find((p) => p.sku.toLowerCase().includes(term.toLowerCase()) || p.name.toLowerCase().includes(term.toLowerCase()));
    if (found) {
      speakPtBr(`Peça ${found.sku}: temos ${found.stock_qty} unidades em estoque. Localização cadastrada no Olist: ${found.localizacao}.`);
    } else {
      speakPtBr(`Filtrei a lista de estoque por ${term}.`);
    }
    return;
  }

  speakPtBr("Comando recebido! Use os exemplos rápidos ou diga: Ler nota XML, Nota 1042 com localização nas costas, Abrir Google ou Abrir Claude.");
}

/* ==========================================================================
   MICROFONE NATIVO (WEB SPEECH API PT-BR)
   ========================================================================== */

function setupSpeechRecognition() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const micBtn = document.getElementById("btnMicMain");
  const titleEl = document.getElementById("micStatusTitle");
  const subEl = document.getElementById("micStatusSub");

  if (!SpeechRec) {
    micBtn.addEventListener("click", () => {
      document.getElementById("voiceTextInput").focus();
      speakPtBr("Seu navegador atual não habilitou captura de voz direta. Digite na caixa ao lado ou clique nos botões de exemplo!");
    });
    return;
  }

  const rec = new SpeechRec();
  rec.lang = "pt-BR";
  rec.interimResults = false;
  rec.maxAlternatives = 1;

  rec.onstart = () => {
    appState.isListening = true;
    micBtn.classList.add("listening");
    titleEl.textContent = "Ouvindo... Pode falar agora!";
    subEl.textContent = "Fale naturalmente em português";
  };

  rec.onend = () => {
    appState.isListening = false;
    micBtn.classList.remove("listening");
    titleEl.textContent = "Clique e Fale seu Comando";
    subEl.textContent = "Reconhecimento em Português (Brasil)";
  };

  rec.onerror = () => {
    appState.isListening = false;
    micBtn.classList.remove("listening");
    titleEl.textContent = "Clique e Fale seu Comando";
    subEl.textContent = "Permita o microfone ou clique nos exemplos ao lado";
  };

  rec.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    document.getElementById("voiceTextInput").value = transcript;
    executeVoiceCommand(transcript);
  };

  appState.recognition = rec;

  micBtn.addEventListener("click", () => {
    if (appState.isListening) {
      rec.stop();
    } else {
      try {
        rec.start();
      } catch (_) {}
    }
  });
}

/* ==========================================================================
   INICIALIZAÇÃO E EVENTOS DA INTERFACE
   ========================================================================== */

async function refreshInitialState() {
  const badgeText = document.getElementById("systemModeText");
  try {
    const res = await fetch("/api/state", { cache: "no-store" });
    if (!res.ok) throw new Error("not local");
    const data = await res.json();
    appState.isLocalServer = true;
    appState.products = data.products || [];
    appState.invoices = data.invoices || [];
    appState.settings = data.settings || appState.settings;

    document.getElementById("cfgStoreName").value = appState.settings.store_name || "";
    document.getElementById("cfgStoreCnpj").value = appState.settings.store_cnpj || "";
    badgeText.textContent = appState.settings.has_olist_token
      ? `Conectado ao PC + Olist Oficial (${appState.settings.masked_token})`
      : "Servidor Local Ativo no PC (Modo Simulador Olist)";

    renderInvoiceFrontAndBack(data.latest_invoice_doc);
    renderQuickProductsList();
  } catch (_) {
    appState.isLocalServer = false;
    loadBrowserStorageFallback();
    document.getElementById("cfgStoreName").value = appState.settings.store_name || "Autopeças Central Ltda";
    document.getElementById("cfgStoreCnpj").value = appState.settings.store_cnpj || "12.345.678/0001-90";
    badgeText.textContent = "Modo Teste Online Interativo (Pronto para Usar)";
    renderInvoiceFrontAndBack(buildClientInvoiceDoc("001042"));
    renderQuickProductsList();
  }
}

function bindEvents() {
  // Alternar voz ligada/desligada
  document.getElementById("btnToggleMute").addEventListener("click", (e) => {
    appState.voiceReplyEnabled = !appState.voiceReplyEnabled;
    e.currentTarget.textContent = appState.voiceReplyEnabled ? "🔊 Resposta por Voz: Ligada" : "🔇 Resposta por Voz: Silenciada";
  });

  // Executar comando digitado
  document.getElementById("btnRunVoiceText").addEventListener("click", () => {
    executeVoiceCommand(document.getElementById("voiceTextInput").value);
  });
  document.getElementById("voiceTextInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") executeVoiceCommand(e.target.value);
  });

  // Chips de exemplo em 1 clique
  document.querySelectorAll(".voice-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      executeVoiceCommand(chip.dataset.cmd);
    });
  });

  // Navegação superior ativa
  document.querySelectorAll(".nav-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".nav-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
    });
  });

  // ITEM 2: Ler XML (Exemplo, Upload ou Drag-and-Drop)
  document.getElementById("btnLoadSampleXml").addEventListener("click", async () => {
    if (appState.isLocalServer) {
      const r = await fetch("/api/xml/parse", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({})
      }).then((x) => x.json());
      if (r.ok) renderXmlTable(r.parsed_xml);
    } else {
      renderXmlTable(parseXmlInBrowser(SAMPLE_XML_CLIENT));
    }
    speakPtBr("Nota XML de exemplo número 94821 carregada! Veja o saldo atual e a coluna Localização no Olist abaixo.");
  });

  document.getElementById("btnConfirmXmlStock").addEventListener("click", confirmCurrentXmlStock);

  const fileInput = document.getElementById("xmlFileInput");
  document.getElementById("btnPickXmlFile").addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = async () => {
      const xmlStr = String(reader.result || "");
      if (appState.isLocalServer) {
        const r = await fetch("/api/xml/parse", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ xml_content: xmlStr, filename: file.name })
        }).then((x) => x.json());
        if (r.ok) renderXmlTable(r.parsed_xml);
      } else {
        renderXmlTable(parseXmlInBrowser(xmlStr, file.name));
      }
      speakPtBr(`Arquivo XML ${file.name} lido com sucesso!`);
    };
    reader.readAsText(file);
  });

  const dz = document.getElementById("xmlDropzone");
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      renderXmlTable(parseXmlInBrowser(String(reader.result || ""), file.name));
      speakPtBr(`Arquivo XML ${file.name} carregado!`);
    };
    reader.readAsText(file);
  });

  // ITEM 3: Buscar NF-e e Imprimir Frente + Costas
  document.getElementById("btnSearchNfe").addEventListener("click", async () => {
    const q = document.getElementById("nfeSearchInput").value.trim();
    if (appState.isLocalServer) {
      const r = await fetch("/api/nfe/load", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q })
      }).then((x) => x.json());
      if (r.ok) renderInvoiceFrontAndBack(r.invoice_doc);
    } else {
      renderInvoiceFrontAndBack(buildClientInvoiceDoc(q));
    }
    speakPtBr("Nota fiscal atualizada na visualização Frente e Costas.");
  });

  document.getElementById("optDuplexAuto").addEventListener("click", () => {
    document.getElementById("optDuplexAuto").classList.add("selected");
    document.getElementById("optManualFlip").classList.remove("selected");
  });
  document.getElementById("optManualFlip").addEventListener("click", () => {
    document.getElementById("optManualFlip").classList.add("selected");
    document.getElementById("optDuplexAuto").classList.remove("selected");
  });

  document.getElementById("btnPrintBothDuplex").addEventListener("click", (e) => {
    e.stopPropagation();
    triggerSheetPrint("both");
  });
  document.getElementById("btnPrintFrontOnly").addEventListener("click", (e) => {
    e.stopPropagation();
    triggerSheetPrint("front");
  });
  document.getElementById("btnPrintBackOnly").addEventListener("click", (e) => {
    e.stopPropagation();
    triggerSheetPrint("back");
  });

  // ITEM 4: Google, Claude & Filtro Rápido de Estoque Olist
  document.getElementById("btnOpenGoogle").addEventListener("click", () => handleGoogleSearch("", true));
  document.getElementById("btnOpenClaude").addEventListener("click", () => handleClaudeTask("", true));
  document.getElementById("quickSkuFilter").addEventListener("input", renderQuickProductsList);

  // ITEM 5: Salvar Configurações Olist
  document.getElementById("btnSaveConfig").addEventListener("click", async () => {
    const store_name = document.getElementById("cfgStoreName").value.trim();
    const store_cnpj = document.getElementById("cfgStoreCnpj").value.trim();
    const olist_token = document.getElementById("cfgOlistToken").value.trim();

    if (appState.isLocalServer) {
      await fetch("/api/settings/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          store_name,
          store_cnpj,
          olist_token: olist_token || "__KEEP__"
        })
      });
      await refreshInitialState();
    } else {
      appState.settings.store_name = store_name;
      appState.settings.store_cnpj = store_cnpj;
      appState.settings.has_olist_token = Boolean(olist_token);
      saveBrowserStorageFallback();
      renderInvoiceFrontAndBack(buildClientInvoiceDoc(appState.currentInvoiceDoc?.nfe_number));
    }
    speakPtBr("Configurações da loja e do Olist salvas com sucesso!");
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  setupSpeechRecognition();
  bindEvents();
  await refreshInitialState();
});
