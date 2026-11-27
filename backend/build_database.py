"""
Pipeline ETL Local de Alta Performance:
Constrói o banco de dados principal `data/autoencyclo.sqlite` a partir da base oficial FIPE + Fichas Técnicas,
filtrando todos os Carros de Passeio, SUVs, Picapes e Utilitários Leves com ano_modelo >= 2000 (2000 até 2027),
agrupando famílias de modelos de forma inteligente, enriquecendo especificações mecânicas de autopeças
(direção, freios, suspensão, câmbio, motorização, potência), carregando os 10 Sistemas / 78 Subcategorias
e populando o índice FTS5 de busca instantânea.
"""
import json
import os
import re
import sqlite3
import time
import unicodedata

from seed_taxonomy import seed_taxonomy_and_demo_parts

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(BASE_DIR, "backend", "schema.sql")
RAW_DB_PATH = os.path.join(BASE_DIR, "data", "raw", "source_veiculos.sqlite")
TARGET_DB_PATH = os.path.join(BASE_DIR, "data", "autoencyclo.sqlite")

BRAND_CLEAN_NAMES = {
    "gm - chevrolet": ("Chevrolet", "GM", "EUA/Brasil", 1, "TD-18", "FRG-GM"),
    "vw - volkswagen": ("Volkswagen", "VW", "Alemanha/Brasil", 1, "TD-121", "FRG-VW"),
    "fiat": ("Fiat", "FIAT", "Itália/Brasil", 1, "TD-35", "FRG-FIA"),
    "ford": ("Ford", "FORD", "EUA/Brasil", 1, "TD-36", "FRG-FOR"),
    "toyota": ("Toyota", "TOY", "Japão/Brasil", 1, "TD-111", "FRG-TOY"),
    "hyundai": ("Hyundai", "HYU", "Coreia/Brasil", 1, "TD-183", "FRG-HYU"),
    "jeep": ("Jeep", "JEEP", "EUA/Brasil", 1, "TD-882", "FRG-JEP"),
    "renault": ("Renault", "REN", "França/Brasil", 1, "TD-93", "FRG-REN"),
    "honda": ("Honda", "HON", "Japão/Brasil", 1, "TD-45", "FRG-HON"),
    "nissan": ("Nissan", "NIS", "Japão/Brasil", 1, "TD-80", "FRG-NIS"),
    "peugeot": ("Peugeot", "PEU", "França/Brasil", 1, "TD-88", "FRG-PEU"),
    "citroën": ("Citroën", "CIT", "França/Brasil", 1, "TD-21", "FRG-CIT"),
    "citroen": ("Citroën", "CIT", "França/Brasil", 1, "TD-21", "FRG-CIT"),
    "mitsubishi": ("Mitsubishi", "MIT", "Japão/Brasil", 1, "TD-77", "FRG-MIT"),
    "caoa chery": ("CAOA Chery", "CHERY", "China/Brasil", 1, "TD-4410", "FRG-CHY"),
    "caoa chery/chery": ("CAOA Chery", "CHERY", "China/Brasil", 1, "TD-4410", "FRG-CHY"),
    "byd": ("BYD", "BYD", "China/Brasil", 1, "TD-4950", "FRG-BYD"),
    "gwm": ("GWM", "GWM", "China/Brasil", 1, "TD-4980", "FRG-GWM"),
    "kia motors": ("Kia", "KIA", "Coreia", 1, "TD-184", "FRG-KIA"),
    "mercedes-benz": ("Mercedes-Benz", "MB", "Alemanha", 1, "TD-74", "FRG-MBB"),
    "bmw": ("BMW", "BMW", "Alemanha", 1, "TD-16", "FRG-BMW"),
    "audi": ("Audi", "AUDI", "Alemanha", 1, "TD-5", "FRG-AUD"),
    "ram": ("RAM", "RAM", "EUA", 1, "TD-4210", "FRG-RAM"),
    "volvo": ("Volvo", "VOL", "Suécia", 0, "TD-120", "FRG-VOL"),
    "land rover": ("Land Rover", "LR", "Reino Unido", 0, "TD-1820", "FRG-LRO"),
    "iveco": ("Iveco", "IVE", "Itália/Brasil", 0, "TD-55", "FRG-IVE"),
    "suzuki": ("Suzuki", "SUZ", "Japão", 0, "TD-109", "FRG-SUZ"),
    "subaru": ("Subaru", "SUB", "Japão", 0, "TD-107", "FRG-SUB"),
    "jac": ("JAC Motors", "JAC", "China", 0, "TD-4600", "FRG-JAC"),
    "troller": ("Troller", "TRL", "Brasil", 0, "TD-9901", "FRG-TRL"),
    "porsche": ("Porsche", "POR", "Alemanha", 0, "TD-92", "FRG-POR"),
    "mini": ("MINI", "MINI", "Reino Unido", 0, "TD-1523", "FRG-MIN"),
    "dodge": ("Dodge", "DOD", "EUA", 0, "TD-29", "FRG-DOD"),
    "chrysler": ("Chrysler", "CHR", "EUA", 0, "TD-20", "FRG-CHR"),
    # Motos & Pesados líderes
    "yamaha": ("Yamaha", "YAM", "Japão/Brasil", 1, "TD-M02", "FRG-YAM"),
    "kawasaki": ("Kawasaki", "KAW", "Japão/Brasil", 1, "TD-M03", "FRG-KAW"),
    "triumph": ("Triumph", "TRI", "Reino Unido/Brasil", 1, "TD-M04", "FRG-TRI"),
    "royal enfield": ("Royal Enfield", "RE", "Índia/Brasil", 1, "TD-M05", "FRG-ROY"),
    "bajaj": ("Bajaj", "BAJ", "Índia/Brasil", 1, "TD-M06", "FRG-BAJ"),
    "shineray": ("Shineray", "SHI", "China/Brasil", 1, "TD-M07", "FRG-SHI"),
    "dafra": ("Dafra", "DAF", "Brasil", 1, "TD-M08", "FRG-DFR"),
    "haojue": ("Haojue", "HAO", "China/Brasil", 1, "TD-M09", "FRG-HAO"),
    "harley-davidson": ("Harley-Davidson", "HD", "EUA/Brasil", 1, "TD-M10", "FRG-HLD"),
    "ducati": ("Ducati", "DUC", "Itália", 1, "TD-M11", "FRG-DUC"),
    "ktm": ("KTM", "KTM", "Áustria", 1, "TD-M12", "FRG-KTM"),
    "mottu": ("Mottu", "MOT", "Brasil", 1, "TD-M13", "FRG-MTU"),
    "scania": ("Scania", "SCA", "Suécia/Brasil", 1, "TD-T01", "FRG-SCA"),
    "daf": ("DAF Caminhões", "DAF", "Holanda/Brasil", 1, "TD-T02", "FRG-DAF"),
    "man": ("MAN / VW Caminhões", "MAN", "Alemanha/Brasil", 1, "TD-T03", "FRG-MAN"),
    "agrale": ("Agrale", "AGR", "Brasil", 1, "TD-T04", "FRG-AGR"),
    "sinotruk": ("Sinotruk", "SIN", "China", 0, "TD-T05", "FRG-SIN"),
}

POPULAR_BY_SEGMENT = {
    "cars": {"gm - chevrolet", "vw - volkswagen", "fiat", "ford", "toyota", "hyundai", "jeep", "renault", "honda", "nissan", "peugeot", "citroën", "citroen", "mitsubishi", "caoa chery", "caoa chery/chery", "byd", "gwm", "kia motors", "mercedes-benz", "bmw", "audi", "ram"},
    "motorcycles": {"honda", "yamaha", "suzuki", "bmw", "kawasaki", "triumph", "royal enfield", "bajaj", "shineray", "haojue", "dafra", "harley-davidson", "ducati", "ktm", "mottu"},
    "trucks": {"mercedes-benz", "vw - volkswagen", "volvo", "scania", "iveco", "ford", "daf", "man", "agrale", "hyundai", "sinotruk"},
}

TIPO_MAP = {"carro": "cars", "moto": "motorcycles", "caminhao": "trucks"}

COMPOUND_FAMILIES = {
    "corolla cross", "grand siena", "grand vitara", "grand livina", "grand cherokee",
    "grand santa", "santa fe", "vera cruz", "land cruiser", "hilux sw4", "etios cross",
    "xsara picasso", "c3 picasso", "c3 aircross", "c4 pallas", "c4 lounge", "c4 cactus",
    "c4 picasso", "grand c4", "207 sw", "206 sw", "307 sw", "pajero tr4", "pajero sport",
    "pajero full", "pajero dakar", "pajero io", "l200 triton", "l200 outdoor", "l200 savana",
    "eclipse cross", "outlander sport", "gol", "novo gol", "fox", "crossfox", "spacefox",
    "space cross", "polo sedan", "classic", "corsa classic", "corsa sedan", "corsa wagon",
    "corsa pick-up", "celta", "prisma", "onix plus", "s10", "trailblazer", "monte carlo",
    "tiggo 2", "tiggo 3x", "tiggo 5x", "tiggo 7", "tiggo 8", "arrizo 5", "arrizo 6",
    "dolphin mini", "dolphin plus", "song plus", "song pro", "yuan plus", "yuan pro", "tan ev", "han ev", "shark",
    "haval h6", "ora 03", "tank 300", "poer", "range rover", "discovery sport", "defender",
    "serie 1", "serie 2", "serie 3", "serie 4", "serie 5", "serie 7", "classe a", "classe b", "classe c", "classe e",
    "sprinter", "master", "ducato", "daily", "boxer", "jumper", "jumpy", "expert", "scudo", "transit", "kangoo", "partner", "berlingo", "fiorino",
    "ford ka", "ka+", "ka sedan", "fiesta sedan", "focus sedan", "ecosport", "f-250", "f-150", "maverick", "bronco sport", "territory",
    "hb20s", "hb20x", "ix35", "hr", "bongo",
}

PICKUP_KEYWORDS = {"strada", "toro", "saveiro", "hilux", "s10", "ranger", "amarok", "montana", "oroch", "l200", "frontier", "rampage", "maverick", "f-250", "f-150", "ram ", "2500", "1500", "3500", "dakota", "courier", "hoggar", "pampa", "shark", "poer", "gladiator"}
UTILITY_KEYWORDS = {"fiorino", "kangoo", "partner", "berlingo", "doblo", "ducato", "master", "sprinter", "boxer", "jumper", "jumpy", "expert", "scudo", "transit", "daily", "hr ", "bongo", "kombi", "town", "effa", "topic", "besta"}
SUV_KEYWORDS = {"compass", "renegade", "commander", "creta", "tracker", "t-cross", "nivus", "taos", "tiguan", "touareg", "ecosport", "duster", "captur", "kardian", "kicks", "hr-v", "cr-v", "wr-v", "zr-v", "corolla cross", "sw4", "rav4", "pajero", "outlander", "asx", "eclipse cross", "tiggo", "haval", "song", "yuan", "tan ", "pulse", "fastback", "2008", "3008", "5008", "c4 cactus", "aircross", "tucson", "ix35", "santa fe", "sportage", "sorento", "xc40", "xc60", "xc90", "q3", "q5", "q7", "q8", "x1", "x2", "x3", "x4", "x5", "x6", "gla", "glb", "glc", "gle", "cayenne", "macan", "troller", "jimny", "vitara", "trailblazer", "equinox", "blazer", "bronco", "territory", "edge"}
SEDAN_KEYWORDS = {"corolla", "civic", "city", "virtus", "voyage", "siena", "grand siena", "cronos", "prisma", "onix plus", "cobalt", "cruze", "vectra", "astra sedan", "classic", "logan", "fluence", "sentra", "versa", "etios sedan", "yaris sedan", "hb20s", "elantra", "azera", "cerato", "jetta", "passat", "santana", "bora", "fusion", "ka sedan", "fiesta sedan", "focus sedan", "arrizo", "seal", "king", "a3 sedan", "a4", "a5", "a6", "320i", "328i", "330i", "c180", "c200", "c250", "c300", "accord", "camry", "linea", "marea", "c4 pallas", "c4 lounge", "408", "passion"}


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    norm = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    return norm or "item"


def extract_family_name(raw_model: str, primeiro_nome: str, primeiro_segundo: str) -> str:
    clean = (raw_model or "").strip()
    if not clean:
        return "Outros"

    low = clean.lower()
    # Normalizações clássicas da FIPE
    if low.startswith("novo gol "):
        return "Gol"
    if low.startswith("novo uno "):
        return "Uno"
    if low.startswith("novo palio "):
        return "Palio"
    if low.startswith("nova strada ") or low.startswith("strada "):
        return "Strada"
    if low.startswith("nova saveiro ") or low.startswith("saveiro "):
        return "Saveiro"
    if low.startswith("nova s10 ") or low.startswith("s10 "):
        return "S10"

    # Verificar compostos conhecidos
    ps_low = (primeiro_segundo or "").strip().lower()
    if ps_low in COMPOUND_FAMILIES:
        return primeiro_segundo.strip()

    tokens = clean.split()
    if len(tokens) >= 2:
        two = f"{tokens[0]} {tokens[1]}".lower()
        if two in COMPOUND_FAMILIES:
            return f"{tokens[0]} {tokens[1]}"
        # Ex: BMW 320i -> Série 3 / Mercedes C-180 -> Classe C? Manter primeiro token claro (ex: 320i, C-180) ou composto numérico curto
        if tokens[0].lower() in {"grand", "novo", "nova", "new", "serie", "série", "classe", "range", "land", "santa", "monte"}:
            return f"{tokens[0]} {tokens[1]}"

    base = (primeiro_nome or tokens[0]).strip()
    # Limpar sufixos colados de motor caso existam
    base = re.sub(r"\d+\.\d+.*$", "", base).strip(" -/") or tokens[0]
    return base


def detect_body_category(raw_model: str, family_name: str, v_type: str = "cars") -> str:
    txt = f"{family_name} {raw_model}".lower()
    if v_type == "motorcycles":
        if any(k in txt for k in ("biz", "pcx", "nmax", "burgman", "elite", "neo", "lead", "adv", "scooter", "vespa", "citycom")):
            return "Scooter / CUB"
        if any(k in txt for k in ("bros", "xre", "lander", "crosser", "tornado", "tenere", "ténéré", "sahara", "versys", "tiger", "gs ", "v-strom", "himalayan", "crf")):
            return "Trail / Big Trail"
        if any(k in txt for k in ("cbr", "yzf", "r3", "r1", "r6", "ninja", "s1000rr", "panigale", "gsx-r", "hayabusa")):
            return "Esportiva"
        return "Street / Naked"
    if v_type == "trucks":
        if any(k in txt for k in ("onibus", "ônibus", "micro", "of-", "oh-", "o-500", "volare", "mascarello", "marcopolo", "apache", "bus")):
            return "Ônibus / Chassi"
        if any(k in txt for k in ("accelo", "delivery", "daily", "hr ", "bongo", "cargo 8", "cargo 7", "710", "815", "915", "sprinter", "master", "ducato")):
            return "VUC / Leve"
        return "Caminhão Pesado"
    for k in PICKUP_KEYWORDS:
        if k in txt:
            return "Picape"
    for k in UTILITY_KEYWORDS:
        if k in txt:
            return "Utilitário"
    for k in SUV_KEYWORDS:
        if k in txt:
            return "SUV"
    for k in SEDAN_KEYWORDS:
        if k in txt:
            return "Sedan"
    if "sw " in txt or "weekend" in txt or "parati" in txt or "wagon" in txt or "spacefox" in txt:
        return "Station Wagon"
    return "Hatch / Passeio"


RE_DISP = re.compile(r"\b([0-6]\.[0-9])\b")
RE_VALVES = re.compile(r"\b(8v|10v|12v|16v|20v|24v|32v)\b", re.IGNORECASE)
RE_HP = re.compile(r"\b(\d{2,4})\s*cv\b", re.IGNORECASE)


def parse_tech_from_name(raw_model: str, fuel: str, ficha: dict | None) -> dict:
    txt = raw_model or ""
    low = txt.lower()

    m_disp = RE_DISP.search(txt)
    disp = m_disp.group(1) if m_disp else ""
    if not disp and ficha and ficha.get("motorizacao"):
        m2 = RE_DISP.search(str(ficha["motorizacao"]))
        if m2:
            disp = m2.group(1)

    m_valves = RE_VALVES.search(txt)
    valves = m_valves.group(1).upper() if m_valves else ""

    # Aspiração
    if "biturbo" in low or "bi-turbo" in low:
        aspiration = "Biturbo"
    elif any(k in low for k in ("turbo", "tsi", "tfsi", "tb ", "t200", "t270", "tdi", "cdti", "thp", "ecoboost", "tgdi")):
        aspiration = "Turbo"
    elif "elétrico" in (fuel or "").lower() or "eletrico" in low or " ev" in low or low.endswith("ev"):
        aspiration = "Elétrico"
    else:
        aspiration = "Aspirado"

    # Câmbio
    ficha_cambio = str(ficha.get("cambio") or "") if ficha else ""
    comb_cambio = f"{low} {ficha_cambio.lower()}"
    if "cvt" in comb_cambio:
        transmission = "CVT"
    elif any(k in comb_cambio for k in ("dual", "dualogic", "i-motion", "imotion", "easyr", "easy-r", "g-sr", "powershift", "dsg", "s-tronic", "pdK", "automatizado")):
        transmission = "Automatizado"
    elif any(k in comb_cambio for k in ("aut.", "aut ", "(aut)", "automático", "automatico", "tiptronic", "at6", "at8", "at9", "step", "hydramatic")):
        transmission = "Automático"
    else:
        transmission = "Manual"

    # Família de motor conhecida
    engine_family = ""
    for ef_key, ef_label in [
        ("firefly", "Firefly"),
        ("fire", "Fire"),
        ("etork", "E.torQ"),
        ("e.torq", "E.torQ"),
        ("t200", "GSE T200 Turbo"),
        ("t270", "GSE T270 Turbo"),
        ("msi", "EA211 MSI"),
        ("tsi", "EA211 / EA888 TSI"),
        ("mpi", "EA211 MPI"),
        ("ea111", "EA111"),
        ("vht", "EA111 VHT"),
        ("ap ", "AP"),
        ("spe/4", "SPE/4"),
        ("econoflex", "Econo.Flex"),
        ("flexpower", "FlexPower"),
        ("ecotec", "Ecotec"),
        ("roc", "Zetec Rocam"),
        ("rocam", "Zetec Rocam"),
        ("sigma", "Sigma"),
        ("duratec", "Duratec"),
        ("dragon", "Dragon 3cc"),
        ("sce", "SCe"),
        ("tce", "TCe Turbo"),
        ("k4m", "K4M 16V"),
        ("i-vtec", "i-VTEC"),
        ("vvt-i", "Dual VVT-i"),
        ("d-4d", "D-4D Diesel"),
        ("multijet", "MultiJet Diesel"),
        ("thp", "THP Turbo"),
        ("puretech", "PureTech"),
    ]:
        if ef_key in low:
            engine_family = ef_label
            break

    # Potência
    power_hp = ""
    if ficha and ficha.get("potencia_cv"):
        power_hp = str(ficha["potencia_cv"]).strip()
    else:
        m_hp = RE_HP.search(txt)
        if m_hp:
            power_hp = f"{m_hp.group(1)} cv"

    # Normalizar combustível
    f_low = (fuel or "").lower()
    if "flex" in low or ("álcool" in f_low and disp and int(raw_model[:0] or "0") == 0):
        pass
    norm_fuel = fuel or "Gasolina"
    if "flex" in low or "econoflex" in low or "flexpower" in low or "total flex" in low or "bi-comb" in low:
        norm_fuel = "Flex"
    elif "híbrido" in f_low or "hybrid" in low or "hev" in low or "phev" in low or "dmi" in low or "dm-i" in low:
        norm_fuel = "Híbrido"
    elif "elétrico" in f_low or "eletrico" in f_low or " ev" in low:
        norm_fuel = "Elétrico"
    elif "diesel" in f_low or "tdi" in low or "d-4d" in low:
        norm_fuel = "Diesel"

    mech = {}
    if ficha:
        for k, label in [
            ("direcao", "direcao"),
            ("freios_dianteiros", "freios_dianteiros"),
            ("freios_traseiros", "freios_traseiros"),
            ("suspensao_dianteira", "suspensao_dianteira"),
            ("suspensao_traseira", "suspensao_traseira"),
            ("torque_kgf_m", "torque_kgfm"),
            ("tracao", "tracao"),
            ("tanque_l", "tanque_litros"),
            ("entre_eixos_mm", "entre_eixos_mm"),
            ("peso_kg", "peso_kg"),
        ]:
            val = ficha.get(k)
            if val is not None and str(val).strip() != "":
                mech[label] = val
        if ficha.get("freios_abs") is not None:
            mech["freios_abs"] = bool(ficha["freios_abs"])
        if ficha.get("ar_condicionado") is not None:
            mech["ar_condicionado"] = bool(ficha["ar_condicionado"])
        if ficha.get("direcao_eletrica") and "direcao" not in mech:
            mech["direcao"] = "Elétrica"
        elif ficha.get("direcao_hidraulica") and "direcao" not in mech:
            mech["direcao"] = "Hidráulica"

    return {
        "displacement": disp,
        "valves": valves,
        "aspiration": aspiration,
        "engine_family": engine_family,
        "power_hp": power_hp,
        "transmission": transmission,
        "fuel": norm_fuel,
        "mech_json": json.dumps(mech, ensure_ascii=False),
    }


def build_database() -> None:
    import gzip
    import shutil

    t0 = time.time()
    os.makedirs(os.path.dirname(TARGET_DB_PATH), exist_ok=True)
    gz_path = os.path.join(BASE_DIR, "data", "raw", "veiculos.sqlite.gz")
    if not os.path.exists(RAW_DB_PATH) and os.path.exists(gz_path):
        print("[PREP] Descompactando veiculos.sqlite.gz temporariamente...")
        with gzip.open(gz_path, "rb") as fi, open(RAW_DB_PATH, "wb") as fo:
            shutil.copyfileobj(fi, fo, length=1024 * 1024)

    tmp_target = TARGET_DB_PATH + ".tmp"
    if os.path.exists(tmp_target):
        os.remove(tmp_target)

    conn = sqlite3.connect(tmp_target)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO sync_logs (sync_type, status, summary) VALUES ('INITIAL_SEED', 'RUNNING', 'Carga 100% Frota Nacional (Carros + Picapes + Motos + Caminhões 1981–2027)')"
    )
    sync_id = cur.lastrowid
    conn.commit()

    src = sqlite3.connect(RAW_DB_PATH)
    src.row_factory = sqlite3.Row

    print("[1/5] Carregando fichas técnicas mecânicas de fábrica (Carros + Motos)...")
    fichas_by_fipe_year = {}
    fichas_by_fipe_any = {}
    for row in src.execute(
        """
        SELECT codigo_fipe, ano_modelo, motorizacao, potencia_cv, torque_kgf_m, cambio,
               direcao, direcao_eletrica, direcao_hidraulica, freios_dianteiros, freios_traseiros,
               suspensao_dianteira, suspensao_traseira, tracao, tanque_l, entre_eixos_mm, peso_kg,
               freios_abs, ar_condicionado
        FROM fichas
        WHERE codigo_fipe IS NOT NULL
        """
    ):
        d = dict(row)
        cf = d["codigo_fipe"].strip()
        yr = d["ano_modelo"]
        fichas_by_fipe_year[(cf, yr)] = d
        if cf not in fichas_by_fipe_any or d.get("suspensao_dianteira"):
            fichas_by_fipe_any[cf] = d
    print(f"  -> {len(fichas_by_fipe_year):,} fichas ano-específicas mapeadas.")

    print("[2/5] Carregando 100% das marcas oficiais (Carros, Picapes, Motos e Caminhões/Ônibus)...")
    src_brands = src.execute(
        """
        SELECT DISTINCT ma.codigo_marca, ma.marca, ma.tipo_veiculo, ma.slug
        FROM marcas ma
        JOIN modelos mo ON mo.codigo_marca = ma.codigo_marca AND mo.tipo_veiculo = ma.tipo_veiculo
        JOIN precos pr ON pr.codigo_modelo = mo.codigo_modelo
        WHERE pr.ano_modelo >= 1980 AND pr.ano_modelo <= 2030
        ORDER BY ma.tipo_veiculo, ma.marca ASC
        """
    ).fetchall()

    brand_id_map = {}
    for b in src_brands:
        raw_name = b["marca"].strip()
        v_type = TIPO_MAP.get(b["tipo_veiculo"], "cars")
        key = raw_name.lower()
        if key in BRAND_CLEAN_NAMES:
            disp_name, abbr, country, _, td_id, fr_code = BRAND_CLEAN_NAMES[key]
        else:
            disp_name = raw_name
            abbr = re.sub(r"[^A-Z0-9]", "", raw_name.upper())[:4] or raw_name[:3].upper()
            country = ""
            td_id = None
            fr_code = None

        popular = 1 if key in POPULAR_BY_SEGMENT.get(v_type, set()) else 0
        slug = b["slug"] or slugify(disp_name)
        cur.execute(
            """
            INSERT INTO brands (fipe_code, vehicle_type, slug, name, display_name, logo_abbr, country, is_popular, tecdoc_mfr_id, fraga_brand_code)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (str(b["codigo_marca"]), v_type, slug, raw_name, disp_name, abbr, country, popular, td_id, fr_code),
        )
        brand_id_map[(b["codigo_marca"], b["tipo_veiculo"])] = (cur.lastrowid, disp_name, v_type)

    conn.commit()
    print(f"  -> {len(brand_id_map)} divisões de montadoras inseridas (Carros + Motos + Pesados).")

    print("[3/5] Extraindo e desduplicando 100% dos modelos, versões e anos (1981 a 2027)...")
    rows = src.execute(
        """
        WITH latest_prices AS (
            SELECT
                codigo_modelo,
                ano_modelo,
                combustivel,
                valor,
                referencia,
                ROW_NUMBER() OVER (
                    PARTITION BY codigo_modelo, ano_modelo, combustivel
                    ORDER BY referencia DESC
                ) AS rn
            FROM precos
            WHERE ano_modelo >= 1980 AND ano_modelo <= 2030
        )
        SELECT
            mo.codigo_modelo,
            mo.codigo_marca,
            mo.tipo_veiculo,
            mo.codigo_fipe,
            mo.modelo,
            mo.primeiro_nome,
            mo.primeiro_segundo_nome,
            lp.ano_modelo,
            lp.combustivel,
            lp.valor,
            lp.referencia
        FROM latest_prices lp
        JOIN modelos mo ON mo.codigo_modelo = lp.codigo_modelo
        WHERE lp.rn = 1
        ORDER BY mo.tipo_veiculo, mo.codigo_marca, mo.modelo, lp.ano_modelo DESC
        """
    ).fetchall()

    family_cache = {}
    versions_batch = []

    for r in rows:
        b_key = (r["codigo_marca"], r["tipo_veiculo"])
        if b_key not in brand_id_map:
            continue
        brand_id, _, v_type = brand_id_map[b_key]
        raw_model = (r["modelo"] or "").strip()
        fam_name = extract_family_name(raw_model, r["primeiro_nome"], r["primeiro_segundo_nome"])
        fam_slug = slugify(fam_name)
        body_cat = detect_body_category(raw_model, fam_name, v_type)

        fam_key = (brand_id, fam_slug)
        if fam_key not in family_cache:
            cur.execute(
                """
                INSERT INTO model_families (brand_id, slug, name, body_category)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(brand_id, slug) DO UPDATE SET updated_at = datetime('now')
                """,
                (brand_id, fam_slug, fam_name, body_cat),
            )
            fam_id = cur.execute(
                "SELECT id FROM model_families WHERE brand_id = ? AND slug = ?", (brand_id, fam_slug)
            ).fetchone()[0]
            family_cache[fam_key] = fam_id
        else:
            fam_id = family_cache[fam_key]

        cf = (r["codigo_fipe"] or "").strip()
        yr = int(r["ano_modelo"])
        ficha = fichas_by_fipe_year.get((cf, yr)) or fichas_by_fipe_any.get(cf)
        parsed = parse_tech_from_name(raw_model, r["combustivel"], ficha)

        # Nome curto da versão (remove repetição do nome da família no início)
        ver_name = raw_model
        if ver_name.lower().startswith(fam_name.lower() + " "):
            ver_name = ver_name[len(fam_name):].strip()
        if not ver_name:
            ver_name = "Padrão"

        versions_batch.append(
            (
                brand_id,
                fam_id,
                cf,
                str(r["codigo_modelo"]),
                raw_model,
                ver_name,
                yr,
                parsed["fuel"],
                parsed["displacement"],
                parsed["valves"],
                parsed["aspiration"],
                parsed["engine_family"],
                parsed["power_hp"],
                parsed["transmission"],
                body_cat,
                parsed["mech_json"],
                r["valor"],
                r["referencia"],
                yr,
            )
        )

    cur.executemany(
        """
        INSERT OR IGNORE INTO vehicle_versions (
            brand_id, family_id, fipe_code, fipe_model_id, raw_model_name, version_name,
            model_year, fuel, displacement, valves, aspiration, engine_family,
            power_hp, transmission, body_type, mechanical_specs_json,
            fipe_price_brl, reference_month, sync_batch_year
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        versions_batch,
    )
    conn.commit()

    # Atualizar estatísticas agregadas por família (min_year, max_year, versions_count)
    cur.execute(
        """
        UPDATE model_families
        SET
            min_year = (SELECT MIN(model_year) FROM vehicle_versions WHERE family_id = model_families.id),
            max_year = (SELECT MAX(model_year) FROM vehicle_versions WHERE family_id = model_families.id),
            versions_count = (SELECT COUNT(*) FROM vehicle_versions WHERE family_id = model_families.id)
        """
    )
    cur.execute("DELETE FROM model_families WHERE versions_count = 0")
    conn.commit()

    total_families = cur.execute("SELECT COUNT(*) FROM model_families").fetchone()[0]
    total_versions = cur.execute("SELECT COUNT(*) FROM vehicle_versions").fetchone()[0]
    print(f"  -> {total_families:,} famílias agrupadas e {total_versions:,} veículos/anos/versões (1981–2027) gravados!")

    print("[4/5] Semeando 10 Sistemas, 89 Subcategorias de Autopeças e Catálogo B2B Demonstrativo...")
    tax_stats = seed_taxonomy_and_demo_parts(conn)
    print(f"  -> {tax_stats}")

    print("[5/5] Construindo Índice Instantâneo Global (SQLite FTS5)...")
    rebuild_fts_index(conn)

    cur.execute(
        """
        UPDATE sync_logs
        SET finished_at = datetime('now'),
            vehicles_added = ?,
            parts_added = ?,
            applications_added = ?,
            status = 'SUCCESS',
            summary = ?
        WHERE id = ?
        """,
        (
            total_versions,
            tax_stats["demo_parts"],
            tax_stats["demo_applications"],
            f"100% Frota Nacional: {len(brand_id_map)} marcas (Leves + Motos + Pesados), {total_families} famílias, {total_versions} versões (1981–2027).",
            sync_id,
        ),
    )
    conn.commit()
    src.close()
    conn.close()

    os.replace(tmp_target, TARGET_DB_PATH)
    size_mb = os.path.getsize(TARGET_DB_PATH) / 1e6
    print(f"[CONCLUÍDO] Banco {TARGET_DB_PATH} pronto em {time.time() - t0:.1f}s ({size_mb:.1f} MB)!")


def rebuild_fts_index(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("DELETE FROM global_search_fts")
    # Indexar famílias de veículos
    cur.execute(
        """
        INSERT INTO global_search_fts (entity_type, entity_id, title, subtitle, keywords)
        SELECT
            'vehicle_family',
            mf.id,
            b.display_name || ' ' || mf.name,
            mf.body_category || ' • ' || COALESCE(mf.min_year, '') || ' a ' || COALESCE(mf.max_year, '') || ' (' || mf.versions_count || ' versões)',
            b.name || ' ' || b.display_name || ' ' || mf.name || ' ' || mf.body_category
        FROM model_families mf
        JOIN brands b ON b.id = mf.brand_id
        """
    )
    # Indexar peças + códigos OEM + equivalentes
    cur.execute(
        """
        INSERT INTO global_search_fts (entity_type, entity_id, title, subtitle, keywords)
        SELECT
            'part',
            p.id,
            p.name,
            p.manufacturer_brand || ' ' || p.manufacturer_code || ' • SKU: ' || p.distributor_sku || CASE WHEN p.oem_code != '' THEN ' • OEM: ' || p.oem_code ELSE '' END,
            p.distributor_sku || ' ' || p.manufacturer_brand || ' ' || p.manufacturer_code || ' ' || p.oem_code || ' ' || sc.name || ' ' || sy.name || ' ' ||
            COALESCE((SELECT GROUP_CONCAT(brand_name || ' ' || ref_code, ' ') FROM part_cross_refs cr WHERE cr.part_id = p.id), '')
        FROM parts p
        JOIN part_subcategories sc ON sc.id = p.subcategory_id
        JOIN part_systems sy ON sy.id = sc.system_id
        """
    )
    conn.commit()


if __name__ == "__main__":
    build_database()
