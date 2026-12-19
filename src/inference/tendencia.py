"""Tendência e episódios em séries trimestrais com erro-padrão robusto a autocorrelação (HAC).

Corrige o R6 da auditoria: 58 trimestres da PNAD Contínua não são 58 evidências independentes —
o mesmo domicílio fica 5 trimestres na amostra (rotação) e o hiato tem inércia. A regressão de
tendência por OLS com EP i.i.d. (`ritmo_convergencia_hiatos`, `quebra_estrutural`) subestima a
incerteza.

**Estimador principal: EWC** (*equal-weighted cosine*; Lazarus, Lewis, Stock & Watson 2018,
*JBES* 36(4), 541–559): a variância de longo prazo de z_t = x_t·û_t é a média dos quadrados das projeções
de z em ν cossenos, Λ_j = √(2/T) Σ_t cos(πj(t − ½)/T) z_t, com ν = ⌊0,4·T^(2/3)⌋ (= 5 para T = 58)
e valores críticos t de Student com ν graus de liberdade. Escolhido por simulação (13/10/2026,
`tests/test_bloco_s.py`): com T = 58 e erro AR(1), a cobertura nominal de 95% fica em ≈ 92% (ρ = 0),
90% (ρ = 0,3), 89% (ρ = 0,7) e 79% (ρ = 0,9). Newey-West com defasagem 4 cobre 78% com ρ = 0,7.

**Sensibilidades reportadas junto:** Newey-West (Bartlett, L = max(⌊4(T/100)^(2/9)⌋, 4)) e GLS com
erro AR(1) (Prais-Winsten iterado, `statsmodels.GLSAR`). Uma tendência só é chamada de "confiável"
quando o IC 95% exclui zero nos três (`tendencia_confiavel`). Nenhum método é confiável com
persistência muito alta (ρ ≥ 0,9) em 58 pontos: o ρ dos resíduos sai na tabela.

O EP design-based de cada trimestre não entra como peso: a regressão descreve a série publicada; a
correção de autocorrelação absorve também a que vem da sobreposição de amostras.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

DEFASAGEM_MINIMA = 4
EPISODIOS_PADRAO = {  # (início, fim) em trimestres (ano, tri), inclusive
    "2012–2014 (antes da recessão)": ((2012, 1), (2014, 4)),
    "2015–2016 (recessão)": ((2015, 1), (2016, 4)),
    "2017–2019 (recuperação lenta)": ((2017, 1), (2019, 4)),
    "2020–2021 (pandemia; coleta por telefone)": ((2020, 1), (2021, 4)),
    "2022–2026 (pós-pandemia)": ((2022, 1), (2026, 4)),
}
METODO = "ewc_lazarus_lewis_stock_watson; sensibilidades newey_west e gls_ar1"


def defasagem_hac(n: int) -> int:
    return max(int(np.floor(4 * (n / 100) ** (2 / 9))), DEFASAGEM_MINIMA)


def graus_ewc(n: int) -> int:
    return max(int(np.floor(0.4 * n ** (2 / 3))), 2)


def cov_ewc(X: np.ndarray, u: np.ndarray, nu: int | None = None) -> tuple[np.ndarray, int]:
    """Matriz de covariância EWC dos coeficientes de OLS (X sem pesos, u = resíduos)."""
    X, u = np.asarray(X, float), np.asarray(u, float)
    T = len(u)
    nu = graus_ewc(T) if nu is None else nu
    Z = X * u[:, None]
    tt = np.arange(1, T + 1)
    L = np.array([np.sqrt(2 / T) * (np.cos(np.pi * j * (tt - 0.5) / T) @ Z) for j in range(1, nu + 1)])
    omega = L.T @ L / nu
    XXi = np.linalg.inv(X.T @ X)
    return XXi @ (T * omega) @ XXi, nu


def tempo_anos(ano, trimestre) -> np.ndarray:
    """Tempo contínuo em anos (2012T1 = 2012,0; 2012T2 = 2012,25…)."""
    return np.asarray(ano, float) + (np.asarray(trimestre, float) - 1) / 4


def tendencia_hac(t, y, z: float = 1.959963984540054) -> dict:
    """y = a + b·t por OLS; t em anos ⇒ b em unidades de y por ano. IC principal por EWC (t com ν
    g.l.); sensibilidades Newey-West e GLS AR(1); EP i.i.d. para mostrar quanto a correção muda."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    n = len(y)
    X = sm.add_constant(t - t.mean())
    fit = sm.OLS(y, X).fit()
    b = float(fit.params[1])
    V, nu = cov_ewc(X, fit.resid)
    ep = float(np.sqrt(max(V[1, 1], 0.0)))
    q = float(stats.t.ppf(0.975, nu))
    L = defasagem_hac(n)
    nw = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": L, "use_correction": True})
    gls = sm.GLSAR(y, X, rho=1).iterative_fit(maxiter=20)
    ep_nw, ep_gls = float(nw.bse[1]), float(gls.bse[1])
    rho = float(np.corrcoef(fit.resid[1:], fit.resid[:-1])[0, 1]) if n > 3 else np.nan
    ic = (b - q * ep, b + q * ep)
    ic_nw = (b - z * ep_nw, b + z * ep_nw)
    b_gls = float(gls.params[1])
    ic_gls = (b_gls - stats.t.ppf(0.975, n - 3) * ep_gls, b_gls + stats.t.ppf(0.975, n - 3) * ep_gls)
    exclui = lambda lo, hi: bool(lo > 0 or hi < 0)  # noqa: E731
    return {"n_periodos": n, "inclinacao_por_ano": b, "ep_ewc": ep, "gl_ewc": nu, "ic_inferior": ic[0],
            "ic_superior": ic[1], "p_valor_ewc": float(2 * stats.t.sf(abs(b / ep), nu)) if ep > 0 else np.nan,
            "ep_newey_west": ep_nw, "defasagem_newey_west": L, "ic_nw_inferior": ic_nw[0], "ic_nw_superior": ic_nw[1],
            "inclinacao_gls_ar1": b_gls, "ep_gls_ar1": ep_gls, "rho_gls_ar1": float(gls.model.rho[0]),
            "ic_gls_inferior": ic_gls[0], "ic_gls_superior": ic_gls[1],
            "ep_iid": float(fit.bse[1]), "razao_ep_ewc_iid": ep / float(fit.bse[1]) if fit.bse[1] > 0 else np.nan,
            "rho_residuos": rho, "r2": float(fit.rsquared), "nivel_medio": float(fit.params[0]),
            "tendencia_confiavel": exclui(*ic) and exclui(*ic_nw) and exclui(*ic_gls)
                                   and np.sign(b) == np.sign(b_gls)}


def episodio_de(ano, trimestre, episodios: dict = EPISODIOS_PADRAO) -> np.ndarray:
    chave = np.asarray(ano, int) * 10 + np.asarray(trimestre, int)
    rot = np.full(len(chave), None, dtype=object)
    for nome, ((a0, t0), (a1, t1)) in episodios.items():
        rot[(chave >= a0 * 10 + t0) & (chave <= a1 * 10 + t1)] = nome
    return rot


def medias_episodios_hac(ano, trimestre, y, episodios: dict = EPISODIOS_PADRAO, referencia: str | None = None,
                         nu: int | None = None) -> pd.DataFrame:
    """Nível médio da série em cada episódio (regressão em dummies de episódio, sem constante) e
    diferença para o episódio de `referencia` (padrão: o primeiro), com covariância EWC e t de
    Student com ν g.l. (`nu`; padrão ⌊0,4·T^(2/3)⌋)."""
    y = np.asarray(y, float)
    ep_rot = episodio_de(ano, trimestre, episodios)
    ok = np.isfinite(y) & pd.notna(ep_rot)
    y, ep_rot = y[ok], ep_rot[ok]
    nomes = [e for e in episodios if (ep_rot == e).any()]
    X = np.column_stack([(ep_rot == e).astype(float) for e in nomes])
    fit = sm.OLS(y, X).fit()
    V, nu = cov_ewc(X, fit.resid, nu)
    q = float(stats.t.ppf(0.975, nu))
    ref = referencia or nomes[0]
    i0 = nomes.index(ref)
    linhas = []
    for i, e in enumerate(nomes):
        dif = float(fit.params[i] - fit.params[i0])
        ep_d = float(np.sqrt(max(V[i, i] + V[i0, i0] - 2 * V[i, i0], 0.0)))
        p = float(2 * stats.t.sf(abs(dif / ep_d), nu)) if ep_d > 0 else np.nan
        linhas.append({"episodio": e, "n_periodos": int((ep_rot == e).sum()), "media": float(fit.params[i]),
                       "ep": float(np.sqrt(max(V[i, i], 0.0))), "dif_vs_referencia": dif, "ep_dif": ep_d,
                       "dif_ic_inferior": dif - q * ep_d, "dif_ic_superior": dif + q * ep_d,
                       "p_valor_dif": p if i != i0 else np.nan, "referencia": ref, "gl_ewc": nu})
    return pd.DataFrame(linhas)


def _apos(ano, trimestre, data: tuple[int, int]) -> np.ndarray:
    return ((np.asarray(ano, int) * 10 + np.asarray(trimestre, int)) >= data[0] * 10 + data[1]).astype(float)


def degraus_ewc(ano, trimestre, y, datas: dict[str, tuple[int, int]]) -> pd.DataFrame:
    """y = a + b·t + Σ_k γ_k·1[t ≥ t_k]: mudanças de PATAMAR em datas fixadas antes, com a
    tendência comum; covariância EWC e t com ν g.l. Devolve uma linha por termo (inclinação e
    cada degrau)."""
    t = tempo_anos(ano, trimestre)
    y = np.asarray(y, float)
    ok = np.isfinite(y)
    cols = [np.ones(ok.sum()), t[ok] - t[ok].mean()] + [_apos(ano, trimestre, d)[ok] for d in datas.values()]
    X = np.column_stack(cols)
    fit = sm.OLS(y[ok], X).fit()
    V, nu = cov_ewc(X, fit.resid)
    q = float(stats.t.ppf(0.975, nu))
    nomes = ["inclinacao_por_ano"] + [f"degrau_{k}" for k in datas]
    linhas = []
    for i, nome in enumerate(nomes, start=1):
        b, ep = float(fit.params[i]), float(np.sqrt(max(V[i, i], 0.0)))
        linhas.append({"termo": nome, "estimativa": b, "ep_ewc": ep, "ic_inferior": b - q * ep, "ic_superior": b + q * ep,
                       "p_valor_ewc": float(2 * stats.t.sf(abs(b / ep), nu)) if ep > 0 else np.nan, "gl_ewc": nu})
    return pd.DataFrame(linhas)


GRADE_RHO_CRITICO = (0.0, 0.5, 0.8)
N_SIM_CRITICO = 2000
SEMENTE_CRITICO = 20261101


def _ar1(rng, n_rep: int, T: int, rho: float) -> np.ndarray:
    """Erros AR(1) estacionários, T × n_rep."""
    e = rng.standard_normal((n_rep, T))
    u = np.empty_like(e)
    u[:, 0] = e[:, 0] / np.sqrt(1 - rho ** 2)
    for i in range(1, T):
        u[:, i] = rho * u[:, i - 1] + e[:, i]
    return u.T


def _t_ewc_vetorizado(X: np.ndarray, U: np.ndarray, nu: int) -> np.ndarray:
    """|t| EWC de cada coeficiente para cada coluna de U (T × R): R × k."""
    T = X.shape[0]
    XXi = np.linalg.inv(X.T @ X)
    B = XXi @ X.T @ U
    E = U - X @ B
    tt = np.arange(1, T + 1)
    C = np.array([np.sqrt(2 / T) * np.cos(np.pi * j * (tt - 0.5) / T) for j in range(1, nu + 1)])
    L = np.einsum("jt,tk,tr->rjk", C, X, E) @ XXi  # R × ν × k
    var = T / nu * (L ** 2).sum(axis=1)
    return np.abs(B.T) / np.sqrt(var)


def degraus_ewc_simulado(ano, trimestre, y, datas: dict[str, tuple[int, int]], n_sim: int = N_SIM_CRITICO,
                         semente: int = SEMENTE_CRITICO) -> pd.DataFrame:
    """`degraus_ewc` com valor crítico simulado (Rumo ao 8, ficha `R8.1.3` §5B).

    Com T = 58 e ν = 5, o t EWC dos degraus rejeita 21–28% das vezes a 5% nominal sob H0 (Monte Carlo de
    R8.1.3). Para cada termo, o crítico é o quantil 95% de |t| sob H0 com erro AR(1), ρ na grade {0; 0,5; 0,8; ρ̂}
    (ρ̂ = AR(1) dos resíduos do modelo na série), e usa-se o MAIOR (conservador). p simulado = maior, na grade, da
    fração de |t*| ≥ |t| (com +1 no numerador e no denominador). Acrescenta `critico_simulado`,
    `ic_inferior_simulado`, `ic_superior_simulado`, `p_valor_simulado` e `rho_hat_residuos`."""
    d = degraus_ewc(ano, trimestre, y, datas)
    t = tempo_anos(ano, trimestre)
    y = np.asarray(y, float)
    ok = np.isfinite(y)
    X = np.column_stack([np.ones(ok.sum()), t[ok] - t[ok].mean()] + [_apos(ano, trimestre, dt)[ok] for dt in datas.values()])
    T = X.shape[0]
    nu = graus_ewc(T)
    r = y[ok] - X @ np.linalg.lstsq(X, y[ok], rcond=None)[0]
    rho_hat = float(np.corrcoef(r[1:], r[:-1])[0, 1])
    grade = sorted({*GRADE_RHO_CRITICO, round(max(rho_hat, 0.0), 3)})
    rng = np.random.default_rng(semente)
    tabs = np.abs(d["estimativa"].to_numpy() / d["ep_ewc"].to_numpy())
    crit = np.full((len(grade), len(d)), np.nan)
    pval = np.full((len(grade), len(d)), np.nan)
    for g, rho in enumerate(grade):
        ts = _t_ewc_vetorizado(X, _ar1(rng, n_sim, T, min(rho, 0.99)), nu)[:, 1:]  # sem o intercepto
        crit[g] = np.quantile(ts, 0.95, axis=0)
        pval[g] = ((ts >= tabs[None, :]).sum(axis=0) + 1) / (n_sim + 1)
    c = crit.max(axis=0)
    ep = d["ep_ewc"].to_numpy()
    return d.assign(rho_hat_residuos=rho_hat, critico_simulado=c, ic_inferior_simulado=d["estimativa"] - c * ep,
                    ic_superior_simulado=d["estimativa"] + c * ep, p_valor_simulado=pval.max(axis=0),
                    n_sim_critico=n_sim)


def quebra_ewc(ano, trimestre, y, data: tuple[int, int]) -> dict:
    """Teste tipo Chow com data conhecida: y = a + b·t + c·D + d·D·(t − t0), D = 1[t ≥ t0];
    c = mudança de patamar, d = mudança de inclinação (por ano), EP EWC."""
    t = tempo_anos(ano, trimestre)
    y = np.asarray(y, float)
    ok = np.isfinite(y)
    t0 = data[0] + (data[1] - 1) / 4
    D = _apos(ano, trimestre, data)[ok]
    X = np.column_stack([np.ones(ok.sum()), t[ok] - t0, D, D * (t[ok] - t0)])
    fit = sm.OLS(y[ok], X).fit()
    V, nu = cov_ewc(X, fit.resid)
    out = {"gl_ewc": nu}
    for i, nome in ((2, "patamar"), (3, "inclinacao")):
        b, ep = float(fit.params[i]), float(np.sqrt(max(V[i, i], 0.0)))
        out[f"coef_mudanca_{nome}"] = b
        out[f"ep_mudanca_{nome}"] = ep
        out[f"p_valor_mudanca_{nome}"] = float(2 * stats.t.sf(abs(b / ep), nu)) if ep > 0 else np.nan
    return out
