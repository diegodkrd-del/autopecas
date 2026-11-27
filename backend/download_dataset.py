"""
Baixa o snapshot oficial aberto da base FIPE + Fichas Técnicas (CaiqueDourado/fipe-ficha-tecnica-veiculos)
ou fallback fipex-labs/dataset para processamento 100% local sem limites de requisição.
"""
import gzip
import json
import os
import shutil
import sys
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "AutoEncyclo-B2B-ETL/1.0 (Python urllib)",
    "Accept": "application/vnd.github+json",
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest_path: str) -> None:
    print(f"[DOWNLOAD] {url} -> {dest_path}")
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=180) as resp, open(dest_path, "wb") as out:
        total = int(resp.headers.get("Content-Length", 0) or 0)
        downloaded = 0
        chunk_size = 1024 * 512
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out.write(chunk)
            downloaded += len(chunk)
            if total:
                pct = (downloaded / total) * 100
                print(f"\r  Progresso: {downloaded / 1e6:.1f} MB / {total / 1e6:.1f} MB ({pct:.1f}%)", end="", flush=True)
        print()


def main() -> int:
    target_sqlite = os.path.join(RAW_DIR, "source_veiculos.sqlite")
    if os.path.exists(target_sqlite) and os.path.getsize(target_sqlite) > 1_000_000:
        print(f"[OK] Base bruta já disponível em {target_sqlite} ({os.path.getsize(target_sqlite)/1e6:.1f} MB)")
        return 0

    release_api = "https://api.github.com/repos/CaiqueDourado/fipe-ficha-tecnica-veiculos/releases/latest"
    print("[INFO] Consultando última release do dataset FIPE + Fichas Técnicas...")
    rel = fetch_json(release_api)
    assets = rel.get("assets", [])
    print("[INFO] Assets encontrados:", [(a["name"], f"{a['size']/1e6:.1f}MB") for a in assets])

    sqlite_asset = next((a for a in assets if a["name"].endswith(".sqlite.gz") or a["name"].endswith(".db.gz")), None)
    if sqlite_asset:
        gz_path = os.path.join(RAW_DIR, sqlite_asset["name"])
        if not os.path.exists(gz_path) or os.path.getsize(gz_path) < sqlite_asset["size"] * 0.95:
            download_file(sqlite_asset["browser_download_url"], gz_path)
        print("[INFO] Descompactando banco SQLite bruto localmente...")
        with gzip.open(gz_path, "rb") as f_in, open(target_sqlite, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out, length=1024 * 1024)
        print(f"[OK] Descompactado: {target_sqlite} ({os.path.getsize(target_sqlite)/1e6:.1f} MB)")
        return 0

    print("[WARN] Nenhum asset .sqlite.gz encontrado na release:", [a["name"] for a in assets])
    return 1


if __name__ == "__main__":
    sys.exit(main())
