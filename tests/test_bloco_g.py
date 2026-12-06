"""Bloco G (Onda 5): os estimadores recuperam efeitos conhecidos em dados simulados e o EMD analítico bate com a
simulação."""
import numpy as np
import pandas as pd
import pytest

from src.processing import bloco_g as G


def _painel_es(efeito: float, n: int = 60, semente: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(semente)
    linhas = []
    for i in range(n):
        trat = int(i < n // 2)
        a_i = rng.normal(40, 8)
        for ano in G.ANOS:
            y = a_i + 0.3 * (ano - 2009) + efeito * trat * (ano >= 2013) + rng.normal(0, 1)
            linhas.append({"CO_IES": f"i{i}", "_u": f"i{i}", "ano": ano, "tratada": trat, "peso": 100 + 10 * i, "Y1": y,
                           "coorte": 2013 if trat else 0})
    return pd.DataFrame(linhas)


def test_event_study_recupera_efeito_e_sem_pre_tendencia():
    df = _painel_es(5.0)
    res = G.event_study(df, "Y1")
    est, ep = G.contraste(res, G.JANELAS_G1["2016–2019"])
    assert est == pytest.approx(5.0, abs=4 * ep)
    pre, _ = G.contraste(res, [2009, 2010, 2011])
    assert abs(pre) < 4 * ep
    assert 0 < ep < 1


def test_wls_cluster_bate_com_statsmodels_cr1_completo():
    """CR1 com G/(G−1) × (n−1)/(n−k) (tarefa 1.2 do Rumo ao 8): igual ao `cov_type="cluster"` do statsmodels, que
    aplica o fator completo, com k contando as dummies de efeito fixo."""
    import statsmodels.api as sm
    df = _painel_es(2.0, n=40)
    x = df.dropna(subset=["Y1"])
    X, _, unid = G._desenho_es(x)
    y, w = x["Y1"].to_numpy(float), x["peso"].to_numpy(float)
    b, v = G.wls_cluster(X, y, w, unid)
    ref = sm.WLS(y, X, weights=w).fit(cov_type="cluster", cov_kwds={"groups": unid})
    np.testing.assert_allclose(b, ref.params, rtol=1e-8)
    np.testing.assert_allclose(np.sqrt(np.diag(v)), ref.bse, rtol=1e-6)
    g, n, k = 40, len(y), X.shape[1]
    assert G.fator_cr1(n, k, g) == pytest.approx(g / (g - 1) * (n - 1) / (n - k))


def test_bootstrap_proximo_do_cr1():
    df = _painel_es(0.0)
    res = G.event_study(df, "Y1")
    _, ep = G.contraste(res, G.JANELAS_G1["2016–2019"])
    b = G.bootstrap_es(df, "Y1", {"2016–2019": G.JANELAS_G1["2016–2019"]}, n_boot=150)
    # rel = 0,4 de propósito (Desvio 84, achado C13): 150 réplicas num painel sintético pequeno; o teste só barra erro
    # grosseiro. A comparação fina bootstrap × CR1 do G1 real está em faseR_g1_boot.csv (passo 3b).
    assert np.std(b["2016–2019"], ddof=1) == pytest.approx(ep, rel=0.4)


@pytest.mark.parametrize("rho", [0.0, 0.7])
def test_var_ar1_bate_com_simulacao(rho):
    rng = np.random.default_rng(3)
    unidade = np.repeat(np.arange(30), 15)
    tempo = np.tile(np.arange(2009, 2024), 30)
    a = rng.normal(size=len(unidade))
    s2 = rng.uniform(0.5, 2.0, 30)
    dp = np.sqrt(G.var_ar1(a, unidade, tempo, s2, rho))
    assert G.simular_ar1(a, unidade, tempo, s2, rho, n_sim=4000) == pytest.approx(dp, rel=0.06)


def test_callaway_santanna_recupera_efeito_escalonado():
    rng = np.random.default_rng(2)
    linhas = []
    for i in range(90):
        coorte = [0, 2011, 2014][i % 3]
        a_i = rng.normal(40, 5)
        for ano in G.ANOS:
            y = a_i + 0.5 * (ano - 2009) + (3.0 if coorte and ano >= coorte else 0.0) + rng.normal(0, 0.5)
            linhas.append({"CO_IES": f"i{i}", "ano": ano, "coorte": coorte, "peso": 1.0, "Y1": y})
    att = G.cs_att(pd.DataFrame(linhas), "Y1", "nunca")
    ag = G.cs_agregado(att)
    assert ag["pós (t ≥ g, até 2019)"] == pytest.approx(3.0, abs=0.3)
    assert ag["e=-2"] == pytest.approx(0.0, abs=0.3)
    media = G.cs_agregado(G.cs_att(pd.DataFrame(linhas), "Y1", "ainda_nao", n_base=3))  # base média pré-adoção (R8.4.4)
    assert media["pós (t ≥ g, até 2019)"] == pytest.approx(3.0, abs=0.3)


def test_base_media_so_com_anos_estimados():
    """Desfecho sem 2009 (Y2): a base média é a média de 2010 e 2011, com pesos que somam −1."""
    anos_d = [a for a in G.ANOS if a not in (2009, G.BASE)]
    c = G.pesos_contraste(anos_d, [2016, 2017, 2018, 2019], [2009, 2010, 2011])
    assert c.sum() == pytest.approx(0.0, abs=1e-12)
    assert c[anos_d.index(2010)] == pytest.approx(-0.5)


def test_contraste_base_media_e_identidade_dos_limites():
    df = _painel_es(4.0)
    df["Y3"] = 10.0 - 0.5 * df["tratada"] * (df["ano"] >= 2013) + np.random.default_rng(5).normal(0, 0.2, len(df))
    df["Y1c"] = df["Y1"] - 0.3 * df["Y3"]
    df["Y1b"] = df["Y1c"] + df["Y3"]
    jan, base = G.JANELAS_G1["2016–2019"], G.BASES_G1[G.BASE_PRINCIPAL]
    th = {y: G.contraste(G.event_study(df, y), jan, base)[0] for y in ("Y1b", "Y1c", "Y3")}
    assert th["Y1b"] - th["Y1c"] == pytest.approx(th["Y3"], abs=1e-9)
    res = G.event_study(df, "Y1")
    assert G.contraste(res, jan, base)[0] == pytest.approx(G.contraste(res, jan)[0] - G.contraste(res, base)[0], abs=1e-12)


def test_g4_recupera_beta():
    rng = np.random.default_rng(4)
    linhas = []
    expo = rng.uniform(0.0, 0.2, 27)
    for u in range(27):
        for t in range(40):
            lsm = 6.5 + 0.01 * t + 0.03 * np.sin(t / 3)
            h = 0.4 + 0.02 * u - 1.0 * expo[u] * lsm + 0.002 * t + rng.normal(0, 0.003)
            linhas.append({"uf": u + 11, "t": t, "ano": 2012 + t // 4, "pop2012": 1.0 + u, "E105": expo[u],
                           "ln_sm_real": lsm, "hiato": h, "amostra_ok": True})
    r = G.g4_estimar(pd.DataFrame(linhas), n_wild=199)
    assert r["beta"] == pytest.approx(-1.0, abs=4 * r["ep_cr1"])
    assert r["p_wild"] < 0.05
    assert r["ic_inferior"] <= -1.0 <= r["ic_superior"] or abs(r["beta"] + 1) < 4 * r["ep_cr1"]


def test_rr_magnitudes_relativas():
    r = G.rr_magnitudes_relativas({2009: 3.0, 2010: 2.0, 2011: 1.0}, theta=10.0, ep=1.0, horizontes=[4, 5, 6, 7], mbar=1.0)
    assert r["delta_max_pre"] == 1.0
    assert r["vies_maximo"] == 5.5
    assert r["ic_inferior"] == pytest.approx(10 - 5.5 - 1.96, abs=0.01)
    r0 = G.rr_magnitudes_relativas({2009: 3.0, 2010: 2.0, 2011: 1.0}, 10.0, 1.0, [4, 5, 6, 7], 0.0)
    assert r0["ic_inferior"] == pytest.approx(10 - 1.96, abs=0.01)
