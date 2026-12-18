"""T3 (B5): conferências B5-1 a B5-4 e regra da §14 da ficha B5, e segundo cálculo das derivadas do Método D."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria import b5_t3_desenho as b5
from src.auditoria.faseR_f1_tendencia import Z, Z80, z_upa


@pytest.fixture(scope="module")
def tabelas():
    return pd.read_csv(b5.SAIDA), pd.read_csv(b5.CANAIS)


def test_gradiente_numerico_igual_a_linearizacao_da_faseR():
    rng = np.random.default_rng(1)
    n = 40
    T = pd.DataFrame({"S_B": rng.uniform(50, 100, n), "W_B": rng.uniform(1, 2, n),
                      "S_N": rng.uniform(20, 60, n), "W_N": rng.uniform(1, 2, n)})
    A = np.zeros((n, len(b5.COLS)))
    for c_faseR, c_b5 in [("S_B", "S1B_T"), ("W_B", "W1B_T"), ("S_N", "S1N_T"), ("W_N", "W1N_T")]:
        A[:, b5.IX[c_b5]] = T[c_faseR]
    A[:, [b5.IX[c] for c in b5.COLS if c not in ("S1B_T", "W1B_T", "S1N_T", "W1N_T")]] = 1.0
    G = b5.gradientes(A.sum(0))
    assert np.allclose(A @ G["P1|Branca × Negra"], z_upa(T), atol=1e-6)


def test_derivada_do_mqo_na_desocupacao_por_diferenca_finita():
    rng = np.random.default_rng(2)
    qs = [(2016 + i // 4, i % 4 + 1) for i in range(30)]
    U = rng.uniform(6, 14, 30)
    y = 50 + 1.5 * U + rng.normal(0, 1, 30)
    X = b5.desenho_X(qs, U)
    c, a, g = b5.derivadas_mqo(X, y)
    h = 1e-6
    for t in (0, 7, 29):
        Xu, Xd = X.copy(), X.copy()
        Xu[t, 2] += h; Xd[t, 2] -= h
        num = (b5.derivadas_mqo(Xu, y)[0] - b5.derivadas_mqo(Xd, y)[0]) / (2 * h)
        assert num == pytest.approx(g[t], abs=1e-6)
        yu = y.copy(); yu[t] += h
        assert (b5.derivadas_mqo(X, yu)[0] - c) / h == pytest.approx(a[t], abs=1e-6)


def test_conferencias_b5_1_e_b5_2(tabelas):
    d, _ = tabelas
    assert len(d) == 6
    assert (d.dif_max_H <= 1e-6).all() and (d.dif_max_U <= 1e-6).all()
    assert (d.dif_coef_publicado <= 1e-9).all()
    assert np.allclose(d.coef, d.coef_ewc, atol=1e-9)


def test_b5_3_registra_razao_e_usa_o_maior(tabelas):
    d, _ = tabelas
    assert np.allclose(d.razao_D2_D, d.ep_D2 / d.ep_D)
    assert np.allclose(d.ep_des, np.maximum(d.ep_D, d.ep_D2))


def test_regra_ic_emd_p_e_bh(tabelas):
    d, _ = tabelas
    q = stats.t.ppf(0.975, d.gl_ewc)
    meia = np.maximum(q * d.ep_ewc, Z * d.ep_des)
    assert np.allclose(d.ic_cons_inf, d.coef - meia) and np.allclose(d.ic_cons_sup, d.coef + meia)
    assert np.allclose(d.emd_cons, np.maximum(d.emd_ewc, (Z + Z80) * d.ep_des))
    assert np.allclose(d.p_cons, np.maximum(d.p_ewc, d.p_des))
    assert np.allclose(d.p_bh_cons, multipletests(d.p_cons, method="fdr_bh")[1])
    assert (d.confiavel_4 == (d.confiavel_3 & ((d.coef.abs() - Z * d.ep_des) > 0))).all()


def test_canais_somam_e_identidade(tabelas):
    _, c = tabelas
    assert set(c.canal) == {"L4", "LE", "L1"}
    assert (c.dif_soma_canais <= 1e-9).all()
    assert (c.dif_identidade <= 1e-9).all()
