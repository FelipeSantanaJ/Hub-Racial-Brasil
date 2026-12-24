"""Desvio 87: os números de Medicina pela CINE 0912 na ficha E6 saem de `e6_superior_composicao.parquet`."""
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
PQ = RAIZ / "data" / "processed" / "e6_superior_composicao.parquet"
FICHA = RAIZ / "docs" / "studies" / "E6" / "ficha.md"


def _f(x: float, casas: int = 1) -> str:
    return f"{x:.{casas}f}".replace(".", ",").replace("-", "−")


@pytest.fixture(scope="module")
def dados():
    # revisão 5 (A4): o parquet é versionado; ausente = checkout quebrado, não teste pulado
    assert PQ.exists(), "e6_superior_composicao.parquet é versionado e não está no checkout"
    return pd.read_parquet(PQ), FICHA.read_text(encoding="utf-8")


def _v(d, ano, recorte, grupo, fluxo, col="pct_negra_entre_declarados"):
    return float(d[(d["ano"] == ano) & (d["recorte"] == recorte) & (d["grupo"] == grupo) & (d["fluxo"] == fluxo)][col].iloc[0])


def test_linha_da_tabela(dados):
    d, ficha = dados
    m = ("curso (CINE detalhada)", "Medicina (CINE 0912)", "ingressantes")
    tot23 = d[(d["ano"] == 2023) & (d["recorte"] == m[0]) & (d["grupo"] == m[1]) & (d["fluxo"] == m[2])]["total"].iloc[0]
    linha = (f"| Medicina (CINE 0912, principal desde o Desvio 87) | {_f(_v(d, 2014, *m, 'pct_nao_declarada'))} | "
             f"{_f(_v(d, 2014, *m))} | {_f(_v(d, 2023, *m, 'pct_nao_declarada'))} | **{_f(_v(d, 2023, *m))}** | "
             f"{round(tot23 / 1000)} mil |")
    assert linha in ficha


def test_matriculados_concluintes_e_h3(dados):
    d, ficha = dados
    cine = ("curso (CINE detalhada)", "Medicina (CINE 0912)")
    mat, conc = _v(d, 2023, *cine, "matriculados"), _v(d, 2023, *cine, "concluintes")
    assert f"matriculados {_f(mat)}% negros e concluintes {_f(conc)}%" in ficha
    difs = [_v(d, 2023, *cine, fl) - _v(d, 2023, "Total", "Total", fl)
            for fl in ("ingressantes", "matriculados", "concluintes")]
    assert all(x < -10 for x in difs)  # H3 confirmada pela CINE nos três fluxos (limiar fixado: 10 p.p.)
    assert (f"ingressantes ({_f(difs[0])} p.p. em relação ao total), matriculados ({_f(difs[1])}) e concluintes "
            f"({_f(difs[2])})") in ficha.replace("\n  ", " ")
    assert f"Em Medicina, {round(mat)}% dos estudantes são negros, contra " \
           f"{round(_v(d, 2023, 'Total', 'Total', 'matriculados'))}% no conjunto da graduação (2023)" in ficha
