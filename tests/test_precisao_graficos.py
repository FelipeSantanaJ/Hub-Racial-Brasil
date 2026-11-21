"""T4 da regra de supressão no grão plotado (Fase 8, 8.2 i; docs/auditoria/r8_f8_precisao_graficos_desenho.md)."""
import numpy as np
import pandas as pd
import pytest

from src.inference import precisao
from src.processing import precisao_graficos as pg


def _celulas(tabela="renda"):
    return pd.DataFrame({"nivel_geografico": ["brasil", "brasil"], "geografia": ["Brasil", "Brasil"],
                         "ano": [2026, 2026], "trimestre": [2, 2], "raca_cor": ["Preta", "Parda"],
                         "sexo": ["Mulher", "Mulher"], "faixa_etaria": ["25-39", "25-39"],
                         "renda_habitual_real_media": [2000.0, 2100.0], pg.COLUNA_TABELA: [tabela, tabela]})


@pytest.fixture
def parquet_marcas(tmp_path, monkeypatch):
    destino = tmp_path / "precisao_graficos.parquet"
    monkeypatch.setattr(pg, "DESTINO", destino)
    yield destino
    pg.definir_modo(None)


def _gravar(destino, publicavel: bool, n_kish: float, cv: float):
    cel = _celulas()
    chave = pg.chave_dominio("renda", "renda_habitual_real_media", pg.dominio(cel))
    assert bool(precisao.publicavel([n_kish], [cv])[0]) is publicavel
    pd.DataFrame({"chave": [chave], "n_kish": [n_kish], "cv": [cv], "publicavel": [publicavel]}).to_parquet(destino)


def test_ponto_com_n_kish_menor_que_30_e_mascarado(parquet_marcas):
    _gravar(parquet_marcas, publicavel=False, n_kish=12.0, cv=0.05)
    pg.definir_modo("aplicar")
    assert np.isnan(pg.marcar(_celulas(), "renda_habitual_real_media", 2050.0))
    assert pg.suprimidos() == 1


def test_ponto_publicavel_nao_e_mascarado(parquet_marcas):
    _gravar(parquet_marcas, publicavel=True, n_kish=400.0, cv=0.04)
    pg.definir_modo("aplicar")
    assert pg.marcar(_celulas(), "renda_habitual_real_media", 2050.0) == 2050.0
    assert pg.suprimidos() == 0


def test_aplicar_sem_parquet_falha(parquet_marcas):
    assert not parquet_marcas.exists()
    with pytest.raises(FileNotFoundError):
        pg.definir_modo("aplicar")


def test_dominio_ausente_do_parquet_falha(parquet_marcas):
    _gravar(parquet_marcas, publicavel=True, n_kish=400.0, cv=0.04)
    pg.definir_modo("aplicar")
    outra = _celulas()
    outra["sexo"] = "Homem"
    with pytest.raises(KeyError):
        pg.marcar(outra, "renda_habitual_real_media", 2050.0)


def test_suavizacao_nao_muda_valores_e_some_com_trimestre_suprimido(parquet_marcas):
    _gravar(parquet_marcas, publicavel=True, n_kish=400.0, cv=0.04)
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
    pg.definir_modo(None)
    antes = pg.suavizar(s)
    pg.definir_modo("aplicar")
    assert pg.suavizar(s).equals(antes)  # sem supressão: idêntica
    m = s.copy()
    m.iloc[4] = np.nan
    depois = pg.suavizar(m)
    # janela par centrada do pandas em i cobre [i-2, i+1]: os pontos que veem o índice 4 são 3..6
    janela = depois.index[(depois.index >= 3) & (depois.index <= 6)]
    assert depois.loc[janela].isna().all()
    fora = depois.index.difference(janela)
    pd.testing.assert_series_equal(depois.loc[fora], antes.loc[fora])


def test_registro_anota_sem_mudar_valor():
    pg.definir_modo("registro")
    try:
        assert pg.marcar(_celulas(), "renda_habitual_real_media", 2050.0) == 2050.0
        assert len(pg._registro) == 1
    finally:
        pg.definir_modo(None)


def test_modo_none_nao_marca():
    pg.definir_modo(None)
    cel = _celulas().drop(columns=pg.COLUNA_TABELA)
    assert pg.marcar(cel, "renda_habitual_real_media", 2050.0) == 2050.0


# Células plotadas diretamente (desenho, item 4): marca da própria linha.
def _linhas(marcas):
    return pd.DataFrame({"estimativa": [1.0, 2.0, 3.0], "ic": [0.5, 1.5, 2.5], "publicavel": marcas})


def test_mascarar_linhas_poe_nan_so_nas_nao_publicaveis(parquet_marcas):
    _gravar(parquet_marcas, True, 100.0, 0.05)
    pg.definir_modo("aplicar")
    out = pg.mascarar_linhas(_linhas([True, False, True]), ["estimativa", "ic"])
    assert out["estimativa"].isna().tolist() == [False, True, False]
    assert out["ic"].isna().tolist() == [False, True, False]
    assert pg.suprimidos() == 1


def test_mascarar_linhas_falha_com_marca_nula(parquet_marcas):
    _gravar(parquet_marcas, True, 100.0, 0.05)
    pg.definir_modo("aplicar")
    with pytest.raises(ValueError):
        pg.mascarar_linhas(_linhas([True, None, True]), ["estimativa"])
    with pytest.raises(KeyError):
        pg.mascarar_linhas(_linhas([True, True, True]).drop(columns="publicavel"), ["estimativa"])


def test_mascarar_linhas_fora_do_aplicar_nao_muda():
    pg.definir_modo(None)
    df = _linhas([False, False, None])
    assert pg.mascarar_linhas(df, ["estimativa"]) is df
