"""Fase 6 (Rumo ao 8; SA2): reextrai dos .dbc já guardados (Fase 5) as colunas que faltam ao SA2.

SIM: + `OBITOGRAV`, `OBITOPUERP` (morte materna). SINASC: + `CONSULTAS`, `CONSPRENAT`, `MESPRENAT` (pré-natal).
Nenhum download: usa `data/raw/externos/datasus/<fonte>/dbc/*.dbc` (registrados em `_downloads.csv` na Fase 5) e confere
o SHA-256 de cada .dbc contra esse registro antes de ler. Saída em `<fonte>/parquet_f6/` (o parquet da Fase 5 não muda).

Roda no venv separado (Desvio 39), da raiz do repositório:
    ~/.venvs/r8_datasus/Scripts/python.exe -I -X utf8 src/ingestion/datasus_f6.py <raiz_do_repo>
"""
import csv
import importlib.util
import sys
from datetime import date
from pathlib import Path

from pyreaddbc import dbc2dbf

_spec = importlib.util.spec_from_file_location("datasus_f5", Path(__file__).with_name("datasus_f5.py"))
f5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(f5)

EXTRAS = {
    "sim": ["OBITOGRAV", "OBITOPUERP"],
    "sinasc": ["CONSULTAS", "CONSPRENAT", "MESPRENAT"],
}


def main(raiz: Path) -> None:
    base = raiz / "data" / "raw" / "externos" / "datasus"
    with open(base / "_downloads.csv", encoding="utf-8") as f:
        reg = {(r["fonte"], int(r["ano"])): r for r in csv.DictReader(f)}
    log = base / "_reextracao_f6.csv"
    linhas = []
    for fonte, (_modelo, colunas) in f5.FONTES.items():
        cols = colunas + EXTRAS[fonte]
        (base / fonte / "parquet_f6").mkdir(parents=True, exist_ok=True)
        for ano in f5.ANOS:
            r = reg[(fonte, ano)]
            dbc = base / fonte / "dbc" / r["arquivo"]
            h = f5.sha256(dbc)
            assert h == r["sha256"], (fonte, ano, "SHA-256 do .dbc diverge do registro da Fase 5")
            saida = base / fonte / "parquet_f6" / f"{fonte}_{ano}.parquet"
            dbf = dbc.with_suffix(".dbf")
            dbc2dbf(str(dbc), str(dbf))
            df, ausentes = f5.ler_dbf(dbf, cols)
            dbf.unlink()
            assert len(df) == int(r["linhas"]), (fonte, ano, len(df), r["linhas"])
            df.to_parquet(saida, index=False)
            linhas.append([fonte, ano, r["arquivo"], h, len(df), " ".join(ausentes), date.today().isoformat()])
            print(f"{fonte} {ano}: ok ({len(df)} linhas; ausentes: {ausentes})", flush=True)
    with open(log, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fonte", "ano", "arquivo_dbc", "sha256_dbc", "linhas", "colunas_ausentes", "data_local"])
        w.writerows(linhas)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
