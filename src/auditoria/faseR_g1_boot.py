"""Fase R, passo 3b: segundo cálculo dos EPs do G1 (R8.4.1): bootstrap por instituição, covariância conjunta
Y1b × Y1c (entra na curva de poder), CR1, EMD e intervalo de Imbens–Manski.

Entrada compartilhada: o painel instituição × ano de `bloco_g.painel_g1` / `amostra_principal` (verificado na
Fase 4). Todo o resto é reimplementado aqui, sem `event_study`, `wls_cluster` nem `bootstrap_deltas`:
  - δ_k (tratada × ano, base 2012) por Frisch–Waugh–Lovell: y e as interações residualizadas nos efeitos fixos de
    instituição e de ano por projeções alternadas ponderadas (em vez da matriz densa de dummies);
  - CR1 no regressor residualizado, fator completo G/(G−1)·(N−1)/(N−K), K = instituições + anos − 1 + δ;
  - bootstrap estratificado (tratada/controle) com OUTRA semente e as mesmas reamostragens para todos os desfechos.

θ = média dos δ na janela − média dos δ em 2009–2011 (base principal). EP = max(CR1, bootstrap), como no Hub.

Uso: python -m src.auditoria.faseR_g1_boot   → docs/auditoria/faseR_g1_boot.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

from src.processing import bloco_g as G   # só para o painel de entrada

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "faseR_g1_boot.csv"
PUB_CONTR = RAIZ / "docs" / "auditoria" / "r8_f4_g1_contrastes.csv"
PUB_PODER = RAIZ / "docs" / "auditoria" / "r8_f4_g1_poder.csv"
YS = ["Y1", "Y1b", "Y1c"]
BASE_ANO = 2012
PRE = [2009, 2010, 2011]
JANELAS = {"2013–2015": [2013, 2014, 2015], "2016–2019": [2016, 2017, 2018, 2019], "2020–2023": [2020, 2021, 2022, 2023]}
N_BOOT = 999
SEMENTE = 7          # diferente da do Hub (20261020)
Z = stats.norm.ppf(0.975)
Z_EMD = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)


def _demean(v: np.ndarray, w: np.ndarray, u: np.ndarray, t: np.ndarray, tol=1e-13, it_max=10_000) -> np.ndarray:
    """Resíduo de v (n × k) na projeção ponderada sobre EF de unidade e de ano (projeções alternadas)."""
    r = v.copy()
    nu, nt = u.max() + 1, t.max() + 1
    wu = np.bincount(u, w, nu); wt = np.bincount(t, w, nt)
    for _ in range(it_max):
        antes = r.copy()
        for idx, ww, n in ((u, wu, nu), (t, wt, nt)):
            m = np.column_stack([np.bincount(idx, w * r[:, j], n) for j in range(r.shape[1])]) / ww[:, None]
            r -= m[idx]
        if np.max(np.abs(r - antes)) < tol:
            break
    return r


def estimar(df: pd.DataFrame, y: str):
    x = df.dropna(subset=[y])
    u = pd.factorize(x["_u"])[0]; anos = np.sort(x["ano"].unique()); t = np.searchsorted(anos, x["ano"].to_numpy())
    anos_d = [a for a in anos if a != BASE_ANO]
    D = np.column_stack([((x["ano"] == a) & (x["tratada"] == 1)).to_numpy(float) for a in anos_d])
    w = x["peso"].to_numpy(float)
    R = _demean(np.column_stack([x[y].to_numpy(float), D]), w, u, t)
    yt, Dt = R[:, 0], R[:, 1:]
    A = (Dt * w[:, None]).T @ Dt
    delta = np.linalg.solve(A, (Dt * w[:, None]).T @ yt)
    e = yt - Dt @ delta
    s = np.vstack([np.bincount(u, w * e * Dt[:, j]) for j in range(Dt.shape[1])]).T   # escore por instituição
    n, g = len(x), u.max() + 1
    k = g + (len(anos) - 1) + len(anos_d)
    Ai = np.linalg.inv(A)
    V = g / (g - 1) * (n - 1) / (n - k) * Ai @ (s.T @ s) @ Ai
    return anos_d, delta, V


def pesos_c(anos_d, janela, base=PRE):
    c = np.array([1 / len(janela) if a in janela else 0.0 for a in anos_d])
    b = [a for a in base if a in anos_d]
    return c - np.array([1 / len(b) if a in b else 0.0 for a in anos_d])


def bootstrap(df: pd.DataFrame) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(SEMENTE)
    grupos = {k: v for k, v in df.groupby("CO_IES")}
    estratos = [df.loc[df.tratada == s, "CO_IES"].unique() for s in (1, 0)]
    out = {y: [] for y in YS}
    for _ in range(N_BOOT):
        partes = []
        for est in estratos:
            for i, uid in enumerate(rng.choice(est, len(est), replace=True)):
                partes.append(grupos[uid].assign(_u=f"{uid}|{len(partes)}"))
        a = pd.concat(partes, ignore_index=True)
        for y in YS:
            out[y].append(estimar(a, y)[1])
    return {y: np.vstack(v) for y, v in out.items()}


def c_im(delta_len: float, s_max: float) -> float:
    """c de Imbens–Manski: Φ(c + Δ/σ_max) − Φ(−c) = 0,95."""
    return optimize.brentq(lambda c: stats.norm.cdf(c + delta_len / s_max) - stats.norm.cdf(-c) - 0.95, 0, 5)


def main() -> pd.DataFrame:
    df = G.amostra_principal(G.painel_g1())
    est = {y: estimar(df, y) for y in YS}
    boot = bootstrap(df)
    pub = pd.read_csv(PUB_CONTR).query("base == 'média 2009–2011' and desfecho in @YS")
    linhas = []
    for y in YS:
        anos_d, delta, V = est[y]
        for jan, anos in JANELAS.items():
            c = pesos_c(anos_d, anos)
            th, cr1, bt = float(c @ delta), float(np.sqrt(c @ V @ c)), float(np.std(boot[y] @ c, ddof=1))
            p = pub[(pub.desfecho == y) & (pub.janela == jan)].iloc[0]
            linhas.append(dict(item=f"θ {y} {jan}", valor=th, publicado=p.estimativa, ep_cr1=cr1, ep_cr1_pub=p.ep_cr1,
                               ep_boot=bt, ep_boot_pub=p.ep_boot, ep=max(cr1, bt), ep_pub=p.ep))
    t = pd.DataFrame(linhas)
    # covariância conjunta Y1b × Y1c na base principal (curva de poder) e EMD/IM
    c = pesos_c(est["Y1b"][0], JANELAS["2016–2019"])
    cov = np.cov(np.vstack([boot["Y1b"] @ c, boot["Y1c"] @ c]), ddof=1)
    pp = pd.read_csv(PUB_PODER).iloc[0]
    extra = [dict(item="DP bootstrap Y1b 2016–2019", valor=np.sqrt(cov[0, 0]), publicado=pp.dp_Y1b_boot),
             dict(item="DP bootstrap Y1c 2016–2019", valor=np.sqrt(cov[1, 1]), publicado=pp.dp_Y1c_boot),
             dict(item="corr bootstrap Y1b × Y1c", valor=cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1]), publicado=pp.corr_boot)]
    g = t.set_index("item")
    for y in YS:
        r = g.loc[f"θ {y} 2016–2019"]
        extra.append(dict(item=f"EMD {y} 2016–2019", valor=Z_EMD * r.ep, publicado=Z_EMD * r.ep_pub))
    b, cc = g.loc["θ Y1b 2016–2019"], g.loc["θ Y1c 2016–2019"]
    lo, hi = min(b.valor, cc.valor), max(b.valor, cc.valor)
    s_lo = cc.ep if cc.valor <= b.valor else b.ep; s_hi = b.ep if cc.valor <= b.valor else cc.ep
    k = c_im(hi - lo, max(s_lo, s_hi))
    lo_p, hi_p = min(b.publicado, cc.publicado), max(b.publicado, cc.publicado)
    s_lo_p = cc.ep_pub if cc.publicado <= b.publicado else b.ep_pub
    s_hi_p = b.ep_pub if cc.publicado <= b.publicado else cc.ep_pub
    k_p = c_im(hi_p - lo_p, max(s_lo_p, s_hi_p))
    extra += [dict(item="IM inferior 2016–2019", valor=lo - k * s_lo, publicado=lo_p - k_p * s_lo_p),
              dict(item="IM superior 2016–2019", valor=hi + k * s_hi, publicado=hi_p + k_p * s_hi_p),
              # o README ("−19 a +25") usa a união dos IC95% individuais de Y1b e Y1c, mais conservadora que o IM
              dict(item="União IC95 inferior 2016–2019", valor=min(b.valor - Z * b.ep, cc.valor - Z * cc.ep),
                   publicado=min(b.publicado - Z * b.ep_pub, cc.publicado - Z * cc.ep_pub)),
              dict(item="União IC95 superior 2016–2019", valor=max(b.valor + Z * b.ep, cc.valor + Z * cc.ep),
                   publicado=max(b.publicado + Z * b.ep_pub, cc.publicado + Z * cc.ep_pub))]
    out = pd.concat([t, pd.DataFrame(extra)], ignore_index=True)
    out.to_csv(SAIDA, index=False, float_format="%.8g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    print(main().round(4).to_string())
