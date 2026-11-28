"""
Aplica os dados iniciais da revenda cliente preenchidos no Assistente de Instalação (.EXE)
diretamente no banco local `data/autoencyclo.sqlite`.
"""
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from store_hub import update_store_settings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_JSON = os.path.join(BASE_DIR, "initial_client_config.json")
DB_PATH = os.path.join(BASE_DIR, "data", "autoencyclo.sqlite")


def main() -> None:
    if not os.path.exists(CFG_JSON) or not os.path.exists(DB_PATH):
        return
    with open(CFG_JSON, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    update_store_settings(conn, cfg)
    conn.close()
    print("[SETUP] Configuração inicial da loja gravada com sucesso!")


if __name__ == "__main__":
    main()
