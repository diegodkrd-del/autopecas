# AutoEncyclo B2B — Enciclopédia de Veículos (2000–2027) & Catálogo de Autopeças

Plataforma completa para distribuidores de autopeças com **93 montadoras oficiais**, **981 famílias de modelos**, **25.489 versões/anos (2000 a 2027)** enriquecidas com **23.500 fichas técnicas mecânicas de fábrica**, dividida nos **10 Sistemas Tradicionais e 88 Subcategorias** de reposição automotiva.

## Como Iniciar Localmente
1. Clique duas vezes em `iniciar_sistema.bat` (ou execute `backend/server.py` com Python 3.11+).
2. Acesse `http://127.0.0.1:8765` no navegador.

## Principais Módulos Entregues
- **Front-end Clean Bento Sandbox (Fundo Branco `#FFFFFF`):**
  - **Bloco 01:** Montadora (Principais da frota nacional ou Todas as 93 marcas).
  - **Bloco 02:** Família do Modelo e filtro por Carroceria (*Passeio, Sedan, SUV, Picape, Utilitário*).
  - **Bloco 03:** Seletor de Ano (`2000` até `2027`) + Motorização, Válvulas, Combustível, Câmbio e Código FIPE.
  - **Faixa Mecânica Travada:** Exibe direção de fábrica, freios, suspensão, tração, potência/torque e valor FIPE.
  - **Bloco 04 & 05:** Os 10 Sistemas e 88 Subdivisões tradicionais sempre estruturados, com cartões de SKU, Código Original (OEM), equivalentes (*Cross-Reference*) e gaveta **"Serve Também Em" (Intercambialidade)**.
- **Alimentação Completa (Itens 1, 2 e 3):**
  1. **Importador ERP CSV / Excel (`.xlsx`):** Upload direto pela interface com planilha modelo inclusa + cadastro manual rápido por faixa de anos.
  2. **Herança Inteligente entre Anos:** Clonagem em 1 clique da grade de peças de um ano para outro ou propagação automática na família inteira.
  3. **Conector Padrão TecDoc & Catálogo Fraga:** Schema e endpoint REST prontos com chaves `tecdoc_ktype`, `tecdoc_article_id`, `tecdoc_generic_article_id` e `fraga_part_id`.
- **Atualização Anual Constante ("1-Click Sync"):**
  - Sincronizador incremental idempotente via API oficial da FIPE que adiciona novos anos e lançamentos sem sobrescrever vínculos de peças existentes.
