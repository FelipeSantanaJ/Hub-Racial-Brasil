"""CV a partir de totais por UPA (src/inference/precisao.py) contra a linearização de
src/inference/variancia.py, e a regra de supressão (R8, Ponto de parada 3)."""
import numpy as np
import pandas as pd
import pytest

from src.inference import precisao, variancia


def _amostra(seed=0, n=6000, upa_unica=True):
    rng = np.random.default_rng(seed)
    estrato = rng.integers(0, 40, size=n)
    upa = estrato * 10 + rng.integers(0, 6, size=n)
    if upa_unica:  # estrato 39 com uma só UPA
        upa = np.where(estrato == 39, 390, upa)
    efeito = rng.normal(0, 0.3, size=400)[upa]
    df = pd.DataFrame({
        "estrato": estrato, "upa": upa,
        "w": rng.uniform(100, 900, size=n),
        "raca": rng.choice(["Branca", "Negra", "Indígena"], p=[0.45, 0.53, 0.02], size=n),
        "sexo": rng.choice(["H", "M"], size=n),
        "y": np.exp(7.5 + efeito + rng.normal(0, 0.7, size=n)),
        "tem_y": rng.random(n) < 0.6,
    })
    return df


def _totais(df, chaves, dominio, y):
    d = df[dominio].assign(wy=lambda x: x["w"] * x[y])
    return (d.groupby([*chaves, "estrato", "upa"]).agg(A=("wy", "sum"), B=("w", "sum"), n=("w", "size"))
            .reset_index())


def _n_h(df):
    return df.groupby("estrato")["upa"].nunique().rename("n_h").reset_index()


def test_media_bate_com_linearizacao():
    df = _amostra()
    dom = df["tem_y"].to_numpy()
    res = precisao.cv_de_totais_upa(_totais(df, ["raca", "sexo"], dom, "y"), ["raca", "sexo"], _n_h(df))
    assert len(res) == 6
    for _, r in res.iterrows():
        cel = (df["raca"] == r["raca"]).to_numpy() & (df["sexo"] == r["sexo"]).to_numpy() & dom
        # universo = todas as linhas (y zerado fora do domínio para não sair do universo)
        ep = variancia.erro_padrao_media_design(np.where(cel, df["y"], 0.0), df["w"], df["upa"], df["estrato"],
                                                dominio=cel)
        media = np.average(df["y"][cel], weights=df["w"][cel])
        assert r["estimativa"] == pytest.approx(media, rel=1e-12)
        assert r["ep"] == pytest.approx(ep, rel=1e-6)
        assert r["n"] == cel.sum()


def test_proporcao_bate_com_linearizacao():
    df = _amostra(seed=1)
    df["ind"] = (df["y"] > 2500).astype(float)
    dom = df["tem_y"].to_numpy()
    res = precisao.cv_de_totais_upa(_totais(df, ["raca"], dom, "ind"), ["raca"], _n_h(df))
    for _, r in res.iterrows():
        cel = (df["raca"] == r["raca"]).to_numpy() & dom
        ep = variancia.erro_padrao_media_design(np.where(cel, df["ind"], 0.0), df["w"], df["upa"], df["estrato"],
                                                dominio=cel)
        assert r["ep"] == pytest.approx(ep, rel=1e-6)


def test_total_bate_com_linearizacao_sem_upa_unica():
    df = _amostra(seed=2, upa_unica=False)
    dom = np.ones(len(df), bool)
    res = precisao.cv_de_totais_upa(_totais(df, ["raca"], dom, "y"), ["raca"], _n_h(df), tipo="total")
    for _, r in res.iterrows():
        cel = (df["raca"] == r["raca"]).to_numpy()
        var, _ = variancia.variancia_linearizada(np.where(cel, df["w"], 0.0), df["upa"], df["estrato"])
        assert r["estimativa"] == pytest.approx(df["w"][cel].sum())
        assert r["ep"] == pytest.approx(np.sqrt(var), rel=1e-6)


def test_universo_por_trimestre():
    """Chaves de universo (ex.: ano/trimestre): cada trimestre usa os seus n_h."""
    a, b = _amostra(seed=3), _amostra(seed=4)
    a["tri"], b["tri"] = 1, 2
    df = pd.concat([a, b], ignore_index=True)
    dom = df["tem_y"].to_numpy()
    n_h = df.groupby(["tri", "estrato"])["upa"].nunique().rename("n_h").reset_index()
    res = precisao.cv_de_totais_upa(_totais(df, ["tri", "raca"], dom, "y"), ["tri", "raca"], n_h,
                                    chaves_universo=["tri"])
    sozinho = precisao.cv_de_totais_upa(_totais(a, ["raca"], a["tem_y"].to_numpy(), "y"), ["raca"], _n_h(a))
    junto = res[res["tri"] == 1].set_index("raca")["ep"]
    assert np.allclose(junto.loc[sozinho["raca"]].to_numpy(), sozinho["ep"].to_numpy(), rtol=1e-12)


def test_regra_supressao():
    n = np.array([29, 30, 500, 500, 500, np.nan])
    cv = np.array([0.1, 0.1, 0.30, 0.3001, np.nan, 0.1])
    assert precisao.publicavel(n, cv).tolist() == [False, True, True, False, False, False]


# ----------------------------------------------------------------------------------------- #
# R8.3.8 — n efetivo de Kish e CV da razão
# ----------------------------------------------------------------------------------------- #
def test_n_kish():
    assert precisao.n_kish([1.0] * 40) == pytest.approx(40)
    assert precisao.n_kish([1.0, 1.0, 2.0]) == pytest.approx(16 / 6)
    assert precisao.n_kish([np.nan, 0.0, -1.0]) == 0.0


def test_n_kish_de_totais_upa():
    df = _amostra(seed=5)
    dom = df["tem_y"].to_numpy()
    t = _totais(df, ["raca"], dom, "y")
    t = t.merge(df[dom].assign(w2=lambda x: x["w"] ** 2).groupby(["raca", "estrato", "upa"])["w2"].sum()
                .rename("B2").reset_index(), on=["raca", "estrato", "upa"])
    res = precisao.cv_de_totais_upa(t, ["raca"], _n_h(df))
    for _, r in res.iterrows():
        cel = (df["raca"] == r["raca"]).to_numpy() & dom
        assert r["n_kish"] == pytest.approx(precisao.n_kish(df["w"][cel]), rel=1e-12)
    assert precisao.cv_de_totais_upa(_totais(df, ["raca"], dom, "y"), ["raca"], _n_h(df))["n_kish"].isna().all()


def test_cv_razao_bate_com_linearizacao_da_razao():
    """CV da razão pela covariância das duas médias = EP de z_R = R·(z_a/M_a − z_b/M_b) ÷ R."""
    df = _amostra(seed=6)
    y, w, u, e = df["y"].to_numpy(), df["w"].to_numpy(), df["upa"].to_numpy(), df["estrato"].to_numpy()
    da, db = (df["raca"] == "Branca").to_numpy(), (df["raca"] == "Indígena").to_numpy()
    r = variancia.diferenca_medias_design(y, w, u, e, da, db)
    cv = precisao.cv_razao(r["media_a"], r["media_b"], r["ep_a"] ** 2, r["ep_b"] ** 2, r["cov_ab"])
    za, ma = variancia.influencia_media(y, w, da)
    zb, mb = variancia.influencia_media(y, w, db)
    var, _ = variancia.variancia_linearizada((ma / mb) * (za / ma - zb / mb), u, e)
    assert cv == pytest.approx(np.sqrt(var) / (ma / mb), rel=1e-9)
    assert np.isnan(precisao.cv_razao(0.0, 1.0, 1.0, 1.0, 0.0))


def test_regra_hiato_exige_os_dois_grupos():
    assert precisao.publicavel_hiato([31, 29, 31], [31, 31, 31], [0.1, 0.1, 0.31]).tolist() == [True, False, False]


def test_tabela_hiatos_traz_supressao():
    from src.utils import pnadc_core
    df = _amostra(seed=7)
    t = pnadc_core.tabela_hiatos_significancia(df, "y", "raca", "Negra", peso="w", upa="upa", estrato="estrato")
    ind = t.loc["Indígena"]
    assert ind["n_kish"] == pytest.approx(precisao.n_kish(df.loc[df["raca"] == "Indígena", "w"]))
    assert ind["n_kish_referencia"] == pytest.approx(precisao.n_kish(df.loc[df["raca"] == "Negra", "w"]))
    assert ind["publicavel"] == bool(precisao.publicavel_hiato(ind["n_kish"], ind["n_kish_referencia"], ind["cv_razao"]))
    ref = t.loc["Negra"]
    assert np.isnan(ref["cv_razao"]) and ref["publicavel"] == bool(precisao.publicavel(ref["n_kish"], ref["cv_media"]))
