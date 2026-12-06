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


# ------------------------------------------------------------------ adendo do Desvio 76 (A1, pool, A5, A6)
def _totais_sinteticos(semente, n_estratos=6, upas=5):
    rng = np.random.default_rng(semente)
    linhas = []
    for h in range(n_estratos):
        for j in range(upas if h else 1):  # estrato 0 com uma UPA só
            b = rng.uniform(50, 150)
            linhas.append({"estrato": h, "upa": f"{h}-{j}", "A": b * rng.uniform(800, 1200), "B": b,
                           "B2": b * b / rng.uniform(2, 6), "n": int(rng.integers(3, 9))})
    return pd.DataFrame(linhas)


def test_a1_cv_da_razao_reproduz_cv_razao_com_covariancia():
    t1, t2 = _totais_sinteticos(1), _totais_sinteticos(2)
    t2 = t2[t2["upa"] != "3-4"]  # UPA sem ninguém de um termo
    nh = t1.groupby("estrato")["upa"].nunique().rename("n_h").reset_index()
    r = pg.cv_razao_de_totais(t1, t2, nh)
    # à parte: variância e covariância das duas médias pela fórmula estratificada
    z = {}
    m = {}
    for k, t in (("a", t1), ("b", t2)):
        m[k] = t["A"].sum() / t["B"].sum()
        z[k] = ((t["A"] - m[k] * t["B"]) / t["B"].sum()).set_axis(pd.MultiIndex.from_frame(t[["estrato", "upa"]]))
    zz = pd.concat(z, axis=1).fillna(0.0).reset_index()

    def cov(x, y):
        s = 0.0
        for h, gr in zz.groupby("estrato"):
            n = nh.set_index("estrato").loc[h, "n_h"]
            if n > 1:
                s += n / (n - 1) * ((gr[x] * gr[y]).sum() - gr[x].sum() * gr[y].sum() / n)
            else:
                s += (gr[x] * gr[y]).sum()
        return s

    esperado = precisao.cv_razao(m["a"], m["b"], cov("a", "a"), cov("b", "b"), cov("a", "b"))
    assert abs(r["cv"] - esperado) <= 1e-12
    assert abs(r["estimativa"] - m["a"] / m["b"]) <= 1e-12


def test_a1_razao_com_um_termo_pequeno_nao_e_publicavel():
    assert not bool(precisao.publicavel_hiato(25.0, 400.0, 0.05))
    assert bool(precisao.publicavel_hiato(31.0, 400.0, 0.05))


def test_a1_marcar_razao_registro_e_aplicar(parquet_marcas):
    num, den = _celulas(), _celulas()
    den["sexo"] = "Homem"
    pg.definir_modo("registro")
    assert pg.marcar_razao(num, "renda_habitual_real_media", den, "renda_habitual_real_media", 95.0, 100.0) == 95.0
    (reg,) = pg._registro.values()
    assert reg["tipo"] == "razao" and reg["den"]["dominio"]["sexo"] == ["Homem"]
    chave = pg._chave_registro(reg)
    pd.DataFrame({"chave": [chave], "publicavel": [False]}).to_parquet(parquet_marcas)
    pg.definir_modo("aplicar")
    assert np.isnan(pg.marcar_razao(num, "renda_habitual_real_media", den, "renda_habitual_real_media", 95.0, 100.0))
    assert pg.suprimidos() == 1


def test_pool_so_dentro_do_bloco_agrupado():
    cel = pd.concat([_celulas().assign(trimestre=t) for t in (1, 2, 3, 4)], ignore_index=True)
    dom = pg.dominio(cel)
    esp = pg.especificacao("renda", "renda_habitual_real_media")
    with pytest.raises(ValueError):
        pg._periodo({"tabela": "renda", "col_valor": "renda_habitual_real_media", "dominio": dom}, esp)
    per = pg._periodo({"dominio": dom, "agrupado": True}, esp)
    assert per == ("lista", ((2026, 1), (2026, 2), (2026, 3), (2026, 4)))
    assert pg.chave_dominio("renda", "x", dom, True) != pg.chave_dominio("renda", "x", dom)
    pg.definir_modo("registro")
    with pg.agrupar_trimestres():
        pg.marcar(cel, "renda_habitual_real_media", 2050.0)
    pg.marcar(_celulas(), "renda_habitual_real_media", 2050.0)
    assert sorted(bool(r.get("agrupado")) for r in pg._registro.values()) == [False, True]
    pg.definir_modo(None)


def _t4(nk_negra=500.0, ep=0.1):
    from src.processing.sensibilidade_populacao import Z95
    rc = 0.25
    linhas = [{"ano": 2020, "visita": 1, "decimo": d, "raca": r, "n_kish_no_decimo": nk, "publicavel": True,
               "razao_de_chances": np.nan, "rc_ic_inferior": np.nan, "rc_ic_superior": np.nan}
              for d in ("D10", "D01") for r, nk in (("Branca", 800.0), ("Negra", nk_negra))]
    linhas.append({"ano": 2020, "visita": 1, "decimo": "topo10", "raca": "Negra", "n_kish_no_decimo": np.nan,
                   "publicavel": None, "razao_de_chances": rc, "rc_ic_inferior": rc * np.exp(-Z95 * ep),
                   "rc_ic_superior": rc * np.exp(Z95 * ep)})
    return pd.DataFrame(linhas)


def test_a5_razao_de_chances_recupera_ep_e_marca():
    out = pg.marca_razao_de_chances(_t4())
    topo = out[out["decimo"] == "topo10"].iloc[0]
    assert abs(topo["cv_razao_de_chances"] - 0.1) <= 1e-12 and topo["publicavel"] is True
    assert pg.marca_razao_de_chances(_t4(nk_negra=20.0)).query("decimo == 'topo10'")["publicavel"].iloc[0] is False
    assert pg.marca_razao_de_chances(_t4(ep=0.35)).query("decimo == 'topo10'")["publicavel"].iloc[0] is False
    with pytest.raises(KeyError):
        pg.marca_razao_de_chances(_t4()[lambda d: d["decimo"] != "D10"])


def test_a5_ic_gravado_reproduzido_pelo_ep_recuperado():
    from pathlib import Path
    from src.processing.sensibilidade_populacao import Z95
    arq = Path(pg.REPO_ROOT) / "data" / "processed" / "t4_decimos_renda_domiciliar.parquet"
    assert arq.exists(), "parquet versionado ausente (data/processed é versionado; Desvio 84): " + arq.name
    out = pg.marca_razao_de_chances(pd.read_parquet(arq))
    rc = out[out["decimo"].isin(["topo10", "base10"])]
    assert rc["publicavel"].notna().all() and len(rc) > 0
    for lado, sinal in (("rc_ic_inferior", -1), ("rc_ic_superior", 1)):
        rec = rc["razao_de_chances"] * np.exp(sinal * Z95 * rc["cv_razao_de_chances"])
        assert ((rec - rc[lado]).abs() / rc[lado]).max() <= 1e-9


def test_a6_marcas_da_fatia_batem_com_variancia_linearizada():
    from src.inference import variancia
    from src.processing import agregacoes_pnadc as ag
    rng = np.random.default_rng(7)
    n = 600
    sub = pd.DataFrame({"estrato": rng.integers(0, 8, n), "peso": rng.uniform(50, 400, n),
                        "renda": rng.lognormal(7, 0.8, n), "cat": rng.choice(["a", "b", "c"], n, p=[0.6, 0.3, 0.1])})
    sub["upa"] = sub["estrato"].astype(str) + "-" + rng.integers(0, 6, n).astype(str)
    nh = sub.groupby("estrato")["upa"].nunique().rename("n_h").reset_index()
    m = ag._marcas_fatia(sub, nh, categoria="cat")
    w = sub["peso"].to_numpy()
    for c in ("a", "b", "c"):
        y = (sub["cat"] == c).astype(float)
        ep = variancia.erro_padrao_media_design(y, w, sub["upa"], sub["estrato"])
        assert abs(m.loc[c, "cv"] - ep / np.average(y, weights=w)) <= 1e-9
        assert abs(m.loc[c, "n_kish"] - precisao.n_kish(w)) <= 1e-9
    mr = ag._marcas_fatia(sub, nh, y="renda")
    ep = variancia.erro_padrao_media_design(sub["renda"], w, sub["upa"], sub["estrato"])
    assert abs(mr.loc["_", "cv"] - ep / np.average(sub["renda"], weights=w)) <= 1e-9
