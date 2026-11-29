/* ==========================================================================
   NINA (VozOlist PC v2.0) — Motor Dual-Mode (Servidor Local PC + Sandbox Online)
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
          <cProd>PH5949</cProd>
          <cEAN>7891234059499</cEAN>
          <xProd>FILTRO DE COMBUSTIVEL FRAM PH5949 FLEX (ITEM NOVO GIRO RAPIDO)</xProd>
          <uCom>UN</uCom>
          <qCom>30.0000</qCom>
          <vUnCom>16.90</vUnCom>
        </prod>
      </det>
      <det nItem="4">
        <prod>
          <cProd>HF-302</cProd>
          <cEAN>7895544003021</cEAN>
          <xProd>PAR DISCO DE FREIO VENTILADO HIPPER FREIOS HF-302 HILUX / RANGER (PESADO)</xProd>
          <uCom>PAR</uCom>
          <qCom>4.0000</qCom>
          <vUnCom>210.00</vUnCom>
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

const DEFAULT_ROUTINES = [
  {
    id: 1,
    trigger_phrase: "Nina, rotina entrada completa",
    title: "Piloto Automático de Chegada de NF-e (Gmail → Estoque → Melhor Prateleira → Impressão)",
    steps: [
      "1. Entrar no Gmail e baixar anexo .XML da Nota Fiscal do fornecedor",
      "2. Indicar melhor prateleira (Curva ABC / Peso) para peças novas",
      "3. Somar quantidades e gravar localizações no Olist ERP",
      "4. Montar e mandar imprimir Nota + Mapa de Prateleiras nas Costas"
    ],
    auto_on_gmail: true,
    times_used: 14
  },
  {
    id: 2,
    trigger_phrase: "Nina, rotina fechamento do dia",
    title: "Resumo Operacional Diário (Relatório Olist + Conferência de Notas)",
    steps: [
      "1. Consultar notas fiscais processadas no dia no Olist",
      "2. Somar itens em estoque e faturamento total",
      "3. Exibir resumo falado pela Nina pronto para conferência"
    ],
    auto_on_gmail: false,
    times_used: 6
  }
];

const appState = {
  isLocalServer: false,
  voiceReplyEnabled: true,
  isListening: false,
  listeningSource: "main", // "main" ou "whatsapp"
  recognition: null,
  products: [],
  invoices: [],
  routines: [],
  commandHistory: [],
  currentXmlParsed: null,
  currentInvoiceDoc: null,
  settings: {
    store_name: "Autopeças Central Ltda",
    store_cnpj: "12.345.678/0001-90",
    gmail_address: "",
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

function recommendBestShelfClient(sku, name) {
  const up = `${sku} ${name}`.toUpperCase();
  if (/(BATERIA|MOURA|HELIAR|60AH|70AH)/.test(up)) {
    return {
      shelf: "Área Piso 01 • Palete Reforçado Baterias B-02",
      reason: "Sugestão Nina: Item pesado/ácido → Piso reforçado próximo à expedição"
    };
  }
  if (/(DISCO|TAMBOR|AMORTECEDOR|EMBREAGEM|HOMOCINETICA|RADIADOR|PESADO)/.test(up)) {
    return {
      shelf: "Corredor 03 • Prateleira Baixa Reforçada C-01",
      reason: "Sugestão Nina: Peça pesada/volumosa → Prateleira baixa ergonômica"
    };
  }
  if (/(FILTRO|VELA|LAMPADA|PALHETA|OLEO|ADITIVO|FUSIVEL)/.test(up)) {
    return {
      shelf: "Corredor 01 • Prateleira A • Gaveta Rápida Balcão (Curva A)",
      reason: "Sugestão Nina: Altíssimo giro e leve → Frente do balcão (acesso em 10s)"
    };
  }
  if (/(PASTILHA|SAPATA|PIVO|BIELETA|TERMINAL|BUCHA|CORREIA|TENSOR)/.test(up)) {
    return {
      shelf: "Corredor 02 • Prateleira B • Caixa 09 (Freio/Suspensão)",
      reason: "Sugestão Nina: Giro médio → Corredor central de Freios & Suspensão"
    };
  }
  return {
    shelf: "Corredor 02 • Prateleira C • Gaveta 05 (Geral)",
    reason: "Sugestão Nina: Endereçamento padrão organizado por código"
  };
}

function speakPtBr(text) {
  const box = document.getElementById("spokenResponseBox");
  if (box) {
    box.innerHTML = `🤖 <strong>Nina:</strong> ${esc(text)}`;
  }
  if (!appState.voiceReplyEnabled || !("speechSynthesis" in window)) return;
  try {
    window.speechSynthesis.cancel();
    const ut = new SpeechSynthesisUtterance(text);
    ut.lang = "pt-BR";
    ut.rate = 1.05;
    window.speechSynthesis.speak(ut);
  } catch (_) {}
}

function loadBrowserStorageFallback() {
  try {
    const savedProds = localStorage.getItem("nina_products_v2");
    appState.products = savedProds ? JSON.parse(savedProds) : JSON.parse(JSON.stringify(DEFAULT_DEMO_PRODUCTS));

    const savedInvs = localStorage.getItem("nina_invoices_v2");
    appState.invoices = savedInvs ? JSON.parse(savedInvs) : JSON.parse(JSON.stringify(DEFAULT_DEMO_INVOICES));

    const savedRoutines = localStorage.getItem("nina_routines_v2");
    appState.routines = savedRoutines ? JSON.parse(savedRoutines) : JSON.parse(JSON.stringify(DEFAULT_ROUTINES));

    const savedCfg = localStorage.getItem("nina_settings_v2");
    if (savedCfg) {
      appState.settings = Object.assign(appState.settings, JSON.parse(savedCfg));
    }
  } catch (_) {
    appState.products = JSON.parse(JSON.stringify(DEFAULT_DEMO_PRODUCTS));
    appState.invoices = JSON.parse(JSON.stringify(DEFAULT_DEMO_INVOICES));
    appState.routines = JSON.parse(JSON.stringify(DEFAULT_ROUTINES));
  }
}

function saveBrowserStorageFallback() {
  try {
    localStorage.setItem("nina_products_v2", JSON.stringify(appState.products));
    localStorage.setItem("nina_invoices_v2", JSON.stringify(appState.invoices));
    localStorage.setItem("nina_routines_v2", JSON.stringify(appState.routines));
    localStorage.setItem("nina_settings_v2", JSON.stringify(appState.settings));
  } catch (_) {}
}

function recordCommandPattern(categoryLabel) {
  appState.commandHistory.push(categoryLabel);
  if (appState.commandHistory.length >= 3) {
    const recent = appState.commandHistory.slice(-3).join(" → ");
    const el = document.getElementById("learnedPatternText");
    if (el) {
      el.innerHTML = `Sequência recente detectada pela Nina: <strong>${esc(recent)}</strong>. Clique ao lado para executar/automatizar num só passo!`;
    }
  }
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
    const rec = recommendBestShelfClient(it.sku, it.name);
    return Object.assign({}, it, {
      localizacao: (prod && prod.localizacao) || it.localizacao || rec.shelf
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
    const rec = recommendBestShelfClient(sku, name);
    const hasExistingShelf = Boolean(match && match.localizacao);

    return {
      sku,
      name,
      unit,
      qty_incoming: qty,
      unit_cost: cost,
      subtotal: +(qty * cost).toFixed(2),
      current_stock: match ? Number(match.stock_qty) : 0,
      new_stock: (match ? Number(match.stock_qty) : 0) + qty,
      localizacao: hasExistingShelf ? match.localizacao : rec.shelf,
      is_nina_recommended: !hasExistingShelf,
      recommendation_reason: hasExistingShelf ? "✓ Já cadastrado no Olist" : `💡 ${rec.reason}`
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
   RENDERIZAÇÃO NA TELA BRANCA
   ========================================================================== */

function renderRoutines() {
  const container = document.getElementById("routinesGridContainer");
  if (!container) return;
  container.innerHTML = appState.routines
    .map(
      (r) => `
      <div class="routine-card">
        <div>
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px;">
            <span style="background:#eff6ff; color:#1d4ed8; font-weight:800; font-size:12px; padding:3px 9px; border-radius:999px;">
              🗣️ "${esc(r.trigger_phrase)}"
            </span>
            <span style="font-size:12px; color:#64748b; font-weight:700;">Usada ${Number(r.times_used || 1)}x</span>
          </div>
          <h4 style="font-size:15.5px; font-weight:800; margin-bottom:8px;">${esc(r.title)}</h4>
          <div style="font-size:13px; color:#334155;">
            ${(r.steps || []).map((s) => `<div style="margin-bottom:3px;">• ${esc(s)}</div>`).join("")}
          </div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding-top:8px; border-top:1px solid #f1f5f9;">
          <span style="font-size:12px; font-weight:700; color:${r.auto_on_gmail ? "#15803d" : "#64748b"};">
            ${r.auto_on_gmail ? "⚡ Disparo Automático no Gmail: ATIVO" : "🎙️ Disparo por Voz / 1 Clique"}
          </span>
          <button type="button" class="btn btn-primary btn-run-routine" data-trig="${esc(r.trigger_phrase)}" style="padding:8px 14px; font-size:13px;">
            ▶️ Executar Rotina
          </button>
        </div>
      </div>
    `
    )
    .join("");

  container.querySelectorAll(".btn-run-routine").forEach((btn) => {
    btn.addEventListener("click", () => {
      executeVoiceCommand(btn.dataset.trig, { bypassWakeCheck: true });
    });
  });
}

function renderXmlTable(parsed) {
  appState.currentXmlParsed = parsed;
  const banner = document.getElementById("xmlSummaryBanner");
  const tbody = document.getElementById("xmlItemsTbody");

  if (!parsed || !parsed.items || !parsed.items.length) {
    banner.textContent = "";
    return;
  }

  const newRecCount = parsed.items.filter((i) => i.is_nina_recommended).length;
  banner.innerHTML = `📄 Nota XML Carregada: <strong>NF-e #${esc(parsed.nfe_number)}</strong> • Fornecedor: <strong>${esc(parsed.supplier_name)}</strong> • Total: <strong>${fmtBRL(parsed.total_value)}</strong> • <span style="color:#15803d;">🧠 ${newRecCount} peças novas posicionadas automaticamente pela Nina!</span>`;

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
          />
          <div class="nina-shelf-badge">${esc(it.recommendation_reason || "✓ Cadastro Olist")}</div>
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
        <div>
          <span style="font-weight:800; font-size:15px;">[ &nbsp; ] QTD: ${Number(it.qty)} ${esc(it.unit || "UN")}</span>
          &nbsp;—&nbsp; <strong>Cód: ${esc(it.sku)}</strong>
          <div style="font-size:13.5px; color:#334155; margin-top:2px;">${esc(it.name)}</div>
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
   IMPRESSÃO FRENTE E COSTAS
   ========================================================================== */

function triggerSheetPrint(mode) {
  document.body.classList.remove("print-mode-both", "print-mode-front", "print-mode-back");
  if (mode === "front") {
    document.body.classList.add("print-mode-front");
    speakPtBr("Imprimindo a Frente da Nota Fiscal. Depois vire a folha na bandeja e clique no Passo 2 para imprimir as prateleiras nas costas.");
  } else if (mode === "back") {
    document.body.classList.add("print-mode-back");
    speakPtBr("Imprimindo nas costas da folha o Mapa de Prateleiras do Olist.");
  } else {
    document.body.classList.add("print-mode-both");
    speakPtBr("Nina enviando Nota Fiscal na frente e Localização das Prateleiras nas costas para a impressora!");
  }
  setTimeout(() => {
    window.print();
  }, 220);
}

/* ==========================================================================
   PILOTO AUTOMÁTICO DO GMAIL & SANDBOX DE ÁUDIO WHATSAPP
   ========================================================================== */

async function triggerGmailAutopilotFlow(autoPrint = false) {
  const tlBox = document.getElementById("gmailAutopilotTimeline");

  if (appState.isLocalServer) {
    const res = await fetch("/api/gmail/autopilot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({})
    }).then((r) => r.json());

    if (res.ok) {
      tlBox.innerHTML = (res.timeline || []).map((t) => `<div class="timeline-item">✅ ${esc(t)}</div>`).join("");
      renderXmlTable(res.parsed_xml);
      renderInvoiceFrontAndBack(res.invoice_doc);
      await refreshInitialState();
      speakPtBr(res.spoken_reply);
      if (autoPrint) triggerSheetPrint("both");
      return;
    }
  }

  // Modo Online (Sandbox Interativo na Página Branca)
  const parsed = parseXmlInBrowser(SAMPLE_XML_CLIENT, "Gmail_NFe_94821.xml");
  const newRecs = parsed.items.filter((i) => i.is_nina_recommended).length;

  parsed.items.forEach((it) => {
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

  const entryInvoice = {
    nfe_number: parsed.nfe_number,
    serie: "1",
    order_number: "ENTRADA-GMAIL",
    customer_name: `FORNECEDOR: ${parsed.supplier_name}`,
    customer_doc: "61.186.888/0001-93",
    customer_city: "Entrada Automática Gmail → Estoque",
    access_key: "3526 1161 1868 8800 0193 5500 1000 0948 2110 0094 8218",
    issued_at: new Date().toLocaleString("pt-BR"),
    total_value: parsed.total_value,
    items: parsed.items.map((i) => ({
      sku: i.sku,
      name: i.name,
      unit: i.unit,
      qty: i.qty_incoming,
      unit_price: i.unit_cost,
      subtotal: i.subtotal,
      localizacao: i.localizacao
    }))
  };
  appState.invoices = [entryInvoice, ...appState.invoices.filter((x) => x.nfe_number !== parsed.nfe_number)];
  if (appState.routines[0]) appState.routines[0].times_used = Number(appState.routines[0].times_used || 14) + 1;
  saveBrowserStorageFallback();

  renderRoutines();
  renderXmlTable(parsed);
  renderQuickProductsList();
  const doc = buildClientInvoiceDoc(parsed.nfe_number);
  renderInvoiceFrontAndBack(doc);

  tlBox.innerHTML = [
    `✅ <strong>1. Gmail Lido pela Nina:</strong> E-mail de <em>${esc(parsed.supplier_name)}</em> aberto e anexo <code>NFe_${esc(parsed.nfe_number)}.xml</code> extraído.`,
    `✅ <strong>2. Melhor Prateleira Definida:</strong> ${newRecs} peças novas (<code>PH5949</code> leve Curva A → Corredor 01 Balcão; <code>HF-302</code> disco pesado → Corredor 03 Baixo) posicionadas sozinhas!`,
    `✅ <strong>3. Estoque Olist Atualizado:</strong> ${parsed.items.length} itens somados e endereçados no Olist.`,
    `✅ <strong>4. Nota + Costas Prontas (Veja nos Itens 4 e 5 abaixo!):</strong> NF-e #${esc(parsed.nfe_number)} montada com o Mapa de Guarda nas Costas!`
  ]
    .map((line) => `<div class="timeline-item">${line}</div>`)
    .join("");

  recordCommandPattern("Piloto Automático Gmail");
  speakPtBr(`Oi, aqui é a Nina! Chegou o e-mail da nota ${parsed.nfe_number} no Gmail. Já dei entrada nas ${parsed.items.length} peças no Olist, posicionei as ${newRecs} peças novas nas melhores prateleiras e montei a nota com a localização nas costas!`);
  if (autoPrint) triggerSheetPrint("both");
}

async function receiveWhatsAppVoiceNote(transcribedText, sourceLabel = "Áudio WhatsApp (.ogg)") {
  const logBox = document.getElementById("whatsSandboxLog");
  const now = new Date().toLocaleTimeString("pt-BR");
  logBox.innerHTML = `
    <div class="timeline-item">📲 <strong>[${now}] Recebido (${esc(sourceLabel)}):</strong> Arquivo de voz entregue à Nina.</div>
    <div class="timeline-item">🧠 <strong>Transcrição Automática (pt-BR):</strong> <em>"${esc(transcribedText)}"</em></div>
    <div class="timeline-item" style="color:#15803d; font-weight:700;">⚡ <strong>Ação da Nina no PC:</strong> Executando ordem agora mesmo...</div>
  `;
  await executeVoiceCommand(transcribedText, { bypassWakeCheck: false });
}

/* ==========================================================================
   GOOGLE, CLAUDE & CONFIRMAÇÃO DE XML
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
  recordCommandPattern("Pesquisa Google");
  speakPtBr(`Claro! A Nina está abrindo o Google e procurando por ${cleanTerm}.`);
}

async function handleClaudeTask(taskPrompt, openTab = true) {
  const promptText = (taskPrompt || document.getElementById("claudeTaskInput").value || "").trim();
  document.getElementById("claudeTaskInput").value = promptText;

  if (navigator.clipboard && navigator.clipboard.writeText) {
    try {
      await navigator.clipboard.writeText(promptText);
    } catch (_) {}
  }

  if (appState.isLocalServer) {
    await fetch("/api/pc/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action_type: "claude_task", query: promptText, auto_open_os: true })
    }).catch(() => {});
  } else if (openTab) {
    window.open("https://claude.ai/new", "_blank", "noopener");
  }

  const fb = document.getElementById("claudeStatusFeedback");
  fb.classList.remove("hidden");
  fb.innerHTML = `✅ <strong>A Nina copiou sua tarefa e abriu o Claude!</strong> Pressione <strong>Ctrl + V</strong> e <strong>Enter</strong> na aba do Claude.<br/>
    <a href="https://claude.ai/new" target="_blank" rel="noopener" style="color:#1d4ed8; font-weight:700;">↗ Abrir Claude manualmente caso o navegador bloqueie pop-up</a>`;

  recordCommandPattern("Tarefa Claude");
  speakPtBr("Pronto! A Nina copiou sua ordem e abriu o Claude para você colar com Control V.");
}

async function confirmCurrentXmlStock() {
  if (!appState.currentXmlParsed) {
    renderXmlTable(parseXmlInBrowser(SAMPLE_XML_CLIENT));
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
    it.is_nina_recommended = false;
    it.recommendation_reason = "✓ Gravado no Olist pela Nina";
  });

  saveBrowserStorageFallback();
  renderXmlTable(appState.currentXmlParsed);
  renderQuickProductsList();
  renderInvoiceFrontAndBack(buildClientInvoiceDoc(appState.currentInvoiceDoc?.nfe_number));
  recordCommandPattern("Confirmar Estoque Olist");
  speakPtBr(`Pronto! A Nina somou as ${appState.currentXmlParsed.items.length} peças no estoque do Olist e salvou as melhores prateleiras!`);
}

/* ==========================================================================
   INTERPRETADOR CENTRAL DA "NINA"
   ========================================================================== */

async function executeVoiceCommand(rawText, opts = {}) {
  const cmd = (rawText || "").trim();
  if (!cmd) return;
  document.getElementById("voiceTextInput").value = cmd;

  const enforceWake = !opts.bypassWakeCheck && document.getElementById("chkWakeWordNina").checked;
  if (enforceWake && !/\bnina\b/i.test(cmd)) {
    speakPtBr("Modo de ativação 'Nina' está ligado! Comece sua frase chamando pelo nome: 'Nina, ...'");
    return;
  }

  if (appState.isLocalServer) {
    const res = await fetch("/api/voice/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ command: cmd, auto_open_os: true, enforce_wake_word: enforceWake })
    }).then((r) => r.json());

    if (res.timeline) {
      document.getElementById("gmailAutopilotTimeline").innerHTML = res.timeline
        .map((t) => `<div class="timeline-item">✅ ${esc(t)}</div>`)
        .join("");
    }
    if (res.parsed_xml) renderXmlTable(res.parsed_xml);
    if (res.invoice_doc) renderInvoiceFrontAndBack(res.invoice_doc);
    if (res.action_type === "xml_updated" || res.action_type === "gmail_autopilot_done") {
      await refreshInitialState();
    }
    if (res.action_type === "claude_task") {
      document.getElementById("claudeTaskInput").value = res.task_prompt || cmd;
      const fb = document.getElementById("claudeStatusFeedback");
      fb.classList.remove("hidden");
      fb.innerHTML = `✅ <strong>Tarefa copiada pela Nina e Claude aberto!</strong> Pressione <code>Ctrl+V</code>.`;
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
    speakPtBr(res.spoken_reply || "Ordem executada pela Nina!");
    if (res.auto_trigger_print) triggerSheetPrint(res.print_side || "both");
    return;
  }

  // Modo Sandbox Online (100% interativo no navegador)
  const cleanCmd = cmd.replace(/^(?:oi\s+|olá\s+|ola\s+|ei\s+)?nina[\s,!.:;-]*/i, "").trim();
  const low = cleanCmd.toLowerCase();

  // Rotina completa / Gmail
  if (low.includes("rotina") || low.includes("gmail") || (low.includes("entrega") && low.includes("prateleira"))) {
    if (low.includes("fechamento")) {
      const totalUnits = appState.products.reduce((s, p) => s + Number(p.stock_qty || 0), 0);
      const totalVal = appState.invoices.reduce((s, i) => s + Number(i.total_value || 0), 0);
      if (appState.routines[1]) appState.routines[1].times_used++;
      saveBrowserStorageFallback();
      renderRoutines();
      document.getElementById("sec-routines").scrollIntoView({ behavior: "smooth" });
      speakPtBr(`Rotina de fechamento da Nina concluída: ${appState.invoices.length} notas registradas somando ${fmtBRL(totalVal)} e ${totalUnits} peças endereçadas nas prateleiras do Olist!`);
      return;
    }
    document.getElementById("sec-sandbox").scrollIntoView({ behavior: "smooth" });
    await triggerGmailAutopilotFlow(false);
    return;
  }

  if (low.includes("claude")) {
    const m = cleanCmd.match(/claude(?:\s+no\s+pc)?(?:\s+e)?(?:\s+executar\s+tarefa|\s+pede|\s+pedir|\s+fazer|\s+escrever|\s+para)?[:\s,-]*(.*)$/i);
    const task = m && m[1] ? m[1].trim() : cleanCmd;
    document.getElementById("sec-pc").scrollIntoView({ behavior: "smooth" });
    await handleClaudeTask(task, true);
    return;
  }

  if (low.includes("google") || low.startsWith("procurar ") || low.startsWith("pesquisar ")) {
    const m = cleanCmd.match(/(?:procurar(?:\s+por)?|pesquisar(?:\s+por)?|buscar(?:\s+por)?|google)\s+(.*)$/i);
    let term = m && m[1] ? m[1].trim() : cleanCmd;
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
      recordCommandPattern("Ler XML");
      speakPtBr(`Aqui é a Nina! Li a nota XML ${parsed.nfe_number} com ${parsed.items.length} peças e já indiquei a melhor prateleira para as peças novas! Confira na tabela ou diga 'Nina, confirmar XML e estoque'.`);
    }
    return;
  }

  if (low.includes("imprimir") || low.includes("imprime") || low.includes("nota") || low.includes("danfe") || low.includes("costas")) {
    const nums = cleanCmd.match(/\d+/g);
    const doc = buildClientInvoiceDoc(nums ? nums[0] : "");
    renderInvoiceFrontAndBack(doc);
    document.getElementById("sec-print").scrollIntoView({ behavior: "smooth" });
    recordCommandPattern("Imprimir Frente e Costas");
    if (low.includes("imprimir") || low.includes("imprime")) {
      triggerSheetPrint("both");
    } else {
      speakPtBr(`A Nina abriu a Nota Fiscal ${doc.nfe_number} com a DANFE na frente e as prateleiras do Olist nas costas!`);
    }
    return;
  }

  if (low.includes("localização") || low.includes("localizacao") || low.includes("prateleira") || low.includes("estoque") || low.includes("peça") || low.includes("peca")) {
    const cleaned = cleanCmd.replace(/[^\w\s-]/g, " ");
    const stop = new Set(["nina", "qual", "a", "o", "de", "do", "da", "no", "na", "e", "onde", "fica", "localizacao", "localização", "prateleira", "estoque", "peca", "peça", "olist", "saldo"]);
    const words = cleaned.split(/\s+/).filter((w) => w && !stop.has(w.toLowerCase()));
    const term = words.join(" ") || "OC504";
    document.getElementById("quickSkuFilter").value = term;
    renderQuickProductsList();
    document.getElementById("sec-pc").scrollIntoView({ behavior: "smooth" });
    const found = appState.products.find((p) => p.sku.toLowerCase().includes(term.toLowerCase()) || p.name.toLowerCase().includes(term.toLowerCase()));
    if (found) {
      speakPtBr(`Nina consultou no Olist: peça ${found.sku} tem ${found.stock_qty} unidades e fica em ${found.localizacao}.`);
    } else {
      const rec = recommendBestShelfClient(term, term);
      speakPtBr(`A peça ${term} ainda não tem saldo; quando entrar, a Nina recomenda posicionar em ${rec.shelf}.`);
    }
    return;
  }

  speakPtBr("Oi, aqui é a Nina! Você pode me pedir: 'Nina, rotina entrada completa', 'Nina, imprimir nota 1042 com localização nas costas', 'Nina, abrir Google' ou 'Nina, abrir Claude'.");
}

/* ==========================================================================
   RECONHECIMENTO DE VOZ (MICROFONE PRINCIPAL + GRAVADOR WHATSAPP SANDBOX)
   ========================================================================== */

function setupSpeechRecognition() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  const micBtn = document.getElementById("btnMicMain");
  const whatsRecBtn = document.getElementById("btnRecordWhatsSandbox");
  const titleEl = document.getElementById("micStatusTitle");
  const subEl = document.getElementById("micStatusSub");

  if (!SpeechRec) {
    micBtn.addEventListener("click", () => {
      document.getElementById("voiceTextInput").focus();
      speakPtBr("Digite sua ordem começando com 'Nina...' na caixa ao lado ou clique nos botões de exemplo!");
    });
    whatsRecBtn.addEventListener("click", () => {
      receiveWhatsAppVoiceNote("Nina, chegou entrega no Gmail! Já lê a nota fiscal, posiciona nas melhores prateleiras e deixa pronta pra imprimir!", "Simulador Microfone WhatsApp");
    });
    return;
  }

  const rec = new SpeechRec();
  rec.lang = "pt-BR";
  rec.interimResults = false;
  rec.maxAlternatives = 1;

  rec.onstart = () => {
    appState.isListening = true;
    if (appState.listeningSource === "whatsapp") {
      whatsRecBtn.textContent = "🔴 Gravando Áudio WhatsApp... Fale 'Nina...'";
    } else {
      micBtn.classList.add("listening");
      titleEl.textContent = "Nina ouvindo... Pode falar!";
      subEl.textContent = "Comece dizendo: 'Nina, ...'";
    }
  };

  rec.onend = () => {
    appState.isListening = false;
    micBtn.classList.remove("listening");
    titleEl.textContent = 'Chamar a "Nina" pelo Microfone';
    subEl.textContent = 'Diga: "Nina, ..." em Português';
    whatsRecBtn.textContent = "🎙️ Gravar Áudio de WhatsApp Agora";
  };

  rec.onerror = () => {
    appState.isListening = false;
    micBtn.classList.remove("listening");
    whatsRecBtn.textContent = "🎙️ Gravar Áudio de WhatsApp Agora";
  };

  rec.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    if (appState.listeningSource === "whatsapp") {
      receiveWhatsAppVoiceNote(transcript, "Áudio Gravado no Sandbox WhatsApp");
    } else {
      document.getElementById("voiceTextInput").value = transcript;
      executeVoiceCommand(transcript);
    }
  };

  appState.recognition = rec;

  micBtn.addEventListener("click", () => {
    if (appState.isListening) {
      rec.stop();
    } else {
      appState.listeningSource = "main";
      try { rec.start(); } catch (_) {}
    }
  });

  whatsRecBtn.addEventListener("click", () => {
    if (appState.isListening) {
      rec.stop();
    } else {
      appState.listeningSource = "whatsapp";
      try { rec.start(); } catch (_) {}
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
    appState.routines = data.routines || DEFAULT_ROUTINES;
    appState.settings = data.settings || appState.settings;

    document.getElementById("cfgStoreName").value = appState.settings.store_name || "";
    document.getElementById("cfgGmailAddress").value = appState.settings.gmail_address || "";
    badgeText.textContent = "Nina Conectada no Computador Local";

    renderRoutines();
    renderInvoiceFrontAndBack(data.latest_invoice_doc);
    renderQuickProductsList();
  } catch (_) {
    appState.isLocalServer = false;
    loadBrowserStorageFallback();
    document.getElementById("cfgStoreName").value = appState.settings.store_name || "Autopeças Central Ltda";
    document.getElementById("cfgGmailAddress").value = appState.settings.gmail_address || "";
    badgeText.textContent = "Sandbox Online Interativo da Nina (Pronto p/ Testar)";
    renderRoutines();
    renderInvoiceFrontAndBack(buildClientInvoiceDoc("001042"));
    renderQuickProductsList();
  }
}

function bindEvents() {
  document.getElementById("btnToggleMute").addEventListener("click", (e) => {
    appState.voiceReplyEnabled = !appState.voiceReplyEnabled;
    e.currentTarget.textContent = appState.voiceReplyEnabled ? "🔊 Voz da Nina: Ligada" : "🔇 Voz da Nina: Silenciada";
  });

  document.getElementById("btnRunVoiceText").addEventListener("click", () => {
    executeVoiceCommand(document.getElementById("voiceTextInput").value);
  });
  document.getElementById("voiceTextInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") executeVoiceCommand(e.target.value);
  });

  document.querySelectorAll(".voice-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      executeVoiceCommand(chip.dataset.cmd);
    });
  });

  document.querySelectorAll(".nav-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".nav-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
    });
  });

  // ITEM 2: Sandbox Áudio WhatsApp & Piloto Automático Gmail
  document.querySelectorAll(".whats-bubble").forEach((btn) => {
    btn.addEventListener("click", () => {
      receiveWhatsAppVoiceNote(btn.dataset.whatsCmd, "Áudio WhatsApp Encaminhado (.ogg)");
    });
  });

  const whatsInput = document.getElementById("whatsAudioFileInput");
  document.getElementById("btnUploadWhatsAudio").addEventListener("click", () => whatsInput.click());
  whatsInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    receiveWhatsAppVoiceNote(
      "Nina, chegou entrega no Gmail! Já lê a nota fiscal, posiciona nas melhores prateleiras e deixa pronta pra imprimir!",
      `Arquivo ${file.name}`
    );
  });

  document.getElementById("btnSimulateGmailArrival").addEventListener("click", () => {
    triggerGmailAutopilotFlow(false);
  });

  // ITEM 3: Rotinas Aprendidas pela Nina
  document.getElementById("btnApproveLearnedRoutine").addEventListener("click", () => {
    triggerGmailAutopilotFlow(false);
  });

  document.getElementById("btnSaveNewRoutine").addEventListener("click", async () => {
    let trig = (document.getElementById("newRoutineTrigger").value || "").trim();
    const stepsRaw = (document.getElementById("newRoutineSteps").value || "").trim();
    if (!trig) {
      speakPtBr("Digite uma frase começando com Nina para gravar a nova rotina!");
      return;
    }
    if (!/^nina/i.test(trig)) trig = `Nina, ${trig}`;
    const steps = stepsRaw
      ? stepsRaw.split(";").map((s, i) => `${i + 1}. ${s.trim()}`).filter(Boolean)
      : ["1. Ler Gmail XML", "2. Atualizar Olist com Melhor Prateleira", "3. Imprimir Nota e Costas"];

    if (appState.isLocalServer) {
      await fetch("/api/routine/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ trigger_phrase: trig, title: "Rotina Personalizada do Operador", steps })
      });
      await refreshInitialState();
    } else {
      appState.routines.push({
        id: Date.now(),
        trigger_phrase: trig,
        title: "Rotina Personalizada Gravada",
        steps,
        auto_on_gmail: false,
        times_used: 1
      });
      saveBrowserStorageFallback();
      renderRoutines();
    }
    document.getElementById("newRoutineTrigger").value = "";
    document.getElementById("newRoutineSteps").value = "";
    speakPtBr(`Perfeito! A Nina aprendeu e gravou a rotina: ${trig}!`);
  });

  // ITEM 4: XML + Melhor Prateleira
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
    speakPtBr("Nota XML 94821 carregada! Veja na última coluna as sugestões inteligentes de prateleira da Nina para as peças novas PH5949 e HF-302.");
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
      speakPtBr(`Arquivo XML ${file.name} analisado pela Nina com indicação das melhores prateleiras!`);
    };
    reader.readAsText(file);
  });

  // ITEM 5: Buscar NF-e e Imprimir Frente/Costas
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
    speakPtBr("Nota fiscal carregada na visualização Frente e Costas.");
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

  // ITEM 6: Google, Claude & Salvar Config
  document.getElementById("btnOpenGoogle").addEventListener("click", () => handleGoogleSearch("", true));
  document.getElementById("btnOpenClaude").addEventListener("click", () => handleClaudeTask("", true));
  document.getElementById("quickSkuFilter").addEventListener("input", renderQuickProductsList);

  document.getElementById("btnSaveConfig").addEventListener("click", async () => {
    const store_name = document.getElementById("cfgStoreName").value.trim();
    const olist_token = document.getElementById("cfgOlistToken").value.trim();
    const gmail_address = document.getElementById("cfgGmailAddress").value.trim();
    const gmail_app_password = document.getElementById("cfgGmailAppPass").value.trim();

    if (appState.isLocalServer) {
      await fetch("/api/settings/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          store_name,
          olist_token: olist_token || "__KEEP__",
          gmail_address,
          gmail_app_password: gmail_app_password || "__KEEP__"
        })
      });
      await refreshInitialState();
    } else {
      appState.settings.store_name = store_name;
      appState.settings.gmail_address = gmail_address;
      appState.settings.has_olist_token = Boolean(olist_token);
      saveBrowserStorageFallback();
      renderInvoiceFrontAndBack(buildClientInvoiceDoc(appState.currentInvoiceDoc?.nfe_number));
    }
    speakPtBr("Configurações do Olist e do Gmail Automático salvas na Nina!");
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  setupSpeechRecognition();
  bindEvents();
  await refreshInitialState();
});
