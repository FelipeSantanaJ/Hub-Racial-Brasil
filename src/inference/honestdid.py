"""Rambachan & Roth (2023, *Review of Economic Studies*) em Python: sensibilidade de um event study a violações de
tendências paralelas (Fase R, F4; ficha `docs/studies/R8.4.5`).

Notação. O event study dá β̂ (períodos pré e pós, sem o período de referência, que vale 0) e Σ̂. β = τ + δ, com
τ_pré = 0; δ é a tendência diferencial. Alvo θ = l'τ_pós. Restrições sobre δ:

- Δ^RM(M̄) — magnitudes relativas: cada variação pós de δ entre períodos consecutivos é no máximo M̄ × a maior
  variação pré (|δ_{t+1} − δ_t| ≤ M̄ · max_s |δ_{s+1} − δ_s|). União de poliedros (um por s e sinal).
- Δ^SD(M) — suavidade: |δ_{t+1} − 2δ_t + δ_{t−1}| ≤ M em todo o caminho.

Inferência para poliedros {δ: Aδ ≤ d}: teste condicional-híbrido de Andrews, Roth & Pakes (ARP, "C-LF", o padrão do
pacote R para Δ^RM), invertido numa grade de θ. Para Δ^RM, o IC é a união dos IC de cada poliedro. Para Δ^SD com
M = 0 (tendência linear), há forma fechada: estimador afim não viesado de variância mínima (`ic_sd0`).

Implementação própria (sem o pacote R, sem cvxpy): LPs pelo `scipy.optimize.linprog` (HiGHS).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats
from scipy.linalg import null_space
from scipy.optimize import linprog

Z95 = 1.959963984540054


# ----------------------------------------------------------------------------------------------------------------- #
# restrições: caminho completo p = (δ_pré..., 0 [referência], δ_pós...)
# ----------------------------------------------------------------------------------------------------------------- #
def _caminho(n_pre: int, n_pos: int) -> np.ndarray:
    """Matriz P (n_pre + 1 + n_pos) × (n_pre + n_pos) que leva δ ao caminho com o 0 da referência."""
    T = n_pre + n_pos
    P = np.zeros((T + 1, T))
    P[:n_pre, :n_pre] = np.eye(n_pre)
    P[n_pre + 1:, n_pre:] = np.eye(n_pos)
    return P


def _difs(n: int) -> np.ndarray:
    D = np.zeros((n - 1, n))
    for i in range(n - 1):
        D[i, i], D[i, i + 1] = -1, 1
    return D


def poliedros_rm(n_pre: int, n_pos: int, mbar: float) -> list[tuple[np.ndarray, np.ndarray]]:
    """Δ^RM(M̄) como união de poliedros (A, d), um por (s, sinal) da variação pré que atinge o máximo."""
    P = _caminho(n_pre, n_pos)
    D = _difs(n_pre + 1 + n_pos) @ P          # variações consecutivas de δ (n_pre pré, n_pos pós)
    pre, pos = D[:n_pre], D[n_pre:]
    out = []
    for s in range(n_pre):
        for sg in (1.0, -1.0):
            linhas = []
            for r in range(n_pre):                              # sg·D_s ≥ |D_r|
                linhas += [pre[r] - sg * pre[s], -pre[r] - sg * pre[s]]
            for t in range(n_pos):                              # |D_t| ≤ M̄·sg·D_s
                linhas += [pos[t] - mbar * sg * pre[s], -pos[t] - mbar * sg * pre[s]]
            A = np.array(linhas)
            A = A[np.abs(A).sum(1) > 1e-12]   # r = s gera linha nula (variância 0): degenera o LP e o condicionamento
            out.append((A, np.zeros(len(A))))
    return out


def poliedro_sd(n_pre: int, n_pos: int, M: float) -> tuple[np.ndarray, np.ndarray]:
    P = _caminho(n_pre, n_pos)
    S = _difs(n_pre + n_pos)[:, :] @ _difs(n_pre + 1 + n_pos) @ P   # segundas diferenças do caminho
    A = np.vstack([S, -S])
    return A, np.full(len(A), M)


# ----------------------------------------------------------------------------------------------------------------- #
# teste ARP condicional-híbrido
# ----------------------------------------------------------------------------------------------------------------- #
@dataclass
class Momentos:
    Y: np.ndarray       # Aβ̂ − d − A·L·τ0(θ̄)
    X: np.ndarray       # A·L·Γ (nuisance)
    S: np.ndarray       # Σ_Y = A Σ A'
    sig: np.ndarray     # sqrt(diag Σ_Y)


def _momentos(beta, sigma, A, d, l, n_pre, theta) -> Momentos:
    n_pos = len(l)
    L = np.vstack([np.zeros((n_pre, n_pos)), np.eye(n_pos)])
    tau0 = theta * l / (l @ l)
    G = null_space(l[None, :])
    S = A @ sigma @ A.T
    sig = np.sqrt(np.clip(np.diag(S), 1e-300, None))
    return Momentos(A @ beta - d - A @ L @ tau0, A @ L @ G, S, sig)


def _dual(m: Momentos, Y=None):
    """max λ'Y s.t. λ ≥ 0, X'λ = 0, σ'λ = 1. Devolve (valor, λ) ou (−inf, None) se inviável."""
    Y = m.Y if Y is None else Y
    k = len(Y)
    Aeq = np.vstack([m.X.T, m.sig[None, :]]) if m.X.shape[1] else m.sig[None, :]
    beq = np.r_[np.zeros(m.X.shape[1]), 1.0]
    r = linprog(-Y, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * k, method="highs")
    if r.status != 0:
        return -np.inf, None
    return -r.fun, r.x


def _cv_lf(m: Momentos, kappa: float, n_sim: int, rng) -> float:
    """Crítico menos favorável: quantil 1−κ de max_λ λ'ξ, ξ ~ N(0, Σ_Y)."""
    C = np.linalg.cholesky(m.S + 1e-12 * np.eye(len(m.S)) * max(np.trace(m.S), 1e-300))
    v = [_dual(m, C @ rng.standard_normal(len(m.S)))[0] for _ in range(n_sim)]
    return float(np.quantile(v, 1 - kappa))


def _intervalo(m: Momentos, lam: np.ndarray, eta: float, c: np.ndarray, z: np.ndarray, sd: float):
    """[V_lo, V_up]: valores de η para os quais λ̂ continua ótimo (bisseção; o conjunto é um intervalo)."""
    def otimo(e):
        v, _ = _dual(m, c * e + z)
        return v - lam @ (c * e + z) <= 1e-9 * max(1.0, abs(v))
    lim = []
    for sentido in (-1, 1):
        passo, dentro = sd, eta
        fora = None
        for _ in range(60):
            x = eta + sentido * passo
            if otimo(x):
                dentro, passo = x, passo * 2
            else:
                fora = x
                break
        if fora is None:
            lim.append(sentido * np.inf); continue
        for _ in range(25):
            meio = (dentro + fora) / 2
            if otimo(meio):
                dentro = meio
            else:
                fora = meio
        lim.append(dentro)
    return lim[0], lim[1]


def rejeita(beta, sigma, A, d, l, n_pre, theta, alpha=0.05, kappa=None, cv_lf=None) -> bool:
    """Teste ARP condicional-híbrido de H0: θ = theta com δ ∈ {Aδ ≤ d}."""
    kappa = alpha / 10 if kappa is None else kappa
    m = _momentos(beta, sigma, A, d, l, n_pre, theta)
    eta, lam = _dual(m)
    if lam is None:                     # dual inviável: η̂ = −∞, não rejeita
        return False
    if cv_lf is not None and eta > cv_lf:
        return True                     # 1º estágio (menos favorável) a κ
    var = float(lam @ m.S @ lam)
    if var <= 0:
        return eta > 0
    sd = np.sqrt(var)
    c = m.S @ lam / var
    z = m.Y - c * (lam @ m.Y)
    vlo, vup = _intervalo(m, lam, eta, c, z, sd)
    if cv_lf is not None:
        vup = min(vup, cv_lf)
    a2 = (alpha - kappa) / (1 - kappa) if cv_lf is not None else alpha
    Fl, Fu, Fe = (stats.norm.cdf(x / sd) for x in (vlo, vup, eta))
    if Fu - Fl <= 1e-15:
        return False
    return (Fu - Fe) / (Fu - Fl) < a2


def ic_poliedro(beta, sigma, A, d, l, n_pre, grade, alpha=0.05, hibrido=True, n_sim=1000, semente=0):
    """θ da grade não rejeitados (vetor booleano)."""
    cv = None
    if hibrido:
        m0 = _momentos(beta, sigma, A, d, l, n_pre, 0.0)   # X e Σ_Y não dependem de θ
        cv = _cv_lf(m0, alpha / 10, n_sim, np.random.default_rng(semente))
    return np.array([not rejeita(beta, sigma, A, d, l, n_pre, th, alpha, cv_lf=cv) for th in grade])


def ic_rm(beta, sigma, n_pre, l, mbar, grade, alpha=0.05, **kw) -> tuple[float, float, np.ndarray]:
    """IC de Δ^RM(M̄): união dos IC dos poliedros. Devolve (mín, máx, máscara) da grade."""
    aceito = np.zeros(len(grade), bool)
    for A, d in poliedros_rm(n_pre, len(l), mbar):
        aceito |= ic_poliedro(beta, sigma, A, d, l, n_pre, grade, alpha, **kw)
    if not aceito.any():
        return np.nan, np.nan, aceito
    return float(grade[aceito].min()), float(grade[aceito].max()), aceito


def ic_sd(beta, sigma, n_pre, l, M, grade, alpha=0.05, **kw):
    A, d = poliedro_sd(n_pre, len(l), M)
    aceito = ic_poliedro(beta, sigma, A, d, l, n_pre, grade, alpha, **kw)
    if not aceito.any():
        return np.nan, np.nan, aceito
    return float(grade[aceito].min()), float(grade[aceito].max()), aceito


def ic_sd0(beta, sigma, n_pre, l, alpha=0.05) -> tuple[float, float, float, float]:
    """Δ^SD(0) (δ linear, δ_ref = 0): estimador afim w'β̂ não viesado para todo τ e toda tendência linear, de
    variância mínima (w_pós = l; w_pré'·t_pré = −l'·t_pós). Devolve (θ̂, EP, IC inf, IC sup)."""
    n_pos = len(l)
    t_pre = np.arange(-n_pre, 0, dtype=float)
    t_pos = np.arange(1, n_pos + 1, dtype=float)
    Spp, Spq = sigma[:n_pre, :n_pre], sigma[:n_pre, n_pre:]
    # min w_pre'Spp w_pre + 2 w_pre'Spq l  s.t. t_pre'w_pre = −l't_pos  (Lagrange)
    Si = np.linalg.inv(Spp)
    alvo = -l @ t_pos
    g = -Si @ (Spq @ l)
    mu = (alvo - t_pre @ g) / (t_pre @ Si @ t_pre)
    w_pre = g + mu * (Si @ t_pre)
    w = np.r_[w_pre, l]
    est, ep = float(w @ beta), float(np.sqrt(w @ sigma @ w))
    z = stats.norm.ppf(1 - alpha / 2)
    return est, ep, est - z * ep, est + z * ep


# ----------------------------------------------------------------------------------------------------------------- #
# Δ^SD(M) com M > 0: FLCI (Armstrong–Kolesár; Rambachan–Roth 2023, §4.1) — Roteiro 2, R2.2
# ----------------------------------------------------------------------------------------------------------------- #
def _sd_mapa(n_pre: int, n_pos: int) -> np.ndarray:
    """G (n_pre + n_pos) × (1 + n_pre + n_pos − 1): δ = G·(s, η), com s = δ_1 − δ_ref (inclinação) e η as segundas
    diferenças do caminho (δ_ref = 0)."""
    T = n_pre + n_pos
    E = np.zeros((T + 1, T + 1))
    E[0, n_pre] = 1.0                                 # δ_ref = 0
    E[1, n_pre], E[1, n_pre + 1] = -1.0, 1.0          # inclinação no 1º pós
    E[2:] = _difs(T) @ _difs(T + 1)                   # segundas diferenças
    Ei = np.linalg.inv(E)[:, 1:]                      # caminho = Ei·(s, η)
    return np.delete(Ei, n_pre, axis=0)


def cv_flci(t: float, alpha: float = 0.05) -> float:
    """Valor crítico da normal dobrada: raiz do quantil 1 − α da χ²(1, t²) não central."""
    return float(np.sqrt(stats.ncx2.ppf(1 - alpha, 1, t * t))) if t > 1e-12 else float(stats.norm.ppf(1 - alpha / 2))


def _flci_partes(sigma, n_pre, l):
    n_pos = len(l)
    G = _sd_mapa(n_pre, n_pos)
    t_pre, C = G[:n_pre, 0], G[:n_pre, 1:].T          # viés = s·(t_pre'w + l't_pos) + η'(C w + c0)
    c0 = G[n_pre:, 1:].T @ l
    return t_pre, float(l @ G[n_pre:, 0]), C, c0


def _flci_meia(w, sigma, l, M, C, c0, alpha):
    v = np.r_[w, l]
    sd = float(np.sqrt(v @ sigma @ v))
    vies = M * float(np.abs(C @ w + c0).sum())
    return sd * cv_flci(vies / sd, alpha), sd, vies


def flci_sd(beta, sigma, n_pre, l, M, alpha=0.05, n_grade=40) -> dict:
    """FLCI para θ = l'τ_pós sob Δ^SD(M). Escolhe w (pesos pré) que minimiza a meia-largura σ(w)·cv_α(b̄(w)/σ(w)),
    com w'δ_pré + l'δ_pós = 0 para toda tendência linear e b̄ = M·Σ|c(w)|. Para cada limite κ de Σ|c|, PQ de variância
    mínima (SLSQP); grade em κ e refino escalar. M = 0 recai em `ic_sd0`."""
    from scipy.optimize import minimize, minimize_scalar
    l = np.asarray(l, float)
    t_pre, alvo_neg, C, c0 = _flci_partes(sigma, n_pre, l)
    e0, s0, _, _ = ic_sd0(beta, sigma, n_pre, l, alpha)
    Spp, Spq = sigma[:n_pre, :n_pre], sigma[:n_pre, n_pre:]
    Si = np.linalg.inv(Spp)
    g = -Si @ (Spq @ l)
    w0 = g + (-alvo_neg - t_pre @ g) / (t_pre @ Si @ t_pre) * (Si @ t_pre)   # o w de ic_sd0
    k0 = float(np.abs(C @ w0 + c0).sum())
    if M == 0 or k0 < 1e-12:
        return dict(est=e0, meia=Z95 * s0 if alpha == 0.05 else s0 * cv_flci(0, alpha), sd=s0, vies=0.0, w=w0)
    q = len(c0)
    # κ mínimo factível (LP): min Σu, u ≥ ±(Cw + c0), t_pre'w = −alvo
    A_ub = np.block([[C, -np.eye(q)], [-C, -np.eye(q)]])
    lp = linprog(np.r_[np.zeros(n_pre), np.ones(q)], A_ub=A_ub, b_ub=np.r_[-c0, c0],
                 A_eq=np.r_[t_pre, np.zeros(q)][None], b_eq=[-alvo_neg], bounds=[(None, None)] * (n_pre + q),
                 method="highs")
    kmin = float(lp.fun)

    def var_min(kappa, x0):
        f = lambda x: x[:n_pre] @ Spp @ x[:n_pre] + 2 * x[:n_pre] @ (Spq @ l)  # noqa: E731
        cons = [dict(type="eq", fun=lambda x: t_pre @ x[:n_pre] + alvo_neg),
                dict(type="ineq", fun=lambda x: x[n_pre:] - (C @ x[:n_pre] + c0)),
                dict(type="ineq", fun=lambda x: x[n_pre:] + (C @ x[:n_pre] + c0)),
                dict(type="ineq", fun=lambda x: kappa - x[n_pre:].sum())]
        r = minimize(f, x0, constraints=cons, method="SLSQP", options=dict(ftol=1e-14, maxiter=500))
        return r.x[:n_pre]

    def x_ini(w):
        return np.r_[w, np.abs(C @ w + c0)]

    cache = {}
    def meia(kappa):
        w = var_min(kappa, x_ini(cache.get("w", w0)))
        cache["w"] = w
        return _flci_meia(w, sigma, l, M, C, c0, alpha)[0], w

    grade = np.linspace(kmin, k0, n_grade)
    vals = [meia(k) for k in grade]
    i = int(np.argmin([v[0] for v in vals]))
    a, b = grade[max(i - 1, 0)], grade[min(i + 1, n_grade - 1)]
    r = minimize_scalar(lambda k: meia(k)[0], bounds=(a, b), method="bounded", options=dict(xatol=1e-10 * (k0 + 1)))
    cand = vals + [meia(r.x)]
    h, w = min(cand, key=lambda v: v[0])
    _, sd, vies = _flci_meia(w, sigma, l, M, C, c0, alpha)
    est = float(w @ beta[:n_pre] + l @ beta[n_pre:])
    return dict(est=est, meia=h, sd=sd, vies=vies, w=w)


def ic_flci_sd(beta, sigma, n_pre, l, M, alpha=0.05) -> tuple[float, float]:
    r = flci_sd(beta, sigma, n_pre, l, M, alpha)
    return r["est"] - r["meia"], r["est"] + r["meia"]
