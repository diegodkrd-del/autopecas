const SYSTEM_ICONS = {
  sparkles: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3L12 3z"/></svg>`,
  engine: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10v6"/><path d="M7 13H3"/><path d="M7 9h10l2 2h2v6h-3l-2 2H9l-2-2V9z"/><path d="M11 6v3"/><path d="M9 6h4"/></svg>`,
  suspension: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v4"/><path d="M8 6h8l-2 3 3 3-3 3 2 3H8"/><path d="M12 18v4"/></svg>`,
  disc: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M16.5 7.5A6.5 6.5 0 0 1 18.5 12"/></svg>`,
  flame: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>`,
  thermometer: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>`,
  cog: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.08a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.08a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>`,
  zap: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>`,
  snowflake: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/><path d="M20 16l-4-4 4-4"/><path d="M4 8l4 4-4 4"/></svg>`,
  shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
};

const SEGMENT_CATEGORIES = {
  cars: ["", "Hatch / Passeio", "Sedan", "SUV", "Picape", "Utilitário"],
  motorcycles: ["", "Street / Naked", "Trail / Big Trail", "Scooter / CUB", "Esportiva"],
  trucks: ["", "Caminhão Pesado", "VUC / Leve", "Ônibus / Chassi"],
};

const state = {
  allBrands: [],
  activeSegment: "cars",
  showOnlyPopularBrands: true,
  selectedBrand: null,
  families: [],
  selectedCategory: "",
  selectedFamily: null,
  years: [],
  eraFilter: "2000plus",
  selectedYear: "",
  versions: [],
  selectedVersion: null,
  vehicleTree: null,
  activeSystemIndex: 0,
  subcatFilterMode: "all",
  subcatSearchQuery: "",
  selectorCollapsed: false,
};

function esc(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function fmtMoney(val) {
  if (val === null || val === undefined || isNaN(val)) return "Sob consulta";
  return Number(val).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function showToast(msg) {
  const el = document.getElementById("appToast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add("hidden"), 3600);
}

// ============================================================================
// MOTOR DUAL-MODE: API PYTHON LOCAL OU GITHUB PAGES ESTÁTICO (SERVERLESS)
// ============================================================================
const staticStore = {
  detected: false,
  isStatic: false,
  stats: null,
  brands: null,
  taxonomy: null,
  searchIndex: null,
  brandChunks: new Map(), // brand_id -> chunk
  familyToBrand: new Map(), // family_id -> brand_id
  versionToBrand: new Map(), // version_id -> brand_id
};

function getOverlay() {
  try {
    const raw = JSON.parse(localStorage.getItem("autopecas_b2b_overlay_v1") || "{}");
    return {
      parts: raw.parts || [],
      apps: raw.apps || [],
      shelves: raw.shelves || [],
      nfes: raw.nfes || [],
      sales: raw.sales || [],
      movements: raw.movements || [],
      settings: raw.settings || {},
      issuedInvoices: raw.issuedInvoices || [
        {
          id: 1,
          direction: "SAÍDA (VENDA)",
          nfe_number: "001041",
          series: "1",
          access_key: "35261100000000000100550010000010411928374650",
          customer_name: "Oficina Mecânica Irmãos Silva Ltda",
          customer_doc: "18.440.912/0001-30",
          total_brl: 273.40,
          issued_at: "2026-11-28 08:30",
          status: "AUTORIZADA",
          items: [
            { sku: "DST-FLT-001", name: "Filtro de Óleo Motor Fire/Firefly Mahle OC504", qty: 4, unit_price: 24.90, total: 99.60 },
            { sku: "DST-FRE-201", name: "Jogo Pastilhas Dianteiras Fiat Strada Cobreq N-541", qty: 2, unit_price: 86.90, total: 173.80 },
          ],
        },
        {
          id: 2,
          direction: "SAÍDA (VENDA)",
          nfe_number: "001042",
          series: "1",
          access_key: "35261100000000000100550010000010421928374651",
          customer_name: "Auto Center Rápido Paulista",
          customer_doc: "29.112.500/0001-11",
          total_brl: 469.00,
          issued_at: "2026-11-28 10:15",
          status: "AUTORIZADA",
          items: [{ sku: "DST-ELE-701", name: "Bateria Automotiva 60Ah Moura M60GD", qty: 1, unit_price: 469.00, total: 469.00 }],
        },
      ],
      voiceLogs: raw.voiceLogs || [],
      emails: raw.emails || [],
      remoteJobs: raw.remoteJobs || [],
      stockAdjusts: raw.stockAdjusts || {},
      partShelves: raw.partShelves || {},
    };
  } catch {
    return { parts: [], apps: [], shelves: [], nfes: [], sales: [], movements: [], settings: {}, issuedInvoices: [], voiceLogs: [], emails: [], remoteJobs: [], stockAdjusts: {}, partShelves: {} };
  }
}

function saveOverlay(ov) {
  localStorage.setItem("autopecas_b2b_overlay_v1", JSON.stringify(ov));
}

async function detectBackendMode() {
  if (staticStore.detected) return staticStore.isStatic;
  try {
    const res = await fetch("./api/stats", { cache: "no-store" });
    const ct = res.headers.get("content-type") || "";
    if (res.ok && ct.includes("application/json")) {
      staticStore.isStatic = false;
      staticStore.detected = true;
      return false;
    }
  } catch (_) {
    // Sem backend Python -> ativar modo estático GitHub Pages
  }
  staticStore.isStatic = true;
  staticStore.detected = true;
  return true;
}

async function ensureStaticCore() {
  if (!staticStore.stats) {
    const [st, br, tx] = await Promise.all([
      fetch("./data/stats.json").then((r) => r.json()),
      fetch("./data/brands.json").then((r) => r.json()),
      fetch("./data/taxonomy.json").then((r) => r.json()),
    ]);
    staticStore.stats = st;
    staticStore.brands = br;
    staticStore.taxonomy = tx;
  }
}

async function ensureSearchIndex() {
  if (!staticStore.searchIndex) {
    staticStore.searchIndex = await fetch("./data/search_index.json").then((r) => r.json());
    for (const f of staticStore.searchIndex.families) {
      staticStore.familyToBrand.set(f[0], f[1]);
    }
  }
}

async function ensureBrandChunk(brandId) {
  const bid = Number(brandId);
  if (!staticStore.brandChunks.has(bid)) {
    const chunk = await fetch(`./data/brands/${bid}.json`).then((r) => r.json());
    for (const f of chunk.families) staticStore.familyToBrand.set(f.id, bid);
    for (const v of chunk.versions) staticStore.versionToBrand.set(v[0], bid);
    staticStore.brandChunks.set(bid, chunk);
  }
  return staticStore.brandChunks.get(bid);
}

function tupleToVersionObj(v, brandObj, famObj, overlayApps) {
  const baseApps = v[17] || [];
  const extraApps = overlayApps.filter((a) => a.vehicle_version_id === v[0]);
  const partSet = new Set([...baseApps.map((a) => a[0]), ...extraApps.map((a) => a.part_id)]);
  return {
    id: v[0],
    brand_id: brandObj.id,
    brand_name: brandObj.display_name,
    brand_abbr: brandObj.logo_abbr,
    family_id: v[1],
    family_name: famObj ? famObj.name : "",
    body_category: famObj ? famObj.body_category : v[13],
    fipe_code: v[2],
    raw_model_name: v[3],
    version_name: v[4],
    model_year: v[5],
    fuel: v[6],
    displacement: v[7],
    valves: v[8],
    aspiration: v[9],
    engine_family: v[10],
    power_hp: v[11],
    transmission: v[12],
    body_type: v[13],
    mechanical_specs: v[14] || {},
    fipe_price_brl: v[15],
    reference_month: v[16],
    mapped_parts_count: partSet.size,
    _base_apps: baseApps,
  };
}

async function staticGet(url) {
  await ensureStaticCore();
  const ov = getOverlay();
  const allParts = [...staticStore.taxonomy.parts, ...ov.parts];
  const [pathname, qsRaw] = url.split("?");
  const params = new URLSearchParams(qsRaw || "");

  if (pathname === "/api/stats") {
    return {
      ...staticStore.stats,
      parts: allParts.length,
      applications: staticStore.stats.applications + ov.apps.length,
    };
  }
  if (pathname === "/api/brands") {
    const vtype = params.get("vehicle_type") || "";
    const q = (params.get("q") || "").toLowerCase();
    return staticStore.brands.filter(
      (b) =>
        (!vtype || b.vehicle_type === vtype) &&
        (!q || b.display_name.toLowerCase().includes(q) || b.name.toLowerCase().includes(q))
    );
  }

  let m = pathname.match(/^\/api\/brands\/(\d+)\/families$/);
  if (m) {
    const chunk = await ensureBrandChunk(Number(m[1]));
    return chunk.families;
  }

  m = pathname.match(/^\/api\/families\/(\d+)\/years$/);
  if (m) {
    const fid = Number(m[1]);
    let bid = staticStore.familyToBrand.get(fid);
    if (!bid) {
      await ensureSearchIndex();
      bid = staticStore.familyToBrand.get(fid);
    }
    const chunk = await ensureBrandChunk(bid);
    const fam = chunk.families.find((f) => f.id === fid);
    const vers = chunk.versions
      .filter((v) => v[1] === fid)
      .map((v) => tupleToVersionObj(v, chunk.brand, fam, ov.apps));
    const byYear = new Map();
    for (const v of vers) {
      const cur = byYear.get(v.model_year) || { model_year: v.model_year, versions_count: 0, mapped_parts_count: 0 };
      cur.versions_count += 1;
      cur.mapped_parts_count += v.mapped_parts_count;
      byYear.set(v.model_year, cur);
    }
    return Array.from(byYear.values()).sort((a, b) => b.model_year - a.model_year);
  }

  m = pathname.match(/^\/api\/families\/(\d+)\/versions$/);
  if (m) {
    const fid = Number(m[1]);
    let bid = staticStore.familyToBrand.get(fid);
    if (!bid) {
      await ensureSearchIndex();
      bid = staticStore.familyToBrand.get(fid);
    }
    const chunk = await ensureBrandChunk(bid);
    const fam = chunk.families.find((f) => f.id === fid);
    const yr = params.get("year");
    return chunk.versions
      .filter((v) => v[1] === fid && (!yr || String(v[5]) === yr))
      .map((v) => tupleToVersionObj(v, chunk.brand, fam, ov.apps));
  }

  m = pathname.match(/^\/api\/vehicles\/(\d+)\/tree$/);
  if (m) {
    const vid = Number(m[1]);
    let bid = staticStore.versionToBrand.get(vid) || (state.selectedBrand && state.selectedBrand.id);
    const chunk = await ensureBrandChunk(bid);
    const rawTuple = chunk.versions.find((v) => v[0] === vid);
    const fam = chunk.families.find((f) => f.id === rawTuple[1]);
    const veh = tupleToVersionObj(rawTuple, chunk.brand, fam, ov.apps);

    const partById = new Map(allParts.map((p) => [p.id, p]));
    const linkedList = [];
    for (const [pid, pos, notes] of veh._base_apps) {
      const p = partById.get(pid);
      if (p) linkedList.push({ ...p, part_id: p.id, position: pos, application_notes: notes });
    }
    for (const oa of ov.apps.filter((a) => a.vehicle_version_id === vid)) {
      const p = partById.get(oa.part_id);
      if (p && !linkedList.some((x) => x.part_id === p.id)) {
        linkedList.push({ ...p, part_id: p.id, position: oa.position, application_notes: oa.application_notes });
      }
    }

    const systems = staticStore.taxonomy.systems.map((sy) => {
      const subcats = staticStore.taxonomy.subcategories
        .filter((sc) => sc.system_id === sy.id)
        .map((sc) => {
          const pts = linkedList.filter((lp) => lp.subcategory_id === sc.id);
          return { ...sc, parts: pts, parts_count: pts.length };
        });
      return {
        ...sy,
        subcategories: subcats,
        subcategories_count: subcats.length,
        parts_count: subcats.reduce((acc, s) => acc + s.parts_count, 0),
      };
    });

    const siblingVers = chunk.versions
      .filter((v) => v[1] === veh.family_id && v[0] !== vid)
      .map((v) => tupleToVersionObj(v, chunk.brand, fam, ov.apps))
      .filter((v) => v.mapped_parts_count > 0)
      .sort((a, b) => Math.abs(a.model_year - veh.model_year) - Math.abs(b.model_year - veh.model_year))
      .slice(0, 8)
      .map((v) => ({ id: v.id, model_year: v.model_year, version_name: v.version_name, fuel: v.fuel, parts_count: v.mapped_parts_count }));

    return {
      vehicle: veh,
      total_linked_parts: systems.reduce((acc, s) => acc + s.parts_count, 0),
      systems,
      donor_candidates: siblingVers,
    };
  }

  m = pathname.match(/^\/api\/parts\/(\d+)\/interchangeability$/);
  if (m) {
    const pid = Number(m[1]);
    const part = allParts.find((p) => p.id === pid);
    return { part, compatible_families: part.compatible_families || [] };
  }

  if (pathname === "/api/search") {
    const q = (params.get("q") || "").trim().toLowerCase();
    await ensureSearchIndex();
    const terms = q.split(/\s+/).filter(Boolean);
    const vehicles = staticStore.searchIndex.families
      .filter((f) => {
        const hay = `${f[2]} ${f[3]} ${f[4]}`.toLowerCase();
        return terms.every((t) => hay.includes(t));
      })
      .slice(0, 12)
      .map((f) => ({
        family_id: f[0],
        brand_id: f[1],
        brand_name: f[2],
        family_name: f[3],
        body_category: f[4],
        min_year: f[5],
        max_year: f[6],
        versions_count: f[7],
      }));

    const parts = allParts
      .filter((p) => {
        const crs = (p.cross_refs || []).map((c) => `${c.brand_name} ${c.ref_code}`).join(" ");
        const hay = `${p.name} ${p.distributor_sku} ${p.manufacturer_brand} ${p.manufacturer_code} ${p.oem_code} ${crs}`.toLowerCase();
        return terms.every((t) => hay.includes(t));
      })
      .slice(0, 12)
      .map((p) => ({
        part_id: p.id,
        distributor_sku: p.distributor_sku,
        name: p.name,
        manufacturer_brand: p.manufacturer_brand,
        manufacturer_code: p.manufacturer_code,
        oem_code: p.oem_code,
        wholesale_price_brl: p.wholesale_price_brl,
        stock_qty: p.stock_qty,
        subcategory_name: p.subcategory_name || "",
      }));

    return { vehicles, parts };
  }

  if (pathname === "/api/sync/logs") {
    return staticStore.stats.last_sync ? [{ ...staticStore.stats.last_sync, started_at: staticStore.stats.last_sync.finished_at }] : [];
  }

  if (pathname === "/api/wms/shelves") {
    const baseShelves = [...(staticStore.taxonomy.shelves || []), ...ov.shelves];
    const enriched = baseShelves.map((sh) => {
      const items = allParts
        .map((p) => ({
          ...p,
          stock_qty: p.stock_qty + Number(ov.stockAdjusts[p.id] || 0),
          shelf_location_id: ov.partShelves[p.id] || p.shelf_location_id,
        }))
        .filter((p) => p.shelf_location_id === sh.id);
      const totalUnits = items.reduce((a, x) => a + (x.stock_qty || 0), 0);
      const costVal = items.reduce((a, x) => a + (x.stock_qty || 0) * (x.cost_price_brl || (x.wholesale_price_brl || 0) * 0.62), 0);
      const saleVal = items.reduce((a, x) => a + (x.stock_qty || 0) * (x.wholesale_price_brl || 0), 0);
      return {
        ...sh,
        items,
        skus_count: items.length,
        total_units: totalUnits,
        stock_cost_value: Math.round(costVal * 100) / 100,
        stock_sale_value: Math.round(saleVal * 100) / 100,
        low_stock_count: items.filter((x) => x.stock_qty <= (x.min_stock || 5)).length,
      };
    });
    return { shelves: enriched, outbox_pending: ov.nfes.filter((n) => n.status === "STOCKED").length * 4 };
  }

  if (pathname === "/api/wms/nfe") {
    const stockedCnt = ov.nfes.filter((n) => n.status === "STOCKED").length;
    return {
      nfes: [...ov.nfes].reverse(),
      outbox_summary: stockedCnt
        ? [
            { target_system: "OLIST_ERP", status: "PENDING", cnt: stockedCnt },
            { target_system: "GOOGLE_SHEETS_STOCK", status: "PENDING", cnt: stockedCnt },
            { target_system: "GOOGLE_SHEETS_ACCOUNTING", status: "PENDING", cnt: stockedCnt },
          ]
        : [],
    };
  }

  if (pathname === "/api/hub/pos-products") {
    const q = (params.get("q") || "").toLowerCase();
    const baseShelves = [...(staticStore.taxonomy.shelves || []), ...ov.shelves];
    return allParts
      .map((p) => {
        const shId = ov.partShelves[p.id] || p.shelf_location_id;
        const sh = baseShelves.find((s) => s.id === shId);
        return {
          ...p,
          stock_qty: Math.max(0, (p.stock_qty || 0) + Number(ov.stockAdjusts[p.id] || 0)),
          shelf_code: sh ? sh.code : p.shelf_code || "BALCÃO",
        };
      })
      .filter(
        (p) =>
          !q ||
          p.name.toLowerCase().includes(q) ||
          p.distributor_sku.toLowerCase().includes(q) ||
          (p.manufacturer_code || "").toLowerCase().includes(q) ||
          (p.oem_code || "").toLowerCase().includes(q) ||
          (p.ean_gtin || "") === q
      )
      .slice(0, 50);
  }

  if (pathname === "/api/ecommerce/catalog") {
    const prods = await staticGet("/api/hub/pos-products");
    return {
      store_name: ov.settings.store_trade_name || "AutoPeças Central Pro — Loja Online",
      whatsapp: ov.settings.store_whatsapp || "5511999999999",
      items: prods.filter((p) => p.stock_qty > 0),
    };
  }

  if (pathname === "/api/hub/dashboard") {
    const prods = await staticGet("/api/hub/pos-products");
    const grossRev = ov.sales.reduce((a, s) => a + s.total_brl, 0);
    const totCmv = ov.sales.reduce((a, s) => a + s.total_cost_cmv_brl, 0);
    const stockedNfes = ov.nfes.filter((n) => n.status === "STOCKED");
    return {
      sales: {
        orders_count: ov.sales.length,
        gross_revenue: Math.round(grossRev * 100) / 100,
        total_cmv: Math.round(totCmv * 100) / 100,
        gross_profit: Math.round((grossRev - totCmv) * 100) / 100,
      },
      purchases: {
        nfes_count: stockedNfes.length,
        purchases_total: stockedNfes.reduce((a, n) => a + (n.total_nfe || 0), 0),
        icms_st_total: stockedNfes.reduce((a, n) => a + (n.total_icms_st || 0), 0),
        ipi_total: stockedNfes.reduce((a, n) => a + (n.total_ipi || 0), 0),
      },
      low_stock_alerts: prods.filter((p) => p.stock_qty <= (p.min_stock || 5)),
      movements_inout: [...ov.movements].reverse(),
      recent_orders: [...ov.sales].reverse(),
      accounts_payable: stockedNfes.flatMap((n) => (n.installments || []).map((d) => ({ nfe_number: n.nfe_number, supplier_name: n.supplier_name, ...d }))),
      settings: {
        store_trade_name: "AutoPeças Central Pro",
        store_cnpj: "00.000.000/0001-00",
        store_whatsapp: "5511999999999",
        license_code: "PRO-SERVER-UNLIMITED",
        gsheets_spreadsheet_url: "https://docs.google.com/spreadsheets/d/1IaMli9vrpLIMgQjoo8vO6a9l02dT4Zlu9EsrWsj7q44/edit",
        ...ov.settings,
      },
      network: {
        hostname: "MODO-DEMO-GITHUB-PAGES",
        local_url: window.location.href,
        lan_urls: ["No Servidor instalado no PC da loja, os IPs Wi-Fi aparecerão aqui (ex: http://192.168.1.100:8765)"],
      },
      outbox_pending: ov.sales.length + stockedNfes.length,
      google_apps_script_code: "// Abra no Servidor Local para copiar o código completo do Webhook Google Sheets",
    };
  }

  if (pathname === "/api/voice/history") {
    return { logs: [...ov.voiceLogs].reverse().slice(0, 20), recent_invoices: [...ov.issuedInvoices].reverse() };
  }

  if (pathname === "/api/ops/emails") {
    return buildStaticEmailOverview(ov);
  }

  if (pathname === "/api/ops/pc-print-poll") {
    return { jobs: [] };
  }
  return {};
}

function parseNfeXmlInBrowser(xmlText, allShelves, allParts, subcats) {
  const doc = new DOMParser().parseFromString(xmlText, "application/xml");
  const txt = (parent, tag) => {
    if (!parent) return "";
    const el = parent.getElementsByTagName(tag)[0];
    return el && el.textContent ? el.textContent.trim() : "";
  };
  const inf = doc.getElementsByTagName("infNFe")[0];
  if (!inf) throw new Error("XML SEFAZ inválido: tag <infNFe> não localizada.");
  const key = (inf.getAttribute("Id") || "").replace(/\D/g, "").slice(0, 44) || `NFE-${Date.now()}`;
  const ide = doc.getElementsByTagName("ide")[0];
  const emit = doc.getElementsByTagName("emit")[0];
  const tot = doc.getElementsByTagName("ICMSTot")[0];

  const installments = Array.from(doc.getElementsByTagName("dup")).map((d) => ({
    number: txt(d, "nDup"),
    due_date: txt(d, "dVenc"),
    amount: parseFloat(txt(d, "vDup") || "0"),
  }));

  const items = Array.from(doc.getElementsByTagName("det")).map((det, idx) => {
    const prod = det.getElementsByTagName("prod")[0];
    const cProd = txt(prod, "cProd");
    const cEAN = txt(prod, "cEAN") === "SEM GTIN" ? "" : txt(prod, "cEAN");
    const xProd = txt(prod, "xProd");
    const qCom = parseFloat(txt(prod, "qCom") || "1");
    const vUn = parseFloat(txt(prod, "vUnCom") || "0");
    const vProd = parseFloat(txt(prod, "vProd") || "0");
    const vFrete = parseFloat(txt(prod, "vFrete") || "0");
    const vST = parseFloat(txt(det, "vICMSST") || "0");
    const vIPI = parseFloat(txt(det, "vIPI") || "0");
    const effCost = Math.round(((vProd + vST + vIPI + vFrete) / Math.max(1, qCom)) * 100) / 100;
    const matched = allParts.find(
      (p) => (cEAN && p.ean_gtin === cEAN) || p.manufacturer_code.toUpperCase() === cProd.toUpperCase()
    );
    const up = xProd.toUpperCase();
    let prefCode = "A-01-N2";
    let reason = "Giro rápido Frente de Balcão";
    if (up.includes("BATERIA")) { prefCode = "P-01-N1"; reason = "Pesado corrosivo → Pátio Nível 1"; }
    else if (up.includes("DISCO")) { prefCode = "B-01-N1"; reason = "Peça pesada → Base Estante B Nível 1"; }
    else if (up.includes("PASTILHA")) { prefCode = "A-02-N2"; reason = "Campeão de vendas → Frente Balcão Nível 2"; }
    else if (up.includes("SENSOR") || up.includes("VELA")) { prefCode = "G-01-N2"; reason = "Componente fino → Gaveteiro Balcão"; }
    const shelf =
      (matched && allShelves.find((s) => s.id === matched.shelf_location_id)) ||
      allShelves.find((s) => s.code.startsWith(prefCode)) ||
      allShelves[0];

    return {
      id: idx + 1,
      item_num: idx + 1,
      supplier_prod_code: cProd,
      barcode_ean: cEAN,
      supplier_desc: xProd,
      ncm: txt(prod, "NCM"),
      cfop: txt(prod, "CFOP"),
      uom: txt(prod, "uCom") || "UN",
      qty_billed: qCom,
      conversion_factor: 1,
      qty_to_stock: Math.round(qCom),
      unit_cost_billed: vUn,
      icms_st_val: vST,
      ipi_val: vIPI,
      freight_val: vFrete,
      effective_unit_cost: effCost,
      suggested_sale_price: Math.round(effCost * 1.48 * 100) / 100,
      mapped_part_id: matched ? matched.id : null,
      mapped_sku: matched ? matched.distributor_sku : null,
      subcategory_id: matched ? matched.subcategory_id : (subcats[0] && subcats[0].id) || 1,
      assigned_shelf_id: shelf ? shelf.id : 1,
      shelf_code: shelf ? shelf.code : "A-01-N2-B01",
      suggestion_reason: matched ? "Reconhecido pelo Código do Fabricante / EAN" : reason,
    };
  });

  return {
    id: Date.now(),
    access_key: key,
    nfe_number: txt(ide, "nNF"),
    series: txt(ide, "serie") || "1",
    issue_date: (txt(ide, "dhEmi") || txt(ide, "dEmi")).slice(0, 10),
    supplier_cnpj: txt(emit, "CNPJ"),
    supplier_name: txt(emit, "xFant") || txt(emit, "xNome"),
    supplier_uf: txt(emit, "UF"),
    total_products: parseFloat(txt(tot, "vProd") || "0"),
    total_icms_st: parseFloat(txt(tot, "vST") || "0"),
    total_ipi: parseFloat(txt(tot, "vIPI") || "0"),
    total_freight: parseFloat(txt(tot, "vFrete") || "0"),
    total_nfe: parseFloat(txt(tot, "vNF") || "0"),
    status: "PENDING_PUTAWAY",
    installments,
    items,
    items_count: items.length,
    total_units: items.reduce((a, i) => a + i.qty_to_stock, 0),
  };
}

async function staticPost(url, body) {
  await ensureStaticCore();
  const ov = getOverlay();
  const allParts = [...staticStore.taxonomy.parts, ...ov.parts];

  if (url === "/api/parts/create-and-link") {
    const newId = 10000 + ov.parts.length + 1;
    const sc = staticStore.taxonomy.subcategories.find((s) => s.id === Number(body.subcategory_id)) || staticStore.taxonomy.subcategories[0];
    const sy = staticStore.taxonomy.systems.find((s) => s.id === sc.system_id) || staticStore.taxonomy.systems[0];
    const crossRefs = [];
    if (body.oem_code) crossRefs.push({ ref_type: "OEM", brand_name: "Original", ref_code: body.oem_code });
    for (const item of (body.cross_refs_text || "").split("|")) {
      if (item.includes(":")) {
        const [bn, rc] = item.split(":");
        crossRefs.push({ ref_type: "EQUIVALENT", brand_name: bn.trim(), ref_code: rc.trim() });
      }
    }
    const newPart = {
      id: newId,
      subcategory_id: sc.id,
      subcategory_code: sc.code,
      subcategory_name: sc.name,
      system_name: sy.name,
      distributor_sku: (body.distributor_sku || `SKU-${newId}`).toUpperCase(),
      name: body.name,
      manufacturer_brand: body.manufacturer_brand || "Aftermarket",
      manufacturer_code: body.manufacturer_code || body.distributor_sku,
      oem_code: body.oem_code || "",
      unit: body.unit || "UN",
      wholesale_price_brl: body.wholesale_price_brl ? Number(body.wholesale_price_brl) : null,
      stock_qty: Number(body.stock_qty || 0),
      specs: {},
      cross_refs: crossRefs,
      compatible_families: [],
    };
    ov.parts.push(newPart);

    let linked = 0;
    if (body.vehicle_version_id && state.selectedBrand) {
      const chunk = await ensureBrandChunk(state.selectedBrand.id);
      if (body.apply_family_year_range && state.selectedFamily) {
        const yf = Number(body.year_from || 2000);
        const yt = Number(body.year_to || 2030);
        for (const v of chunk.versions) {
          if (v[1] === state.selectedFamily.id && v[5] >= yf && v[5] <= yt) {
            ov.apps.push({ part_id: newId, vehicle_version_id: v[0], position: body.position || "Padrão", application_notes: body.application_notes || "" });
            linked++;
          }
        }
      } else {
        ov.apps.push({ part_id: newId, vehicle_version_id: Number(body.vehicle_version_id), position: body.position || "Padrão", application_notes: body.application_notes || "" });
        linked = 1;
      }
    }
    saveOverlay(ov);
    return { ok: true, part_id: newId, linked_vehicles: linked };
  }

  if (url === "/api/inherit") {
    const srcTree = await staticGet(`/api/vehicles/${body.source_version_id}/tree`);
    let copied = 0;
    for (const sy of srcTree.systems) {
      for (const sc of sy.subcategories) {
        for (const p of sc.parts) {
          ov.apps.push({ part_id: p.part_id, vehicle_version_id: Number(body.target_version_id), position: p.position, application_notes: p.application_notes });
          copied++;
        }
      }
    }
    saveOverlay(ov);
    return { copied_applications: copied };
  }

  if (url === "/api/sync/annual") {
    return { status: "ok", summary: "Modo Demonstração GitHub Pages: Base estática 1981–2027 já está 100% atualizada no navegador! (Para gravar no SQLite definitivo, rode localmente)." };
  }

  if (url === "/api/wms/shelves") {
    const baseShelves = [...(staticStore.taxonomy.shelves || []), ...ov.shelves];
    let nextId = baseShelves.length + 100;
    const aisle = (body.aisle || "D").toUpperCase();
    const label = body.aisle_label || `Corredor ${aisle}`;
    let created = 0;
    if (body.batch_mode) {
      for (let r = 1; r <= Number(body.racks_count || 2); r++) {
        for (let l = 1; l <= Number(body.levels_count || 3); l++) {
          for (let b = 1; b <= Number(body.bins_count || 2); b++) {
            const code = `${aisle}-${String(r).padStart(2, "0")}-N${l}-B${String(b).padStart(2, "0")}`;
            if (!baseShelves.some((s) => s.code === code)) {
              ov.shelves.push({ id: nextId++, code, aisle, aisle_label: label, rack: String(r).padStart(2, "0"), level: `N${l}`, bin_box: `B${String(b).padStart(2, "0")}`, zone_type: l === 1 ? "HEAVY_FLOOR" : body.zone_type, notes: body.notes || "" });
              created++;
            }
          }
        }
      }
    } else {
      const code = `${aisle}-${String(body.rack || "01").padStart(2, "0")}-${body.level || "N2"}-${body.bin_box || "B01"}`;
      ov.shelves.push({ id: nextId++, code, aisle, aisle_label: label, rack: body.rack, level: body.level, bin_box: body.bin_box, zone_type: body.zone_type, notes: body.notes || "" });
      created = 1;
    }
    saveOverlay(ov);
    return { ok: true, shelves_created: created };
  }

  if (url === "/api/wms/nfe/parse") {
    let xmlText = body.xml_text || "";
    if (body.use_sample) {
      xmlText = await fetch("./data/sample_nfe.xml").then((r) => r.text());
    } else if (body.xml_base64) {
      const bin = atob(body.xml_base64);
      const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
      xmlText = new TextDecoder("utf-8").decode(bytes);
    }
    const allShelves = [...(staticStore.taxonomy.shelves || []), ...ov.shelves];
    const parsed = parseNfeXmlInBrowser(xmlText, allShelves, allParts, staticStore.taxonomy.subcategories);
    const existing = ov.nfes.find((n) => n.access_key === parsed.access_key);
    if (existing) return existing;
    ov.nfes.push(parsed);
    saveOverlay(ov);
    return parsed;
  }

  const mConf = url.match(/^\/api\/wms\/nfe\/(\d+)\/confirm$/);
  if (mConf) {
    const nid = Number(mConf[1]);
    const nfe = ov.nfes.find((n) => n.id === nid);
    const allShelves = [...(staticStore.taxonomy.shelves || []), ...ov.shelves];
    const overrides = new Map((body.items || []).map((x) => [Number(x.item_id), x]));
    let totalUnits = 0;
    for (const it of nfe.items) {
      const o = overrides.get(it.id) || {};
      const shId = Number(o.assigned_shelf_id || it.assigned_shelf_id);
      const shObj = allShelves.find((s) => s.id === shId);
      const conv = Number(o.conversion_factor || 1);
      const qty = Math.max(1, Math.round(it.qty_billed * conv));
      it.assigned_shelf_id = shId;
      it.shelf_code = shObj ? shObj.code : it.shelf_code;
      it.shelf_aisle_label = shObj ? shObj.aisle_label : "";
      it.qty_to_stock = qty;
      totalUnits += qty;
      if (it.mapped_part_id) {
        ov.stockAdjusts[it.mapped_part_id] = Number(ov.stockAdjusts[it.mapped_part_id] || 0) + qty;
        ov.partShelves[it.mapped_part_id] = shId;
      } else {
        const newPid = 20000 + ov.parts.length + 1;
        ov.parts.push({
          id: newPid,
          subcategory_id: it.subcategory_id,
          distributor_sku: `LJ-${it.supplier_prod_code}`,
          name: it.supplier_desc,
          manufacturer_brand: nfe.supplier_name.split(" ")[0],
          manufacturer_code: it.supplier_prod_code,
          oem_code: "",
          ean_gtin: it.barcode_ean,
          unit: "UN",
          cost_price_brl: it.effective_unit_cost,
          wholesale_price_brl: Number(o.suggested_sale_price || it.suggested_sale_price),
          stock_qty: qty,
          shelf_location_id: shId,
          shelf_code: it.shelf_code,
        });
      }
    }
    nfe.status = "STOCKED";
    nfe.total_units = totalUnits;
    saveOverlay(ov);
    const route = [...nfe.items].sort((a, b) => (a.shelf_code || "").localeCompare(b.shelf_code || ""));
    return { ok: true, stocked_items: nfe.items.length, total_units_added: totalUnits, nfe, putaway_route: route };
  }

  if (url === "/api/hub/pos-checkout") {
    const prods = await staticGet("/api/hub/pos-products");
    let subtotal = 0;
    let cmv = 0;
    const lines = [];
    for (const it of body.items || []) {
      const p = prods.find((x) => x.id === Number(it.part_id));
      if (!p) continue;
      const qty = Math.max(1, Number(it.qty || 1));
      const uPrice = Number(it.unit_price_brl || p.wholesale_price_brl || 0);
      const uCost = Number(p.cost_price_brl || uPrice * 0.62);
      subtotal += uPrice * qty;
      cmv += uCost * qty;
      ov.stockAdjusts[p.id] = Number(ov.stockAdjusts[p.id] || 0) - qty;
      ov.movements.push({
        created_at: new Date().toISOString().slice(0, 19).replace("T", " "),
        movement_type: "PDV_SALE",
        distributor_sku: p.distributor_sku,
        part_name: p.name,
        shelf_code: p.shelf_code,
        qty_delta: -qty,
        balance_after: Math.max(0, p.stock_qty - qty),
        reference_doc: body.customer_name || "Balcão",
      });
      lines.push({ part_id: p.id, sku: p.distributor_sku, part_name: p.name, shelf_code: p.shelf_code, qty, unit_price: uPrice, line_total: uPrice * qty });
    }
    const disc = Number(body.discount_brl || 0);
    const total = Math.max(0, subtotal - disc);
    const order = {
      id: Date.now(),
      order_number: `${body.channel === "ECOMMERCE_ONLINE" ? "WEB" : "PDV"}-${String(ov.sales.length + 1).padStart(5, "0")}`,
      channel: body.channel || "PDV_BALCAO",
      customer_name: body.customer_name || "Consumidor Balcão",
      vehicle_info: body.vehicle_info || "",
      payment_method: body.payment_method || "PIX",
      total_brl: Math.round(total * 100) / 100,
      total_cost_cmv_brl: Math.round(cmv * 100) / 100,
      gross_profit_brl: Math.round((total - cmv) * 100) / 100,
      items: lines,
    };
    ov.sales.push(order);
    saveOverlay(ov);
    return { ok: true, order };
  }

  if (url === "/api/hub/settings") {
    ov.settings = { ...ov.settings, ...body };
    saveOverlay(ov);
    return { ok: true, settings: ov.settings };
  }

  if (url === "/api/hub/flush-sync") {
    return { sent: 0, total_pending: 0 };
  }

  if (url === "/api/hub/remote-update") {
    return { ok: true, output: "Modo Estático Online já está na versão mais recente publicada." };
  }

  if (url === "/api/voice/command") {
    return executeStaticVoiceCommand(body, ov);
  }

  if (url === "/api/ops/emails/scan") {
    return runStaticEmailScan(ov);
  }

  if (url === "/api/ops/followup-done") {
    const em = ov.emails.find((e) => e.id === Number(body.email_id));
    if (em) em.followup_done = 1;
    saveOverlay(ov);
    return { ok: true };
  }

  if (url === "/api/ops/mobile-order") {
    const cmd = body.command_text || "";
    const isMail = /email|e-mail|spam|whats/i.test(cmd);
    let summary = "";
    if (isMail) {
      const scanRes = runStaticEmailScan(ov);
      summary = `Caixa de e-mail revisada: ${scanRes.scan_counts.urgent_mgr} urgentes p/ Gerência, ${scanRes.scan_counts.orders_sales} pedidos p/ Equipe de Vendas e ${scanRes.scan_counts.spam_deleted} spams deletados!`;
    } else {
      const vres = await executeStaticVoiceCommand({ transcript: cmd }, ov);
      summary = vres.spoken_reply;
    }
    const isPrint = /imprimir|danfe|relat/i.test(cmd);
    const job = {
      id: ov.remoteJobs.length + 1,
      job_type: isPrint ? "PRINT_ON_PC" : "TASK_ON_PC",
      command_text: cmd,
      origin_device: "CELULAR_REMOTO",
      status: isPrint ? "ENVIADO_IMPRESSORA_PC" : "EXECUTADO_NO_PC",
      result_summary: summary,
      created_at: new Date().toLocaleTimeString("pt-BR"),
    };
    ov.remoteJobs.push(job);
    saveOverlay(ov);
    return { ok: true, job_id: job.id, status: job.status, spoken_reply: `Ordem transmitida ao Computador Central! ${summary}` };
  }

  return { summary: "Salvo na sessão local do navegador (Modo Estático GitHub Pages)!", articles_processed: 1, applications_linked: 1 };
}

async function apiGet(url) {
  if (await detectBackendMode()) {
    return staticGet(url);
  }
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function apiPost(url, body) {
  if (await detectBackendMode()) {
    return staticPost(url, body);
  }
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `Erro HTTP ${res.status}`);
  return data;
}

// ============================================================================
// INICIALIZAÇÃO & ESTATÍSTICAS GERAIS
// ============================================================================
async function loadStats() {
  const st = await apiGet("/api/stats");
  document.getElementById("headerStatsText").textContent =
    `${st.brands} Marcas • ${st.families.toLocaleString("pt-BR")} Modelos • ` +
    `${st.vehicle_versions.toLocaleString("pt-BR")} Versões (${st.min_year}–${st.max_year}) • ` +
    `${st.subcategories} Subdivisões • ${st.applications.toLocaleString("pt-BR")} Aplicações`;
}

async function loadBrands() {
  state.allBrands = await apiGet("/api/brands");
  renderBrands();

  // Popular dropdown do modal de sincronização anual
  const syncSelect = document.getElementById("syncBrandSelect");
  syncSelect.innerHTML = `<option value="">Verificar Novas Marcas Globais (Rápido)</option>` +
    state.allBrands.map((b) => `<option value="${b.id}">Sincronizar Novos Modelos: ${esc(b.display_name)}</option>`).join("");
}

function renderBrands() {
  const q = document.getElementById("brandFilterInput").value.trim().toLowerCase();
  let segBrands = state.allBrands.filter((b) => (b.vehicle_type || "cars") === state.activeSegment);
  document.getElementById("btnFilterAllBrands").textContent = `Todas (${segBrands.length})`;

  let list = segBrands;
  if (!q && state.showOnlyPopularBrands) {
    list = list.filter((b) => b.is_popular === 1);
  } else if (q) {
    list = list.filter(
      (b) => b.display_name.toLowerCase().includes(q) || b.name.toLowerCase().includes(q)
    );
  }

  const container = document.getElementById("brandsContainer");
  if (!list.length) {
    container.innerHTML = `<div class="empty-sandbox-hint"><p>Nenhuma marca encontrada para "${esc(q)}".</p></div>`;
    return;
  }

  container.innerHTML = list
    .map((b) => {
      const sel = state.selectedBrand && state.selectedBrand.id === b.id ? "selected" : "";
      return `
        <button class="brand-tile ${sel}" data-brand-id="${b.id}">
          <div class="brand-abbr-box">${esc(b.logo_abbr)}</div>
          <div style="min-width:0">
            <div class="brand-tile-name">${esc(b.display_name)}</div>
            <div class="brand-tile-meta">${b.families_count} modelos • ${b.versions_count.toLocaleString("pt-BR")} versões</div>
          </div>
        </button>
      `;
    })
    .join("");

  container.querySelectorAll(".brand-tile").forEach((btn) => {
    btn.addEventListener("click", () => {
      const brand = state.allBrands.find((x) => x.id === Number(btn.dataset.brandId));
      if (brand) selectBrand(brand);
    });
  });
}

// ============================================================================
// ETAPA 01 -> ETAPA 02 (FAMÍLIAS DE MODELOS)
// ============================================================================
async function selectBrand(brand, autoSelectFamilyId = null) {
  if (brand.vehicle_type && brand.vehicle_type !== state.activeSegment) {
    state.activeSegment = brand.vehicle_type;
    document.querySelectorAll("#segmentTypeChips .chip").forEach((c) => {
      c.classList.toggle("active", c.dataset.vtype === state.activeSegment);
    });
  }
  state.selectedBrand = brand;
  state.selectedFamily = null;
  state.selectedYear = "";
  state.selectedVersion = null;
  state.selectedCategory = "";

  const cats = SEGMENT_CATEGORIES[state.activeSegment] || SEGMENT_CATEGORIES.cars;
  const chipsContainer = document.getElementById("bodyCategoryChips");
  chipsContainer.innerHTML = cats
    .map((cat) => `<button class="chip ${cat === "" ? "active" : ""}" data-cat="${esc(cat)}">${cat === "" ? "Todos" : esc(cat.replace("Hatch / ", ""))}</button>`)
    .join("");
  chipsContainer.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      state.selectedCategory = chip.dataset.cat;
      chipsContainer.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      renderFamilies();
    });
  });

  const famInput = document.getElementById("familyFilterInput");
  famInput.disabled = false;
  famInput.value = "";

  updateStepperVisuals(2);
  renderBrands();

  state.families = await apiGet(`/api/brands/${brand.id}/families`);
  renderFamilies();

  document.getElementById("yearsStripContainer").innerHTML = `<div class="years-placeholder">Anos disponíveis (desde 2000) aparecerão aqui</div>`;
  document.getElementById("versionsContainer").innerHTML = `
    <div class="empty-sandbox-hint">
      <div class="hint-circle">02</div>
      <p>Agora selecione o <strong>Modelo</strong> de ${esc(brand.display_name)} no Bloco 02.</p>
    </div>`;

  if (autoSelectFamilyId) {
    const fam = state.families.find((f) => f.id === Number(autoSelectFamilyId));
    if (fam) await selectFamily(fam);
  }
}

function renderFamilies() {
  const q = document.getElementById("familyFilterInput").value.trim().toLowerCase();
  let list = state.families;
  if (state.selectedCategory) {
    list = list.filter((f) => f.body_category === state.selectedCategory);
  }
  if (q) {
    list = list.filter((f) => f.name.toLowerCase().includes(q));
  }

  document.getElementById("familiesCountBadge").textContent = `${list.length} modelos`;
  const container = document.getElementById("familiesContainer");
  if (!list.length) {
    container.innerHTML = `<div class="empty-sandbox-hint"><p>Nenhum modelo nesta categoria/filtro.</p></div>`;
    return;
  }

  container.innerHTML = list
    .map((f) => {
      const sel = state.selectedFamily && state.selectedFamily.id === f.id ? "selected" : "";
      return `
        <button class="family-row ${sel}" data-fam-id="${f.id}">
          <div>
            <div class="row-title">${esc(f.name)}</div>
            <div class="row-subtitle">Anos ${f.min_year} a ${f.max_year} • ${f.versions_count} versões</div>
          </div>
          <div class="row-badges">
            <span class="tag-cat">${esc(f.body_category)}</span>
          </div>
        </button>
      `;
    })
    .join("");

  container.querySelectorAll(".family-row").forEach((btn) => {
    btn.addEventListener("click", () => {
      const fam = state.families.find((x) => x.id === Number(btn.dataset.famId));
      if (fam) selectFamily(fam);
    });
  });
}

// ============================================================================
// ETAPA 02 -> ETAPA 03 (ANOS >= 2000 E VERSÕES TÉCNICAS)
// ============================================================================
async function selectFamily(fam) {
  state.selectedFamily = fam;
  state.selectedYear = "";
  state.selectedVersion = null;

  updateStepperVisuals(3);
  renderFamilies();

  const [years, versions] = await Promise.all([
    apiGet(`/api/families/${fam.id}/years`),
    apiGet(`/api/families/${fam.id}/versions`),
  ]);

  state.years = years;
  state.versions = versions;
  // Pré-selecionar o ano mais recente disponível por padrão para agilizar
  if (years.length > 0) {
    state.selectedYear = String(years[0].model_year);
  }
  renderYearsAndVersions();
}

function renderYearsAndVersions() {
  const minEra = state.eraFilter === "2000plus" ? 2000 : 1980;
  let visibleYears = state.years.filter((y) => y.model_year >= minEra);
  // Se o modelo for um clássico encerrado antes de 2000 (ex: Monza, Escort, Opala), destravar anos automaticamente
  if (visibleYears.length === 0 && state.years.length > 0) {
    visibleYears = state.years;
  }
  const allowedYearSet = new Set(visibleYears.map((y) => String(y.model_year)));
  if (state.selectedYear && !allowedYearSet.has(state.selectedYear)) {
    state.selectedYear = visibleYears.length ? String(visibleYears[0].model_year) : "";
  }

  const eraVersions = state.versions.filter((v) => allowedYearSet.has(String(v.model_year)));

  const yearsBox = document.getElementById("yearsStripContainer");
  const allActive = state.selectedYear === "" ? "active" : "";
  yearsBox.innerHTML =
    `<button class="year-pill ${allActive}" data-year="">Todos (${eraVersions.length})</button>` +
    visibleYears
      .map((y) => {
        const act = String(y.model_year) === state.selectedYear ? "active" : "";
        const dot = y.mapped_parts_count > 0 ? `<span class="year-dot" title="${y.mapped_parts_count} peças mapeadas"></span>` : "";
        return `<button class="year-pill ${act}" data-year="${y.model_year}">${y.model_year}${dot}</button>`;
      })
      .join("");

  yearsBox.querySelectorAll(".year-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedYear = btn.dataset.year;
      renderYearsAndVersions();
    });
  });

  const filtered = state.selectedYear
    ? eraVersions.filter((v) => String(v.model_year) === state.selectedYear)
    : eraVersions;

  const container = document.getElementById("versionsContainer");

  container.innerHTML = filtered
    .map((v) => {
      const sel = state.selectedVersion && state.selectedVersion.id === v.id ? "selected" : "";
      const tags = [
        v.displacement ? `${v.displacement}` : "",
        v.valves || "",
        v.aspiration !== "Aspirado" ? v.aspiration : "",
        v.fuel,
        v.transmission,
      ].filter(Boolean);

      return `
        <button class="version-row ${sel}" data-ver-id="${v.id}">
          <div style="min-width:0">
            <div class="row-title">${v.model_year} • ${esc(v.version_name)}</div>
            <div class="tech-mini-tags">
              ${tags.map((t) => `<span class="tech-mini-tag">${esc(t)}</span>`).join("")}
              <span class="tech-mini-tag">FIPE ${esc(v.fipe_code)}</span>
            </div>
          </div>
          <div class="row-badges">
            ${v.mapped_parts_count > 0 ? `<span class="tag-parts-ok">${v.mapped_parts_count} SKUs</span>` : ""}
          </div>
        </button>
      `;
    })
    .join("");

  container.querySelectorAll(".version-row").forEach((btn) => {
    btn.addEventListener("click", () => {
      const ver = state.versions.find((x) => x.id === Number(btn.dataset.verId));
      if (ver) selectVersion(ver.id);
    });
  });
}

// ============================================================================
// ETAPA 03 -> ETAPA 04 (VEÍCULO TRAVADO + ÁRVORE UNIVERSAL DE 10 SISTEMAS)
// ============================================================================
async function selectVersion(versionId, preserveSystemIndex = false) {
  const tree = await apiGet(`/api/vehicles/${versionId}/tree`);
  state.vehicleTree = tree;
  state.selectedVersion = tree.vehicle;
  if (!preserveSystemIndex) {
    state.activeSystemIndex = 0;
  }

  updateStepperVisuals(4);
  renderYearsAndVersions();
  renderLockedVehicleBanner();
  renderSystemsWorkspace();

  document.getElementById("lockedVehicleBanner").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function renderLockedVehicleBanner() {
  const v = state.vehicleTree.vehicle;
  const ms = v.mechanical_specs || {};

  document.getElementById("lockedVehicleBanner").classList.remove("hidden");
  document.getElementById("btnToggleSelectorCollapse").classList.remove("hidden");

  document.getElementById("lockedBrandAbbr").textContent = v.brand_abbr || v.brand_name.slice(0, 3).toUpperCase();
  document.getElementById("lockedBodyType").textContent = v.body_category;
  document.getElementById("lockedFipeCode").textContent = v.fipe_code;
  document.getElementById("lockedModelYear").textContent = v.model_year;
  document.getElementById("lockedFullTitle").textContent = `${v.brand_name} ${v.raw_model_name} (${v.model_year})`;

  const specsItems = [
    {
      label: "Motorização & Combustível",
      val: [v.displacement, v.valves, v.engine_family, v.aspiration, v.fuel].filter(Boolean).join(" • ") || v.fuel,
    },
    {
      label: "Potência / Torque",
      val: [v.power_hp, ms.torque_kgfm ? `${ms.torque_kgfm} kgfm` : ""].filter(Boolean).join(" • ") || "Padrão Montadora",
    },
    {
      label: "Câmbio & Tração",
      val: [v.transmission, ms.tracao || ""].filter(Boolean).join(" • "),
    },
    {
      label: "Sistema de Direção",
      val: ms.direcao || "Consultar aplicação",
    },
    {
      label: "Freios Diant. / ABS",
      val: [ms.freios_dianteiros, ms.freios_abs ? "Com ABS" : ""].filter(Boolean).join(" • ") || "Disco / Padrão série",
    },
    {
      label: "Suspensão Dianteira",
      val: ms.suspensao_dianteira || "Independente McPherson / Série",
    },
    {
      label: "Valor Referência FIPE",
      val: fmtMoney(v.fipe_price_brl),
    },
  ];

  document.getElementById("mechanicalSpecsGrid").innerHTML = specsItems
    .map(
      (s) => `
      <div class="mech-spec-box">
        <div class="mech-spec-label">${esc(s.label)}</div>
        <div class="mech-spec-val">${esc(s.val)}</div>
      </div>`
    )
    .join("");
}

function renderSystemsWorkspace() {
  const ws = document.getElementById("partsWorkspace");
  ws.classList.remove("hidden");

  const systems = state.vehicleTree.systems;
  document.getElementById("workspacePartsSummary").innerHTML =
    `<strong>${state.vehicleTree.total_linked_parts} SKUs vinculados</strong> neste veículo distribuídos nas <strong>10 divisões universais</strong>`;

  const grid = document.getElementById("systemsBentoGrid");
  grid.innerHTML = systems
    .map((sy, idx) => {
      const act = idx === state.activeSystemIndex ? "active" : "";
      const hasSkus = sy.parts_count > 0 ? "has-skus" : "";
      const iconSvg = SYSTEM_ICONS[sy.icon_name] || SYSTEM_ICONS.engine;
      return `
        <button class="system-bento-card ${act}" data-sys-idx="${idx}">
          <div class="sys-card-top">
            <div class="sys-icon-wrap">${iconSvg}</div>
            <span class="sys-sku-badge ${hasSkus}">
              ${sy.parts_count > 0 ? `${sy.parts_count} SKUs` : `${sy.subcategories_count} partes`}
            </span>
          </div>
          <div>
            <div class="sys-card-name">${esc(sy.name)}</div>
            <div class="sys-card-meta">${sy.subcategories_count} subdivisões tradicionais</div>
          </div>
        </button>
      `;
    })
    .join("");

  grid.querySelectorAll(".system-bento-card").forEach((card) => {
    card.addEventListener("click", () => {
      state.activeSystemIndex = Number(card.dataset.sysIdx);
      renderSystemsWorkspace();
    });
  });

  renderActiveSystemSubcategories();
}

function renderActiveSystemSubcategories() {
  const sy = state.vehicleTree.systems[state.activeSystemIndex];
  if (!sy) return;

  document.getElementById("activeSystemCodePill").textContent = `${sy.code} • TECDOC ${sy.tecdoc_assembly_group || "-"}`;
  document.getElementById("activeSystemTitle").textContent = sy.name;
  document.getElementById("activeSystemDesc").textContent = sy.short_desc;

  // Sugestão inteligente de herança caso este ano tenha 0 peças mas anos irmãos tenham
  const suggBar = document.getElementById("inheritanceSuggestionBar");
  const donors = state.vehicleTree.donor_candidates || [];
  if (state.vehicleTree.total_linked_parts === 0 && donors.length > 0) {
    const best = donors[0];
    suggBar.classList.remove("hidden");
    suggBar.innerHTML = `
      <div>
        <strong>⚡ Sugestão de Herança Inteligente:</strong> Este ano/versão ainda não possui SKUs vinculados, mas encontramos
        <strong>${best.parts_count} peças</strong> mapeadas em <em>${best.model_year} • ${esc(best.version_name)}</em>.
      </div>
      <button class="btn btn-primary btn-sm" id="btnQuickInheritBest">Clonar ${best.parts_count} Peças em 1 Clique</button>
    `;
    document.getElementById("btnQuickInheritBest").addEventListener("click", async () => {
      const res = await apiPost("/api/inherit", {
        source_version_id: best.id,
        target_version_id: state.selectedVersion.id,
      });
      showToast(`${res.copied_applications} peças herdadas com sucesso!`);
      await selectVersion(state.selectedVersion.id, true);
    });
  } else {
    suggBar.classList.add("hidden");
  }

  let subcats = sy.subcategories;
  if (state.subcatFilterMode === "with_parts") {
    subcats = subcats.filter((s) => s.parts_count > 0);
  } else if (state.subcatFilterMode === "empty") {
    subcats = subcats.filter((s) => s.parts_count === 0);
  }

  const q = state.subcatSearchQuery.trim().toLowerCase();
  if (q) {
    subcats = subcats.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        s.code.toLowerCase().includes(q) ||
        s.parts.some(
          (p) =>
            p.name.toLowerCase().includes(q) ||
            p.distributor_sku.toLowerCase().includes(q) ||
            p.oem_code.toLowerCase().includes(q) ||
            p.manufacturer_brand.toLowerCase().includes(q) ||
            p.manufacturer_code.toLowerCase().includes(q)
        )
    );
  }

  const listEl = document.getElementById("subcategoriesList");
  if (!subcats.length) {
    listEl.innerHTML = `<div class="empty-sandbox-hint"><p>Nenhuma parte encontrada com o filtro selecionado.</p></div>`;
    return;
  }

  listEl.innerHTML = subcats
    .map((sc) => {
      const hasCls = sc.parts_count > 0 ? "has-parts" : "";
      const cardsHtml = sc.parts.length
        ? `<div class="parts-cards-grid">
            ${sc.parts
              .map((p) => {
                const eqPreview = (p.cross_refs || [])
                  .slice(0, 3)
                  .map((c) => `${esc(c.brand_name)} ${esc(c.ref_code)}`)
                  .join(" • ");
                return `
                  <div class="part-sku-card">
                    <div>
                      <div class="part-card-head">
                        <span class="part-mfr-pill">${esc(p.manufacturer_brand)} • ${esc(p.manufacturer_code)}</span>
                        <span class="part-stock-pill">${p.stock_qty} ${esc(p.unit)}</span>
                      </div>
                      <div class="part-card-title">${esc(p.name)}</div>
                    </div>
                    <div class="part-codes-grid">
                      <span class="code-chip">SKU: <strong>${esc(p.distributor_sku)}</strong></span>
                      ${p.oem_code ? `<span class="code-chip">OEM: <strong>${esc(p.oem_code)}</strong></span>` : ""}
                      ${p.shelf_code ? `<span class="shelf-badge" title="${esc(p.shelf_aisle_label || 'Endereço físico no estoque')}">📍 ${esc(p.shelf_code)}</span>` : ""}
                      <span class="code-chip">Posição: <strong>${esc(p.position)}</strong></span>
                    </div>
                    ${p.application_notes ? `<div class="part-cross-preview">Obs: ${esc(p.application_notes)}</div>` : ""}
                    ${eqPreview ? `<div class="part-cross-preview">Equiv.: ${eqPreview}</div>` : ""}
                    <div class="part-card-foot">
                      <span class="part-price">${fmtMoney(p.wholesale_price_brl)}</span>
                      <div style="display:flex;gap:6px">
                        <button class="btn btn-primary btn-sm btn-quick-pos" data-part-id="${p.part_id}" data-sku="${esc(p.distributor_sku)}" data-name="${esc(p.name)}" data-price="${p.wholesale_price_brl || 0}" data-shelf="${esc(p.shelf_code || 'BALCÃO')}">
                          🛒 + Balcão
                        </button>
                        <button class="btn btn-outline btn-sm btn-open-interchange" data-part-id="${p.part_id}">
                          Serve Em →
                        </button>
                      </div>
                    </div>
                  </div>
                `;
              })
              .join("")}
          </div>`
        : "";

      return `
        <div class="subcat-block ${hasCls}">
          <div class="subcat-top-bar">
            <div class="subcat-title-wrap">
              <span class="subcat-code-tag">${esc(sc.code)}</span>
              <span class="subcat-name">${esc(sc.name)}</span>
              <span class="subcat-tech-hint">Posição: ${esc(sc.typical_positions)} • Troca ref.: ${esc(sc.replacement_interval_km)} • Fraga ${esc(sc.fraga_group_code)}</span>
            </div>
            <button class="btn btn-outline btn-sm btn-add-sku" data-sc-id="${sc.id}" data-sc-name="${esc(sc.name)}" data-sc-pos="${esc(sc.typical_positions)}">
              + Cadastrar / Vincular SKU
            </button>
          </div>
          ${cardsHtml}
        </div>
      `;
    })
    .join("");

  listEl.querySelectorAll(".btn-open-interchange").forEach((btn) => {
    btn.addEventListener("click", () => openPartDrawer(Number(btn.dataset.partId)));
  });

  listEl.querySelectorAll(".btn-quick-pos").forEach((btn) => {
    btn.addEventListener("click", () => {
      addToPosCart({
        part_id: Number(btn.dataset.partId),
        distributor_sku: btn.dataset.sku,
        name: btn.dataset.name,
        wholesale_price_brl: Number(btn.dataset.price || 0),
        shelf_code: btn.dataset.shelf,
      });
    });
  });

  listEl.querySelectorAll(".btn-add-sku").forEach((btn) => {
    btn.addEventListener("click", () =>
      openAddPartModal(Number(btn.dataset.scId), btn.dataset.scName, btn.dataset.scPos)
    );
  });
}

// ============================================================================
// GAVETA DE INTERCAMBIALIDADE ("SERVE TAMBÉM EM") & CROSS-REFERENCE
// ============================================================================
async function openPartDrawer(partId) {
  const data = await apiGet(`/api/parts/${partId}/interchangeability`);
  const p = data.part;
  const fams = data.compatible_families || [];

  document.getElementById("drawerSubcatCode").textContent = `${p.subcategory_code} • ${p.system_name}`;
  document.getElementById("drawerPartTitle").textContent = `${p.manufacturer_brand} ${p.manufacturer_code}`;

  const specsEntries = Object.entries(p.specs || {});
  const specsHtml = specsEntries.length
    ? specsEntries
        .map(([k, v]) => `<span class="code-chip">${esc(k)}: <strong>${esc(v)}</strong></span>`)
        .join("")
    : `<span class="muted-text">Padrão dimensional original OEM</span>`;

  const crossHtml = (p.cross_refs || []).length
    ? p.cross_refs
        .map(
          (c) =>
            `<span class="code-chip">[${esc(c.ref_type)}] ${esc(c.brand_name)}: <strong>${esc(c.ref_code)}</strong></span>`
        )
        .join("")
    : `<span class="muted-text">Sem códigos cruzados adicionais</span>`;

  document.getElementById("drawerBodyContent").innerHTML = `
    <div class="drawer-section">
      <h3 style="font-size:1.05rem;margin-bottom:8px">${esc(p.name)}</h3>
      <div class="part-codes-grid" style="margin-bottom:10px">
        <span class="code-chip">SKU Distribuidor: <strong>${esc(p.distributor_sku)}</strong></span>
        ${p.oem_code ? `<span class="code-chip">OEM Original: <strong>${esc(p.oem_code)}</strong></span>` : ""}
        ${p.tecdoc_article_id ? `<span class="code-chip">TecDoc: <strong>${esc(p.tecdoc_article_id)}</strong></span>` : ""}
        ${p.fraga_part_id ? `<span class="code-chip">Fraga: <strong>${esc(p.fraga_part_id)}</strong></span>` : ""}
      </div>
      <div style="display:flex;gap:16px;align-items:center">
        <span class="part-price">${fmtMoney(p.wholesale_price_brl)}</span>
        <span class="part-stock-pill">Estoque: ${p.stock_qty} ${esc(p.unit)}</span>
      </div>
    </div>

    <div class="drawer-section">
      <h4>Medidas & Especificações Técnicas</h4>
      <div class="part-codes-grid">${specsHtml}</div>
    </div>

    <div class="drawer-section">
      <h4>Códigos Equivalentes (Cross-Reference)</h4>
      <div class="part-codes-grid">${crossHtml}</div>
    </div>

    <div class="drawer-section">
      <h4>Intercambialidade — Serve Também Em (${fams.length} Famílias de Veículos)</h4>
      ${
        fams.length
          ? fams
              .map(
                (f) => `
                <div class="compat-vehicle-item">
                  <div>
                    <div class="row-title">${esc(f.brand_name)} ${esc(f.family_name)} (${f.year_from}–${f.year_to})</div>
                    <div class="row-subtitle">${f.versions_matched} versões compatíveis • ${esc(f.fuels)} • ${esc(f.position)}</div>
                  </div>
                  <button class="btn btn-outline btn-sm btn-jump-compat" data-brand-id="${f.brand_id}" data-fam-id="${f.family_id}">
                    Abrir Veículo
                  </button>
                </div>`
              )
              .join("")
          : `<p class="muted-text">Nenhum veículo vinculado ainda.</p>`
      }
    </div>
  `;

  document.querySelectorAll(".btn-jump-compat").forEach((btn) => {
    btn.addEventListener("click", async () => {
      document.getElementById("partDrawerBackdrop").classList.add("hidden");
      const b = state.allBrands.find((x) => x.id === Number(btn.dataset.brandId));
      if (b) {
        state.selectorCollapsed = false;
        document.getElementById("selectorBentoGrid").classList.remove("collapsed");
        await selectBrand(b, Number(btn.dataset.famId));
      }
    });
  });

  document.getElementById("partDrawerBackdrop").classList.remove("hidden");
}

// ============================================================================
// STEPPER & NAVEGAÇÃO VISUAL DAS SANDBOXES
// ============================================================================
function updateStepperVisuals(activeStep) {
  const s1 = document.getElementById("sandboxStep1");
  const s2 = document.getElementById("sandboxStep2");
  const s3 = document.getElementById("sandboxStep3");

  s1.className = "sandbox-card " + (activeStep === 1 ? "active-step" : "completed-step");
  s2.className =
    "sandbox-card " +
    (activeStep < 2 ? "locked-step" : activeStep === 2 ? "active-step" : "completed-step");
  s3.className =
    "sandbox-card " +
    (activeStep < 3 ? "locked-step" : activeStep === 3 ? "active-step" : "completed-step");

  const c1 = document.getElementById("crumbStep1");
  const c2 = document.getElementById("crumbStep2");
  const c3 = document.getElementById("crumbStep3");
  const c4 = document.getElementById("crumbStep4");

  document.getElementById("crumbBrandText").textContent = state.selectedBrand
    ? state.selectedBrand.display_name
    : "Escolher Montadora";
  document.getElementById("crumbFamilyText").textContent = state.selectedFamily
    ? state.selectedFamily.name
    : "Modelo / Família";
  document.getElementById("crumbVersionText").textContent = state.selectedVersion
    ? `${state.selectedVersion.model_year} • ${state.selectedVersion.version_name.slice(0, 26)}`
    : "Ano (2000+) & Versão";

  c2.disabled = !state.selectedBrand;
  c3.disabled = !state.selectedFamily;
  c4.disabled = !state.selectedVersion;

  [c1, c2, c3, c4].forEach((c, idx) => {
    const num = idx + 1;
    c.classList.toggle("active", num === activeStep);
    c.classList.toggle("done", num < activeStep);
  });
}

// ============================================================================
// CADASTRO DIRETO DE SKU, IMPORTAÇÃO CSV/XLSX, TECDOC & SYNC ANUAL
// ============================================================================
function openAddPartModal(subcatId, subcatName, defaultPos) {
  document.getElementById("formSubcategoryId").value = subcatId;
  document.getElementById("addPartModalTitle").textContent = `Vincular Peça em: ${subcatName}`;
  document.getElementById("formPosition").value = defaultPos || "Dianteiro";
  if (state.selectedFamily && state.selectedVersion) {
    document.getElementById("formFamilyLabel").textContent =
      `${state.selectedVersion.brand_name} ${state.selectedFamily.name}`;
    document.getElementById("formYearFrom").value = state.selectedFamily.min_year || 2015;
    document.getElementById("formYearTo").value = state.selectedFamily.max_year || 2026;
  }
  document.getElementById("addPartModalBackdrop").classList.remove("hidden");
}

async function refreshSyncLogs() {
  const logs = await apiGet("/api/sync/logs");
  const box = document.getElementById("syncLogsContainer");
  box.innerHTML = `
    <table class="logs-table">
      <thead>
        <tr>
          <th>Data/Hora</th>
          <th>Operação</th>
          <th>Status</th>
          <th>Resumo</th>
        </tr>
      </thead>
      <tbody>
        ${logs
          .map(
            (l) => `
          <tr>
            <td>${esc(l.finished_at || l.started_at)}</td>
            <td><strong>${esc(l.sync_type)}</strong></td>
            <td>${esc(l.status)}</td>
            <td>${esc(l.summary)}</td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function setupEventListeners() {
  // Seletor de Segmento (Carros/Picapes | Motos | Caminhões/Pesados)
  document.querySelectorAll("#segmentTypeChips .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      state.activeSegment = chip.dataset.vtype;
      document.querySelectorAll("#segmentTypeChips .chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      renderBrands();
    });
  });

  // Seletor de Era (2000+ padrão vs 1981+ completo)
  document.querySelectorAll("#eraFilterPills .mini-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      state.eraFilter = pill.dataset.era;
      document.querySelectorAll("#eraFilterPills .mini-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      if (state.selectedFamily) renderYearsAndVersions();
    });
  });

  // Filtros de Marca
  document.getElementById("brandFilterInput").addEventListener("input", renderBrands);
  document.getElementById("btnFilterPopularBrands").addEventListener("click", () => {
    state.showOnlyPopularBrands = true;
    document.getElementById("btnFilterPopularBrands").classList.add("active");
    document.getElementById("btnFilterAllBrands").classList.remove("active");
    renderBrands();
  });
  document.getElementById("btnFilterAllBrands").addEventListener("click", () => {
    state.showOnlyPopularBrands = false;
    document.getElementById("btnFilterAllBrands").classList.add("active");
    document.getElementById("btnFilterPopularBrands").classList.remove("active");
    renderBrands();
  });

  // Filtros de Família / Carroceria
  document.getElementById("familyFilterInput").addEventListener("input", renderFamilies);
  document.querySelectorAll("#bodyCategoryChips .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      state.selectedCategory = chip.dataset.cat;
      document.querySelectorAll("#bodyCategoryChips .chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      renderFamilies();
    });
  });

  // Filtros de Subcategorias
  document.querySelectorAll("#subcatFilterTabs .tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.subcatFilterMode = btn.dataset.mode;
      document.querySelectorAll("#subcatFilterTabs .tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderActiveSystemSubcategories();
    });
  });
  document.getElementById("subcatQuickFilter").addEventListener("input", (e) => {
    state.subcatSearchQuery = e.target.value;
    renderActiveSystemSubcategories();
  });

  // Colapsar / Expandir Sandboxes Superiores
  const toggleBtn = document.getElementById("btnToggleSelectorCollapse");
  toggleBtn.addEventListener("click", () => {
    state.selectorCollapsed = !state.selectorCollapsed;
    document.getElementById("selectorBentoGrid").classList.toggle("collapsed", state.selectorCollapsed);
    toggleBtn.textContent = state.selectorCollapsed ? "Expandir Seleção ▼" : "Recolher Seleção ▲";
  });

  document.getElementById("btnChangeVehicle").addEventListener("click", () => {
    state.selectorCollapsed = false;
    document.getElementById("selectorBentoGrid").classList.remove("collapsed");
    toggleBtn.textContent = "Recolher Seleção ▲";
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  document.getElementById("btnResetHome").addEventListener("click", () => {
    state.selectorCollapsed = false;
    document.getElementById("selectorBentoGrid").classList.remove("collapsed");
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // Fechar Drawer & Modais
  document.getElementById("btnCloseDrawer").addEventListener("click", () => {
    document.getElementById("partDrawerBackdrop").classList.add("hidden");
  });
  document.getElementById("partDrawerBackdrop").addEventListener("click", (e) => {
    if (e.target.id === "partDrawerBackdrop") e.target.classList.add("hidden");
  });
  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById(btn.dataset.closeModal).classList.add("hidden");
    });
  });

  // Busca Global Omnibox (Ctrl+K)
  const searchInput = document.getElementById("globalSearchInput");
  const dropdown = document.getElementById("globalSearchDropdown");
  let searchTimer = null;

  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      searchInput.focus();
      searchInput.select();
    } else if (e.key === "Escape") {
      dropdown.classList.add("hidden");
      document.getElementById("partDrawerBackdrop").classList.add("hidden");
    }
  });

  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    const q = searchInput.value.trim();
    if (q.length < 2) {
      dropdown.classList.add("hidden");
      return;
    }
    searchTimer = setTimeout(async () => {
      const res = await apiGet(`/api/search?q=${encodeURIComponent(q)}`);
      if (!res.vehicles.length && !res.parts.length) {
        dropdown.innerHTML = `<div class="search-group-title">Nenhum resultado encontrado para "${esc(q)}"</div>`;
        dropdown.classList.remove("hidden");
        return;
      }

      let html = "";
      if (res.vehicles.length) {
        html += `<div class="search-group-title">Veículos (2000–2027)</div>`;
        html += res.vehicles
          .map(
            (v) => `
            <div class="search-result-item" data-jump-brand="${v.brand_id}" data-jump-fam="${v.family_id}">
              <div>
                <div class="search-result-main">${esc(v.brand_name)} ${esc(v.family_name)}</div>
                <div class="search-result-sub">${esc(v.body_category)} • ${v.min_year} a ${v.max_year} (${v.versions_count} versões)</div>
              </div>
              <span class="tag-cat">Abrir Modelo →</span>
            </div>`
          )
          .join("");
      }
      if (res.parts.length) {
        html += `<div class="search-group-title">Peças, SKUs & Códigos OEM / Equivalentes</div>`;
        html += res.parts
          .map(
            (p) => `
            <div class="search-result-item" data-jump-part="${p.part_id}">
              <div>
                <div class="search-result-main">${esc(p.manufacturer_brand)} ${esc(p.manufacturer_code)} — ${esc(p.name)}</div>
                <div class="search-result-sub">SKU: ${esc(p.distributor_sku)} ${p.oem_code ? "• OEM: " + esc(p.oem_code) : ""} • ${esc(p.subcategory_name)}</div>
              </div>
              <span class="tag-parts-ok">${fmtMoney(p.wholesale_price_brl)}</span>
            </div>`
          )
          .join("");
      }

      dropdown.innerHTML = html;
      dropdown.classList.remove("hidden");

      dropdown.querySelectorAll("[data-jump-fam]").forEach((el) => {
        el.addEventListener("click", async () => {
          dropdown.classList.add("hidden");
          const b = state.allBrands.find((x) => x.id === Number(el.dataset.jumpBrand));
          if (b) {
            state.selectorCollapsed = false;
            document.getElementById("selectorBentoGrid").classList.remove("collapsed");
            await selectBrand(b, Number(el.dataset.jumpFam));
          }
        });
      });

      dropdown.querySelectorAll("[data-jump-part]").forEach((el) => {
        el.addEventListener("click", () => {
          dropdown.classList.add("hidden");
          openPartDrawer(Number(el.dataset.jumpPart));
        });
      });
    }, 180);
  });

  document.addEventListener("click", (e) => {
    if (!e.target.closest(".omnibox-wrapper")) {
      dropdown.classList.add("hidden");
    }
  });

  // Form Cadastrar/Vincular Nova Peça
  document.getElementById("addPartForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      subcategory_id: Number(document.getElementById("formSubcategoryId").value),
      distributor_sku: document.getElementById("formSku").value,
      unit: document.getElementById("formUnit").value,
      name: document.getElementById("formPartName").value,
      manufacturer_brand: document.getElementById("formMfrBrand").value,
      manufacturer_code: document.getElementById("formMfrCode").value,
      oem_code: document.getElementById("formOemCode").value,
      wholesale_price_brl: document.getElementById("formPrice").value,
      stock_qty: document.getElementById("formStock").value,
      position: document.getElementById("formPosition").value,
      cross_refs_text: document.getElementById("formCrossRefs").value,
      tecdoc_article_id: document.getElementById("formTecdocId").value,
      fraga_part_id: document.getElementById("formFragaId").value,
      application_notes: document.getElementById("formAppNotes").value,
      vehicle_version_id: state.selectedVersion ? state.selectedVersion.id : null,
      apply_family_year_range: document.getElementById("formApplyRange").checked,
      year_from: document.getElementById("formYearFrom").value,
      year_to: document.getElementById("formYearTo").value,
    };

    const res = await apiPost("/api/parts/create-and-link", payload);
    document.getElementById("addPartModalBackdrop").classList.add("hidden");
    e.target.reset();
    showToast(`Peça cadastrada e vinculada a ${res.linked_vehicles} versões!`);
    await loadStats();
    if (state.selectedVersion) {
      await selectVersion(state.selectedVersion.id, true);
    }
  });

  // Modal Importação CSV / Excel & Conector TecDoc/Fraga
  const sampleTecdocPayload = {
    articles: [
      {
        distributor_sku: "TD-BOSCH-991",
        tecdoc_article_id: "0986494660",
        fraga_part_id: "FRG-45991",
        tecdoc_generic_article_id: "402",
        brand: "Bosch",
        manufacturer_code: "0986494660",
        oem_code: "2Q0698151E",
        name: "Pastilha de Freio Dianteira Plataforma MQB TSI (Via Conector TecDoc)",
        price: 164.9,
        stock: 52,
        cross_references: [
          { type: "TECDOC", brand: "TRW", code: "GDB2155" },
          { type: "FRAGA", brand: "Cobreq", code: "N-2019" },
        ],
        linkages: [
          { fipe_code: "005490-9", year_from: 2018, year_to: 2027, position: "Dianteiro", notes: "Homologado TecDoc" },
        ],
      },
    ],
  };
  document.getElementById("tecdocJsonInput").value = JSON.stringify(sampleTecdocPayload, null, 2);

  document.getElementById("btnOpenImportModal").addEventListener("click", () => {
    document.getElementById("importModalBackdrop").classList.remove("hidden");
  });

  document.getElementById("spreadsheetFileInput").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const buf = await file.arrayBuffer();
    const bytes = new Uint8Array(buf);
    let binary = "";
    for (let i = 0; i < bytes.byteLength; i++) binary += String.fromCharCode(bytes[i]);
    const b64 = btoa(binary);

    const resBox = document.getElementById("spreadsheetImportResult");
    resBox.textContent = "Processando planilha...";
    resBox.classList.remove("hidden");

    const res = await apiPost("/api/import/spreadsheet", {
      filename: file.name,
      content_base64: b64,
    });
    resBox.textContent = res.summary;
    showToast("Planilha importada com sucesso!");
    await loadStats();
    if (state.selectedVersion) await selectVersion(state.selectedVersion.id, true);
  });

  document.getElementById("btnRunTecdocImport").addEventListener("click", async () => {
    const raw = document.getElementById("tecdocJsonInput").value;
    const parsed = JSON.parse(raw);
    const res = await apiPost("/api/import/tecdoc-fraga", parsed);
    const box = document.getElementById("tecdocImportResult");
    box.textContent = `Processado com sucesso: ${res.articles_processed} artigos TecDoc/Fraga e ${res.applications_linked} veículos vinculados.`;
    box.classList.remove("hidden");
    await loadStats();
    if (state.selectedVersion) await selectVersion(state.selectedVersion.id, true);
  });

  // Modal Sincronização Anual
  document.getElementById("btnOpenSyncModal").addEventListener("click", async () => {
    document.getElementById("syncModalBackdrop").classList.remove("hidden");
    await refreshSyncLogs();
  });

  document.getElementById("btnExecuteAnnualSync").addEventListener("click", async () => {
    const btn = document.getElementById("btnExecuteAnnualSync");
    btn.disabled = true;
    btn.textContent = "Sincronizando...";
    try {
      const brandId = document.getElementById("syncBrandSelect").value;
      const res = await apiPost("/api/sync/annual", { brand_id: brandId || null });
      const box = document.getElementById("annualSyncResultBox");
      box.textContent = res.summary;
      box.classList.remove("hidden");
      await loadStats();
      await loadBrands();
      await refreshSyncLogs();
    } finally {
      btn.disabled = false;
      btn.textContent = "Executar Sincronização Agora";
    }
  });

  // Modal Herança entre Anos
  document.getElementById("btnOpenInheritModal").addEventListener("click", () => {
    if (!state.selectedVersion) return;
    document.getElementById("inheritTargetLabel").textContent =
      `${state.selectedVersion.brand_name} ${state.selectedVersion.raw_model_name} (${state.selectedVersion.model_year})`;
    const donors = state.vehicleTree.donor_candidates || [];
    const listEl = document.getElementById("inheritDonorsList");
    if (!donors.length) {
      listEl.innerHTML = `<p class="muted-text">Outras versões desta família ainda não possuem peças adicionais para clonar.</p>`;
    } else {
      listEl.innerHTML = donors
        .map(
          (d) => `
          <div class="donor-item">
            <div>
              <div class="row-title">${d.model_year} • ${esc(d.version_name)} (${esc(d.fuel)})</div>
              <div class="row-subtitle">${d.parts_count} peças mapeadas prontas para cópia</div>
            </div>
            <button class="btn btn-primary btn-sm btn-copy-donor" data-src-id="${d.id}">Clonar Agora</button>
          </div>`
        )
        .join("");

      listEl.querySelectorAll(".btn-copy-donor").forEach((b) => {
        b.addEventListener("click", async () => {
          const res = await apiPost("/api/inherit", {
            source_version_id: Number(b.dataset.srcId),
            target_version_id: state.selectedVersion.id,
          });
          document.getElementById("inheritModalBackdrop").classList.add("hidden");
          showToast(`${res.copied_applications} aplicações clonadas!`);
          await selectVersion(state.selectedVersion.id, true);
        });
      });
    }
    document.getElementById("inheritModalBackdrop").classList.remove("hidden");
  });

  document.getElementById("btnAutoInheritWholeFamily").addEventListener("click", async () => {
    if (!state.selectedFamily) return;
    const res = await apiPost("/api/inherit-family", { family_id: state.selectedFamily.id });
    document.getElementById("inheritModalBackdrop").classList.add("hidden");
    showToast(`Propagadas ${res.copied_applications} aplicações entre anos consecutivos da família!`);
    await loadStats();
    if (state.selectedVersion) await selectVersion(state.selectedVersion.id, true);
  });
}

function setupLayoutLab() {
  const panel = document.getElementById("layoutLabPanel");
  const toggle = document.getElementById("btnToggleLayoutLab");
  const close = document.getElementById("btnCloseLayoutLab");
  const notesEl = document.getElementById("labFeedbackNotes");

  if (!panel || !toggle) return;

  notesEl.value = localStorage.getItem("autopecas_ui_feedback_notes") || "";
  notesEl.addEventListener("input", () => {
    localStorage.setItem("autopecas_ui_feedback_notes", notesEl.value);
  });

  toggle.addEventListener("click", () => panel.classList.toggle("hidden"));
  close.addEventListener("click", () => panel.classList.add("hidden"));

  document.querySelectorAll("#labSelectorLayoutPills .mini-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#labSelectorLayoutPills .mini-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const mode = btn.dataset.layout;
      const grid = document.getElementById("selectorBentoGrid");
      grid.classList.remove("layout-stack");
      document.body.classList.remove("mode-sidebar-layout");
      if (mode === "stack") grid.classList.add("layout-stack");
      if (mode === "sidebar") document.body.classList.add("mode-sidebar-layout");
      showToast(`Layout alterado: ${btn.textContent}`);
    });
  });

  document.querySelectorAll("#labSystemsGridPills .mini-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#labSystemsGridPills .mini-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const sysGrid = document.getElementById("systemsBentoGrid");
      sysGrid.classList.toggle("sys-cols-2", btn.dataset.sysgrid === "cols2");
    });
  });

  document.getElementById("btnCopyLabNotes").addEventListener("click", async () => {
    const activeLayout = document.querySelector("#labSelectorLayoutPills .mini-pill.active")?.textContent || "";
    const activeSys = document.querySelector("#labSystemsGridPills .mini-pill.active")?.textContent || "";
    const txt = `[Feedback UI AUTOPEÇAS]\nLayout preferido: ${activeLayout} | Sistemas: ${activeSys}\nObservações:\n${notesEl.value || "(Sem notas adicionais)"}`;
    await navigator.clipboard.writeText(txt);
    showToast("Anotações copiadas! Basta colar no chat.");
  });
}

// ============================================================================
// MÓDULO FASE A: WMS DE PRATELEIRAS & RECEBIMENTO DE NF-e XML (FORNECEDORES)
// ============================================================================
let wmsState = {
  shelves: [],
  selectedAisle: "",
  stagedNfe: null,
};

async function refreshOutboxPill() {
  try {
    const data = await apiGet("/api/wms/shelves");
    wmsState.shelves = data.shelves || [];
    const pending = data.outbox_pending || 0;
    document.getElementById("offlineOutboxText").textContent =
      pending > 0
        ? `Offline-First Ativo • Fila Sync Olist/Sheets: ${pending} eventos prontos`
        : `Offline-First Ativo • Estoque & Prateleiras Sincronizados`;
  } catch (_) {}
}

async function loadWmsView() {
  const data = await apiGet("/api/wms/shelves");
  wmsState.shelves = data.shelves || [];
  renderWmsShelves();
}

function renderWmsShelves() {
  const q = (document.getElementById("wmsSearchInput")?.value || "").trim().toLowerCase();
  const shelves = wmsState.shelves;

  const totalSkus = shelves.reduce((a, s) => a + s.skus_count, 0);
  const totalUnits = shelves.reduce((a, s) => a + s.total_units, 0);
  const totalCost = shelves.reduce((a, s) => a + (s.stock_cost_value || 0), 0);
  const totalSale = shelves.reduce((a, s) => a + (s.stock_sale_value || 0), 0);

  document.getElementById("wmsKpiStrip").innerHTML = `
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Endereços / Prateleiras Ativas</div>
      <div class="wms-kpi-val">${shelves.length} locais</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Peças Guardadas (Unidades)</div>
      <div class="wms-kpi-val">${totalUnits.toLocaleString("pt-BR")} un (${totalSkus} SKUs)</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Custo Imobilizado em Estoque</div>
      <div class="wms-kpi-val">${fmtMoney(totalCost)}</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Potencial de Venda Balcão</div>
      <div class="wms-kpi-val">${fmtMoney(totalSale)}</div>
    </div>
  `;

  const aisles = Array.from(new Set(shelves.map((s) => s.aisle)));
  const filterWrap = document.getElementById("wmsAisleFilters");
  filterWrap.innerHTML =
    `<button class="chip ${wmsState.selectedAisle === "" ? "active" : ""}" data-aisle="">Todos os Setores (${shelves.length})</button>` +
    aisles
      .map((a) => {
        const lbl = shelves.find((s) => s.aisle === a)?.aisle_label || `Corredor ${a}`;
        return `<button class="chip ${wmsState.selectedAisle === a ? "active" : ""}" data-aisle="${esc(a)}">Setor ${esc(a)} • ${esc(lbl.split("•")[0].trim())}</button>`;
      })
      .join("");

  filterWrap.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      wmsState.selectedAisle = btn.dataset.aisle;
      renderWmsShelves();
    });
  });

  const filtered = shelves.filter((sh) => {
    if (wmsState.selectedAisle && sh.aisle !== wmsState.selectedAisle) return false;
    if (!q) return true;
    if (sh.code.toLowerCase().includes(q) || (sh.aisle_label || "").toLowerCase().includes(q) || (sh.notes || "").toLowerCase().includes(q)) return true;
    return (sh.items || []).some(
      (it) =>
        it.name.toLowerCase().includes(q) ||
        it.distributor_sku.toLowerCase().includes(q) ||
        (it.manufacturer_code || "").toLowerCase().includes(q) ||
        (it.oem_code || "").toLowerCase().includes(q)
    );
  });

  document.getElementById("wmsShelvesGrid").innerHTML = filtered
    .map(
      (sh) => `
      <div class="shelf-bento-card ${sh.items.length ? "has-items" : ""}">
        <div class="shelf-card-head">
          <span class="shelf-code-big">📍 ${esc(sh.code)}</span>
          <span class="tag-cat">${esc(sh.zone_type)} • Nível ${esc(sh.level)}</span>
        </div>
        <div>
          <div class="row-title">${esc(sh.aisle_label)} (Estante ${esc(sh.rack)} • Box ${esc(sh.bin_box)})</div>
          <div class="row-subtitle">${esc(sh.notes || "Prateleira pronta para alocação")}</div>
        </div>
        <div class="part-codes-grid">
          <span class="code-chip">SKUs: <strong>${sh.skus_count}</strong></span>
          <span class="code-chip">Saldo Físico: <strong>${sh.total_units} un</strong></span>
          <span class="code-chip">Valor Custo: <strong>${fmtMoney(sh.stock_cost_value)}</strong></span>
        </div>
        ${
          sh.items.length
            ? `<div class="shelf-items-mini-list">
                ${sh.items
                  .map(
                    (it) => `
                    <div class="shelf-mini-item">
                      <div style="min-width:0">
                        <strong>${esc(it.manufacturer_brand)} ${esc(it.manufacturer_code)}</strong> — ${esc(it.name.slice(0, 44))}
                      </div>
                      <span class="part-stock-pill">${it.stock_qty} ${esc(it.unit)}</span>
                    </div>`
                  )
                  .join("")}
               </div>`
            : `<div class="muted-text" style="font-size:0.75rem">Vazia — disponível para novos itens</div>`
        }
      </div>`
    )
    .join("");
}

async function loadNfeView() {
  const [shelvesResp, nfeResp] = await Promise.all([apiGet("/api/wms/shelves"), apiGet("/api/wms/nfe")]);
  wmsState.shelves = shelvesResp.shelves || [];
  renderNfeHistory(nfeResp.nfes || [], nfeResp.outbox_summary || []);
}

function renderNfeHistory(nfes, outbox) {
  document.getElementById("nfeOutboxPills").innerHTML = outbox.length
    ? outbox
        .map((o) => `<span class="code-chip">${esc(o.target_system)}: <strong>${o.cnt} (${esc(o.status)})</strong></span>`)
        .join("")
    : `<span class="code-chip">Fila Outbox pronta p/ Olist ERP & Google Sheets</span>`;

  const wrap = document.getElementById("nfeHistoryTableWrap");
  if (!nfes.length) {
    wrap.innerHTML = `<p class="muted-text">Nenhuma NF-e importada ainda. Clique em <strong>"⚡ Testar com NF-e SEFAZ Realista"</strong> acima para simular o recebimento completo!</p>`;
    return;
  }

  wrap.innerHTML = `
    <div class="nfe-table-scroll">
      <table class="nfe-items-table">
        <thead>
          <tr>
            <th>NF-e / Série</th>
            <th>Emissão</th>
            <th>Fornecedor (CNPJ)</th>
            <th>Itens / Unid.</th>
            <th>ICMS-ST + IPI</th>
            <th>Total NF-e</th>
            <th>Boletos / Duplicatas</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          ${nfes
            .map(
              (n) => `
            <tr>
              <td><strong>#${esc(n.nfe_number)}</strong> / ${esc(n.series)}</td>
              <td>${esc(n.issue_date)}</td>
              <td><strong>${esc(n.supplier_name)}</strong><br/><span class="muted-text">${esc(n.supplier_cnpj)}</span></td>
              <td>${n.items_count} itens (${n.total_units} un)</td>
              <td>${fmtMoney((n.total_icms_st || 0) + (n.total_ipi || 0))}</td>
              <td><strong>${fmtMoney(n.total_nfe)}</strong></td>
              <td>${(n.installments || []).map((d) => `${esc(d.due_date)}: ${fmtMoney(d.amount)}`).join("<br/>") || "À vista"}</td>
              <td><span class="${n.status === "STOCKED" ? "part-stock-pill" : "shelf-badge"}">${n.status === "STOCKED" ? "ESTOQUE ALIMENTADO" : "AGUARDANDO GUARDA"}</span></td>
            </tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function renderStagedNfe(nfe) {
  wmsState.stagedNfe = nfe;
  const area = document.getElementById("nfeStagingArea");
  area.classList.remove("hidden");

  const shelfOptionsHtml = (selectedId) =>
    wmsState.shelves
      .map(
        (s) =>
          `<option value="${s.id}" ${Number(s.id) === Number(selectedId) ? "selected" : ""}>📍 ${esc(s.code)} — ${esc(s.aisle_label)}</option>`
      )
      .join("");

  area.innerHTML = `
    <div class="nfe-stage-card">
      <div class="subcat-top-bar">
        <div>
          <span class="step-pill step-pill-blue">CONFERÊNCIA DE ENTRADA NF-e #${esc(nfe.nfe_number)}</span>
          <h3 style="margin-top:4px">${esc(nfe.supplier_name)} (CNPJ ${esc(nfe.supplier_cnpj)})</h3>
          <div class="muted-text">Chave SEFAZ: <code>${esc(nfe.access_key)}</code> • Emissão: ${esc(nfe.issue_date)}</div>
        </div>
        ${
          nfe.status === "STOCKED"
            ? `<span class="part-stock-pill">✅ Nota já lançada no estoque!</span>`
            : `<button class="btn btn-primary" id="btnConfirmNfePutaway">✅ Confirmar Entrada no Estoque & Gerar Romaneio de Guarda</button>`
        }
      </div>

      <div class="nfe-summary-grid">
        <div class="mech-spec-box"><div class="mech-spec-label">Valor Produtos</div><div class="mech-spec-val">${fmtMoney(nfe.total_products)}</div></div>
        <div class="mech-spec-box"><div class="mech-spec-label">ICMS-ST + IPI + Frete</div><div class="mech-spec-val">${fmtMoney((nfe.total_icms_st || 0) + (nfe.total_ipi || 0) + (nfe.total_freight || 0))}</div></div>
        <div class="mech-spec-box"><div class="mech-spec-label">Total da Nota Fiscal</div><div class="mech-spec-val">${fmtMoney(nfe.total_nfe)}</div></div>
        <div class="mech-spec-box"><div class="mech-spec-label">Duplicatas (Contas a Pagar)</div><div class="mech-spec-val">${(nfe.installments || []).length} parcela(s) extraída(s)</div></div>
      </div>

      <div class="nfe-table-scroll">
        <table class="nfe-items-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Cód. Forn. / EAN</th>
              <th>Descrição na Nota Fiscal & Vínculo</th>
              <th>Qtd Nota</th>
              <th>Fator CX→UN</th>
              <th>Custo Real Un. (c/ ST+IPI)</th>
              <th>Preço Venda Sugerido</th>
              <th>Prateleira Sugerida (WMS)</th>
            </tr>
          </thead>
          <tbody>
            ${nfe.items
              .map(
                (it) => `
              <tr data-nfe-item-id="${it.id}">
                <td>${it.item_num}</td>
                <td><strong>${esc(it.supplier_prod_code)}</strong><br/><span class="muted-text">${esc(it.barcode_ean || "Sem EAN")}</span></td>
                <td>
                  <strong>${esc(it.supplier_desc)}</strong><br/>
                  <span class="muted-text">${it.mapped_sku ? `✅ Vinculado ao SKU <strong>${esc(it.mapped_sku)}</strong>` : "🆕 Novo SKU será criado automaticamente"} • ${esc(it.suggestion_reason)}</span>
                </td>
                <td>${it.qty_billed} ${esc(it.uom)}</td>
                <td><input type="number" step="1" min="1" class="nfe-inline-input inp-conv" style="width:62px" value="${it.conversion_factor}" /></td>
                <td><strong>${fmtMoney(it.effective_unit_cost)}</strong></td>
                <td><input type="number" step="0.01" class="nfe-inline-input inp-sale" style="width:92px" value="${it.suggested_sale_price}" /></td>
                <td>
                  <select class="nfe-inline-select sel-shelf">${shelfOptionsHtml(it.assigned_shelf_id)}</select>
                </td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;

  const btnConf = document.getElementById("btnConfirmNfePutaway");
  if (btnConf) {
    btnConf.addEventListener("click", async () => {
      btnConf.disabled = true;
      btnConf.textContent = "Gravando Estoque & Endereços...";
      const itemOverrides = Array.from(area.querySelectorAll("tr[data-nfe-item-id]")).map((tr) => ({
        item_id: Number(tr.dataset.nfeItemId),
        conversion_factor: Number(tr.querySelector(".inp-conv").value || 1),
        suggested_sale_price: Number(tr.querySelector(".inp-sale").value || 0),
        assigned_shelf_id: Number(tr.querySelector(".sel-shelf").value),
      }));

      const res = await apiPost(`/api/wms/nfe/${nfe.id}/confirm`, { items: itemOverrides });
      showToast(`Estoque atualizado (+${res.total_units_added} unidades)! Romaneio de Guarda gerado.`);
      area.classList.add("hidden");
      renderPutawaySlip(res.nfe, res.putaway_route || []);
      await Promise.all([loadStats(), refreshOutboxPill(), loadNfeView()]);
    });
  }
}

function renderPutawaySlip(nfe, route) {
  const slip = document.getElementById("nfePutawaySlipArea");
  slip.classList.remove("hidden");
  slip.innerHTML = `
    <div class="putaway-slip-card">
      <div class="subcat-top-bar">
        <div>
          <span class="part-stock-pill">✅ ENTRADA CONCLUÍDA • FILA OLIST & GOOGLE SHEETS ATUALIZADA</span>
          <h3 style="margin-top:6px">Romaneio de Guarda Física nas Prateleiras — NF-e #${esc(nfe.nfe_number)}</h3>
          <p class="muted-text">Itens ordenados sequencialmente por Corredor → Estante → Nível para guarda rápida sem caminhar em zigue-zague:</p>
        </div>
        <button class="btn btn-outline btn-sm" onclick="window.print()">🖨️ Imprimir Mapa de Guarda</button>
      </div>
      <div class="nfe-table-scroll">
        <table class="nfe-items-table">
          <thead>
            <tr>
              <th>Ordem de Guarda (Prateleira)</th>
              <th>Quantidade a Guardar</th>
              <th>Peça / Código</th>
              <th>Código de Barras (EAN)</th>
            </tr>
          </thead>
          <tbody>
            ${route
              .map(
                (r) => `
              <tr>
                <td><span class="shelf-code-big">📍 ${esc(r.shelf_code)}</span> <span class="muted-text">${esc(r.shelf_aisle_label || "")}</span></td>
                <td><strong style="font-size:0.95rem">${r.qty_to_stock} UN</strong></td>
                <td><strong>${esc(r.supplier_prod_code)}</strong> — ${esc(r.supplier_desc)}</td>
                <td><code>${esc(r.barcode_ean || "-")}</code></td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

function setupWmsAndNfeModule() {
  // Alternância entre as 7 abas principais do Sistema Comercial da Loja
  document.querySelectorAll("#mainModuleTabs .module-tab").forEach((tab) => {
    tab.addEventListener("click", async () => {
      document.querySelectorAll("#mainModuleTabs .module-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      const view = tab.dataset.view;
      document.getElementById("viewCatalogSection").classList.toggle("hidden", view !== "catalog");
      document.getElementById("viewVoiceSection").classList.toggle("hidden", view !== "voice");
      document.getElementById("viewEmailMobileSection").classList.toggle("hidden", view !== "emailmobile");
      document.getElementById("viewPosSection").classList.toggle("hidden", view !== "pos");
      document.getElementById("viewNfeSection").classList.toggle("hidden", view !== "nfe");
      document.getElementById("viewWmsSection").classList.toggle("hidden", view !== "wms");
      document.getElementById("viewAccountingSection").classList.toggle("hidden", view !== "accounting");
      document.getElementById("viewServerHubSection").classList.toggle("hidden", view !== "serverhub");

      if (view === "voice") await loadVoiceView();
      if (view === "emailmobile") await loadEmailMobileView();
      if (view === "pos") await loadPosView();
      if (view === "nfe") await loadNfeView();
      if (view === "wms") await loadWmsView();
      if (view === "accounting") await loadAccountingView();
      if (view === "serverhub") await loadServerHubView();
    });
  });

  // Botão Testar com XML Exemplo SEFAZ
  document.getElementById("btnLoadSampleNfeXml")?.addEventListener("click", async () => {
    await loadNfeView();
    const staged = await apiPost("/api/wms/nfe/parse", { use_sample: true });
    renderStagedNfe(staged);
    showToast(`NF-e #${staged.nfe_number} lida com sucesso! Confira as prateleiras sugeridas.`);
  });

  // Upload de arquivo .XML real do fornecedor
  document.getElementById("nfeXmlFileInput")?.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    await loadNfeView();
    const buf = await file.arrayBuffer();
    const bytes = new Uint8Array(buf);
    let binary = "";
    for (let i = 0; i < bytes.byteLength; i++) binary += String.fromCharCode(bytes[i]);
    const staged = await apiPost("/api/wms/nfe/parse", { xml_base64: btoa(binary) });
    renderStagedNfe(staged);
    showToast(`XML "${file.name}" processado offline!`);
    e.target.value = "";
  });

  // Busca no Mapa WMS
  document.getElementById("wmsSearchInput")?.addEventListener("input", renderWmsShelves);

  // Modal Nova Prateleira / Corredor em Lote
  document.getElementById("btnOpenNewShelfModal")?.addEventListener("click", () => {
    document.getElementById("newShelfModalBackdrop").classList.remove("hidden");
  });

  document.getElementById("shelfBatchMode")?.addEventListener("change", (e) => {
    document.getElementById("shelfBatchInputs").classList.toggle("hidden", !e.target.checked);
    document.getElementById("shelfSingleInputs").classList.toggle("hidden", e.target.checked);
  });

  document.getElementById("newShelfForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const batchMode = document.getElementById("shelfBatchMode").checked;
    const res = await apiPost("/api/wms/shelves", {
      aisle: document.getElementById("shelfAisle").value,
      aisle_label: document.getElementById("shelfAisleLabel").value,
      zone_type: document.getElementById("shelfZoneType").value,
      notes: document.getElementById("shelfNotes").value,
      batch_mode: batchMode,
      racks_count: document.getElementById("shelfBatchRacks").value,
      levels_count: document.getElementById("shelfBatchLevels").value,
      bins_count: document.getElementById("shelfBatchBins").value,
      rack: document.getElementById("shelfSingleRack").value,
      level: document.getElementById("shelfSingleLevel").value,
      bin_box: document.getElementById("shelfSingleBin").value,
    });
    document.getElementById("newShelfModalBackdrop").classList.add("hidden");
    showToast(`${res.shelves_created} endereço(s) de prateleira criado(s)!`);
    await loadWmsView();
  });
}

// ============================================================================
// FASES B, C, D & E: PDV BALCÃO, CONTÁBIL/IN-OUT, E-COMMERCE & SERVIDOR CENTRAL
// ============================================================================
let posCart = [];
let cachedAppsScriptCode = "";

function updatePosBadge() {
  const totalQty = posCart.reduce((a, x) => a + x.qty, 0);
  const el = document.getElementById("posCartCountBadge");
  if (el) el.textContent = totalQty > 0 ? `(${totalQty})` : "";
}

function addToPosCart(partObj) {
  const existing = posCart.find((x) => x.part_id === partObj.part_id);
  if (existing) {
    existing.qty += 1;
  } else {
    posCart.push({
      part_id: partObj.part_id || partObj.id,
      sku: partObj.distributor_sku,
      name: partObj.name,
      unit_price_brl: Number(partObj.wholesale_price_brl || 0),
      shelf_code: partObj.shelf_code || "BALCÃO",
      qty: 1,
    });
  }
  if (state.selectedVersion) {
    const vehInput = document.getElementById("posVehicleInfo");
    if (vehInput && !vehInput.value) {
      vehInput.value = `${state.selectedVersion.brand_name} ${state.selectedVersion.raw_model_name} (${state.selectedVersion.model_year})`;
    }
  }
  updatePosBadge();
  renderPosCart();
  showToast(`Adicionado ao Balcão: ${partObj.distributor_sku} (📍 ${partObj.shelf_code || "BALCÃO"})`);
}

async function loadPosView() {
  const q = (document.getElementById("posBarcodeInput")?.value || "").trim();
  const prods = await apiGet(`/api/hub/pos-products?q=${encodeURIComponent(q)}`);
  const listEl = document.getElementById("posCatalogList");
  listEl.innerHTML = prods
    .map(
      (p) => `
      <div class="family-row">
        <div style="min-width:0">
          <div class="row-title">${esc(p.manufacturer_brand)} ${esc(p.manufacturer_code)} — ${esc(p.name)}</div>
          <div class="part-codes-grid" style="margin-top:4px">
            <span class="code-chip">SKU: <strong>${esc(p.distributor_sku)}</strong></span>
            <span class="shelf-badge">📍 ${esc(p.shelf_code)}</span>
            <span class="part-stock-pill">${p.stock_qty} ${esc(p.unit)}</span>
          </div>
        </div>
        <div style="text-align:right;flex-shrink:0">
          <div class="part-price" style="margin-bottom:4px">${fmtMoney(p.wholesale_price_brl)}</div>
          <button class="btn btn-primary btn-sm btn-pos-add" data-json="${esc(JSON.stringify({ id: p.id, distributor_sku: p.distributor_sku, name: p.name, wholesale_price_brl: p.wholesale_price_brl, shelf_code: p.shelf_code }))}">
            + Adicionar
          </button>
        </div>
      </div>`
    )
    .join("");

  listEl.querySelectorAll(".btn-pos-add").forEach((b) => {
    b.addEventListener("click", () => addToPosCart(JSON.parse(b.dataset.json)));
  });
  renderPosCart();
}

function renderPosCart() {
  const wrap = document.getElementById("posCartItemsWrap");
  if (!wrap) return;
  const disc = Number(document.getElementById("posDiscountInput")?.value || 0);
  const subtotal = posCart.reduce((a, x) => a + x.unit_price_brl * x.qty, 0);
  const net = Math.max(0, subtotal - disc);
  document.getElementById("posTotalDisplay").textContent = fmtMoney(net);

  if (!posCart.length) {
    wrap.innerHTML = `<div class="empty-sandbox-hint" style="padding:18px"><p>Carrinho vazio. Bipe/busque uma peça à esquerda ou clique em <strong>🛒 + Balcão</strong> na Enciclopédia de Veículos.</p></div>`;
    return;
  }

  wrap.innerHTML = posCart
    .map(
      (it, idx) => `
      <div class="donor-item">
        <div style="min-width:0">
          <div class="row-title">${esc(it.sku)} — ${esc(it.name)}</div>
          <div class="row-subtitle"><span class="shelf-badge">📍 Buscar na Prateleira: ${esc(it.shelf_code)}</span> • ${fmtMoney(it.unit_price_brl)} un</div>
        </div>
        <div style="display:flex;align-items:center;gap:6px">
          <input type="number" min="1" value="${it.qty}" data-idx="${idx}" class="nfe-inline-input inp-cart-qty" style="width:58px" />
          <strong>${fmtMoney(it.unit_price_brl * it.qty)}</strong>
          <button type="button" class="btn-icon-close btn-cart-del" data-idx="${idx}">✕</button>
        </div>
      </div>`
    )
    .join("");

  wrap.querySelectorAll(".inp-cart-qty").forEach((inp) => {
    inp.addEventListener("change", () => {
      posCart[Number(inp.dataset.idx)].qty = Math.max(1, Number(inp.value || 1));
      updatePosBadge();
      renderPosCart();
    });
  });
  wrap.querySelectorAll(".btn-cart-del").forEach((btn) => {
    btn.addEventListener("click", () => {
      posCart.splice(Number(btn.dataset.idx), 1);
      updatePosBadge();
      renderPosCart();
    });
  });
}

async function loadAccountingView() {
  const dash = await apiGet("/api/hub/dashboard");
  cachedAppsScriptCode = dash.google_apps_script_code || "";
  if (dash.settings?.gsheets_spreadsheet_url) {
    document.getElementById("btnOpenMasterGoogleSheet").href = dash.settings.gsheets_spreadsheet_url;
  }

  document.getElementById("accKpiStrip").innerHTML = `
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Faturamento Bruto (Vendas)</div>
      <div class="wms-kpi-val">${fmtMoney(dash.sales.gross_revenue)} (${dash.sales.orders_count} ped.)</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">CMV (Custo Peças Vendidas)</div>
      <div class="wms-kpi-val">${fmtMoney(dash.sales.total_cmv)}</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Lucro Bruto Imediato</div>
      <div class="wms-kpi-val" style="color:var(--success)">${fmtMoney(dash.sales.gross_profit)}</div>
    </div>
    <div class="wms-kpi-card">
      <div class="wms-kpi-label">Compras NF-e (ICMS-ST + IPI)</div>
      <div class="wms-kpi-val">${fmtMoney(dash.purchases.purchases_total)} <span class="muted-text" style="font-size:0.75rem">(Imp: ${fmtMoney(dash.purchases.icms_st_total + dash.purchases.ipi_total)})</span></div>
    </div>
  `;

  document.getElementById("accLowStockWrap").innerHTML = dash.low_stock_alerts.length
    ? dash.low_stock_alerts
        .map(
          (p) => `
          <div class="shelf-mini-item" style="margin-bottom:6px">
            <div><strong>${esc(p.distributor_sku)}</strong> — ${esc(p.name.slice(0, 42))} <span class="shelf-badge">📍 ${esc(p.shelf_code)}</span></div>
            <span class="shelf-badge" style="background:#fee2e2;color:#991b1b;border-color:#fecaca">Saldo: ${p.stock_qty} (Mín ${p.min_stock})</span>
          </div>`
        )
        .join("")
    : `<p class="muted-text">✅ Todos os itens estão acima do estoque mínimo de segurança!</p>`;

  document.getElementById("accPayablesWrap").innerHTML = dash.accounts_payable.length
    ? dash.accounts_payable
        .map(
          (d) => `
          <div class="shelf-mini-item" style="margin-bottom:6px">
            <div>Vencimento <strong>${esc(d.due_date)}</strong> • NF-e #${esc(d.nfe_number)} (${esc(d.supplier_name)})</div>
            <strong>${fmtMoney(d.amount)}</strong>
          </div>`
        )
        .join("")
    : `<p class="muted-text">Nenhuma duplicata pendente registrada.</p>`;

  document.getElementById("accMovementsWrap").innerHTML = dash.movements_inout.length
    ? `<div class="nfe-table-scroll">
        <table class="nfe-items-table">
          <thead><tr><th>Data/Hora</th><th>Tipo IN/OUT</th><th>SKU & Peça</th><th>Prateleira</th><th>Movimento</th><th>Saldo Após</th><th>Documento Ref.</th></tr></thead>
          <tbody>
            ${dash.movements_inout
              .map(
                (m) => `
              <tr>
                <td>${esc(m.created_at)}</td>
                <td><span class="${m.qty_delta > 0 ? "part-stock-pill" : "shelf-badge"}">${m.qty_delta > 0 ? "ENTRADA (IN)" : "SAÍDA (OUT)"}</span></td>
                <td><strong>${esc(m.distributor_sku)}</strong> — ${esc(m.part_name)}</td>
                <td><code>${esc(m.shelf_code)}</code></td>
                <td><strong>${m.qty_delta > 0 ? "+" + m.qty_delta : m.qty_delta}</strong></td>
                <td>${m.balance_after}</td>
                <td>${esc(m.reference_doc)}</td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
       </div>`
    : `<p class="muted-text">Movimentações de entrada (XML) e saída (PDV/E-commerce) aparecerão automaticamente aqui.</p>`;
}

async function loadServerHubView() {
  const [dash, ecom] = await Promise.all([apiGet("/api/hub/dashboard"), apiGet("/api/ecommerce/catalog")]);
  cachedAppsScriptCode = dash.google_apps_script_code || "";
  const s = dash.settings || {};
  const net = dash.network || {};

  document.getElementById("lanNetworkBanner").innerHTML = `
    <div class="subcat-top-bar">
      <div>
        <span class="step-pill step-pill-blue">SERVIDOR CENTRAL SEMPRE LIGADO (${esc(net.hostname || "LOJA-CENTRAL")})</span>
        <h3 style="margin-top:4px">Endereços na Rede Local (Wi-Fi / Cabo) para os Terminais de Balcão e Celulares</h3>
        <p class="muted-text">Abra qualquer um dos links abaixo nos outros computadores ou celulares conectados ao Wi-Fi da loja (sem instalar nada neles):</p>
      </div>
    </div>
    <div class="part-codes-grid" style="margin-top:10px">
      <span class="code-chip">Neste Computador Central: <strong>${esc(net.local_url)}</strong></span>
      ${(net.lan_urls || []).map((u) => `<span class="part-stock-pill" style="font-size:0.82rem">📡 Rede da Loja: <strong>${esc(u)}</strong></span>`).join("")}
      ${net.tailscale_remote_url ? `<span class="shelf-badge">🔐 Seu Acesso Remoto Tailscale: <strong>${esc(net.tailscale_remote_url)}</strong></span>` : ""}
    </div>
  `;

  document.getElementById("cfgTradeName").value = s.store_trade_name || "";
  document.getElementById("cfgCnpj").value = s.store_cnpj || "";
  document.getElementById("cfgWhatsapp").value = s.store_whatsapp || "";
  document.getElementById("cfgLicenseCode").value = s.license_code || "";
  document.getElementById("cfgOlistEnabled").value = s.olist_enabled || "0";
  document.getElementById("cfgOlistToken").value = s.olist_api_token || "";
  document.getElementById("cfgGsheetsEnabled").value = s.gsheets_enabled || "0";
  document.getElementById("cfgGsheetsUrl").value = s.gsheets_spreadsheet_url || "";
  document.getElementById("cfgGsheetsWebhook").value = s.gsheets_webhook_url || "";
  document.getElementById("cfgTailscaleKey").value = s.tailscale_auth_key || "";
  document.getElementById("cfgRustdeskId").value = s.rustdesk_id || "";

  document.getElementById("ecomPreviewTitle").textContent = ecom.store_name || "Vitrine Online";
  document.getElementById("ecomActiveSkusCount").textContent = `${ecom.items.length} peças disponíveis`;
  const ecomGrid = document.getElementById("ecomStorefrontGrid");
  ecomGrid.innerHTML = ecom.items
    .map(
      (it) => `
      <div class="family-row">
        <div style="min-width:0">
          <div class="row-title">${esc(it.manufacturer_brand)} ${esc(it.manufacturer_code)} — ${esc(it.name)}</div>
          <div class="row-subtitle">${esc(it.system_name)} • ${esc(it.subcategory_name)} • Em estoque: <strong>${it.stock_qty} ${esc(it.unit)}</strong></div>
        </div>
        <div style="text-align:right;flex-shrink:0">
          <div class="part-price" style="margin-bottom:4px">${fmtMoney(it.wholesale_price_brl)}</div>
          <button class="btn btn-primary btn-sm btn-ecom-buy" data-part-id="${it.id}" data-name="${esc(it.name)}" data-price="${it.wholesale_price_brl}">
            Comprar Online (Teste)
          </button>
        </div>
      </div>`
    )
    .join("");

  ecomGrid.querySelectorAll(".btn-ecom-buy").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const res = await apiPost("/api/hub/pos-checkout", {
        channel: "ECOMMERCE_ONLINE",
        customer_name: "Cliente E-commerce Online",
        payment_method: "PIX",
        items: [{ part_id: Number(btn.dataset.partId), qty: 1, unit_price_brl: Number(btn.dataset.price) }],
      });
      showToast(`Pedido Online ${res.order.order_number} recebido! Estoque atualizado automaticamente.`);
      await Promise.all([loadStats(), refreshOutboxPill(), loadServerHubView()]);
    });
  });
}

function setupCommercialHubListeners() {
  document.getElementById("posBarcodeInput")?.addEventListener("input", loadPosView);
  document.getElementById("posDiscountInput")?.addEventListener("input", renderPosCart);
  document.getElementById("btnClearPosCart")?.addEventListener("click", () => {
    posCart = [];
    updatePosBadge();
    renderPosCart();
  });

  document.getElementById("posCheckoutForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!posCart.length) {
      showToast("Adicione ao menos uma peça ao carrinho!");
      return;
    }
    const res = await apiPost("/api/hub/pos-checkout", {
      channel: "PDV_BALCAO",
      customer_name: document.getElementById("posCustomerName").value,
      customer_doc: document.getElementById("posCustomerDoc").value,
      vehicle_info: document.getElementById("posVehicleInfo").value,
      payment_method: document.getElementById("posPaymentMethod").value,
      discount_brl: Number(document.getElementById("posDiscountInput").value || 0),
      items: posCart,
    });
    const ord = res.order;
    document.getElementById("posReceiptArea").classList.remove("hidden");
    document.getElementById("posReceiptArea").innerHTML = `
      <div class="putaway-slip-card" style="padding:14px">
        <strong>✅ Venda ${esc(ord.order_number)} Concluída!</strong> • Total: <strong>${fmtMoney(ord.total_brl)}</strong> • Lucro Bruto: <strong>${fmtMoney(ord.gross_profit_brl)}</strong><br/>
        <span class="muted-text">Estoque baixado na hora e evento enviado para fila Olist ERP & Planilha Contábil.</span>
      </div>
    `;
    posCart = [];
    document.getElementById("posDiscountInput").value = "0";
    updatePosBadge();
    await Promise.all([loadStats(), refreshOutboxPill(), loadPosView()]);
  });

  document.getElementById("btnFlushSyncNow")?.addEventListener("click", async () => {
    const res = await apiPost("/api/hub/flush-sync", {});
    showToast(`Sincronização executada (${res.sent || 0} enviados, ${res.total_pending || 0} aguardando credenciais/rede).`);
    await Promise.all([refreshOutboxPill(), loadAccountingView()]);
  });

  document.getElementById("storeSettingsForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    await apiPost("/api/hub/settings", {
      store_trade_name: document.getElementById("cfgTradeName").value,
      store_cnpj: document.getElementById("cfgCnpj").value,
      store_whatsapp: document.getElementById("cfgWhatsapp").value,
      license_code: document.getElementById("cfgLicenseCode").value,
      olist_enabled: document.getElementById("cfgOlistEnabled").value,
      olist_api_token: document.getElementById("cfgOlistToken").value,
      gsheets_enabled: document.getElementById("cfgGsheetsEnabled").value,
      gsheets_spreadsheet_url: document.getElementById("cfgGsheetsUrl").value,
      gsheets_webhook_url: document.getElementById("cfgGsheetsWebhook").value,
      whatsapp_manager_phone: document.getElementById("cfgWppManager")?.value || "",
      whatsapp_sales_phone: document.getElementById("cfgWppSales")?.value || "",
      imap_enabled: document.getElementById("cfgImapEnabled")?.value || "0",
      imap_user: document.getElementById("cfgImapUser")?.value || "",
      imap_app_password: document.getElementById("cfgImapPass")?.value || "",
      tailscale_auth_key: document.getElementById("cfgTailscaleKey").value,
      rustdesk_id: document.getElementById("cfgRustdeskId").value,
    });
    showToast("Configurações da Loja salvas com sucesso no Servidor Central!");
    await loadServerHubView();
  });

  document.getElementById("btnCopyAppsScriptCode")?.addEventListener("click", async () => {
    await navigator.clipboard.writeText(cachedAppsScriptCode || "");
    showToast("Script conector Google Sheets copiado para a área de transferência!");
  });

  document.getElementById("btnTriggerRemoteUpdate")?.addEventListener("click", async () => {
    const res = await apiPost("/api/hub/remote-update", {});
    showToast(res.ok ? "Sistema atualizado via GitHub!" : `Aviso: ${res.output}`);
  });
}

// ============================================================================
// ETAPA 1 OPERACIONAL: ASSISTENTE DE COMANDOS POR VOZ OLIST / TINY ERP
// ============================================================================
let voiceState = {
  recognition: null,
  isListening: false,
  pendingDraft: null,
  lastInvoices: [],
};

async function executeStaticVoiceCommand(body, ov) {
  const transcript = (body.transcript || "").trim();
  const low = transcript.toLowerCase();
  const dash = await staticGet("/api/hub/dashboard");
  const prods = await staticGet("/api/hub/pos-products");
  const nums = low.match(/\b(\d{1,10})\b/);
  const firstNum = nums ? nums[1] : "";

  const finish = (intent, spoken, extra = {}) => {
    ov.voiceLogs.push({ created_at: new Date().toISOString().slice(0, 19).replace("T", " "), transcript, intent, spoken_reply: spoken, status: "OK" });
    saveOverlay(ov);
    return { ok: true, transcript, intent, olist_mode: "LOCAL_TWIN", spoken_reply: spoken, store: dash.settings, ...extra };
  };

  if (body.pending_draft) {
    if (["confirmar", "confirmo", "sim", "pode emitir", "autorizar"].some((w) => low.includes(w))) {
      const nextNum = String(1041 + ov.issuedInvoices.length).padStart(6, "0");
      const newInv = {
        id: ov.issuedInvoices.length + 1,
        direction: "SAÍDA (VENDA)",
        nfe_number: nextNum,
        series: "1",
        access_key: `3526110000000000010055001${nextNum}1928374659`,
        customer_name: body.pending_draft.customer_name,
        customer_doc: body.pending_draft.customer_doc || "",
        total_brl: body.pending_draft.total_brl,
        issued_at: new Date().toISOString().slice(0, 16).replace("T", " "),
        status: "AUTORIZADA",
        items: body.pending_draft.items,
      };
      ov.issuedInvoices.push(newInv);
      saveOverlay(ov);
      return finish("CONFIRM_PENDING", `Nota Fiscal número ${Number(nextNum)} emitida e autorizada para ${newInv.customer_name}. DANFE pronta na tela para impressão!`, {
        clear_pending: true,
        cards_type: "printable_danfe",
        invoice: newInv,
      });
    }
    if (["cancelar", "não", "nao"].some((w) => low.includes(w))) {
      return finish("CANCEL_PENDING", "Emissão cancelada com segurança.", { clear_pending: true });
    }
  }

  if (low.includes("imprimir") || low.includes("danfe")) {
    const inv = firstNum
      ? ov.issuedInvoices.find((i) => Number(i.nfe_number) === Number(firstNum) || i.nfe_number.includes(firstNum))
      : ov.issuedInvoices[ov.issuedInvoices.length - 1];
    if (inv) {
      return finish("PRINT_INVOICE", `Abrindo DANFE da Nota Fiscal ${Number(inv.nfe_number)} de ${inv.customer_name} para impressão.`, {
        cards_type: "printable_danfe",
        invoice: inv,
        auto_print: true,
      });
    }
  }

  if (low.includes("xml")) {
    const staged = await staticPost("/api/wms/nfe/parse", { use_sample: true });
    const res = await staticPost(`/api/wms/nfe/${staged.id}/confirm`, { items: [] });
    return finish("REGISTER_XML_NFE", `Nota XML número ${staged.nfe_number} de ${staged.supplier_name} cadastrada no estoque com ${res.total_units_added} unidades endereçadas nas prateleiras!`, {
      cards_type: "putaway_done",
      putaway: res,
    });
  }

  if (["relatório", "relatorio", "faturamento", "contas a pagar", "estoque mínimo", "estoque minimo"].some((w) => low.includes(w))) {
    let rtype = "geral";
    if (low.includes("estoque")) rtype = "estoque_critico";
    else if (low.includes("pagar") || low.includes("boleto")) rtype = "contas_pagar";
    else if (low.includes("faturamento") || low.includes("lucro")) rtype = "faturamento";
    return finish(
      "GENERATE_REPORT",
      `Relatório gerado na tela: Faturamento bruto de R$ ${dash.sales.gross_revenue.toFixed(2)}, lucro imediato de R$ ${dash.sales.gross_profit.toFixed(2)} e ${dash.low_stock_alerts.length} alertas de reposição.`,
      { cards_type: "printable_report", report_type: rtype, dashboard: dash, generated_at: new Date().toLocaleString("pt-BR") }
    );
  }

  if (["emitir nota", "gerar nota", "faturar", "fazer nota"].some((w) => low.includes(w))) {
    const p0 = prods[0];
    const mCli = transcript.match(/(?:para|cliente)\s+([a-zA-ZÀ-ÿ0-9\s&\.-]+)/i);
    const cli = mCli ? mCli[1].trim() : "Oficina Cliente Balcão";
    const draft = {
      order_number: "AVULSA",
      customer_name: cli,
      customer_doc: "",
      total_brl: Math.round((p0.wholesale_price_brl || 49.9) * 2 * 100) / 100,
      items: [{ sku: p0.distributor_sku, name: p0.name, qty: 2, unit_price: p0.wholesale_price_brl || 49.9, total: Math.round((p0.wholesale_price_brl || 49.9) * 2 * 100) / 100 }],
    };
    return finish("PREPARE_ISSUE_NFE", `Preparei a Nota Fiscal para ${draft.customer_name} no valor de R$ ${draft.total_brl.toFixed(2)}. Diga CONFIRMAR ou clique no botão verde para autorizar.`, {
      cards_type: "confirm_nfe",
      pending_draft: draft,
    });
  }

  if (low.includes("nota") || low.includes("nfe")) {
    const allInvs = [
      ...[...ov.issuedInvoices].reverse(),
      ...ov.nfes.map((n) => ({ id: n.id, direction: "ENTRADA (COMPRA XML)", nfe_number: n.nfe_number, series: n.series, access_key: n.access_key, customer_name: n.supplier_name, total_brl: n.total_nfe, issued_at: n.issue_date, status: n.status, items: [] })),
    ];
    return finish("SEARCH_INVOICES", `Encontrei ${allInvs.length} notas fiscais registradas. Clique em Imprimir DANFE em qualquer nota ou peça por voz.`, {
      cards_type: "invoices_list",
      invoices: allInvs,
    });
  }

  if (["estoque", "saldo", "prateleira", "preço", "preco"].some((w) => low.includes(w))) {
    const cleanQ = low
      .replace(/[^\w\sÀ-ÿ-]/g, " ")
      .replace(/\b(qual|quais|o|a|os|as|e|estoque|saldo|prateleira|onde|fica|preço|preco|do|da|de|no|na|tiny|olist|peça|peca)\b/g, " ")
      .replace(/\s+/g, " ")
      .trim();
    const matches = await staticGet(`/api/hub/pos-products?q=${encodeURIComponent(cleanQ)}`);
    if (matches.length) {
      const t = matches[0];
      return finish("QUERY_STOCK", `Temos ${t.stock_qty} ${t.unit} de ${t.manufacturer_brand} ${t.manufacturer_code} na prateleira ${t.shelf_code}, custando R$ ${(t.wholesale_price_brl || 0).toFixed(2)}.`, {
        cards_type: "stock_list",
        items: matches.slice(0, 10),
      });
    }
  }

  return finish("HELP", "Posso emitir notas fiscais, buscar notas para imprimir DANFE, cadastrar XMLs no estoque, consultar prateleiras ou gerar relatórios. Clique em um exemplo acima ou fale novamente!", {
    cards_type: "help",
  });
}

function speakPortuguese(text) {
  if (!document.getElementById("chkVoiceSpeakBack")?.checked) return;
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const ut = new SpeechSynthesisUtterance(text);
  ut.lang = "pt-BR";
  ut.rate = 1.06;
  window.speechSynthesis.speak(ut);
}

async function runVoiceCommandText(text) {
  if (!text || !text.trim()) return;
  document.getElementById("voiceTranscriptInput").value = text.trim();

  const res = await apiPost("/api/voice/command", {
    transcript: text.trim(),
    pending_draft: voiceState.pendingDraft,
  });

  if (res.clear_pending) voiceState.pendingDraft = null;
  if (res.pending_draft) voiceState.pendingDraft = res.pending_draft;

  document.getElementById("voiceModeBadge").textContent =
    res.olist_mode === "LIVE_API" ? "🟢 Conectado à API Olist/Tiny Real" : "🔵 Modo Gêmeo Local (Pronto p/ Token Olist)";

  const banner = document.getElementById("voiceReplyBanner");
  banner.classList.remove("hidden");
  banner.innerHTML = `🔊 <strong>Resposta do Assistente:</strong> ${esc(res.spoken_reply)}`;

  speakPortuguese(res.spoken_reply);
  renderVoiceResultCanvas(res);
  await Promise.all([loadStats(), refreshOutboxPill(), loadVoiceHistory()]);
}

function renderDanfeHtml(inv, store) {
  const items = inv.items || [];
  return `
    <div class="danfe-a4-sheet">
      <div class="subcat-top-bar no-print" style="margin-bottom:14px">
        <span class="part-stock-pill">✅ DOCUMENTO FISCAL PRONTO PARA IMPRESSÃO</span>
        <div style="display:flex;gap:8px">
          ${inv.danfe_url ? `<a href="${esc(inv.danfe_url)}" target="_blank" class="btn btn-outline btn-sm">📄 Abrir PDF Oficial Tiny</a>` : ""}
          <button type="button" class="btn btn-primary btn-sm" onclick="window.print()">🖨️ Imprimir DANFE Agora</button>
        </div>
      </div>
      <div class="danfe-header-box">
        <div>
          <div style="font-size:0.72rem;font-weight:700;color:var(--text-muted)">EMITENTE</div>
          <div style="font-size:1.05rem;font-weight:800">${esc(store?.store_trade_name || "AUTOPEÇAS PRO")}</div>
          <div style="font-size:0.8rem">CNPJ: ${esc(store?.store_cnpj || "00.000.000/0001-00")}</div>
        </div>
        <div style="text-align:center;border-left:1px solid #cbd5e1;border-right:1px solid #cbd5e1;padding:0 10px">
          <div style="font-size:1.1rem;font-weight:900">DANFE</div>
          <div style="font-size:0.72rem">Documento Auxiliar da NF-e</div>
          <div style="font-size:0.92rem;font-weight:800;margin-top:4px">Nº ${esc(inv.nfe_number)} • Série ${esc(inv.series || "1")}</div>
        </div>
        <div>
          <div style="font-size:0.72rem;font-weight:700;color:var(--text-muted)">CHAVE DE ACESSO SEFAZ (44 DÍGITOS)</div>
          <div class="danfe-key-box">${esc(inv.access_key || "")}</div>
          <div style="font-size:0.74rem;margin-top:4px">Status: <strong>${esc(inv.status)}</strong> • Emissão: ${esc(inv.issued_at)}</div>
        </div>
      </div>

      <div class="nfe-summary-grid" style="margin-top:0">
        <div class="mech-spec-box"><div class="mech-spec-label">Destinatário / Cliente</div><div class="mech-spec-val">${esc(inv.customer_name)}</div></div>
        <div class="mech-spec-box"><div class="mech-spec-label">CPF / CNPJ Destinatário</div><div class="mech-spec-val">${esc(inv.customer_doc || "Consumidor")}</div></div>
        <div class="mech-spec-box"><div class="mech-spec-label">Valor Total da Nota</div><div class="mech-spec-val">${fmtMoney(inv.total_brl)}</div></div>
      </div>

      <table class="nfe-items-table">
        <thead>
          <tr><th>Código SKU</th><th>Descrição do Produto / Peça</th><th>Qtd</th><th>Vlr. Unitário</th><th>Total Item</th></tr>
        </thead>
        <tbody>
          ${
            items.length
              ? items
                  .map(
                    (it) => `
                <tr>
                  <td><strong>${esc(it.sku)}</strong></td>
                  <td>${esc(it.name)}</td>
                  <td>${it.qty} UN</td>
                  <td>${fmtMoney(it.unit_price)}</td>
                  <td><strong>${fmtMoney(it.total)}</strong></td>
                </tr>`
                  )
                  .join("")
              : `<tr><td colspan="5">Nota consolidada — Valor Total ${fmtMoney(inv.total_brl)}</td></tr>`
          }
        </tbody>
      </table>
    </div>
  `;
}

function renderVoiceResultCanvas(res) {
  const zone = document.getElementById("printableDocumentZone");
  const ctype = res.cards_type;

  if (ctype === "confirm_nfe" && res.pending_draft) {
    const d = res.pending_draft;
    zone.innerHTML = `
      <div class="nfe-stage-card">
        <div class="subcat-top-bar">
          <div>
            <span class="shelf-badge">🛡️ TRAVA DE CONFIRMAÇÃO FISCAL SEFAZ / OLIST</span>
            <h3 style="margin-top:6px">Confirmar Emissão de NF-e para: ${esc(d.customer_name)}?</h3>
            <p class="muted-text">Diga em voz alta <strong>"CONFIRMAR"</strong> ou clique no botão abaixo para autorizar.</p>
          </div>
          <div style="display:flex;gap:8px">
            <button class="btn btn-outline" id="btnCancelVoiceDraft">Cancelar</button>
            <button class="btn btn-primary" id="btnConfirmVoiceDraft">✅ Confirmar & Emitir Nota (${fmtMoney(d.total_brl)})</button>
          </div>
        </div>
        <table class="nfe-items-table" style="margin-top:12px">
          <thead><tr><th>SKU</th><th>Peça</th><th>Qtd</th><th>Unitário</th><th>Subtotal</th></tr></thead>
          <tbody>
            ${d.items.map((i) => `<tr><td><strong>${esc(i.sku)}</strong></td><td>${esc(i.name)}</td><td>${i.qty}</td><td>${fmtMoney(i.unit_price)}</td><td><strong>${fmtMoney(i.total)}</strong></td></tr>`).join("")}
          </tbody>
        </table>
      </div>
    `;
    document.getElementById("btnConfirmVoiceDraft").addEventListener("click", () => runVoiceCommandText("Confirmar emissão"));
    document.getElementById("btnCancelVoiceDraft").addEventListener("click", () => runVoiceCommandText("Cancelar"));
    return;
  }

  if (ctype === "printable_danfe" && res.invoice) {
    zone.innerHTML = renderDanfeHtml(res.invoice, res.store);
    if (res.auto_print) setTimeout(() => window.print(), 350);
    return;
  }

  if (ctype === "invoices_list") {
    voiceState.lastInvoices = res.invoices || [];
    zone.innerHTML = `
      <div class="subcategories-sandbox">
        <div class="subcat-top-bar" style="margin-bottom:10px">
          <h3>🧾 Notas Fiscais Localizadas (${voiceState.lastInvoices.length})</h3>
          <button class="btn btn-outline btn-sm no-print" onclick="window.print()">🖨️ Imprimir Lista</button>
        </div>
        <div class="nfe-table-scroll">
          <table class="nfe-items-table">
            <thead><tr><th>Tipo</th><th>Nº NF-e</th><th>Cliente / Fornecedor</th><th>Emissão</th><th>Valor Total</th><th>Status</th><th class="no-print">Ação</th></tr></thead>
            <tbody>
              ${voiceState.lastInvoices
                .map(
                  (inv, idx) => `
                <tr>
                  <td><span class="tag-cat">${esc(inv.direction)}</span></td>
                  <td><strong>#${esc(inv.nfe_number)}</strong></td>
                  <td><strong>${esc(inv.customer_name)}</strong></td>
                  <td>${esc(inv.issued_at)}</td>
                  <td><strong>${fmtMoney(inv.total_brl)}</strong></td>
                  <td><span class="part-stock-pill">${esc(inv.status)}</span></td>
                  <td class="no-print">
                    <button class="btn btn-primary btn-sm btn-print-inv-row" data-idx="${idx}">🖨️ Abrir / Imprimir DANFE</button>
                  </td>
                </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
    zone.querySelectorAll(".btn-print-inv-row").forEach((b) => {
      b.addEventListener("click", () => {
        const inv = voiceState.lastInvoices[Number(b.dataset.idx)];
        zone.innerHTML = renderDanfeHtml(inv, res.store);
      });
    });
    return;
  }

  if (ctype === "printable_report" && res.dashboard) {
    const d = res.dashboard;
    zone.innerHTML = `
      <div class="danfe-a4-sheet">
        <div class="subcat-top-bar" style="margin-bottom:14px">
          <div>
            <span class="step-pill step-pill-blue">RELATÓRIO GERENCIAL & OPERACIONAL OLIST / LOJA</span>
            <h3 style="margin-top:4px">${esc(res.store?.store_trade_name || "AUTOPEÇAS PRO")} — Emitido em ${esc(res.generated_at)}</h3>
          </div>
          <button class="btn btn-primary btn-sm no-print" onclick="window.print()">🖨️ Imprimir Relatório A4</button>
        </div>
        <div class="wms-kpi-strip">
          <div class="wms-kpi-card"><div class="wms-kpi-label">Faturamento Vendas</div><div class="wms-kpi-val">${fmtMoney(d.sales.gross_revenue)}</div></div>
          <div class="wms-kpi-card"><div class="wms-kpi-label">CMV (Custo Peças)</div><div class="wms-kpi-val">${fmtMoney(d.sales.total_cmv)}</div></div>
          <div class="wms-kpi-card"><div class="wms-kpi-label">Lucro Bruto Real</div><div class="wms-kpi-val" style="color:var(--success)">${fmtMoney(d.sales.gross_profit)}</div></div>
          <div class="wms-kpi-card"><div class="wms-kpi-label">Compras NF-e Entrada</div><div class="wms-kpi-val">${fmtMoney(d.purchases.purchases_total)}</div></div>
        </div>
        <h4 style="margin:12px 0 6px">Itens em Alerta de Estoque Mínimo (${d.low_stock_alerts.length})</h4>
        <table class="nfe-items-table">
          <thead><tr><th>SKU</th><th>Peça</th><th>Prateleira WMS</th><th>Saldo Atual</th><th>Mínimo</th></tr></thead>
          <tbody>
            ${
              d.low_stock_alerts.length
                ? d.low_stock_alerts.map((p) => `<tr><td><strong>${esc(p.distributor_sku)}</strong></td><td>${esc(p.name)}</td><td>${esc(p.shelf_code)}</td><td><strong>${p.stock_qty}</strong></td><td>${p.min_stock}</td></tr>`).join("")
                : `<tr><td colspan="5">Nenhum item crítico abaixo do estoque mínimo!</td></tr>`
            }
          </tbody>
        </table>
        <h4 style="margin:16px 0 6px">Contas a Pagar / Duplicatas Extraídas (${d.accounts_payable.length})</h4>
        <table class="nfe-items-table">
          <thead><tr><th>Vencimento</th><th>NF-e</th><th>Fornecedor</th><th>Valor Boleto</th></tr></thead>
          <tbody>
            ${
              d.accounts_payable.length
                ? d.accounts_payable.map((p) => `<tr><td><strong>${esc(p.due_date)}</strong></td><td>#${esc(p.nfe_number)}</td><td>${esc(p.supplier_name)}</td><td><strong>${fmtMoney(p.amount)}</strong></td></tr>`).join("")
                : `<tr><td colspan="4">Sem boletos pendentes cadastrados.</td></tr>`
            }
          </tbody>
        </table>
      </div>
    `;
    if (res.auto_print) setTimeout(() => window.print(), 350);
    return;
  }

  if (ctype === "stock_list") {
    zone.innerHTML = `
      <div class="subcategories-sandbox">
        <h3 style="margin-bottom:10px">📍 Posição de Estoque & Prateleiras Encontradas</h3>
        <div class="list-stack">
          ${(res.items || [])
            .map(
              (it) => `
            <div class="family-row">
              <div>
                <div class="row-title">${esc(it.manufacturer_brand)} ${esc(it.manufacturer_code)} — ${esc(it.name)}</div>
                <div class="part-codes-grid" style="margin-top:4px">
                  <span class="code-chip">SKU: <strong>${esc(it.distributor_sku)}</strong></span>
                  <span class="shelf-badge">📍 Prateleira: ${esc(it.shelf_code)}</span>
                </div>
              </div>
              <div style="text-align:right">
                <div class="part-price">${fmtMoney(it.wholesale_price_brl)}</div>
                <span class="part-stock-pill">${it.stock_qty} ${esc(it.unit)}</span>
              </div>
            </div>`
            )
            .join("")}
        </div>
      </div>
    `;
    return;
  }

  if (ctype === "putaway_done" && res.putaway) {
    zone.innerHTML = `<div class="putaway-slip-card"><h3>✅ Nota XML Efetivada por Voz (+${res.putaway.total_units_added} unidades nas prateleiras)!</h3></div>`;
    return;
  }

  zone.innerHTML = "";
}

async function loadVoiceHistory() {
  const hist = await apiGet("/api/voice/history");
  const wrap = document.getElementById("voiceHistoryWrap");
  if (!wrap) return;
  const logs = hist.logs || [];
  wrap.innerHTML = logs.length
    ? logs
        .map(
          (l) => `
        <div class="shelf-mini-item" style="margin-bottom:6px">
          <div>🎙️ <strong>"${esc(l.transcript)}"</strong> → <span class="muted-text">${esc(l.spoken_reply)}</span></div>
          <span class="tag-cat">${esc(l.intent)}</span>
        </div>`
        )
        .join("")
    : `<p class="muted-text">Nenhum comando falado ainda nesta sessão. Clique no microfone azul ou em uma das sugestões acima!</p>`;
}

async function loadVoiceView() {
  await loadVoiceHistory();
}

function toggleMicrophoneListening() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    showToast("Seu navegador não suporta captura nativa de voz (use Google Chrome ou Microsoft Edge, ou digite na barra acima).");
    document.getElementById("voiceTranscriptInput")?.focus();
    return;
  }

  const orb = document.getElementById("btnVoiceMicOrb");
  const headline = document.getElementById("voiceListeningHeadline");

  if (voiceState.isListening && voiceState.recognition) {
    voiceState.recognition.stop();
    return;
  }

  const rec = new SpeechRec();
  rec.lang = "pt-BR";
  rec.interimResults = true;
  rec.maxAlternatives = 1;
  voiceState.recognition = rec;

  rec.onstart = () => {
    voiceState.isListening = true;
    orb.classList.add("listening");
    headline.textContent = "🔴 Ouvindo em Português... Pode falar o comando para o Olist/Tiny!";
  };

  rec.onresult = (event) => {
    let interim = "";
    let finalTxt = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const t = event.results[i][0].transcript;
      if (event.results[i].isFinal) finalTxt += t;
      else interim += t;
    }
    document.getElementById("voiceTranscriptInput").value = finalTxt || interim;
    if (finalTxt) {
      runVoiceCommandText(finalTxt);
    }
  };

  rec.onerror = () => {
    voiceState.isListening = false;
    orb.classList.remove("listening");
    headline.textContent = "Clique no Microfone e fale o que deseja executar";
  };

  rec.onend = () => {
    voiceState.isListening = false;
    orb.classList.remove("listening");
    headline.textContent = "Clique no Microfone e fale o que deseja executar";
  };

  rec.start();
}

function switchToVoiceTabAndListen(startMic = false) {
  const voiceTabBtn = document.querySelector('#mainModuleTabs .module-tab[data-view="voice"]');
  if (voiceTabBtn) voiceTabBtn.click();
  if (startMic) setTimeout(() => toggleMicrophoneListening(), 150);
}

function setupVoiceModuleListeners() {
  document.getElementById("btnVoiceMicOrb")?.addEventListener("click", toggleMicrophoneListening);
  document.getElementById("btnTopbarVoiceShortcut")?.addEventListener("click", () => switchToVoiceTabAndListen(true));

  window.addEventListener("keydown", (e) => {
    if (e.altKey && e.key.toLowerCase() === "v") {
      e.preventDefault();
      switchToVoiceTabAndListen(true);
    }
  });

  document.getElementById("voiceManualForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    runVoiceCommandText(document.getElementById("voiceTranscriptInput").value);
  });

  document.querySelectorAll("#voicePresetChips .chip").forEach((chip) => {
    chip.addEventListener("click", () => runVoiceCommandText(chip.dataset.cmd));
  });
}

// ============================================================================
// ETAPA 2 OPERACIONAL: TRIAGEM DE E-MAILS, WHATSAPP & CONTROLE CELULAR -> PC
// ============================================================================
function runStaticEmailScan(ov) {
  const mgrPhone = (ov.settings.whatsapp_manager_phone || "5511999999999").replace(/\D/g, "");
  const salesPhone = (ov.settings.whatsapp_sales_phone || "5511988888888").replace(/\D/g, "");
  if (!ov.emails.length) {
    ov.emails = [
      {
        id: 1,
        sender_name: "Financeiro Distribuidora Nacional",
        subject: "URGENTE: Vencimento Hoje Boleto NF-e #94821 (R$ 2.108,73)",
        snippet: "A parcela 001 vence na data de hoje. Evite bloqueio automático de faturamento.",
        received_at: "Hoje 08:12",
        category: "URGENT_MANAGEMENT",
        whatsapp_target: "GERENCIA",
        whatsapp_link: `https://wa.me/${mgrPhone}?text=${encodeURIComponent("🚨 *[URGENTE GERÊNCIA]* Boleto NF-e #94821 R$ 2.108,73 vence hoje!")}`,
        action_taken: "Encaminhado alerta prioritário para WhatsApp da Gerência.",
        recommended_followup: "Confirmar pagamento do boleto NF-e #94821 com o financeiro hoje.",
        followup_done: 0,
      },
      {
        id: 2,
        sender_name: "Oficina Mecânica Irmãos Silva",
        subject: "PEDIDO DE PEÇAS - Fiat Strada 2022 e Gol 1.6",
        snippet: "Preciso separar p/ motoboy retirar: 2 Filtros OC504, 1 Pastilha Strada Cobreq e 1 Pastilha Gol Bosch.",
        received_at: "Hoje 08:45",
        category: "ORDER_SALES",
        whatsapp_target: "EQUIPE_VENDAS",
        whatsapp_link: `https://wa.me/${salesPhone}?text=${encodeURIComponent("🟢 *[NOVO PEDIDO - VENDAS]* Oficina Irmãos Silva pediu: 2x OC504 + Pastilhas Strada/Gol!")}`,
        action_taken: "Encaminhado pedido para WhatsApp da Equipe de Vendas.",
        recommended_followup: "Confirmar faturamento do pedido da Oficina Irmãos Silva no PDV/Olist.",
        followup_done: 0,
      },
      {
        id: 3,
        sender_name: "Faturamento Cofap / Marelli",
        subject: "Envio Automático NF-e #94821 - Arquivo XML Anexo",
        snippet: "Segue anexo o arquivo XML autorizado pela SEFAZ para entrada no estoque.",
        received_at: "Hoje 09:05",
        category: "NFE_XML",
        whatsapp_target: "",
        whatsapp_link: "",
        action_taken: "Anexo XML extraído automaticamente para conferência de prateleiras.",
        recommended_followup: "Conferir mercadoria física e imprimir Romaneio de Guarda.",
        followup_done: 0,
      },
      {
        id: 4,
        sender_name: "Auto Elétrica Estrela",
        subject: "Cotação: 3 Baterias Moura 60Ah M60GD",
        snippet: "Conseguem preço de atacado para entrega hoje à tarde?",
        received_at: "Hoje 09:30",
        category: "ORDER_SALES",
        whatsapp_target: "EQUIPE_VENDAS",
        whatsapp_link: `https://wa.me/${salesPhone}?text=${encodeURIComponent("🟢 *[COTAÇÃO - VENDAS]* Auto Elétrica Estrela cotando 3 Baterias Moura 60Ah!")}`,
        action_taken: "Encaminhado para WhatsApp da Equipe de Vendas.",
        recommended_followup: "Enviar proposta das 3 baterias Moura pelo WhatsApp em até 30 min.",
        followup_done: 0,
      },
      {
        id: 5,
        sender_name: "Promoções Milionárias Online",
        subject: "GANHE PRÊMIO AGORA! Clique aqui sorteio criptomoeda",
        snippet: "Marketing lista fria automática.",
        received_at: "Hoje 09:41",
        category: "SPAM_DELETED",
        action_taken: "🗑️ Deletado automaticamente (Spam bloqueado).",
        recommended_followup: "",
        followup_done: 1,
      },
    ];
    saveOverlay(ov);
  }
  return buildStaticEmailOverview(ov, { urgent_mgr: 1, orders_sales: 2, xml_nfe: 1, spam_deleted: 1 });
}

function buildStaticEmailOverview(ov, scanCounts = null) {
  const recs = ov.emails
    .filter((e) => e.recommended_followup && !e.followup_done && e.category !== "SPAM_DELETED")
    .map((e) => ({
      email_id: e.id,
      priority: e.category === "URGENT_MANAGEMENT" ? "ALTA" : "MÉDIA",
      sector: e.whatsapp_target || "ESTOQUE",
      title: e.subject,
      recommendation: e.recommended_followup,
      whatsapp_link: e.whatsapp_link,
    }));
  return {
    scan_counts: scanCounts,
    emails: ov.emails.filter((e) => e.category !== "SPAM_DELETED"),
    spam_deleted_log: ov.emails.filter((e) => e.category === "SPAM_DELETED"),
    recommendations: recs,
    remote_jobs: [...ov.remoteJobs].reverse(),
  };
}

async function loadEmailMobileView() {
  const data = await apiGet("/api/ops/emails");
  renderEmailMobileOverview(data);
}

function renderEmailMobileOverview(data) {
  // 1. Fila de ordens remotas Celular -> PC
  const jobsWrap = document.getElementById("remotePcJobsWrap");
  const jobs = data.remote_jobs || [];
  jobsWrap.innerHTML = jobs.length
    ? `<div style="margin-top:8px">
        <div class="mech-spec-label" style="margin-bottom:6px">Últimas Ordens Enviadas do Celular para o Computador Central:</div>
        ${jobs
          .slice(0, 6)
          .map(
            (j) => `
          <div class="shelf-mini-item" style="margin-bottom:5px">
            <div>📱 <strong>"${esc(j.command_text)}"</strong> → <span class="muted-text">${esc(j.result_summary)}</span></div>
            <span class="part-stock-pill">${esc(j.status)}</span>
          </div>`
          )
          .join("")}
       </div>`
    : "";

  // 2. Recomendações de seguimento (Follow-up)
  const recWrap = document.getElementById("followupRecommendationsWrap");
  const recs = data.recommendations || [];
  recWrap.innerHTML = recs.length
    ? recs
        .map(
          (r) => `
        <div class="family-row" style="border-left:4px solid ${r.priority === "ALTA" ? "#dc2626" : "#2563eb"}">
          <div>
            <div class="part-codes-grid" style="margin-bottom:4px">
              <span class="shelf-badge">${esc(r.priority)} • SETOR: ${esc(r.sector)}</span>
            </div>
            <div class="row-title">${esc(r.title)}</div>
            <div class="row-subtitle">👉 <strong>Recomendação:</strong> ${esc(r.recommendation)}</div>
          </div>
          <div style="display:flex;gap:6px;flex-shrink:0;flex-wrap:wrap">
            ${r.whatsapp_link ? `<a href="${esc(r.whatsapp_link)}" target="_blank" class="btn btn-primary btn-sm">📲 Abrir no WhatsApp</a>` : ""}
            ${r.email_id ? `<button class="btn btn-outline btn-sm btn-done-followup" data-eid="${r.email_id}">✓ Concluído</button>` : ""}
          </div>
        </div>`
        )
        .join("")
    : `<p class="muted-text">Clique em <strong>"📬 Ler Caixa de E-mail Agora"</strong> acima para analisar todas as mensagens recebidas e gerar recomendações de acompanhamento!</p>`;

  recWrap.querySelectorAll(".btn-done-followup").forEach((b) => {
    b.addEventListener("click", async () => {
      await apiPost("/api/ops/followup-done", { email_id: Number(b.dataset.eid) });
      showToast("Processo marcado como acompanhado/concluído!");
      await loadEmailMobileView();
    });
  });

  // 3. E-mails Triados
  const badgeForCat = (cat) => {
    if (cat === "URGENT_MANAGEMENT") return `<span class="shelf-badge" style="background:#fee2e2;color:#991b1b;border-color:#fecaca">🔴 URGENTE → WHATS GERÊNCIA</span>`;
    if (cat === "ORDER_SALES") return `<span class="part-stock-pill">🟢 PEDIDO → WHATS EQUIPE VENDAS</span>`;
    if (cat === "NFE_XML") return `<span class="step-pill step-pill-blue">📄 NF-e XML → FILA ESTOQUE</span>`;
    return `<span class="tag-cat">INFORMATIVO</span>`;
  };

  const emails = data.emails || [];
  document.getElementById("triagedEmailsWrap").innerHTML = emails.length
    ? emails
        .map(
          (e) => `
        <div class="donor-item" style="flex-direction:column;align-items:stretch;gap:6px">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">
            ${badgeForCat(e.category)}
            <span class="muted-text">${esc(e.received_at)}</span>
          </div>
          <div class="row-title">${esc(e.subject)}</div>
          <div class="row-subtitle"><strong>De:</strong> ${esc(e.sender_name)} — ${esc(e.snippet)}</div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:4px;flex-wrap:wrap;gap:8px">
            <span class="muted-text" style="font-size:0.74rem">✅ ${esc(e.action_taken)}</span>
            ${e.whatsapp_link ? `<a href="${esc(e.whatsapp_link)}" target="_blank" class="btn btn-outline btn-sm">📲 Enviar p/ WhatsApp (${esc(e.whatsapp_target)})</a>` : ""}
          </div>
        </div>`
        )
        .join("")
    : `<p class="muted-text">Nenhuma mensagem triada ainda. Clique em Ler Caixa de E-mail Agora.</p>`;

  // 4. Spams Deletados
  const spams = data.spam_deleted_log || [];
  document.getElementById("deletedSpamWrap").innerHTML = spams.length
    ? spams
        .map(
          (s) => `
        <div class="shelf-mini-item">
          <div>
            <strong>${esc(s.subject)}</strong><br/>
            <span class="muted-text">Remetente bloqueado: ${esc(s.sender_name)} • ${esc(s.action_taken)}</span>
          </div>
          <span class="tag-cat">DELETADO</span>
        </div>`
        )
        .join("")
    : `<p class="muted-text">Caixa limpa — nenhum spam pendente.</p>`;
}

async function sendMobileOrderToPc(cmdText) {
  if (!cmdText || !cmdText.trim()) return;
  document.getElementById("mobileOrderInput").value = cmdText.trim();
  const res = await apiPost("/api/ops/mobile-order", {
    command_text: cmdText.trim(),
    origin_device: "CELULAR_REMOTO",
  });
  const fb = document.getElementById("mobileOrderFeedbackBox");
  fb.classList.remove("hidden");
  fb.innerHTML = `📱➡️💻 <strong>Servidor Central Respondeu:</strong> ${esc(res.spoken_reply)}`;
  speakPortuguese(res.spoken_reply);
  await loadEmailMobileView();
}

function startPcPrintJobPoller() {
  // Se esta aba estiver aberta no Computador Central (não em ?modo=celular), escuta ordens vindas do celular para acionar a impressora!
  const params = new URLSearchParams(window.location.search);
  if (params.get("modo") === "celular") {
    const tabBtn = document.querySelector('#mainModuleTabs .module-tab[data-view="emailmobile"]');
    if (tabBtn) tabBtn.click();
    return;
  }

  setInterval(async () => {
    try {
      if (staticStore.isStatic) return;
      const poll = await apiGet("/api/ops/pc-print-poll");
      for (const job of poll.jobs || []) {
        showToast(`📱 Ordem recebida do Celular: "${job.command_text}" — Imprimindo neste PC!`);
        const vTab = document.querySelector('#mainModuleTabs .module-tab[data-view="voice"]');
        if (vTab) vTab.click();
        if (job.payload && job.payload.cards_type) {
          renderVoiceResultCanvas({ ...job.payload, auto_print: true });
        }
      }
    } catch (_) {}
  }, 4500);
}

function setupEmailAndMobileListeners() {
  document.getElementById("btnScanEmailsNow")?.addEventListener("click", async () => {
    const res = await apiPost("/api/ops/emails/scan", {});
    renderEmailMobileOverview(res);
    const sc = res.scan_counts || {};
    const msg = `E-mails processados: ${sc.urgent_mgr || 0} urgentes para Gerência, ${sc.orders_sales || 0} pedidos para Vendas, ${sc.xml_nfe || 0} XMLs extraídos e ${sc.spam_deleted || 0} spams deletados!`;
    showToast(msg);
    speakPortuguese(msg);
  });

  document.getElementById("mobileCustomOrderForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    sendMobileOrderToPc(document.getElementById("mobileOrderInput").value);
  });

  document.querySelectorAll("#mobileQuickActionsGrid [data-mob-cmd]").forEach((btn) => {
    btn.addEventListener("click", () => sendMobileOrderToPc(btn.dataset.mobCmd));
  });

  document.getElementById("btnMobileVoiceOrder")?.addEventListener("click", () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      showToast("Use Chrome/Safari no celular para falar, ou toque nos botões rápidos abaixo!");
      return;
    }
    const rec = new SpeechRec();
    rec.lang = "pt-BR";
    rec.onstart = () => showToast("🔴 Fale no celular a ordem para o Computador Central...");
    rec.onresult = (ev) => {
      const txt = ev.results[0][0].transcript;
      sendMobileOrderToPc(txt);
    };
    rec.start();
  });
}

(async function init() {
  setupEventListeners();
  setupLayoutLab();
  setupWmsAndNfeModule();
  setupCommercialHubListeners();
  setupVoiceModuleListeners();
  setupEmailAndMobileListeners();
  await Promise.all([loadStats(), loadBrands(), refreshOutboxPill()]);
  startPcPrintJobPoller();
})();
