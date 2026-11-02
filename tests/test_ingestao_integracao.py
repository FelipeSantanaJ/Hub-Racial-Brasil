"""Filtros e junções de ingestão do bloco de integração que não tinham teste (Rumo ao 8, tarefa 1.5d; problema 8
do anexo A): `_censo_i1` (I1), `base_h34` (H3.4) e o pareamento de `gerar_pares` (H4.2). Dados sintéticos."""
import duckdb
import numpy as np
import pandas as pd
import pytest

from src.processing import bloco_integracao as BI


# ------------------------------------------------------------------------------------------------ I1: Censo
def _censo_sintetico(tmp_path) -> str:
    linhas = [  # P0130 espécie do domicílio; P0180 faixa de idade de 5 anos (05 = 20–24, ficha I1); P0210 cor
        dict(P0130="01", P0180="05", P0210="1", P0950="1", P1080="1500", MP1080="0"),   # entra, ocupada com renda
        dict(P0130="05", P0180="17", P0210="2", P0950="1", P1080="0", MP1080="0"),      # entra, renda 0 → sem renda
        dict(P0130="01", P0180="04", P0210="1", P0950="1", P1080="900", MP1080="0"),    # 15–19: fora (20+)
        dict(P0130="02", P0180="06", P0210="1", P0950="1", P1080="900", MP1080="0"),    # espécie 02: fora
        dict(P0130="01", P0180="06", P0210="9", P0950="1", P1080="900", MP1080="0"),    # cor ignorada: fora
        dict(P0130="01", P0180="06", P0210="4", P0950="2", P1080="700", MP1080="1"),    # não ocupada: sem renda
        dict(P0130="01", P0180="06", P0210="5", P0950="1", P1080="abc", MP1080="1"),    # renda ilegível → NULL
        dict(P0130="01", P0180="5", P0210="1", P0950="1", P1080="900", MP1080="0"),     # código sem zero: fora
    ]
    df = pd.DataFrame(linhas).assign(P0020="35", P0100=[str(i) for i in range(len(linhas))], P0110="10.5")
    df.to_parquet(tmp_path / "pessoas.parquet", index=False)
    return (tmp_path / "*.parquet").as_posix()


def test_censo_i1_filtros(tmp_path):
    d = BI._censo_i1(_censo_sintetico(tmp_path)).sort_values("dom").reset_index(drop=True)
    assert d["dom"].tolist() == [0, 1, 5, 6]
    assert d["raca"].tolist() == [1, 2, 4, 5]
    assert d["ocup_renda"].fillna(False).tolist() == [True, False, False, False]
    assert d.loc[0, "renda"] == pytest.approx(1500) and np.isnan(d.loc[3, "renda"])
    assert d["nao_imputado"].tolist() == [True, True, False, False]
    assert d["w"].tolist() == [10.5] * 4 and (d["uf"] == 35).all()


# ------------------------------------------------------------------------------------------------ H3.4: POF
def test_montar_h34_juncoes():
    m = pd.DataFrame({"COD_UPA": ["1", "1", "1", "2", "3"], "NUM_DOM": ["01", "01", "01", "01", "01"],
                      "V0405": ["1", "2", "3", "4", "5"], "PESO_FINAL": ["2", "2", "2", "3", "4"],
                      "RENDA_DISP_PC": ["100", "100", "x", "50", "70"]})
    dom = pd.DataFrame({"COD_UPA": ["1", "2", "3"], "NUM_DOM": ["01", "01", "01"], "V0217": ["1", "2", "1"]})
    alu = pd.DataFrame({"COD_UPA": ["1", "1", "2"], "NUM_DOM": ["01", "01", "01"], "V8000_DEFLA": ["300", "200", "abc"]})
    r = BI._montar_h34(m, dom, alu)
    assert len(r) == 5  # left join não duplica pessoas
    assert r["moradores"].tolist() == [3, 3, 3, 1, 1]
    assert r["aluguel_mensal"].iloc[:3].tolist() == [500, 500, 500]  # soma dos aluguéis do domicílio
    # Risco latente: aluguel ilegível vira NaN e a soma do domicílio dá 0 (groupby.sum), não NaN — o domicílio entraria
    # como "própria" com riqueza 0. Sem efeito hoje: 0 de 48.935 valores ilegíveis na POF 2017–18 (conferido 02/11/2026).
    assert r["aluguel_mensal"].iloc[3] == 0
    assert np.isnan(r["aluguel_mensal"].iloc[4])  # domicílio sem aluguel estimado: NaN (fica fora de "própria")
    assert r["raca"].tolist()[:2] == ["Branca", "Negra"] and pd.isna(r["raca"].iloc[2])  # Amarela fora
    assert r["raca"].tolist()[3:] == ["Negra", "Indígena"]
    assert r["renda_pc"].tolist() == [100, 100, 0, 50, 70]  # ilegível → 0
    assert r["V0217"].tolist() == ["1", "1", "1", "2", "1"]


# ------------------------------------------------------------------------------------------------ H4.2: pares
def _pessoa(**k):
    base = dict(UF="35", Estrato="3510", UPA="1", V1008="01", V1014="1", V2003="01", V2007="1", V2008="10",
                V20081="05", V20082="1980", idade=40, raca="Branca", VD3004="5", V1028=100.0, estado="ocupado", visita=1)
    base.update(k)
    return base


def _parear(b0: list[dict], b1: list[dict]) -> pd.DataFrame:
    con = duckdb.connect()
    con.register("b0_df", pd.DataFrame(b0))
    con.register("b1_df", pd.DataFrame(b1))
    con.execute("CREATE TABLE b0 AS SELECT * FROM b0_df")
    con.execute("CREATE TABLE b1 AS SELECT * FROM b1_df")
    dups = BI._parear(con, 2020, 1)
    return con.execute("SELECT * FROM pu ORDER BY upa").df(), dups


def test_pareamento_mesma_pessoa():
    b0 = [_pessoa(UPA="1"),                                       # par válido
          _pessoa(UPA="2"),                                       # sexo muda: não é a mesma pessoa
          _pessoa(UPA="3"),                                       # visita salta 2: fora
          _pessoa(UPA="4", V20082="9999", idade=30),              # nascimento ignorado, idade +1: par
          _pessoa(UPA="5", V20082="9999", idade=30),              # nascimento ignorado, idade +2: fora
          _pessoa(UPA="6", idade=17),                             # menor de 18 em t: fora
          _pessoa(UPA="7", V20081="06")]                          # mês de nascimento muda: fora
    b1 = [_pessoa(UPA="1", visita=2, estado="desocupado"),
          _pessoa(UPA="2", visita=2, V2007="2"),
          _pessoa(UPA="3", visita=3),
          _pessoa(UPA="4", V20082="9999", idade=31, visita=2),
          _pessoa(UPA="5", V20082="9999", idade=32, visita=2),
          _pessoa(UPA="6", idade=18, visita=2),
          _pessoa(UPA="7", visita=2)]
    pu, dups = _parear(b0, b1)
    assert pu["upa"].tolist() == ["1", "4"] and dups == 0
    assert pu.loc[0, "estado0"] == "ocupado" and pu.loc[0, "estado1"] == "desocupado"
    assert pu.loc[0, "ano"] == 2020 and pu.loc[0, "trimestre"] == 1


def test_pareamento_descarta_duplicados():
    b0 = [_pessoa(UPA="1"), _pessoa(UPA="2")]
    b1 = [_pessoa(UPA="1", visita=2), _pessoa(UPA="1", visita=2, V1014="1"), _pessoa(UPA="2", visita=2)]
    pu, dups = _parear(b0, b1)
    assert pu["upa"].tolist() == ["2"] and dups == 1
