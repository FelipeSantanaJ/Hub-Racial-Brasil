"""Fase 6, F3, bloco 1: descompressão dos .dbc do DATASUS (único passo que usa biblioteca de terceiros do formato).

Roda no venv separado `~/.venvs/r8_datasus` (pyreaddbc), como arquivo, sem importar nada de `src/`. Para cada arquivo
do bloco 1 (desenho §4 e §10): confere o SHA-256 contra `data/raw/externos/datasus/_downloads.csv` e grava o `.dbf`
em `data/raw/fase6_f3/dbf/` (fora do git). A leitura do DBF é feita por `fase6_f3_datasus.py`, com código próprio.

Uso: ~/.venvs/r8_datasus/Scripts/python -I -X utf8 src/auditoria/fase6_f3_dbc.py [raiz]
"""
import csv
import hashlib
import sys
from pathlib import Path

import pyreaddbc

ARQUIVOS = [("sim", a) for a in (2022, 2023, 2024)] + [("sinasc", a) for a in (2015, 2022, 2023, 2024)]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def main(raiz: Path) -> int:
    base = raiz / "data/raw/externos/datasus"
    reg = {(r["fonte"], int(r["ano"])): r for r in csv.DictReader(open(base / "_downloads.csv", encoding="utf-8"))}
    saida = raiz / "data/raw/fase6_f3/dbf"
    saida.mkdir(parents=True, exist_ok=True)
    erros = 0
    for fonte, ano in ARQUIVOS:
        r = reg[(fonte, ano)]
        dbc = base / fonte / "dbc" / r["arquivo"]
        ok = sha256(dbc) == r["sha256"]
        print(f"{r['arquivo']}: SHA-256 {'confere' if ok else 'NAO CONFERE'}")
        if not ok:
            erros += 1
            continue
        dbf = saida / (dbc.stem + ".dbf")
        if not dbf.exists():
            pyreaddbc.dbc2dbf(str(dbc), str(dbf))
        print(f"  -> {dbf.name} ({dbf.stat().st_size / 1e6:.0f} MB)")
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]))
