"""Rumo ao 8, tarefa 1.3 (ficha `docs/studies/R8.1.3`): tamanho do teste de degraus publicado, data e forma da queda.

(A) Monte Carlo do tamanho no modelo EXATO de `bloco_b.gerar_b1` (`tendencia.degraus_ewc`, degraus 2015T1, 2020T1 e
    2022T1, EWC ν = 5), sob H0 sem degrau, erro AR(1) ρ ∈ {0; 0,5; 0,8}, 5.000 réplicas; conferência do t por uma
    reimplementação do EWC em numpy (`_ewc_t_independente`).
(B) Crítico simulado (maior quantil 95% de |t| na grade de ρ ∪ {ρ̂}) e bootstrap em blocos, se o tamanho sair de 4–7%.
(C) Data: sup-Wald de patamar (tendência comum) e de patamar + inclinação, crítico simulado; data = argmin SSR; IC por
    bootstrap paramétrico AR(1) e por Bai (1997); Bai-Perron (patamares, tendência comum, m ≤ 3,
    h = 8) por busca exaustiva do mínimo global do SSR, m por BIC (LWZ ao lado).
(D) Forma: AIC/BIC dos modelos i–vi da ficha.
(E) Estabilidade antes/depois da queda (`tendencia.tendencia_hac`), margem de equivalência ±0,5 p.p./ano.

Uso:
    python -m src.auditoria.r8_quebra
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.inference import multiplicidade, tendencia
from src.processing.bloco_b import DEGRAUS

REPO_ROOT = Path(__file__).resolve().parents[2]
PROC = REPO_ROOT / "data" / "processed"
SAIDA = REPO_ROOT / "docs" / "auditoria"
SEMENTE = 20261101
GRADE_RHO = (0.0, 0.5, 0.8)
N_MC = 5000
N_SIM_CRIT = 2000
N_BOOT = 2000
APARO = 0.15
H_BP = 8
MARGEM_ESTAVEL = 0.5  # p.p./ano
BAI97_C95 = 11.03  # quantil 97,5% de argmax W(s) − |s|/2 (Bai 1997, REStat 79(4)); conferido pela distribuição fechada


# ========================================================================================================= #
# séries
# ========================================================================================================= #
def series() -> dict[str, pd.DataFrame]:
    h = pd.read_parquet(PROC / "hiato_racial.parquet").sort_values(["ano", "trimestre"])
    a2 = pd.read_parquet(PROC / "a2_metricas_hiato.parquet")
    a2 = a2[(a2["conceito"] == "mensal") & (a2["comparacao"] == "Branca × Negra")].sort_values(["ano", "trimestre"])
    s = pd.read_parquet(PROC / "sensibilidade_hiato_populacao.parquet")
    s = s[(s["populacao"] == "P4") & (s["comparacao"] == "Branca × Negra")].sort_values(["ano", "trimestre"])
    f = lambda d, c: d[["ano", "trimestre"]].assign(valor=d[c].to_numpy(float)).reset_index(drop=True)  # noqa: E731
    return {"P1 · Branca × Negra · hiato_pct": f(h, "hiato_percentual"),
            "P1 · Branca × Negra · log_pontos": f(a2, "log_pontos"),
            "P4 · Branca × Negra · hiato_pct": f(s, "hiato_percentual")}


def rotulo(ano, tri) -> str:
    return f"{int(ano)}T{int(tri)}"


# ========================================================================================================= #
# álgebra
# ========================================================================================================= #
def ar1(rng, n_rep: int, T: int, rho: float) -> np.ndarray:
    e = rng.standard_normal((n_rep, T))
    u = np.empty_like(e)
    u[:, 0] = e[:, 0] / np.sqrt(1 - rho ** 2)
    for t in range(1, T):
        u[:, t] = rho * u[:, t - 1] + e[:, t]
    return u


def ols_ssr(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """SSR de Y (T × B) em X, vetorizado."""
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    r = Y - X @ b
    return (r ** 2).sum(axis=0)


def ewc_wald(X: np.ndarray, Y: np.ndarray, idx: list[int], nu: int) -> np.ndarray:
    """Wald EWC de H0: β[idx] = 0 para cada coluna de Y (T × B). Reimplementação vetorizada (não usa `tendencia`)."""
    T = X.shape[0]
    XXi = np.linalg.inv(X.T @ X)
    B = XXi @ X.T @ Y
    U = Y - X @ B
    tt = np.arange(1, T + 1)
    C = np.array([np.sqrt(2 / T) * np.cos(np.pi * j * (tt - 0.5) / T) for j in range(1, nu + 1)])  # ν × T
    # L_j = Σ_t c_jt x_t u_t  → (B × ν × k)
    L = np.einsum("jt,tk,tb->bjk", C, X, U)
    omega = np.einsum("bjk,bjl->bkl", L, L) / nu
    V = XXi[None] @ (T * omega) @ XXi[None]
    b = B[idx].T  # B × q
    Vq = V[:, idx][:, :, idx]
    return np.einsum("bi,bij,bj->b", b, np.linalg.inv(Vq), b)


def _ewc_t_independente(X: np.ndarray, y: np.ndarray, j: int, nu: int) -> float:
    return float(np.sign(np.linalg.lstsq(X, y, rcond=None)[0][j]) * np.sqrt(ewc_wald(X, y[:, None], [j], nu)[0]))


def aic_bic(ssr: float, T: int, k: int) -> tuple[float, float]:
    return T * np.log(ssr / T) + 2 * k, T * np.log(ssr / T) + k * np.log(T)


def rho_residuos(r: np.ndarray) -> float:
    return float(np.corrcoef(r[1:], r[:-1])[0, 1])


# ========================================================================================================= #
# (A) tamanho no modelo publicado
# ========================================================================================================= #
def x_degraus(ano, tri, datas: dict) -> np.ndarray:
    t = tendencia.tempo_anos(ano, tri)
    return np.column_stack([np.ones(len(t)), t - t.mean()] + [tendencia._apos(ano, tri, d) for d in datas.values()])


def tamanho(s: pd.DataFrame, rng) -> tuple[pd.DataFrame, dict]:
    ano, tri = s["ano"].to_numpy(), s["trimestre"].to_numpy()
    T = len(s)
    nu = tendencia.graus_ewc(T)
    q = stats.t.ppf(0.975, nu)
    X = x_degraus(ano, tri, DEGRAUS)
    nomes = list(DEGRAUS)
    linhas, conf = [], {"max_dif_t": 0.0, "n_conferidas": 0}
    for rho in GRADE_RHO:
        U = ar1(rng, N_MC, T, rho).T  # T × B
        tstats = np.column_stack([np.sqrt(ewc_wald(X, U, [2 + k], nu)) for k in range(3)])  # |t|
        # conferência: a função publicada nas 200 primeiras réplicas
        for b in range(200):
            d = tendencia.degraus_ewc(ano, tri, U[:, b], DEGRAUS)
            tp = np.abs(d["estimativa"].to_numpy()[1:] / d["ep_ewc"].to_numpy()[1:])
            conf["max_dif_t"] = max(conf["max_dif_t"], float(np.max(np.abs(tp - tstats[b]))))
            conf["n_conferidas"] += 1
        rej = tstats > q
        for k, nm in enumerate(nomes):
            p = rej[:, k].mean()
            linhas.append({"rho": rho, "teste": f"degrau_{nm}", "tamanho": p, "ep_mc": np.sqrt(p * (1 - p) / N_MC),
                           "critico_nominal": q, "critico_simulado_95": float(np.quantile(tstats[:, k], 0.95))})
        p = rej.any(axis=1).mean()
        linhas.append({"rho": rho, "teste": "algum dos 3", "tamanho": p, "ep_mc": np.sqrt(p * (1 - p) / N_MC),
                       "critico_nominal": q, "critico_simulado_95": np.nan})
    return pd.DataFrame(linhas), conf


def degraus_corrigidos(s: pd.DataFrame, rng) -> pd.DataFrame:
    """(B) γ_k do modelo publicado com crítico simulado (max na grade ∪ ρ̂) e IC por bootstrap em blocos (percentil-t)."""
    ano, tri, y = s["ano"].to_numpy(), s["trimestre"].to_numpy(), s["valor"].to_numpy(float)
    T = len(y)
    nu = tendencia.graus_ewc(T)
    X = x_degraus(ano, tri, DEGRAUS)
    pub = tendencia.degraus_ewc(ano, tri, y, DEGRAUS)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    rho_hat = rho_residuos(r)
    grade = sorted({*GRADE_RHO, round(max(rho_hat, 0.0), 3)})
    crit = {}
    for rho in grade:
        U = ar1(rng, N_SIM_CRIT, T, min(rho, 0.99)).T
        for k in range(3):
            crit[(rho, k)] = float(np.quantile(np.sqrt(ewc_wald(X, U, [2 + k], nu)), 0.95))
    # bootstrap em blocos móveis (bloco 8) dos resíduos, percentil-t
    nb = int(np.ceil(T / H_BP))
    tb = np.empty((N_BOOT, 3))
    for i in range(N_BOOT):
        ini = rng.integers(0, T - H_BP + 1, nb)
        rs = np.concatenate([r[j:j + H_BP] for j in ini])[:T]
        ys = X @ b + rs
        bs = np.linalg.lstsq(X, ys, rcond=None)[0]
        for k in range(3):
            w = ewc_wald(X, ys[:, None], [2 + k], nu)[0]
            ep = abs(bs[2 + k]) / np.sqrt(w) if w > 0 else np.nan
            tb[i, k] = (bs[2 + k] - b[2 + k]) / ep
    linhas = []
    for k, nm in enumerate(DEGRAUS):
        row = pub[pub["termo"] == f"degrau_{nm}"].iloc[0]
        g, ep = float(row["estimativa"]), float(row["ep_ewc"])
        cmax = max(crit[(rho, k)] for rho in grade)
        lo_t, hi_t = np.nanquantile(tb[:, k], [0.025, 0.975])
        linhas.append({"termo": f"degrau_{nm}", "estimativa": g, "ep_ewc": ep, "t": g / ep, "rho_hat_residuos": rho_hat,
                       "critico_nominal": float(stats.t.ppf(0.975, nu)), "critico_simulado_max": cmax,
                       **{f"critico_rho_{rho}": crit[(rho, k)] for rho in grade},
                       "ic_nominal_inf": float(row["ic_inferior"]), "ic_nominal_sup": float(row["ic_superior"]),
                       "ic_corrigido_inf": g - cmax * ep, "ic_corrigido_sup": g + cmax * ep,
                       "rejeita_corrigido": bool(abs(g / ep) > cmax),
                       "ic_bootstrap_blocos_inf": g - hi_t * ep, "ic_bootstrap_blocos_sup": g - lo_t * ep})
    return pd.DataFrame(linhas)


# ========================================================================================================= #
# (C) data estimada
# ========================================================================================================= #
def _indices_aparados(T: int) -> range:
    return range(int(np.floor(APARO * T)), int(np.ceil((1 - APARO) * T)))  # τ = índice do 1º ponto com D = 1


def _x_patamar(T: int, tau: int, inclinacao: bool = False) -> np.ndarray:
    t = np.arange(T, dtype=float)
    D = (t >= tau).astype(float)
    cols = [np.ones(T), t, D] + ([D * (t - tau)] if inclinacao else [])
    return np.column_stack(cols)


def sup_wald(Y: np.ndarray, inclinacao: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """sup-Wald EWC e argmin SSR para cada coluna de Y (T × B)."""
    T = Y.shape[0]
    nu = tendencia.graus_ewc(T)
    idx = [2, 3] if inclinacao else [2]
    W, S = [], []
    for tau in _indices_aparados(T):
        X = _x_patamar(T, tau, inclinacao)
        W.append(ewc_wald(X, Y, idx, nu))
        S.append(ols_ssr(X, Y))
    W, S = np.array(W), np.array(S)
    taus = np.array(list(_indices_aparados(T)))
    return W.max(axis=0), taus[S.argmin(axis=0)]


def criticos_sup(T: int, rho_hat: float, rng, inclinacao: bool) -> dict[float, np.ndarray]:
    out = {}
    for rho in sorted({*GRADE_RHO, round(max(rho_hat, 0.0), 3)}):
        out[rho] = sup_wald(ar1(rng, N_SIM_CRIT, T, min(rho, 0.99)).T, inclinacao)[0]
    return out


def bp_busca_mat(Y: np.ndarray, m: int) -> tuple[np.ndarray, list[tuple[int, ...]]]:
    """Mínimo global do SSR com m patamares (tendência comum), segmentos ≥ H_BP, para cada coluna de Y (busca
    exaustiva em todas as combinações de datas, equivalente à programação dinâmica no resultado)."""
    T = Y.shape[0]
    t = np.arange(T, dtype=float)
    best = np.full(Y.shape[1], np.inf)
    arg: list[tuple[int, ...]] = [()] * Y.shape[1]
    for taus in itertools.combinations(range(H_BP, T - H_BP + 1), m):
        if any(b - a < H_BP for a, b in zip(taus[:-1], taus[1:])):
            continue
        X = np.column_stack([np.ones(T), t] + [(t >= k).astype(float) for k in taus])
        ssr = ols_ssr(X, Y)
        melhor = ssr < best
        best[melhor] = ssr[melhor]
        for i in np.where(melhor)[0]:
            arg[i] = taus
    return best, arg


def bp_busca(y: np.ndarray, m: int) -> tuple[float, tuple[int, ...]]:
    s, a = bp_busca_mat(y[:, None], m)
    return float(s[0]), a[0]


def data_estimada(s: pd.DataFrame, rng) -> dict:
    y = s["valor"].to_numpy(float)
    T = len(y)
    lab = [rotulo(a, t) for a, t in zip(s["ano"], s["trimestre"])]
    t = np.arange(T, dtype=float)
    r0 = y - np.column_stack([np.ones(T), t]) @ np.linalg.lstsq(np.column_stack([np.ones(T), t]), y, rcond=None)[0]
    rho0 = rho_residuos(r0)
    out = {"rho_hat_tendencia": rho0}
    for nome, incl in (("patamar", False), ("patamar_inclinacao", True)):
        w, tau = sup_wald(y[:, None], incl)
        crit = criticos_sup(T, rho0, rng, incl)
        ps = {rho: float((c >= w[0]).mean()) for rho, c in crit.items()}
        out[nome] = {"sup_wald": float(w[0]), "tau_hat": lab[int(tau[0])], "tau_idx": int(tau[0]),
                     "critico95_por_rho": {str(k): float(np.quantile(c, 0.95)) for k, c in crit.items()},
                     "p_por_rho": {str(k): v for k, v in ps.items()}, "p_conservador": max(ps.values())}
    # IC da data (patamar): bootstrap paramétrico AR(1) + Bai (1997)
    tau = out["patamar"]["tau_idx"]
    X = _x_patamar(T, tau)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    rho = rho_residuos(r)
    e = r[1:] - rho * r[:-1]
    es = rng.choice(e, (T, N_BOOT))
    u = np.empty((T, N_BOOT))
    u[0] = rng.choice(r, N_BOOT)
    for k in range(1, T):
        u[k] = rho * u[k - 1] + es[k]
    taus_b = sup_wald((X @ b)[:, None] + u)[1]
    lo, hi = np.quantile(taus_b, [0.025, 0.975])
    nu = tendencia.graus_ewc(T)
    tt = np.arange(1, T + 1)
    lam = np.array([np.sqrt(2 / T) * np.cos(np.pi * j * (tt - 0.5) / T) @ r for j in range(1, nu + 1)])
    s2lr = float((lam ** 2).mean())
    meia = int(np.ceil(BAI97_C95 * s2lr / b[2] ** 2))
    out["patamar"].update({"gamma": float(b[2]), "rho_residuos": rho,
                           "ic95_bootstrap": [lab[int(np.floor(lo))], lab[int(np.ceil(hi))]],
                           "dist_bootstrap_top": pd.Series([lab[k] for k in taus_b]).value_counts().head(6).to_dict(),
                           "ic95_bai1997": [lab[max(tau - meia - 1, 0)], lab[min(tau + meia + 1, T - 1)]],
                           "s2_longo_prazo_ewc": s2lr})
    # Bai-Perron
    bp = {0: (float(ols_ssr(np.column_stack([np.ones(T), t]), y[:, None])[0]), ())}
    for m in (1, 2, 3):
        bp[m] = bp_busca(y, m)
    lin = []
    for m, (ssr, taus) in bp.items():
        k = 2 + 2 * m
        lwz = T * np.log(ssr / T) + 0.299 * k * np.log(T) ** 2.1
        lin.append({"m": m, "ssr": ssr, "datas": [lab[x] for x in taus], "bic": aic_bic(ssr, T, k)[1], "lwz": lwz})
    bpdf = pd.DataFrame(lin)
    m_bic = int(bpdf.loc[bpdf["bic"].idxmin(), "m"])
    m_teste = max(m_bic, 1)
    f_obs = ((bp[0][0] - bp[m_teste][0]) / m_teste) / (bp[m_teste][0] / (T - 2 - 2 * m_teste))
    # p do sup-F(m) por simulação sob H0 AR(1), na grade de ρ ∪ ρ̂ (N_SIM_CRIT réplicas por ρ)
    ps = {}
    for rho_s in sorted({*GRADE_RHO, round(max(rho0, 0.0), 3)}):
        U = ar1(rng, N_SIM_CRIT, T, min(rho_s, 0.99)).T
        s0 = ols_ssr(np.column_stack([np.ones(T), t]), U)
        sm_ = bp_busca_mat(U, m_teste)[0]
        fs = ((s0 - sm_) / m_teste) / (sm_ / (T - 2 - 2 * m_teste))
        ps[str(rho_s)] = float((fs >= f_obs).mean())
    out["bai_perron"] = {"tabela": bpdf.to_dict(orient="records"), "m_bic": m_bic,
                         "m_lwz": int(bpdf.loc[bpdf["lwz"].idxmin(), "m"]), "m_testado": m_teste,
                         "supF": float(f_obs), "p_por_rho": ps, "p_conservador": max(ps.values()),
                         "datas_m_bic": [lab[x] for x in bp[m_bic][1]]}
    return out


# ========================================================================================================= #
# (D) forma
# ========================================================================================================= #
def _rampa(T: int, t1: int, t2: int) -> np.ndarray:
    t = np.arange(T, dtype=float)
    return np.clip((t - t1) / (t2 - t1), 0.0, 1.0)


def formas(s: pd.DataFrame, data: dict) -> pd.DataFrame:
    ano, tri, y = s["ano"].to_numpy(), s["trimestre"].to_numpy(), s["valor"].to_numpy(float)
    T = len(y)
    lab = [rotulo(a, b) for a, b in zip(ano, tri)]
    t = np.arange(T, dtype=float)
    um = np.ones(T)
    lin = []

    def add(mod, cat, X, k, desc):
        ssr = float(ols_ssr(X, y[:, None])[0])
        aic, bic = aic_bic(ssr, T, k)
        lin.append({"modelo": mod, "categoria": cat, "k": k, "ssr": ssr, "aic": aic, "bic": bic, "descricao": desc})

    add("i", "degrau", x_degraus(ano, tri, DEGRAUS), 5, "tendência + degraus 2015T1, 2020T1, 2022T1 (publicado)")
    lo, hi = _indices_aparados(T)[0], _indices_aparados(T)[-1]
    for mod, com_t in (("ii", True), ("ii-b", False)):
        best = (np.inf, None)
        for t1 in range(lo, hi + 1):
            for t2 in range(t1 + 2, hi + 1):
                X = np.column_stack([um, t, _rampa(T, t1, t2)] if com_t else [um, _rampa(T, t1, t2)])
                ssr = float(ols_ssr(X, y[:, None])[0])
                if ssr < best[0]:
                    best = (ssr, (t1, t2))
        t1, t2 = best[1]
        X = np.column_stack([um, t, _rampa(T, t1, t2)] if com_t else [um, _rampa(T, t1, t2)])
        add(mod, "rampa", X, (3 if com_t else 2) + 2,
            f"rampa {lab[t1]}→{lab[t2]}" + (" + tendência" if com_t else " sem tendência"))
    add("iii", "tendência", np.column_stack([um, t]), 2, "tendência única")
    melhor_j = None
    for J in (1, 2, 3):
        best = (np.inf, None)
        for ks in itertools.combinations(range(4, T - 4), J):
            if any(b - a < 4 for a, b in zip(ks[:-1], ks[1:])):
                continue
            X = np.column_stack([um, t] + [np.maximum(t - k, 0) for k in ks])
            ssr = float(ols_ssr(X, y[:, None])[0])
            if ssr < best[0]:
                best = (ssr, ks)
        bic = aic_bic(best[0], T, 2 + 2 * J)[1]
        if melhor_j is None or bic < melhor_j[0]:
            melhor_j = (bic, J, best[1])
    _, J, ks = melhor_j
    add("iv", "rampa/segmentos", np.column_stack([um, t] + [np.maximum(t - k, 0) for k in ks]), 2 + 2 * J,
        f"joinpoint J={J} em " + ", ".join(lab[k] for k in ks))
    tau = data["patamar"]["tau_idx"]
    add("v", "degrau", _x_patamar(T, tau), 4, f"tendência + 1 degrau em {lab[tau]} (estimado)")
    bp = data["bai_perron"]
    m = bp["m_bic"]
    if m > 0:
        taus = [lab.index(d) for d in bp["datas_m_bic"]]
        add("vi", "degrau", np.column_stack([um, t] + [(t >= k).astype(float) for k in taus]), 2 + 2 * m,
            "Bai-Perron m=%d em %s" % (m, ", ".join(bp["datas_m_bic"])))
    df = pd.DataFrame(lin).sort_values("aic").reset_index(drop=True)
    df["delta_aic"] = df["aic"] - df["aic"].min()
    return df


def decidir_forma(f: pd.DataFrame) -> dict:
    top = f.iloc[0]
    cat = lambda c: "degrau" if c == "degrau" else ("tendência" if c == "tendência" else "rampa")  # noqa: E731
    outra = f[f["categoria"].map(cat) != cat(top["categoria"])].iloc[0]
    delta = float(outra["aic"] - top["aic"])
    return {"melhor": top["modelo"], "categoria": cat(top["categoria"]), "descricao": top["descricao"],
            "segunda_categoria": cat(outra["categoria"]), "segundo_modelo": outra["modelo"], "delta_aic": delta,
            "forma_identificada": delta >= 2}


# ========================================================================================================= #
# (E) estabilidade
# ========================================================================================================= #
def estabilidade(s: pd.DataFrame, f: pd.DataFrame, forma: dict) -> list[dict]:
    lab = [rotulo(a, b) for a, b in zip(s["ano"], s["trimestre"])]
    desc = f.set_index("modelo").loc[forma["melhor"], "descricao"]
    if forma["categoria"] == "rampa" and "rampa" in desc:
        a, b = desc.split("rampa ")[1].split(" ")[0].split("→")
        ini, fim = lab.index(a), lab.index(b)
    elif forma["categoria"] == "degrau" and forma["melhor"] == "v":
        ini = fim = lab.index(desc.split(" em ")[1].split(" ")[0])
    elif forma["melhor"] == "iv":
        # joinpoint: a queda é o segmento entre nós com a inclinação mais negativa (leitura de "trecho da queda" da
        # ficha para linear por partes; regra fixada antes de ver as inclinações dos trechos)
        nos = [lab.index(x.strip()) for x in desc.split(" em ")[1].split(",")]
        T = len(lab)
        t = np.arange(T, dtype=float)
        X = np.column_stack([np.ones(T), t] + [np.maximum(t - k, 0) for k in nos])
        b = np.linalg.lstsq(X, s["valor"].to_numpy(float), rcond=None)[0]
        incl = np.cumsum(b[1:])  # inclinação de cada segmento (por trimestre)
        bordas = [0] + nos + [T - 1]
        j = int(np.argmin(incl))
        ini, fim = bordas[j], bordas[j + 1]
        if j == 0 or j == len(nos):
            return [{"trecho": "não se aplica", "nota": "queda no segmento da ponta"}]
    else:
        return [{"trecho": "não se aplica", "nota": f"forma {forma['melhor']} sem trecho único de queda"}]
    out = []
    for nome, sel in (("antes", slice(0, ini + 1)), ("depois", slice(fim, None))):
        x = s.iloc[sel]
        r = tendencia.tendencia_hac(tendencia.tempo_anos(x["ano"], x["trimestre"]), x["valor"])
        emd = (stats.t.ppf(0.975, r["gl_ewc"]) + stats.t.ppf(0.80, r["gl_ewc"])) * r["ep_ewc"]
        estavel = bool(r["ic_inferior"] > -MARGEM_ESTAVEL and r["ic_superior"] < MARGEM_ESTAVEL)
        out.append({"trecho": nome, "de": lab[sel.start or 0], "ate": lab[(sel.stop or len(lab)) - 1],
                    "n": r["n_periodos"], "inclinacao_por_ano": r["inclinacao_por_ano"], "ic_inferior": r["ic_inferior"],
                    "ic_superior": r["ic_superior"], "gl_ewc": r["gl_ewc"], "emd": emd, "rho_residuos": r["rho_residuos"],
                    "ic_inclui_zero": bool(r["ic_inferior"] <= 0 <= r["ic_superior"]), "estavel_margem": estavel})
    return out


def main() -> None:
    rng = np.random.default_rng(SEMENTE)
    resumo = {}
    tam_all, deg_all, form_all = [], [], []
    for nome, s in series().items():
        print(f"== {nome}", flush=True)
        tam, conf = tamanho(s, rng)
        deg = degraus_corrigidos(s, rng)
        data = data_estimada(s, rng)
        f = formas(s, data)
        forma = decidir_forma(f)
        est = estabilidade(s, f, forma)
        fam = pd.DataFrame({"teste": ["sup-Wald patamar", "sup-Wald patamar+inclinação", "Bai-Perron supF(m)"],
                            "p_valor": [data["patamar"]["p_conservador"], data["patamar_inclinacao"]["p_conservador"],
                                        data["bai_perron"]["p_conservador"]]})
        fam = multiplicidade.adicionar_fdr(fam, None)
        tam_all.append(tam.assign(serie=nome))
        deg_all.append(deg.assign(serie=nome))
        form_all.append(f.assign(serie=nome))
        resumo[nome] = {"conferencia_t": conf, "data": data, "forma": forma, "estabilidade": est,
                        "familia_fdr": fam.to_dict(orient="records")}
        print(tam.to_string(), deg.to_string(), f.to_string(), json.dumps(forma, ensure_ascii=False), sep="\n", flush=True)
    pd.concat(tam_all).to_csv(SAIDA / "r8_quebra_tamanho.csv", index=False)
    pd.concat(deg_all).to_csv(SAIDA / "r8_quebra_degraus_corrigidos.csv", index=False)
    pd.concat(form_all).to_csv(SAIDA / "r8_quebra_formas.csv", index=False)
    (SAIDA / "r8_quebra_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2, default=float),
                                                encoding="utf-8")


if __name__ == "__main__":
    main()
