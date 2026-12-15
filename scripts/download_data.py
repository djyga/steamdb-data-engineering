"""Télécharge le dump SteamDB depuis les releases de leinstay/steamdb vers data/raw/.

Usage:
    python scripts/download_data.py                      # version figée du projet
    python scripts/download_data.py --tag latest         # dernière version
    python scripts/download_data.py --file steamdb.min.json.gz
"""

import argparse
import shutil
import sys
import urllib.request
from pathlib import Path

REPO = "leinstay/steamdb"
DEFAULT_TAG = "2026-12-03" #j'ai changer la version de la db a une version plus recente avant de proceder au nettoyage la premiere version ete celle du #"2026-11-11"  # version utilisée par le projet
COPIE = "https://github.com/justsamyyyy/steamdb-data-engineering/releases/download/data-2026-12-03"
FILES = ("steamdb.json", "steamdb.min.json", "steamdb.min.json.gz")
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def build_url(tag: str, filename: str) -> str:
    if tag == DEFAULT_TAG:
        return f"{COPIE}/{filename}"
    if tag == "latest":
        return f"https://github.com/{REPO}/releases/latest/download/{filename}"
    return f"https://github.com/{REPO}/releases/download/{tag}/{filename}"


def download(url: str, dest: Path) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url) as resp, open(tmp, "wb") as out:
        total = int(resp.headers.get("Content-Length", 0))
        done = 0
        while chunk := resp.read(1 << 20):
            out.write(chunk)
            done += len(chunk)
            if total:
                print(f"\r{done / 1e6:,.0f} / {total / 1e6:,.0f} Mo", end="", flush=True)
    print()
    if total and tmp.stat().st_size != total:
        tmp.unlink()
        sys.exit(f"Téléchargement incomplet : {url}")
    shutil.move(tmp, dest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tag", default=DEFAULT_TAG, help=f"tag de release ou 'latest' (défaut : {DEFAULT_TAG})")
    parser.add_argument("--file", default="steamdb.min.json.gz", choices=FILES, help="fichier à télécharger")
    parser.add_argument("--force", action="store_true", help="re-télécharger même si le fichier existe")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    dest = RAW_DIR / args.file
    if dest.exists() and not args.force:
        print(f"Déjà présent : {dest} (utilise --force pour re-télécharger)")
        return

    url = build_url(args.tag, args.file)
    print(f"Téléchargement de {url}")
    download(url, dest)
    print(f"OK -> {dest}")


if __name__ == "__main__":
    main()
