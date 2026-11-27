"""
Taxonomia Universal de Autopeças B2B (10 Sistemas Tradicionais + 78 Subcategorias)
e Catálogo Mestre Demonstrativo Realista (OEM + Cross-Reference + Aplicações Inteligentes).
Compatível com padrões de agrupamento TecDoc (Assembly Groups) e Catálogo Fraga.
"""
import json
import sqlite3

SYSTEMS = [
    {
        "code": "SYS-00",
        "slug": "revisao-filtros",
        "name": "Kit Revisão & Filtros",
        "short_desc": "Filtros de óleo, ar, combustível, cabine, lubrificantes e itens de revisão periódica",
        "icon_name": "sparkles",
        "accent_color": "#0284C7",
        "display_order": 1,
        "tecdoc_assembly_group": "100259",
        "subcategories": [
            ("REV-01", "filtro-de-oleo", "Filtro de Óleo do Motor", "Motor", "10.000 km", "7", "FLT-001"),
            ("REV-02", "filtro-de-ar-motor", "Filtro de Ar do Motor", "Motor", "10.000 km", "8", "FLT-002"),
            ("REV-03", "filtro-de-combustivel", "Filtro de Combustível", "Linha de Combustível", "10.000 km", "9", "FLT-003"),
            ("REV-04", "filtro-de-cabine-ac", "Filtro de Cabine / Ar-Condicionado", "Habitáculo", "10.000 km", "424", "FLT-004"),
            ("REV-05", "oleo-lubrificante-motor", "Óleo Lubrificante do Motor", "Cárter", "10.000 km", "3224", "LUB-001"),
            ("REV-06", "fluido-de-freio", "Fluido de Freio (DOT 4 / DOT 5.1)", "Reservatório Freio", "20.000 km", "3226", "LUB-002"),
            ("REV-07", "bujao-anel-carter", "Bujão e Anel de Vedação do Cárter", "Cárter", "10.000 km", "593", "MOT-099"),
        ],
    },
    {
        "code": "SYS-01",
        "slug": "motor",
        "name": "Motor & Cabeçote",
        "short_desc": "Conjunto móvel, cabeçote, distribuição (correias/correntes), juntas, retentores e lubrificação",
        "icon_name": "engine",
        "accent_color": "#2563EB",
        "display_order": 2,
        "tecdoc_assembly_group": "100002",
        "subcategories": [
            ("MOT-01", "kit-correia-dentada-tensor", "Kit Correia Dentada + Tensor", "Distribuição", "50.000 km", "307", "MOT-010"),
            ("MOT-02", "corrente-de-comando-kit", "Kit Corrente de Comando e Guias", "Distribuição", "120.000 km", "1389", "MOT-011"),
            ("MOT-03", "correia-poly-v-acessorios", "Correia Poly-V / Alternador e Polias", "Acessórios", "40.000 km", "305", "MOT-012"),
            ("MOT-04", "jogo-juntas-motor", "Jogo de Juntas Completo / Junta de Cabeçote", "Cabeçote / Bloco", "Retífica", "318", "MOT-020"),
            ("MOT-05", "junta-tampa-valvulas", "Junta da Tampa de Válvulas", "Cabeçote", "60.000 km", "321", "MOT-021"),
            ("MOT-06", "pistao-com-aneis", "Pistão e Jogo de Anéis de Segmento", "Bloco", "Retífica", "329", "MOT-030"),
            ("MOT-07", "bronzina-biela-mancal", "Bronzinas de Biela e de Mancal", "Virabrequim", "Retífica", "335", "MOT-031"),
            ("MOT-08", "valvulas-admissao-escape", "Válvulas de Admissão, Escape e Tuchos", "Cabeçote", "Retífica", "342", "MOT-040"),
            ("MOT-09", "comando-de-valvulas", "Eixo Comando de Válvulas e Balancins", "Cabeçote", "Sob demanda", "348", "MOT-041"),
            ("MOT-10", "bomba-de-oleo", "Bomba de Óleo e Pescador", "Lubrificação", "100.000 km", "355", "MOT-050"),
            ("MOT-11", "retentores-motor", "Retentores do Virabrequim / Comando / Haste", "Vedação", "60.000 km", "360", "MOT-055"),
            ("MOT-12", "coxim-do-motor", "Coxim / Suporte do Motor (Dir / Esq / Inferior)", "Fixação Motor", "60.000 km", "247", "MOT-060"),
        ],
    },
    {
        "code": "SYS-02",
        "slug": "suspensao-direcao",
        "name": "Suspensão & Direção",
        "short_desc": "Amortecedores, molas, bandejas, pivôs, buchas, bieletas, terminais, axiais e caixas de direção",
        "icon_name": "suspension",
        "accent_color": "#0F766E",
        "display_order": 3,
        "tecdoc_assembly_group": "100011",
        "subcategories": [
            ("SUS-01", "amortecedor-dianteiro", "Amortecedor Dianteiro", "Dianteiro Esq/Dir", "50.000 km", "854", "SUS-001"),
            ("SUS-02", "amortecedor-traseiro", "Amortecedor Traseiro", "Traseiro Esq/Dir", "50.000 km", "854", "SUS-002"),
            ("SUS-03", "kit-batente-coifa-coxim", "Kit Amortecedor (Coxim + Rolamento + Batente + Coifa)", "Dianteiro / Traseiro", "50.000 km", "1180", "SUS-003"),
            ("SUS-04", "mola-helicoidal-feixe", "Mola Helicoidal / Feixe de Molas", "Dianteiro / Traseiro", "80.000 km", "188", "SUS-004"),
            ("SUS-05", "bandeja-braco-oscilante", "Bandeja / Braço Oscilante da Suspensão", "Dianteiro Inf/Sup", "60.000 km", "273", "SUS-010"),
            ("SUS-06", "pivo-de-suspensao", "Pivô de Suspensão", "Inferior / Superior", "50.000 km", "2462", "SUS-011"),
            ("SUS-07", "bieleta-barra-estabilizadora", "Bieleta da Barra Estabilizadora", "Dianteiro / Traseiro", "40.000 km", "3229", "SUS-012"),
            ("SUS-08", "buchas-suspensao-eixo", "Buchas de Bandeja, Barra Estabilizadora e Eixo Traseiro", "Diant / Tras", "50.000 km", "251", "SUS-013"),
            ("SUS-09", "cubo-de-roda-rolamento", "Cubo de Roda e Kit Rolamento de Roda", "Diant / Tras", "70.000 km", "654", "SUS-020"),
            ("SUS-10", "terminal-de-direcao", "Terminal de Direção (Ponteira)", "Esquerdo / Direito", "50.000 km", "914", "DIR-001"),
            ("SUS-11", "barra-axial-articulacao", "Barra Axial / Articulação Axial", "Caixa de Direção", "50.000 km", "915", "DIR-002"),
            ("SUS-12", "caixa-de-direcao", "Caixa de Direção (Mecânica / Hidráulica / Elétrica)", "Dianteiro", "100.000 km", "286", "DIR-003"),
            ("SUS-13", "bomba-direcao-hidraulica", "Bomba de Direção Hidráulica e Reservatório", "Motor", "100.000 km", "287", "DIR-004"),
        ],
    },
    {
        "code": "SYS-03",
        "slug": "freios",
        "name": "Sistema de Freios & ABS",
        "short_desc": "Pastilhas, discos ventilados/sólidos, tambores, sapatas, cilindros, flexíveis e sensores ABS",
        "icon_name": "disc",
        "accent_color": "#DC2626",
        "display_order": 4,
        "tecdoc_assembly_group": "100006",
        "subcategories": [
            ("FRE-01", "pastilha-freio-dianteira", "Jogo de Pastilhas de Freio Dianteiras", "Dianteiro", "25.000 km", "402", "FRE-001"),
            ("FRE-02", "pastilha-freio-traseira", "Jogo de Pastilhas de Freio Traseiras", "Traseiro", "35.000 km", "402", "FRE-002"),
            ("FRE-03", "disco-freio-dianteiro", "Par de Discos de Freio Dianteiros (Ventilado / Sólido)", "Dianteiro", "50.000 km", "82", "FRE-003"),
            ("FRE-04", "disco-freio-traseiro", "Par de Discos de Freio Traseiros", "Traseiro", "60.000 km", "82", "FRE-004"),
            ("FRE-05", "tambor-e-sapata-freio", "Tambor de Freio e Jogo de Sapatas / Lonas", "Traseiro", "60.000 km", "123", "FRE-005"),
            ("FRE-06", "cilindro-mestre-freio", "Cilindro Mestre de Freio", "Cofre Motor", "80.000 km", "258", "FRE-010"),
            ("FRE-07", "cilindro-de-roda", "Cilindro de Roda Traseiro (Burrinho)", "Traseiro Esq/Dir", "60.000 km", "277", "FRE-011"),
            ("FRE-08", "servo-freio-pinca", "Servo Freio (Hidrovácuo), Pinça e Reparos de Pinça", "Diant / Tras", "100.000 km", "78", "FRE-012"),
            ("FRE-09", "flexivel-cabo-freio-mao", "Flexível de Freio e Cabo de Freio de Estacionamento", "Diant / Tras", "60.000 km", "83", "FRE-015"),
            ("FRE-10", "sensor-abs", "Sensor de Rotação da Roda (ABS)", "Diant / Tras Esq/Dir", "Sob demanda", "412", "FRE-020"),
        ],
    },
    {
        "code": "SYS-04",
        "slug": "combustao-injecao",
        "name": "Combustão, Alimentação & Ignição",
        "short_desc": "Bomba de combustível, bicos injetores, TBI, velas, bobinas, cabos, sonda lambda e sobrealimentação",
        "icon_name": "flame",
        "accent_color": "#EA580C",
        "display_order": 5,
        "tecdoc_assembly_group": "100254",
        "subcategories": [
            ("CMB-01", "vela-de-ignicao", "Jogo de Velas de Ignição (Níquel / Platina / Iridium)", "Cabeçote", "30.000 km", "686", "IGN-001"),
            ("CMB-02", "bobina-de-ignicao", "Bobina de Ignição (Individual Pencil / Bloco)", "Cabeçote", "60.000 km", "689", "IGN-002"),
            ("CMB-03", "cabo-de-vela", "Jogo de Cabos de Vela de Ignição", "Cabeçote", "40.000 km", "685", "IGN-003"),
            ("CMB-04", "bomba-combustivel-modulo", "Módulo / Refil da Bomba Elétrica de Combustível e Boia", "Tanque / Alta Pressão", "80.000 km", "458", "INJ-001"),
            ("CMB-05", "bico-injetor-valvula", "Bico Injetor (Multiponto / Injeção Direta GDI / Diesel Common Rail)", "Flauta / Cabeçote", "80.000 km", "3902", "INJ-002"),
            ("CMB-06", "corpo-borboleta-tbi", "Corpo de Borboleta Eletrônico (TBI)", "Admissão", "100.000 km", "158", "INJ-003"),
            ("CMB-07", "sonda-lambda-oxigenio", "Sonda Lambda / Sensor de Oxigênio (Pré e Pós-Catalisador)", "Coletor / Escape", "80.000 km", "3922", "INJ-004"),
            ("CMB-08", "flauta-regulador-pressao", "Flauta de Combustível, Regulador de Pressão e Canister", "Admissão", "Sob demanda", "1290", "INJ-005"),
            ("CMB-09", "turbocompressor-intercooler", "Turbocompressor, Válvula Wastegate e Intercooler", "Admissão Turbo", "150.000 km", "2234", "INJ-010"),
        ],
    },
    {
        "code": "SYS-05",
        "slug": "arrefecimento",
        "name": "Sistema de Arrefecimento",
        "short_desc": "Radiador, bomba d'água, válvula termostática, carcaça, reservatório, ventoinha e aditivos",
        "icon_name": "thermometer",
        "accent_color": "#0891B2",
        "display_order": 6,
        "tecdoc_assembly_group": "100007",
        "subcategories": [
            ("ARR-01", "bomba-dagua", "Bomba D'Água", "Bloco Motor", "50.000 km", "1260", "ARR-001"),
            ("ARR-02", "valvula-termostatica-carcaca", "Válvula Termostática e Carcaça Completa / Cavalete", "Cabeçote", "50.000 km", "316", "ARR-002"),
            ("ARR-03", "radiador-agua-motor", "Radiador de Arrefecimento do Motor", "Frontal", "100.000 km", "470", "ARR-003"),
            ("ARR-04", "reservatorio-expansao-tampa", "Reservatório de Expansão e Tampa de Pressão", "Cofre Motor", "50.000 km", "397", "ARR-004"),
            ("ARR-05", "eletroventilador-ventoinha", "Eletroventilador (Ventoinha), Defletor e Resistência", "Radiador", "100.000 km", "508", "ARR-005"),
            ("ARR-06", "mangueiras-tubos-agua", "Mangueiras de Radiador e Tubo de Circulação D'Água", "Arrefecimento", "60.000 km", "475", "ARR-006"),
            ("ARR-07", "sensor-temperatura-agua", "Sensor de Temperatura da Água (Cebolinha)", "Cabeçote / Carcaça", "60.000 km", "830", "ARR-007"),
            ("ARR-08", "aditivo-radiador", "Aditivo / Líquido de Arrefecimento Orgânico (OAT)", "Sistema Completo", "30.000 km", "3228", "ARR-008"),
        ],
    },
    {
        "code": "SYS-06",
        "slug": "transmissao-embreagem",
        "name": "Transmissão, Câmbio & Embreagem",
        "short_desc": "Kits de embreagem, atuadores, volante, juntas homocinéticas, trizetas, semieixos e fluidos AT/CVT",
        "icon_name": "cog",
        "accent_color": "#4F46E5",
        "display_order": 7,
        "tecdoc_assembly_group": "100050",
        "subcategories": [
            ("TRN-01", "kit-embreagem", "Kit de Embreagem (Platô + Disco + Rolamento)", "Câmbio Manual", "70.000 km", "479", "EMB-001"),
            ("TRN-02", "atuador-cilindro-embreagem", "Atuador Hidráulico CSC e Cilindro Mestre do Pedal", "Embreagem", "70.000 km", "620", "EMB-002"),
            ("TRN-03", "volante-motor-bimassa", "Volante do Motor (Rígido / Bimassa)", "Virabrequim", "120.000 km", "577", "EMB-003"),
            ("TRN-04", "junta-homocinetica", "Junta Homocinética Fixa (Lado Roda) e Deslizante", "Dianteiro Esq/Dir", "80.000 km", "5", "TRN-010"),
            ("TRN-05", "trizeta-tulipa", "Trizeta e Tulipa (Lado Câmbio)", "Câmbio Esq/Dir", "80.000 km", "615", "TRN-011"),
            ("TRN-06", "semieixo-cardan", "Semieixo Completo / Eixo Cardan e Cruzetas (Picapes)", "Transmissão", "120.000 km", "13", "TRN-012"),
            ("TRN-07", "coifa-homocinetica", "Kit Coifa Protetora de Homocinética / Câmbio", "Roda / Câmbio", "40.000 km", "194", "TRN-013"),
            ("TRN-08", "filtro-oleo-cambio-automatico", "Filtro e Fluido de Câmbio Automático / CVT / DSG", "Câmbio AT/CVT", "60.000 km", "416", "TRN-020"),
            ("TRN-09", "coxim-de-cambio", "Coxim / Calço da Caixa de Câmbio", "Inferior / Esq", "60.000 km", "248", "TRN-025"),
            ("TRN-10", "kit-relacao-coroa-corrente-pinhao", "Kit Relação Completo (Coroa + Corrente + Pinhão — Motos)", "Roda Traseira Moto", "20.000 km", "9101", "MOT-REL-01"),
        ],
    },
    {
        "code": "SYS-07",
        "slug": "eletrica-iluminacao",
        "name": "Elétrica, Partida & Sensores",
        "short_desc": "Bateria, alternador, motor de partida, sensores de injeção (MAP/rotação/fase), chaves e iluminação",
        "icon_name": "zap",
        "accent_color": "#D97706",
        "display_order": 8,
        "tecdoc_assembly_group": "100010",
        "subcategories": [
            ("ELE-01", "bateria-automotiva", "Bateria Automotiva (Convencional / EFB / AGM Start-Stop)", "Cofre Motor", "3 anos", "1", "ELE-001"),
            ("ELE-02", "alternador-regulador", "Alternador Completo, Regulador de Voltagem e Polia Roda-Livre", "Motor", "120.000 km", "4", "ELE-002"),
            ("ELE-03", "motor-de-partida", "Motor de Partida (Arranque), Impulsor Bendix e Automático", "Bloco / Câmbio", "120.000 km", "2", "ELE-003"),
            ("ELE-04", "sensor-rotacao-fase", "Sensor de Rotação (CKP) e Sensor de Fase (CMP)", "Motor", "Sob demanda", "833", "ELE-010"),
            ("ELE-05", "sensor-map-maf", "Sensor de Pressão Absoluta (MAP) e Fluxo de Ar (MAF)", "Coletor Admissão", "Sob demanda", "3946", "ELE-011"),
            ("ELE-06", "interruptor-oleo-freio-re", "Interruptores (Pressão de Óleo, Luz de Freio e Luz de Ré)", "Motor / Pedal / Câmbio", "Sob demanda", "805", "ELE-012"),
            ("ELE-07", "chave-seta-comutador", "Chave de Seta, Cinta de Airbag (Hard Disk) e Comutador Ignição", "Coluna Direção", "Sob demanda", "1563", "ELE-020"),
            ("ELE-08", "lampadas-farois-lanternas", "Lâmpadas (Halógena / LED), Farol Principal e Lanterna Traseira", "Frontal / Traseiro", "Sob demanda", "106", "ELE-030"),
        ],
    },
    {
        "code": "SYS-08",
        "slug": "climatizacao",
        "name": "Ar-Condicionado & Climatização",
        "short_desc": "Compressor de A/C, condensador, evaporador, válvula de expansão, pressostato e ventilação interna",
        "icon_name": "snowflake",
        "accent_color": "#0284C7",
        "display_order": 9,
        "tecdoc_assembly_group": "100243",
        "subcategories": [
            ("CLI-01", "compressor-ar-condicionado", "Compressor do Ar-Condicionado e Bobina Magnética", "Motor", "120.000 km", "447", "CLI-001"),
            ("CLI-02", "condensador-ar-condicionado", "Condensador do Ar-Condicionado", "Frontal", "100.000 km", "448", "CLI-002"),
            ("CLI-03", "evaporador-valvula-expansao", "Núcleo Evaporador e Válvula de Expansão / Filtro Secador", "Caixa Evaporadora", "100.000 km", "450", "CLI-003"),
            ("CLI-04", "motor-ventilador-interno", "Motor Ventilador Interno (Caixa de Ar) e Resistência", "Painel", "Sob demanda", "2669", "CLI-004"),
            ("CLI-05", "pressostato-ac", "Pressostato / Sensor de Pressão do A/C", "Linha A/C", "Sob demanda", "2359", "CLI-005"),
        ],
    },
    {
        "code": "SYS-09",
        "slug": "escapamento-carroceria",
        "name": "Escapamento, Carroceria & Acabamento",
        "short_desc": "Catalisador, silenciosos, palhetas, amortecedores de tampa, retrovisores, fechaduras e lataria",
        "icon_name": "shield",
        "accent_color": "#475569",
        "display_order": 10,
        "tecdoc_assembly_group": "100004",
        "subcategories": [
            ("ESC-01", "catalisador-coletor", "Catalisador e Tubo Primário com Flexível", "Saída Motor", "100.000 km", "429", "ESC-001"),
            ("ESC-02", "silencioso-intermediario-traseiro", "Silencioso Intermediário, Traseiro e Coxins de Borracha", "Assoalho", "60.000 km", "3436", "ESC-002"),
            ("ESC-03", "palheta-limpador-parabrisa", "Par de Palhetas do Limpador de Para-brisa e Traseira", "Para-brisa", "12 meses", "298", "CAR-001"),
            ("ESC-04", "amortecedor-porta-malas-capo", "Amortecedor a Gás de Tampa Traseira / Porta-Malas e Capô", "Traseiro / Frontal", "Sob demanda", "219", "CAR-002"),
            ("ESC-05", "retrovisor-externo-lente", "Espelho Retrovisor Externo e Lente Subconjunto", "Esquerdo / Direito", "Sob demanda", "50", "CAR-003"),
            ("ESC-06", "macaneta-fechadura-maquina-vidro", "Maçaneta, Fechadura Elétrica e Máquina de Vidro", "Portas", "Sob demanda", "1361", "CAR-004"),
            ("ESC-07", "parachoque-grade-paralama", "Para-choque, Grade Frontal, Para-lama e Capô", "Carroceria Externa", "Colisão", "749", "CAR-005"),
        ],
    },
]


# Catálogo demonstrativo realista B2B com códigos reais do mercado brasileiro + regras de vínculo automático
DEMO_PARTS = [
    # --- LINHA FIAT (Strada, Toro, Argo, Cronos, Palio, Uno, Fiorino, Mobi, Siena) ---
    {
        "subcat": "REV-01",
        "sku": "DST-FLT-001",
        "name": "Filtro de Óleo Blindado Motor Fire / Firefly 1.0 1.3 1.4",
        "brand": "Mahle Metal Leve",
        "mfr_code": "OC504",
        "oem": "46751179",
        "unit": "UN",
        "price": 24.90,
        "stock": 340,
        "tecdoc": "TD-OC504",
        "fraga": "FRG-88102",
        "specs": {"rosca": "M20x1.5", "altura_mm": 76, "diametro_ext_mm": 68, "valvula_anti_retorno": "Sim"},
        "cross": [("OEM", "Fiat / Mopar", "46751179"), ("OEM", "Fiat / Mopar", "55230822"), ("EQUIVALENT", "Mann-Filter", "W610/3"), ("EQUIVALENT", "Tecfil", "PSL55"), ("EQUIVALENT", "Fram", "PH5949"), ("EQUIVALENT", "Bosch", "0986B00016")],
        "rule": {"brands": ["fiat"], "families": ["strada", "palio", "uno", "siena", "fiorino", "mobi", "argo", "cronos", "idea", "punto", "doblo"], "fuels": ["Flex", "Gasolina"], "position": "Motor", "notes": "Motores 1.0 / 1.3 / 1.4 Fire, Evo e Firefly"},
    },
    {
        "subcat": "REV-02",
        "sku": "DST-FLT-002",
        "name": "Filtro de Ar do Motor Fiat Strada / Argo / Cronos / Pulse 1.3 Firefly",
        "brand": "Mann-Filter",
        "mfr_code": "C27031",
        "oem": "52046268",
        "unit": "UN",
        "price": 42.50,
        "stock": 185,
        "tecdoc": "TD-C27031",
        "fraga": "FRG-88290",
        "specs": {"comprimento_mm": 267, "largura_mm": 122, "altura_mm": 55},
        "cross": [("OEM", "Fiat / Mopar", "52046268"), ("EQUIVALENT", "Mahle Metal Leve", "LX4350"), ("EQUIVALENT", "Tecfil", "ARL4161"), ("EQUIVALENT", "Wega", "FAP3289")],
        "rule": {"brands": ["fiat"], "families": ["strada", "argo", "cronos", "pulse", "fastback"], "min_year": 2017, "position": "Caixa de Ar", "notes": "Motores 1.0 / 1.3 Firefly e T200"},
    },
    {
        "subcat": "SUS-01",
        "sku": "DST-SUS-101",
        "name": "Amortecedor Dianteiro Turbogás Fiat Strada Working / Endurance / Freedom",
        "brand": "Cofap",
        "mfr_code": "GP32964",
        "oem": "52137841",
        "unit": "UN",
        "price": 389.00,
        "stock": 64,
        "tecdoc": "TD-GP32964",
        "fraga": "FRG-12094",
        "specs": {"tipo": "Pressurizado Turbogás", "estrutura": "Telescópico McPherson", "inclui_prato": "Sim"},
        "cross": [("OEM", "Fiat / Mopar", "52137841"), ("EQUIVALENT", "Nakata", "HG41218"), ("EQUIVALENT", "Monroe", "SP089"), ("EQUIVALENT", "Kayaba KYB", "339781")],
        "rule": {"brands": ["fiat"], "families": ["strada", "fiorino"], "min_year": 2014, "position": "Dianteiro Direito/Esquerdo", "notes": "Suspensão dianteira reforçada Picape / Utilitário"},
    },
    {
        "subcat": "FRE-01",
        "sku": "DST-FRE-201",
        "name": "Jogo de Pastilhas de Freio Dianteiras Sistema Teves Fiat Strada / Argo / Palio",
        "brand": "Cobreq",
        "mfr_code": "N-541",
        "oem": "77365772",
        "unit": "JOGO",
        "price": 86.90,
        "stock": 210,
        "tecdoc": "TD-N541",
        "fraga": "FRG-45019",
        "specs": {"sistema_freio": "Teves / ATE", "comprimento_mm": 151.3, "altura_mm": 52.5, "espessura_mm": 17.5, "sensor_desgaste": "Acústico"},
        "cross": [("OEM", "Fiat / Mopar", "77365772"), ("EQUIVALENT", "Fras-le", "PD/1490"), ("EQUIVALENT", "Bosch", "0986BB0931"), ("EQUIVALENT", "Syl", "SYL1240"), ("EQUIVALENT", "Jurid", "HQJ2305A")],
        "rule": {"brands": ["fiat"], "families": ["strada", "palio", "siena", "argo", "cronos", "uno", "fiorino"], "position": "Dianteiro", "notes": "Pinça sistema Teves disco ventilado"},
    },
    {
        "subcat": "MOT-01",
        "sku": "DST-MOT-301",
        "name": "Kit Correia Dentada + Tensor Fiat 1.0 / 1.4 8V Fire & Evo",
        "brand": "Continental Contitech",
        "mfr_code": "CT488K2",
        "oem": "7087809",
        "unit": "KIT",
        "price": 159.90,
        "stock": 140,
        "tecdoc": "TD-CT488K2",
        "fraga": "FRG-30112",
        "specs": {"dentes": 124, "largura_mm": 22, "inclui_tensor": "Sim ( Metálico )"},
        "cross": [("OEM", "Fiat / Mopar", "7087809"), ("EQUIVALENT", "Gates", "KS305"), ("EQUIVALENT", "Dayco", "KTB285"), ("EQUIVALENT", "SKF", "VKMA02206")],
        "rule": {"brands": ["fiat"], "families": ["strada", "palio", "uno", "siena", "fiorino", "mobi"], "position": "Distribuição", "notes": "Motores Fire e Fire Evo 8V"},
    },

    # --- LINHA VOLKSWAGEN (Gol, Voyage, Saveiro, Polo, Virtus, Fox, T-Cross, Nivus) ---
    {
        "subcat": "REV-01",
        "sku": "DST-FLT-010",
        "name": "Filtro de Óleo VW 1.0 / 1.6 EA111 & EA211 MSI / TSI",
        "brand": "Mann-Filter",
        "mfr_code": "W712/95",
        "oem": "04E115561H",
        "unit": "UN",
        "price": 46.80,
        "stock": 290,
        "tecdoc": "TD-W71295",
        "fraga": "FRG-88401",
        "specs": {"rosca": "3/4-16 UNF", "pressao_abertura_bar": 2.5, "valvula_anti_dreno": "Dupla Silicone"},
        "cross": [("OEM", "Volkswagen / Audi", "04E115561H"), ("OEM", "Volkswagen", "030115561AN"), ("EQUIVALENT", "Mahle Metal Leve", "OC1196"), ("EQUIVALENT", "Tecfil", "PSL545"), ("EQUIVALENT", "Bosch", "0986B00058")],
        "rule": {"brands": ["vw - volkswagen", "volkswagen"], "families": ["gol", "voyage", "saveiro", "polo", "virtus", "fox", "spacefox", "up!", "t-cross", "nivus", "golf"], "position": "Motor", "notes": "Motores EA111 e EA211 (MPI, MSI e 170/200/250 TSI)"},
    },
    {
        "subcat": "FRE-01",
        "sku": "DST-FRE-210",
        "name": "Jogo de Pastilhas de Freio Dianteiras VW Gol G5/G6/G7 / Voyage / Saveiro / Fox",
        "brand": "Bosch",
        "mfr_code": "0986BB0895",
        "oem": "5U0698151A",
        "unit": "JOGO",
        "price": 94.50,
        "stock": 175,
        "tecdoc": "TD-0986BB0895",
        "fraga": "FRG-45102",
        "specs": {"sistema_freio": "Teves FS-III", "comprimento_mm": 146.0, "altura_mm": 54.7, "espessura_mm": 19.0},
        "cross": [("OEM", "Volkswagen", "5U0698151A"), ("EQUIVALENT", "Cobreq", "N-254"), ("EQUIVALENT", "Fras-le", "PD/86"), ("EQUIVALENT", "Jurid", "HQJ2241A")],
        "rule": {"brands": ["vw - volkswagen", "volkswagen"], "families": ["gol", "voyage", "saveiro", "fox", "polo"], "min_year": 2008, "position": "Dianteiro", "notes": "Disco dianteiro ventilado 256mm"},
    },
    {
        "subcat": "FRE-03",
        "sku": "DST-FRE-211",
        "name": "Par de Discos de Freio Dianteiros Ventilados 256mm 5 Furos / 4 Furos Linha VW",
        "brand": "Fremax",
        "mfr_code": "BD5602",
        "oem": "5U0615301C",
        "unit": "PAR",
        "price": 248.00,
        "stock": 92,
        "tecdoc": "TD-BD5602",
        "fraga": "FRG-46210",
        "specs": {"diametro_ext_mm": 256, "espessura_pista_mm": 22, "espessura_min_mm": 19, "revestimento": "Carbon+ Pintura Anticorrosiva"},
        "cross": [("OEM", "Volkswagen", "5U0615301C"), ("EQUIVALENT", "Hipper Freios", "HF302E"), ("EQUIVALENT", "TRW Varga", "RCDI09220"), ("EQUIVALENT", "Bosch", "0986BB4360")],
        "rule": {"brands": ["vw - volkswagen", "volkswagen"], "families": ["gol", "voyage", "saveiro", "fox", "polo", "virtus"], "min_year": 2009, "position": "Dianteiro", "notes": "Substituir sempre em par junto com as pastilhas"},
    },
    {
        "subcat": "CMB-01",
        "sku": "DST-IGN-410",
        "name": "Jogo 4 Velas de Ignição Laser Iridium / Platina VW EA211 / TSI & Flex",
        "brand": "NGK",
        "mfr_code": "KER7A-8DEG",
        "oem": "04C905616D",
        "unit": "JOGO",
        "price": 136.00,
        "stock": 150,
        "tecdoc": "TD-KER7A8DEG",
        "fraga": "FRG-55014",
        "specs": {"abertura_mm": 0.8, "sextavado_mm": 16, "grau_termico": "7"},
        "cross": [("OEM", "Volkswagen", "04C905616D"), ("EQUIVALENT", "Bosch", "YR6LEU"), ("EQUIVALENT", "Delphi", "XS10620")],
        "rule": {"brands": ["vw - volkswagen", "volkswagen"], "families": ["gol", "voyage", "saveiro", "fox", "polo", "virtus", "t-cross", "nivus", "up!"], "min_year": 2013, "position": "Cabeçote", "notes": "Motores 3cc (ajustar 3 un) e 4cc EA211"},
    },
    {
        "subcat": "TRN-01",
        "sku": "DST-EMB-610",
        "name": "Kit de Embreagem Completo 200mm (Platô + Disco + Rolamento) VW 1.0 / 1.6",
        "brand": "LuK Schaeffler",
        "mfr_code": "620308400",
        "oem": "032141015P",
        "unit": "KIT",
        "price": 569.00,
        "stock": 48,
        "tecdoc": "TD-620308400",
        "fraga": "FRG-61088",
        "specs": {"diametro_disco_mm": 200, "estrias": 28, "inclui_rolamento": "Sim"},
        "cross": [("OEM", "Volkswagen", "032141015P"), ("EQUIVALENT", "Sachs", "6594"), ("EQUIVALENT", "Valeo", "228215")],
        "rule": {"brands": ["vw - volkswagen", "volkswagen"], "families": ["gol", "voyage", "saveiro", "fox", "polo"], "transmissions": ["Manual"], "position": "Câmbio Manual", "notes": "Câmbio MQ200 5 marchas"},
    },

    # --- LINHA CHEVROLET (Onix, Prisma, Tracker, Montana, Spin, Cobat, Corsa, Celta, S10) ---
    {
        "subcat": "REV-01",
        "sku": "DST-FLT-020",
        "name": "Filtro de Óleo GM Família I / SPE/4 / CSS Prime 1.0 1.4 1.8 & 1.0/1.2 Turbo",
        "brand": "ACDelco / Mahle",
        "mfr_code": "OC90",
        "oem": "93156300",
        "unit": "UN",
        "price": 23.50,
        "stock": 410,
        "tecdoc": "TD-OC90",
        "fraga": "FRG-88012",
        "specs": {"rosca": "M18x1.5", "altura_mm": 79, "diametro_ext_mm": 76},
        "cross": [("OEM", "GM / Chevrolet", "93156300"), ("OEM", "ACDelco", "88905845"), ("EQUIVALENT", "Mann-Filter", "W712/22"), ("EQUIVALENT", "Tecfil", "PSL619"), ("EQUIVALENT", "Fram", "PH4722")],
        "rule": {"brands": ["gm - chevrolet", "chevrolet"], "families": ["onix", "prisma", "corsa", "celta", "montana", "spin", "cobalt", "agile", "meriva", "astra", "vectra", "tracker", "cruze"], "position": "Motor", "notes": "Ampla cobertura linha leve GM 2000–2026"},
    },
    {
        "subcat": "SUS-06",
        "sku": "DST-SUS-120",
        "name": "Pivô da Bandeja Inferior Dianteira GM Onix / Prisma / Cobalt / Spin",
        "brand": "Nakata",
        "mfr_code": "N93035",
        "oem": "95217519",
        "unit": "UN",
        "price": 89.90,
        "stock": 130,
        "tecdoc": "TD-N93035",
        "fraga": "FRG-14099",
        "specs": {"pino_mm": 16.0, "fixacao": "3 Rebites / Parafusos Inclusos", "lado": "Ambidestro"},
        "cross": [("OEM", "GM / Chevrolet", "95217519"), ("EQUIVALENT", "TRW", "JBJ1048"), ("EQUIVALENT", "Viemar", "503285"), ("EQUIVALENT", "Cofap", "PSC04015M")],
        "rule": {"brands": ["gm - chevrolet", "chevrolet"], "families": ["onix", "prisma", "cobalt", "spin", "sonic"], "min_year": 2012, "position": "Dianteiro Inferior Esq/Dir", "notes": "Acompanha kit de parafusos de alta resistência"},
    },
    {
        "subcat": "ARR-01",
        "sku": "DST-ARR-520",
        "name": "Bomba D'Água Alumínio Rotor Metálico GM Onix / Prisma / Corsa / Celta / Montana 1.0 1.4 1.8",
        "brand": "Urba / Brosol",
        "mfr_code": "UB0146",
        "oem": "93383829",
        "unit": "UN",
        "price": 134.90,
        "stock": 88,
        "tecdoc": "TD-UB0146",
        "fraga": "FRG-71005",
        "specs": {"inclui_o_ring": "Sim", "material_rotor": "Aço Estampado", "polia_dentes": 19},
        "cross": [("OEM", "GM / Chevrolet", "93383829"), ("EQUIVALENT", "Schadek", "20089"), ("EQUIVALENT", "SKF", "VKPC85412"), ("EQUIVALENT", "Nakata", "NKBA03146")],
        "rule": {"brands": ["gm - chevrolet", "chevrolet"], "families": ["onix", "prisma", "corsa", "celta", "montana", "spin", "cobalt", "meriva"], "max_year": 2021, "position": "Bloco Motor", "notes": "Motores 4 cilindros Família I / SPE/4"},
    },

    # --- LINHA TOYOTA & PICAPES (Hilux, SW4, Corolla, Corolla Cross, Yaris, Etios + S10/Ranger/Toro) ---
    {
        "subcat": "REV-03",
        "sku": "DST-FLT-030",
        "name": "Filtro de Combustível Diesel Separador Toyota Hilux / SW4 2.8 & 3.0 D-4D",
        "brand": "Mann-Filter",
        "mfr_code": "PU835X",
        "oem": "233900L070",
        "unit": "UN",
        "price": 78.90,
        "stock": 160,
        "tecdoc": "TD-PU835X",
        "fraga": "FRG-88910",
        "specs": {"tipo": "Elemento Ecológico", "altura_mm": 74, "diametro_ext_mm": 84, "inclui_vedacao": "Sim"},
        "cross": [("OEM", "Toyota", "233900L070"), ("OEM", "Toyota", "233900L041"), ("EQUIVALENT", "Mahle Metal Leve", "KX268D"), ("EQUIVALENT", "Tecfil", "PEC3023"), ("EQUIVALENT", "Bosch", "0986AF6015")],
        "rule": {"brands": ["toyota"], "families": ["hilux", "sw4"], "fuels": ["Diesel"], "position": "Copo Decantador Motor", "notes": "Motores Turbodiesel 2.5, 2.8 GD e 3.0 D-4D"},
    },
    {
        "subcat": "FRE-01",
        "sku": "DST-FRE-230",
        "name": "Jogo de Pastilhas Cerâmicas Dianteiras Toyota Corolla / Corolla Cross 1.8 Hybrid & 2.0",
        "brand": "Fras-le Ceramaxx",
        "mfr_code": "PD/2192-CMAXX",
        "oem": "0446502460",
        "unit": "JOGO",
        "price": 198.00,
        "stock": 74,
        "tecdoc": "TD-PD2192",
        "fraga": "FRG-45880",
        "specs": {"composto": "Cerâmica Baixo Pó", "antirruido": "Shim Multicamada", "sistema": "Advics"},
        "cross": [("OEM", "Toyota", "0446502460"), ("OEM", "Toyota", "0446502220"), ("EQUIVALENT", "Cobreq", "N-2075C"), ("EQUIVALENT", "Bosch", "0986BB0992"), ("EQUIVALENT", "Akebono", "AN-815WK")],
        "rule": {"brands": ["toyota"], "families": ["corolla", "corolla cross"], "min_year": 2009, "position": "Dianteiro", "notes": "Composto cerâmico silencioso padrão original"},
    },

    # --- LINHA HYUNDAI / JEEP / RENAULT / HONDA (HB20, Creta, Renegade, Compass, Kwid, Sandero, Civic, HR-V) ---
    {
        "subcat": "SUS-07",
        "sku": "DST-SUS-140",
        "name": "Bieleta da Barra Estabilizadora Dianteira Jeep Renegade / Compass / Fiat Toro",
        "brand": "Axios Monroe",
        "mfr_code": "5312490",
        "oem": "51939949",
        "unit": "UN",
        "price": 112.00,
        "stock": 115,
        "tecdoc": "TD-5312490",
        "fraga": "FRG-15320",
        "specs": {"comprimento_centro_mm": 270, "material": "Compósito / Aço Forjado Reforçado", "lado": "Esquerdo / Direito"},
        "cross": [("OEM", "Jeep / Mopar", "51939949"), ("OEM", "Fiat / Mopar", "52060977"), ("EQUIVALENT", "Nakata", "N99234"), ("EQUIVALENT", "Cofap", "BTC03112"), ("EQUIVALENT", "TRW", "JTS1192")],
        "rule": {"brands": ["jeep", "fiat", "ram"], "families": ["renegade", "compass", "commander", "toro", "rampage"], "min_year": 2015, "position": "Dianteiro Esq/Dir", "notes": "Plataforma Small Wide 4x2 e 4x4"},
    },
    {
        "subcat": "CMB-04",
        "sku": "DST-INJ-450",
        "name": "Refil Bomba Elétrica de Combustível Flex Universal Alta Vazão (Bosch / Marwal)",
        "brand": "Bosch",
        "mfr_code": "F000TE0103",
        "oem": "5U0919051A",
        "unit": "UN",
        "price": 189.90,
        "stock": 220,
        "tecdoc": "TD-F000TE0103",
        "fraga": "FRG-50001",
        "specs": {"pressao_bar": 4.2, "vazao_lh": 95, "tensao_v": 12, "acompanha": "Pré-filtro + Chicote + Mangueira Corrugada"},
        "cross": [("OEM", "Bosch", "0580454094"), ("EQUIVALENT", "Magneti Marelli", "MAM00210"), ("EQUIVALENT", "Delphi", "FE10103")],
        "rule": {"brands": ["vw - volkswagen", "fiat", "gm - chevrolet", "ford", "renault", "hyundai", "honda"], "families": ["gol", "fox", "strada", "palio", "onix", "hb20", "creta", "ka", "ecosport", "sandero", "logan", "kwid", "duster", "fit", "civic", "hr-v"], "fuels": ["Flex"], "position": "Interna Tanque", "notes": "Kit completo para módulos sistema Bosch Flex"},
    },
    {
        "subcat": "ELE-01",
        "sku": "DST-ELE-701",
        "name": "Bateria Automotiva 60Ah Selada Livre de Manutenção (CCA 460A / EFB Compatível)",
        "brand": "Moura",
        "mfr_code": "M60GD",
        "oem": "51892401",
        "unit": "UN",
        "price": 469.00,
        "stock": 95,
        "tecdoc": "TD-M60GD",
        "fraga": "FRG-90060",
        "specs": {"capacidade_ah": 60, "cca_a": 460, "polo_positivo": "Direito", "dimensoes_mm": "242x175x175"},
        "cross": [("EQUIVALENT", "Heliar", "HF60DD"), ("EQUIVALENT", "Bosch", "S5X60D"), ("EQUIVALENT", "ACDelco", "60AD")],
        "rule": {"vehicle_type": "cars", "brands": ["vw - volkswagen", "fiat", "gm - chevrolet", "ford", "toyota", "hyundai", "renault", "honda", "peugeot", "citroen"], "families": ["gol", "voyage", "saveiro", "polo", "virtus", "strada", "argo", "cronos", "onix", "prisma", "tracker", "corolla", "hb20", "creta", "sandero", "duster", "ka", "ranger", "civic", "hr-v"], "position": "Cofre do Motor", "notes": "Caixa baixa padrão 60Ah polo direito"},
    },

    # --- LINHA MOTOCICLETAS (Honda CG / Bros / Biz / CB / XRE & Yamaha Fazer / Factor / Lander) ---
    {
        "subcat": "TRN-10",
        "sku": "DST-MOT-801",
        "name": "Kit Relação Transmissão Aço 1045 (Coroa + Pinhão + Corrente 428H) Honda CG 150 / 160 Titan / Fan / Start",
        "brand": "DID / KMC",
        "mfr_code": "DID-235521",
        "oem": "06406-KVS-J00",
        "unit": "KIT",
        "price": 119.90,
        "stock": 310,
        "tecdoc": "TD-MOTO-235521",
        "fraga": "FRG-MT-001",
        "specs": {"coroa_dentes": 44, "pinhao_dentes": 15, "passo_corrente": "428Hx118L", "material": "Aço 1045 Temperado"},
        "cross": [("OEM", "Honda HAMP", "H0640-KVS-900"), ("EQUIVALENT", "Vaz", "H03989X"), ("EQUIVALENT", "Riffel", "71215"), ("EQUIVALENT", "Nakata", "NKMT1012")],
        "rule": {"vehicle_type": "motorcycles", "brands": ["honda"], "families": ["cg"], "min_year": 2004, "position": "Transmissão Traseira", "notes": "Linha CG Titan / Fan / Start / Cargo 150 e 160"},
    },
    {
        "subcat": "FRE-01",
        "sku": "DST-MOT-802",
        "name": "Jogo de Pastilhas de Freio Dianteira Motos Street / Trail (Honda CG / Bros / CB & Yamaha Fazer / Lander)",
        "brand": "Cobreq Moto",
        "mfr_code": "N-941",
        "oem": "06455-KRE-K01",
        "unit": "JOGO",
        "price": 29.90,
        "stock": 450,
        "tecdoc": "TD-MOTO-N941",
        "fraga": "FRG-MT-045",
        "specs": {"composto": "Orgânico Street", "posicao": "Pinça Dianteira"},
        "cross": [("OEM", "Honda", "06455-KRE-K01"), ("EQUIVALENT", "Fischer", "FJ1340M"), ("EQUIVALENT", "Fras-le", "PD/349"), ("EQUIVALENT", "Potenza", "PTZ112")],
        "rule": {"vehicle_type": "motorcycles", "brands": ["honda", "yamaha"], "families": ["cg", "nxr", "cb", "xre", "fazer", "ys", "xtz"], "min_year": 2005, "position": "Dianteiro", "notes": "Versões equipadas com freio a disco dianteiro"},
    },

    # --- LINHA PESADA / CAMINHÕES & ÔNIBUS (Mercedes-Benz, VW/MAN, Volvo, Scania, Iveco, Ford Cargo, DAF) ---
    {
        "subcat": "REV-03",
        "sku": "DST-PES-901",
        "name": "Filtro Racor Separador Água/Diesel R120-10M Completo Linha Pesada Euro 5 / Euro 6",
        "brand": "Parker Racor",
        "mfr_code": "R120LJ-10M-AQII",
        "oem": "A9584770015",
        "unit": "UN",
        "price": 114.50,
        "stock": 260,
        "tecdoc": "TD-R120LJ10M",
        "fraga": "FRG-PS-120",
        "specs": {"micragem": "10 Micra Aquabloc II", "rosca": "1\"-14 UNS", "copo": "Rosca p/ Copo Acrílico Sensor"},
        "cross": [("OEM", "Mercedes-Benz", "A9584770015"), ("OEM", "Volvo", "20998807"), ("OEM", "VW / MAN", "2R0127177J"), ("EQUIVALENT", "Mann-Filter", "WK1060/3x"), ("EQUIVALENT", "Tecfil", "PSD460/1"), ("EQUIVALENT", "Fleetguard", "FS19914")],
        "rule": {"vehicle_type": "trucks", "brands": ["mercedes-benz", "vw - volkswagen", "volvo", "scania", "iveco", "ford", "daf"], "min_year": 2000, "position": "Chassi Pré-Filtro", "notes": "Aplicação universal Linha Pesada e Semipesada Diesel"},
    },
    {
        "subcat": "FRE-05",
        "sku": "DST-PES-902",
        "name": "Jogo de Lonas de Freio Pneumático 8\" S-Came Caminhões & Carretas (8 Peças)",
        "brand": "Fras-le Heavy Duty",
        "mfr_code": "CA/32-X",
        "oem": "2RP609525",
        "unit": "JOGO",
        "price": 239.00,
        "stock": 140,
        "tecdoc": "TD-CA32X",
        "fraga": "FRG-PS-402",
        "specs": {"largura_pol": "8 polegadas", "rebites_furos": 96, "eixo": "Tração / Truck / Carreta"},
        "cross": [("OEM", "VW / MAN", "2RP609525"), ("OEM", "Mercedes-Benz", "A6954230410"), ("EQUIVALENT", "Duroline", "DC332"), ("EQUIVALENT", "Lonaflex", "L-632")],
        "rule": {"vehicle_type": "trucks", "brands": ["mercedes-benz", "vw - volkswagen", "volvo", "scania", "iveco", "ford", "daf"], "min_year": 1990, "position": "Traseiro / Tração", "notes": "Tambor pneumático linha pesada"},
    },
]


def seed_taxonomy_and_demo_parts(conn: sqlite3.Connection) -> dict:
    cur = conn.cursor()
    subcat_map = {}

    for sys_item in SYSTEMS:
        cur.execute(
            """
            INSERT INTO part_systems (code, slug, name, short_desc, icon_name, accent_color, display_order, tecdoc_assembly_group)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                name=excluded.name,
                short_desc=excluded.short_desc,
                icon_name=excluded.icon_name,
                accent_color=excluded.accent_color,
                display_order=excluded.display_order,
                tecdoc_assembly_group=excluded.tecdoc_assembly_group
            """,
            (
                sys_item["code"],
                sys_item["slug"],
                sys_item["name"],
                sys_item["short_desc"],
                sys_item["icon_name"],
                sys_item["accent_color"],
                sys_item["display_order"],
                sys_item["tecdoc_assembly_group"],
            ),
        )
        sys_id = cur.execute("SELECT id FROM part_systems WHERE code = ?", (sys_item["code"],)).fetchone()[0]

        for idx, (sc_code, sc_slug, sc_name, pos, interval, td_id, fr_code) in enumerate(sys_item["subcategories"], start=1):
            cur.execute(
                """
                INSERT INTO part_subcategories (
                    system_id, code, slug, name, typical_positions, replacement_interval_km,
                    display_order, tecdoc_generic_article_id, fraga_group_code
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    system_id=excluded.system_id,
                    name=excluded.name,
                    typical_positions=excluded.typical_positions,
                    replacement_interval_km=excluded.replacement_interval_km,
                    display_order=excluded.display_order,
                    tecdoc_generic_article_id=excluded.tecdoc_generic_article_id,
                    fraga_group_code=excluded.fraga_group_code
                """,
                (sys_id, sc_code, sc_slug, sc_name, pos, interval, idx, td_id, fr_code),
            )
            sc_id = cur.execute("SELECT id FROM part_subcategories WHERE code = ?", (sc_code,)).fetchone()[0]
            subcat_map[sc_code] = sc_id

    parts_inserted = 0
    apps_inserted = 0

    for item in DEMO_PARTS:
        sc_id = subcat_map[item["subcat"]]
        cur.execute(
            """
            INSERT INTO parts (
                subcategory_id, distributor_sku, name, manufacturer_brand, manufacturer_code,
                oem_code, unit, specs_json, wholesale_price_brl, stock_qty,
                tecdoc_article_id, fraga_part_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(distributor_sku) DO UPDATE SET
                name=excluded.name,
                manufacturer_brand=excluded.manufacturer_brand,
                manufacturer_code=excluded.manufacturer_code,
                oem_code=excluded.oem_code,
                wholesale_price_brl=excluded.wholesale_price_brl,
                stock_qty=excluded.stock_qty,
                specs_json=excluded.specs_json
            """,
            (
                sc_id,
                item["sku"],
                item["name"],
                item["brand"],
                item["mfr_code"],
                item["oem"],
                item["unit"],
                json.dumps(item["specs"], ensure_ascii=False),
                item["price"],
                item["stock"],
                item["tecdoc"],
                item["fraga"],
            ),
        )
        part_id = cur.execute("SELECT id FROM parts WHERE distributor_sku = ?", (item["sku"],)).fetchone()[0]
        parts_inserted += 1

        for ref_type, ref_brand, ref_code in item["cross"]:
            cur.execute(
                """
                INSERT OR IGNORE INTO part_cross_refs (part_id, ref_type, brand_name, ref_code)
                VALUES (?, ?, ?, ?)
                """,
                (part_id, ref_type, ref_brand, ref_code),
            )

        # Aplicar regra automática inteligente sobre os veículos já carregados no banco
        rule = item.get("rule")
        if rule:
            clauses = ["1=1"]
            params = []
            v_type = rule.get("vehicle_type", "cars")
            if v_type:
                clauses.append("b.vehicle_type = ?")
                params.append(v_type)
            if rule.get("brands"):
                b_likes = " OR ".join(["LOWER(b.name) LIKE ? OR LOWER(b.display_name) LIKE ?" for _ in rule["brands"]])
                clauses.append(f"({b_likes})")
                for b in rule["brands"]:
                    params.extend([f"%{b.lower()}%", f"%{b.lower()}%"])
            if rule.get("families"):
                f_in = ",".join(["?" for _ in rule["families"]])
                clauses.append(f"LOWER(mf.name) IN ({f_in})")
                params.extend([f.lower() for f in rule["families"]])
            if rule.get("fuels"):
                fl_likes = " OR ".join(["LOWER(vv.fuel) LIKE ?" for _ in rule["fuels"]])
                clauses.append(f"({fl_likes})")
                params.extend([f"%{fl.lower()}%" for fl in rule["fuels"]])
            if rule.get("transmissions"):
                tr_in = ",".join(["?" for _ in rule["transmissions"]])
                clauses.append(f"vv.transmission IN ({tr_in})")
                params.extend(rule["transmissions"])
            if rule.get("min_year"):
                clauses.append("vv.model_year >= ?")
                params.append(rule["min_year"])
            if rule.get("max_year"):
                clauses.append("vv.model_year <= ?")
                params.append(rule["max_year"])

            where_sql = " AND ".join(clauses)
            sql = f"""
                INSERT OR IGNORE INTO part_applications (part_id, vehicle_version_id, position, application_notes, verified, source)
                SELECT ?, vv.id, ?, ?, 1, 'ENGINE_RULE'
                FROM vehicle_versions vv
                JOIN brands b ON b.id = vv.brand_id
                JOIN model_families mf ON mf.id = vv.family_id
                WHERE {where_sql}
            """
            cur.execute(sql, [part_id, rule["position"], rule["notes"], *params])
            apps_inserted += cur.rowcount if cur.rowcount > 0 else 0

    conn.commit()
    return {
        "systems": len(SYSTEMS),
        "subcategories": len(subcat_map),
        "demo_parts": parts_inserted,
        "demo_applications": apps_inserted,
    }
