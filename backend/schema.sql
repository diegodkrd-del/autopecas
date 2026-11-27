-- ============================================================================
-- AutoEncyclo B2B - Enciclopédia de Veículos (2000–Atual) & Catálogo de Peças
-- Compatível com SQLite 3 (FTS5) e preparado para migração PostgreSQL
-- Suporte nativo a: Importação CSV/ERP, Herança entre Anos e Padrão TecDoc/Fraga
-- ============================================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;

-- 1. MONTADORAS / MARCAS
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fipe_code TEXT NOT NULL,
    vehicle_type TEXT NOT NULL DEFAULT 'cars', -- cars (inclui passeio, SUVs, picapes e utilitários leves)
    slug TEXT NOT NULL,
    name TEXT NOT NULL,
    display_name TEXT NOT NULL,
    logo_abbr TEXT NOT NULL,
    country TEXT DEFAULT '',
    is_popular INTEGER NOT NULL DEFAULT 0,
    tecdoc_mfr_id TEXT DEFAULT NULL,
    fraga_brand_code TEXT DEFAULT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(fipe_code, vehicle_type)
);

CREATE INDEX IF NOT EXISTS idx_brands_popular ON brands(vehicle_type, is_popular DESC, display_name ASC);
CREATE INDEX IF NOT EXISTS idx_brands_slug ON brands(slug);

-- 2. FAMÍLIAS DE MODELOS (Agrupamento inteligente: Gol, Strada, Onix, Hilux...)
CREATE TABLE IF NOT EXISTS model_families (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_id INTEGER NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    slug TEXT NOT NULL,
    name TEXT NOT NULL,
    body_category TEXT NOT NULL DEFAULT 'Passeio', -- Hatch, Sedan, SUV, Picape, Utilitário, Minivan, Esportivo
    min_year INTEGER DEFAULT NULL,
    max_year INTEGER DEFAULT NULL,
    versions_count INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(brand_id, slug)
);

CREATE INDEX IF NOT EXISTS idx_families_brand ON model_families(brand_id, name ASC);

-- 3. VERSÕES E ANOS DE VEÍCULOS (Todos os veículos >= 2000)
CREATE TABLE IF NOT EXISTS vehicle_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_id INTEGER NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    family_id INTEGER NOT NULL REFERENCES model_families(id) ON DELETE CASCADE,
    fipe_code TEXT NOT NULL,
    fipe_model_id TEXT DEFAULT '',
    raw_model_name TEXT NOT NULL,
    version_name TEXT NOT NULL,
    model_year INTEGER NOT NULL CHECK (model_year >= 1980),
    fuel TEXT NOT NULL DEFAULT 'Flex',
    displacement TEXT DEFAULT '',       -- Ex: 1.0, 1.3, 1.4, 1.6, 2.0, 2.8
    valves TEXT DEFAULT '',             -- Ex: 8V, 12V, 16V, 24V
    aspiration TEXT DEFAULT 'Aspirado', -- Aspirado | Turbo | Biturbo | Elétrico
    engine_family TEXT DEFAULT '',      -- Ex: Fire, Firefly, EA111, EA211, Família I, CSS Prime
    power_hp TEXT DEFAULT '',
    transmission TEXT DEFAULT 'Manual', -- Manual | Automático | CVT | Automatizado
    body_type TEXT DEFAULT 'Passeio',
    mechanical_specs_json TEXT NOT NULL DEFAULT '{}', -- Direção, freios, suspensão, tração, torque, tanque, ABS, A/C
    fipe_price_brl REAL DEFAULT NULL,
    reference_month TEXT DEFAULT '',
    tecdoc_ktype TEXT DEFAULT NULL,     -- Conector TecDoc K-Type
    fraga_vehicle_id TEXT DEFAULT NULL, -- Conector Catálogo Fraga
    source TEXT NOT NULL DEFAULT 'FIPE_OFFICIAL',
    sync_batch_year INTEGER DEFAULT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(brand_id, fipe_code, raw_model_name, model_year, fuel)
);

CREATE INDEX IF NOT EXISTS idx_versions_family_year ON vehicle_versions(family_id, model_year DESC);
CREATE INDEX IF NOT EXISTS idx_versions_brand_year ON vehicle_versions(brand_id, model_year DESC);
CREATE INDEX IF NOT EXISTS idx_versions_fipe ON vehicle_versions(fipe_code);
CREATE INDEX IF NOT EXISTS idx_versions_engine ON vehicle_versions(displacement, valves, fuel);
CREATE INDEX IF NOT EXISTS idx_versions_tecdoc ON vehicle_versions(tecdoc_ktype);

-- 4. DIVISÕES / SISTEMAS TRADICIONAIS DO VEÍCULO (Sandbox 04)
CREATE TABLE IF NOT EXISTS part_systems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    short_desc TEXT NOT NULL,
    icon_name TEXT NOT NULL,
    accent_color TEXT NOT NULL DEFAULT '#2563EB',
    display_order INTEGER NOT NULL DEFAULT 0,
    tecdoc_assembly_group TEXT DEFAULT NULL
);

-- 5. SUBCATEGORIAS / TIPOS DE PEÇAS TRADICIONAIS (78 grupos padrão de distribuidora)
CREATE TABLE IF NOT EXISTS part_subcategories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    system_id INTEGER NOT NULL REFERENCES part_systems(id) ON DELETE CASCADE,
    code TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    typical_positions TEXT DEFAULT 'Unico',
    replacement_interval_km TEXT DEFAULT '',
    display_order INTEGER NOT NULL DEFAULT 0,
    tecdoc_generic_article_id TEXT DEFAULT NULL,
    fraga_group_code TEXT DEFAULT NULL
);

CREATE INDEX IF NOT EXISTS idx_subcat_system ON part_subcategories(system_id, display_order ASC);

-- 6. CATÁLOGO MESTRE DE PEÇAS (SKUs do Distribuidor + OEM + Especificações)
CREATE TABLE IF NOT EXISTS parts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subcategory_id INTEGER NOT NULL REFERENCES part_subcategories(id) ON DELETE RESTRICT,
    distributor_sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    manufacturer_brand TEXT NOT NULL,   -- Cofap, Nakata, Bosch, Mahle, Cobreq, SKF, NGK, Luk...
    manufacturer_code TEXT NOT NULL,    -- Ex: GP30119, N-254, 0986BB0895
    oem_code TEXT DEFAULT '',           -- Código Original da Montadora
    ean_gtin TEXT DEFAULT '',
    unit TEXT NOT NULL DEFAULT 'UN',    -- UN, PAR, JOGO, KIT, LT
    specs_json TEXT NOT NULL DEFAULT '{}',
    wholesale_price_brl REAL DEFAULT NULL,
    stock_qty INTEGER NOT NULL DEFAULT 0,
    tecdoc_article_id TEXT DEFAULT NULL,
    fraga_part_id TEXT DEFAULT NULL,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_parts_subcat ON parts(subcategory_id);
CREATE INDEX IF NOT EXISTS idx_parts_oem ON parts(oem_code);
CREATE INDEX IF NOT EXISTS idx_parts_mfr_code ON parts(manufacturer_code);

-- 7. REFERÊNCIAS CRUZADAS (Cross-Reference: OEM + Concorrentes + TecDoc + Fraga)
CREATE TABLE IF NOT EXISTS part_cross_refs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_id INTEGER NOT NULL REFERENCES parts(id) ON DELETE CASCADE,
    ref_type TEXT NOT NULL DEFAULT 'EQUIVALENT', -- OEM | EQUIVALENT | TECDOC | FRAGA
    brand_name TEXT NOT NULL,
    ref_code TEXT NOT NULL,
    UNIQUE(part_id, brand_name, ref_code)
);

CREATE INDEX IF NOT EXISTS idx_cross_refs_code ON part_cross_refs(ref_code);

-- 8. MATRIZ DE APLICAÇÃO N:N (Vínculo Peça <-> Veículo/Ano/Versão + Herança)
CREATE TABLE IF NOT EXISTS part_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_id INTEGER NOT NULL REFERENCES parts(id) ON DELETE CASCADE,
    vehicle_version_id INTEGER NOT NULL REFERENCES vehicle_versions(id) ON DELETE CASCADE,
    position TEXT NOT NULL DEFAULT 'Padrão', -- Dianteiro, Traseiro, Direito, Esquerdo, Ambos, Motor
    application_notes TEXT DEFAULT '',       -- Ex: Disco ventilado 256mm / Com ABS
    verified INTEGER NOT NULL DEFAULT 1,
    inherited_from_version_id INTEGER DEFAULT NULL REFERENCES vehicle_versions(id) ON DELETE SET NULL,
    source TEXT NOT NULL DEFAULT 'MANUAL',   -- MANUAL | CSV_IMPORT | YEAR_INHERITANCE | TECDOC_SYNC | FRAGA_SYNC | ENGINE_RULE
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(part_id, vehicle_version_id, position)
);

CREATE INDEX IF NOT EXISTS idx_app_vehicle ON part_applications(vehicle_version_id);
CREATE INDEX IF NOT EXISTS idx_app_part ON part_applications(part_id);

-- 9. HISTÓRICO DE ATUALIZAÇÕES ANUAIS & IMPORTAÇÕES
CREATE TABLE IF NOT EXISTS sync_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sync_type TEXT NOT NULL, -- INITIAL_SEED | ANNUAL_VEHICLE_SYNC | CSV_PARTS_IMPORT | YEAR_INHERITANCE | TECDOC_FRAGA_IMPORT
    started_at TEXT NOT NULL DEFAULT (datetime('now')),
    finished_at TEXT DEFAULT NULL,
    vehicles_added INTEGER NOT NULL DEFAULT 0,
    vehicles_updated INTEGER NOT NULL DEFAULT 0,
    parts_added INTEGER NOT NULL DEFAULT 0,
    applications_added INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'RUNNING',
    summary TEXT DEFAULT ''
);

-- 10. ÍNDICE DE BUSCA INSTANTÂNEA GLOBAL (Ctrl+K Omnibox via SQLite FTS5)
CREATE VIRTUAL TABLE IF NOT EXISTS global_search_fts USING fts5(
    entity_type,   -- 'vehicle_family' | 'part'
    entity_id UNINDEXED,
    title,
    subtitle,
    keywords,
    tokenize = 'unicode61 remove_diacritics 2'
);
