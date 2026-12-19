"""Desvio 87 — verificação independente (regra 3) da % negra em Medicina pela CINE 0912 no E6.

Refaz em DuckDB SQL, direto do CSV de cursos dentro do zip do INEP (sem passar pelo parquet da ingestão nem pelo pandas
do `bloco_eh_externos`), a % negra entre declarados em Medicina (`CO_CINE_AREA_DETALHADA` = 0912) e no total da
graduação, por fluxo (ingressantes, matriculados, concluintes), em 2014 e 2023, e compara com
`e6_superior_composicao.parquet`. Tolerância 1e-9 (p.p.). Grava `docs/auditoria/e6_cine_verif.csv`.

Uso: python -m src.auditoria.e6_cine_verif
"""
from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path

import duckdb
import pandas as pd

from src.processing.agregacoes_pnadc import OUTPUT_DIR

RAIZ = Path(__file__).resolve().parents[2]
INEP = RAIZ / "data" / "raw" / "externos" / "inep"
SAIDA = RAIZ / "docs" / "auditoria" / "e6_cine_verif.csv"
TOL = 1e-9
FLUXOS = {"ING": "ingressantes", "MAT": "matriculados", "CONC": "concluintes"}


def _n(c: str) -> str:
    return f"COALESCE(TRY_CAST({c} AS DOUBLE), 0)"


def sql_pct(con, csv: Path, k: str, medicina: bool) -> float:
    filtro = "AND CO_CINE_AREA_DETALHADA = '0912'" if medicina else ""
    q = f"""SELECT 100 * SUM({_n(f'QT_{k}_PRETA')} + {_n(f'QT_{k}_PARDA')})
                       / SUM({_n(f'QT_{k}')} - {_n(f'QT_{k}_CORND')})
            FROM read_csv('{csv.as_posix()}', delim=';', header=true, all_varchar=true, encoding='latin-1', quote='"')
            WHERE TP_NIVEL_ACADEMICO = '1' {filtro}"""
    return float(con.execute(q).fetchone()[0])


def main() -> None:
    e6 = pd.read_parquet(OUTPUT_DIR / "e6_superior_composicao.parquet")
    linhas = []
    tmp = Path(tempfile.mkdtemp(prefix="e6_cine_"))
    try:
        con = duckdb.connect()
        for ano in (2014, 2023):
            membro = f"MICRODADOS_CADASTRO_CURSOS_{ano}.CSV"
            with zipfile.ZipFile(INEP / f"microdados_censo_da_educacao_superior_{ano}.zip") as z:
                nome = [n for n in z.namelist() if n.upper().endswith(membro)][0]
                csv = tmp / membro
                with z.open(nome) as src, open(csv, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 24)
            for k, fluxo in FLUXOS.items():
                for grupo, recorte, med in (("Medicina (CINE 0912)", "curso (CINE detalhada)", True),
                                            ("Total", "Total", False)):
                    pub = e6[(e6["ano"] == ano) & (e6["recorte"] == recorte) & (e6["grupo"] == grupo)
                             & (e6["fluxo"] == fluxo)]["pct_negra_entre_declarados"]
                    ind = sql_pct(con, csv, k, med)
                    dif = abs(float(pub.iloc[0]) - ind)
                    linhas.append({"item": f"E6 {ano} {grupo} {fluxo} % negra entre declarados",
                                   "publicado": float(pub.iloc[0]), "independente": ind, "diferenca": dif,
                                   "tolerancia": TOL, "passa": bool(dif <= TOL)})
            csv.unlink()
        con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    v = pd.DataFrame(linhas)
    v.to_csv(SAIDA, index=False)
    print(f"verificações: {int(v['passa'].sum())} de {len(v)}; máx. dif. {v['diferenca'].max():.2e}")


if __name__ == "__main__":
    main()
