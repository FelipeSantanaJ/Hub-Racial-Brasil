"""HB1 (Rumo ao 8, Fase 6), item 5: harmonização dos indicadores de habitação, um caso por código e período.

Códigos dos dicionários oficiais da Visita 1 (2016–2025), lidos em 20/11/2026 (ficha HB1 §13).
"""
import numpy as np
import pandas as pd
import pytest

from src.processing.agregacoes_habitacao import construir_indicadores


def _linha(ano, **kw):
    base = {"ano": ano, "S01002": "1", "S01007": "1", "S01017": "1", "V2001": 2, "S01006": 1,
            "S01011": np.nan, "S01011A": np.nan, "S01011B": np.nan, "S01011C": np.nan,
            "S01012": np.nan, "S01012A": np.nan}
    base.update(kw)
    return base


def _ind(linhas):
    return construir_indicadores(pd.DataFrame(linhas))


@pytest.mark.parametrize("codigo,esperado", [("1", 1.0), ("2", 0.0), ("3", 0.0), ("4", 0.0), ("5", 0.0)])
def test_esgoto_s01012_2016_2018(codigo, esperado):
    for ano, banheiro in [(2016, {"S01011": 1}), (2018, {"S01011A": 1})]:
        r = _ind([_linha(ano, S01012=codigo, **banheiro)])
        assert r["esgoto_adequado"].iloc[0] == esperado
        assert r["esgoto_adequado_com_banheiro"].iloc[0] == esperado


@pytest.mark.parametrize("codigo,esperado", [("1", 1.0), ("2", 1.0), ("3", 0.0), ("4", 0.0), ("5", 0.0),
                                             ("6", 0.0), ("7", 0.0)])
def test_esgoto_s01012a_2019_mais(codigo, esperado):
    r = _ind([_linha(2025, S01011A=1, S01012A=codigo)])
    assert r["esgoto_adequado"].iloc[0] == esperado


def test_sem_banheiro_nem_sanitario_conta_como_nao_adequado():
    r = _ind([_linha(2016, S01011=0), _linha(2025, S01011A=0, S01011B=0, S01011C="2"),
              _linha(2025, S01011A=0, S01011C="2")])
    assert list(r["esgoto_adequado"]) == [0.0, 0.0, 0.0]
    assert r["esgoto_adequado_com_banheiro"].isna().all()
    assert list(r["sem_banheiro_nem_sanitario"]) == [1.0, 1.0, 1.0]


def test_vazio_com_banheiro_ou_sanitario_continua_vazio():
    r = _ind([_linha(2025, S01011A=1), _linha(2025, S01011A=0, S01011C="1"), _linha(2025, S01011A=0, S01011B=1),
              _linha(2016, S01011=2), _linha(2025)])
    assert r["esgoto_adequado"].isna().all()


def test_banheiro_2016_fora_da_serie():
    r = _ind([_linha(2016, S01011=1), _linha(2016, S01011=0), _linha(2017, S01011A=1), _linha(2017, S01011A=0)])
    assert r["tem_banheiro_exclusivo"].isna().tolist() == [True, True, False, False]
    assert r["tem_banheiro_exclusivo"].iloc[2:].tolist() == [1.0, 0.0]
    assert r["tem_banheiro_ou_sanitario_2016"].iloc[:2].tolist() == [1.0, 0.0]
    assert r["tem_banheiro_ou_sanitario_2016"].iloc[2:].isna().all()


@pytest.mark.parametrize("codigo,esperado", [("1", 1.0), ("2", 1.0), ("3", 0.0), ("4", 0.0), ("5", 0.0), ("6", 0.0)])
def test_parede(codigo, esperado):
    assert _ind([_linha(2025, S01002=codigo)])["parede_alvenaria"].iloc[0] == esperado


@pytest.mark.parametrize("codigo,esperado", [("1", 1.0), ("2", 0.0), ("6", 0.0)])
def test_agua(codigo, esperado):
    assert _ind([_linha(2016, S01007=codigo)])["agua_rede_geral"].iloc[0] == esperado


@pytest.mark.parametrize("codigo,esperado", [("1", 1.0), ("2", 1.0), ("3", 0.0), ("7", 0.0)])
def test_imovel(codigo, esperado):
    assert _ind([_linha(2025, S01017=codigo)])["imovel_proprio"].iloc[0] == esperado


def test_adensamento():
    r = _ind([_linha(2025, V2001=5, S01006=2), _linha(2025, V2001=4, S01006=2), _linha(2025, V2001=3, S01006=0)])
    assert r["adensamento_excessivo"].iloc[0] == 1.0
    assert r["adensamento_excessivo"].iloc[1] == 0.0
    assert np.isnan(r["adensamento_excessivo"].iloc[2])
