"""Fase 6 no README (24/12/2026, F2): fecha a cadeia tabela → ficha → README.

O README é conferido contra as fichas (`test_readme_faseR.py::test_secao_saude_moradia_violencia_igual_as_fichas`);
aqui as fichas são conferidas contra as tabelas versionadas (`docs/auditoria/r8_f6_*.csv`): rodar o gerador das
fichas sem gravar tem de dar exatamente os blocos versionados das seções 10 e 11. E os três valores da HB0 que o
gerador escreve à mão ("menos de 0,02%", "menos de 0,05%", "um em cada quatro") têm de continuar valendo nas tabelas.
"""
import re

import pandas as pd
import pytest

from src.auditoria import r8_f6_fichas as F

FICHAS = ["SA0", "VI0", "HB0", "SA1", "SA2", "SA3", "HB1", "HB2", "HB3", "VI1", "VI2"]


@pytest.fixture(scope="module")
def gerado():
    cap = {}

    def esc(ficha, s10, s11):
        if ficha in F.APROVADA:
            s11 = s11.replace(F.PROPOSTA, F.APROVADA[ficha])
        cap[ficha] = {"": s10.strip(), ":s11": s11.strip()}

    orig = F.escrever
    F.escrever = esc
    try:
        for k in FICHAS:
            getattr(F, k.lower())()
    finally:
        F.escrever = orig
    return cap


@pytest.mark.parametrize("ficha", FICHAS)
def test_fichas_saem_das_tabelas(gerado, ficha):
    t = (F.E / ficha / "ficha.md").read_text(encoding="utf-8")
    for sec, txt in gerado[ficha].items():
        m = re.search(rf"<!-- r8f6:{ficha.lower()}{sec}:inicio -->\n(.*?)\n<!-- r8f6:{ficha.lower()}{sec}:fim -->", t,
                      re.S)
        assert m, f"{ficha}{sec}: bloco não encontrado"
        assert m.group(1) == txt, f"{ficha}{sec} difere do gerado: rode python -m src.auditoria.r8_f6_fichas {ficha}"


def test_valores_escritos_a_mao_na_hb0_valem_nas_tabelas():
    c = pd.read_csv(F.A / "r8_f6_hb0_censo_uf.csv", dtype={"uf": str}).set_index("uf")
    p = pd.read_csv(F.A / "r8_f6_hb0_pnadc.csv", dtype={"uf": str})
    assert c.loc["BR", "pct_ign_ou_imp"] < 0.02                          # "menos de 0,02% dos moradores" (Censo)
    assert p[p.uf == "BR"]["pct_ign"].max() < 0.05                       # "na PNADC, em menos de 0,05%"
    assert 22 <= 100 - c.loc["BR", "pct_conc_grupo"] <= 28               # "cerca de um em cada quatro domicílios"
