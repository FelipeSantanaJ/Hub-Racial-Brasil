"""Validação de `src.inference.honestdid` (Fase R, F4) em casos com solução conhecida.

1. Sem ruído, o IC de Δ^RM(M̄) converge para o conjunto identificado, que tem fórmula fechada:
   θ ∈ l'β_pós ± M̄ · D · Σ_t l_t · t, com D = maior variação pré (o caminho pós sai de 0 e anda no máximo M̄·D por
   período).
2. Δ^SD(0) (tendência linear): o estimador de forma fechada é exatamente não viesado (θ̂ = θ com β sem ruído e qualquer Σ);
   e o teste ARP sem ruído devolve o mesmo ponto.
3. Tamanho: sob δ = 0 ∈ Δ^RM(1), o teste em θ verdadeiro rejeita perto de 5% (Monte Carlo pequeno).
"""
import numpy as np
import pytest

from src.inference import honestdid as hd

N_PRE, N_POS = 3, 4
L = np.full(N_POS, 0.25)                              # média dos 4 períodos pós
T_POS = np.arange(1, N_POS + 1)


def _beta(delta_pre, delta_pos, tau=1.0):
    return np.r_[delta_pre, tau + np.asarray(delta_pos)]


@pytest.mark.parametrize("mbar", [0.0, 0.5, 1.0])
def test_rm_sem_ruido_converge_ao_conjunto_identificado(mbar):
    pre = np.array([-0.3, -0.1, -0.05])               # variações: 0,2; 0,05; 0,05 → D = 0,2
    beta = _beta(pre, np.zeros(N_POS))
    sigma = 1e-10 * np.eye(N_PRE + N_POS)
    grade = np.round(np.arange(0.4, 1.6001, 0.01), 6)     # contém os limites esperados (0,5 a 1,5) com folga
    lo, hi, _ = hd.ic_rm(beta, sigma, N_PRE, L, mbar, grade, n_sim=200)
    meia = mbar * 0.2 * (L @ T_POS)
    assert lo == pytest.approx(1 - meia, abs=0.011) and hi == pytest.approx(1 + meia, abs=0.011)


def test_sd0_forma_fechada_nao_viesada_e_arp_bate():
    s = 0.1
    pre = s * np.arange(-N_PRE, 0)
    beta = _beta(pre, s * T_POS)
    rng = np.random.default_rng(1)
    B = rng.standard_normal((N_PRE + N_POS, N_PRE + N_POS))
    est, ep, _, _ = hd.ic_sd0(beta, B @ B.T + np.eye(N_PRE + N_POS), N_PRE, L)
    assert est == pytest.approx(1.0, abs=1e-12) and ep > 0
    grade = np.round(np.arange(0.9, 1.1001, 0.002), 6)
    lo, hi, _ = hd.ic_sd(beta, 1e-10 * np.eye(N_PRE + N_POS), N_PRE, L, 0.0, grade, n_sim=200)
    assert lo == pytest.approx(1.0, abs=0.003) and hi == pytest.approx(1.0, abs=0.003)


def test_tamanho_rm_sob_h0():
    rng = np.random.default_rng(20261127)
    sigma = 0.04 * np.eye(N_PRE + N_POS)
    C = np.linalg.cholesky(sigma)
    poli = hd.poliedros_rm(N_PRE, N_POS, 1.0)
    rej = 0
    n = 60
    for _ in range(n):
        beta = _beta(np.zeros(N_PRE), np.zeros(N_POS)) + C @ rng.standard_normal(N_PRE + N_POS)
        rej += all(hd.rejeita(beta, sigma, A, d, L, N_PRE, 1.0) for A, d in poli)
    assert rej / n <= 0.15


# --- benchmark externo e G1 (Fase R, F4): só CSVs versionados ----------------------------------------------- #
def test_benchmark_readme_do_pacote():
    import pandas as pd
    from pathlib import Path
    b = pd.read_csv(Path(__file__).resolve().parents[1] / "docs" / "auditoria" / "faseR_f4_benchmark.csv")
    sd = b[b.restricao == "SD"].iloc[0]
    assert abs(sd.dif_lb) < 2e-4 and abs(sd.dif_ub) < 2e-4                 # FLCI M = 0: 4ª casa
    rm = b[b.restricao == "RM"]
    larg = rm.readme_ub - rm.readme_lb
    assert (pd.concat([rm.dif_lb.abs(), rm.dif_ub.abs()], axis=1).max(axis=1) / larg <= 0.10).all()
    assert (rm.lb <= rm.readme_lb + 1e-9).all() and (rm.ub >= rm.readme_ub - 1e-9).all()   # sempre mais conservador
    assert ((rm.lb <= 0) == (rm.readme_lb <= 0)).all()                    # mesma ruptura (M̄ = 2)


def test_g1_regra_r845_e_textos():
    import pandas as pd
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1]
    r = pd.read_csv(raiz / "docs" / "auditoria" / "faseR_f4_honestdid.csv")
    sd = r[(r.y == "Y1") & (r.restricao == "SD") & (r.M == 0)].iloc[0]
    assert sd.ic_inf > 0                                                    # §8: H1 não refutada
    br = lambda x: f"{abs(x):.1f}".replace(".", ",") if x >= 0 else "−" + f"{abs(x):.1f}".replace(".", ",")  # noqa: E731
    t = " ".join((raiz / "docs" / "studies" / "R8.4.5" / "ficha.md").read_text(encoding="utf-8").split())
    assert f"IC {br(sd.ic_inf)} a {br(sd.ic_sup)}" in t
    rm = r[(r.restricao == "RM") & (r.M == 0.25)]
    assert rm.inclui_zero.all()                                             # frase "um quarto … todos incluem zero"
    from src.auditoria import faseR_f4_honestdid as f4
    assert f4.relatorio() == f4.RELATORIO.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------------- Roteiro 2, R2.2: FLCI
def _sigma_teste(seed=3):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(N_PRE + N_POS, N_PRE + N_POS))
    return A @ A.T / 10 + np.eye(N_PRE + N_POS) * 0.2


def test_flci_m0_igual_forma_fechada_e_monotono():
    S = _sigma_teste()
    b = _beta([0.1, -0.2, 0.05], [0.0] * N_POS)
    e0, s0, lo0, hi0 = hd.ic_sd0(b, S, N_PRE, L)
    lo, hi = hd.ic_flci_sd(b, S, N_PRE, L, 0.0)
    assert abs(lo - lo0) < 1e-8 and abs(hi - hi0) < 1e-8
    larg = [np.diff(hd.ic_flci_sd(b, S, N_PRE, L, M))[0] for M in [0.0, 0.05, 0.2, 0.5, 1.0]]
    assert all(b2 >= b1 - 1e-9 for b1, b2 in zip(larg, larg[1:]))


def test_flci_otimo_contra_nelder_mead():
    """A meia-largura achada (PQ em grade + refino) não é maior que a de Nelder–Mead direto em χ(w)."""
    from scipy.linalg import null_space
    from scipy.optimize import minimize
    S = _sigma_teste(5)
    b = _beta([0.0, 0.0, 0.0], [0.0] * N_POS)
    t_pre, alvo, C, c0 = hd._flci_partes(S, N_PRE, L)
    for M in [0.1, 0.5]:
        r = hd.flci_sd(b, S, N_PRE, L, M)
        w0 = r["w"]
        N = null_space(t_pre[None])
        f = lambda z: hd._flci_meia(w0 + N @ z, S, L, M, C, c0, 0.05)[0]  # noqa: E731
        melhor = min(minimize(f, z0, method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-12, maxiter=4000)).fun
                     for z0 in [np.zeros(N.shape[1])] + [np.random.default_rng(k).normal(size=N.shape[1]) for k in range(4)])
        assert r["meia"] <= melhor * (1 + 1e-6)


def test_flci_cobertura_no_pior_caso():
    """δ com segundas diferenças ±M alternadas (pior caso para o w escolhido) + tendência linear; cobertura ≥ 93%."""
    S = _sigma_teste(7)
    M, tau = 0.3, 1.0
    t_pre, alvo, C, c0 = hd._flci_partes(S, N_PRE, L)
    G = hd._sd_mapa(N_PRE, N_POS)
    r = hd.flci_sd(np.zeros(N_PRE + N_POS), S, N_PRE, L, M)
    eta = M * np.sign(C @ r["w"] + c0)                 # η que maximiza o viés do w ótimo
    delta = G @ np.r_[0.7, eta]
    cobre, rng, Lc = 0, np.random.default_rng(11), np.linalg.cholesky(S)
    for _ in range(400):
        b = delta + np.r_[np.zeros(N_PRE), np.full(N_POS, tau)] + Lc @ rng.normal(size=N_PRE + N_POS)
        lo, hi = hd.ic_flci_sd(b, S, N_PRE, L, M)
        cobre += lo <= tau <= hi
    assert cobre / 400 >= 0.93


def test_r22_benchmark_e_regra():
    from src.auditoria import faseR2_r22_flci as r22
    n = r22.numeros()
    assert n["bench_ok"] and n["bench_dif"] <= r22.TOL_BENCH
    import pandas as pd
    f4 = pd.read_csv(r22.AUD / "faseR_f4_honestdid.csv")
    f4 = f4[(f4.y == "Y1") & (f4.restricao == "SD") & (f4.M == 0)].iloc[0]
    assert abs(n["y1_M0"][0] - f4.ic_inf) < 1e-6 and abs(n["y1_M0"][1] - f4.ic_sup) < 1e-6   # FLCI(0) = F4
    assert r22.relatorio() == r22.RELATORIO.read_text(encoding="utf-8")
