"""T3 (revisão independente de 17/12): erro de desenho do coeficiente de ciclo da B5, com a covariância entre
trimestres e o erro na desocupação; canais emprego × renda no P4. Desenho e critérios fixados antes de rodar na §14
de `docs/studies/B5/ficha.md` (commit 98c23a2).

- Totais por UPA e trimestre direto do extrato: renda e pesos de P1 e de P4 (Branca; Negra = Preta + Parda; total,
  homens, mulheres) e desocupados/força de trabalho de 14+.
- Método D: Taylor conjunta. Gradiente de cada estatística nos totais do trimestre (diferença central), z por UPA,
  derivadas do MQO em y (a_t) e na desocupação (g_t), soma por UPA nos 58 trimestres, variância no `Estrato`.
- Método D2: Rao–Wu conjunto (`faseR_f1_tendencia.multiplicadores`, B = 1.000, semente 20261127), reestimando o MQO
  em cada réplica com o hiato e a desocupação recalculados.
- EWC, Newey-West e GLS AR(1): os da B5 (`bloco_b.ciclo_ewc`), sem mudança.

Uso: python -m src.auditoria.b5_t3_desenho   → docs/auditoria/b5_t3_desenho.csv e b5_t3_canais.csv
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.faseR_f1_tendencia import (AUD, B, DEFLATOR, EXTRATO, RAIZ, SEMENTE, Z, Z80, multiplicadores,
                                              trimestres, var_taylor)
from src.inference import tendencia
from src.processing.bloco_b import ciclo_ewc

PROC = RAIZ / "data" / "processed"
SAIDA = AUD / "b5_t3_desenho.csv"
CANAIS = AUD / "b5_t3_canais.csv"
GRUPOS = {"Branca × Negra": "1=1", "Branca × Negra, homens": "p.V2007 = '1'", "Branca × Negra, mulheres": "p.V2007 = '2'"}
SUF = {"Branca × Negra": "T", "Branca × Negra, homens": "H", "Branca × Negra, mulheres": "M"}
RACAS = {"B": "p.V2010 = '1'", "N": "p.V2010 in ('2','4')"}


def colunas() -> list[str]:
    cols = [f"{m}{r}_{s}" for s in SUF.values() for r in RACAS for m in ("S1", "W1", "S4", "W4")]
    return cols + ["D", "F"]


COLS = colunas()
IX = {c: i for i, c in enumerate(COLS)}


def totais(ano: int, tri: int) -> pd.DataFrame:
    y = "p.VD4016 * d.deflator_habitual"
    p1 = f"p.VD4002 = '1' and p.V2009 >= 18 and p.VD4016 > 0 and {y} is not null"
    p4 = "p.V2009 >= 18"
    p4y = f"p.V2009 >= 18 and p.VD4002 = '1' and {y} is not null"
    partes = []
    for comp, sx in GRUPOS.items():
        s = SUF[comp]
        for r, rc in RACAS.items():
            base = f"{sx} and {rc}"
            partes += [f"sum(case when {base} and {p1} then p.V1028 * {y} else 0 end) S1{r}_{s}",
                       f"sum(case when {base} and {p1} then p.V1028 else 0 end) W1{r}_{s}",
                       f"sum(case when {base} and {p4y} then p.V1028 * {y} else 0 end) S4{r}_{s}",
                       f"sum(case when {base} and {p4} then p.V1028 else 0 end) W4{r}_{s}"]
    partes += ["sum(case when p.VD4001 = '1' and p.VD4002 = '2' then p.V1028 else 0 end) D",
               "sum(case when p.VD4001 = '1' then p.V1028 else 0 end) F"]
    return duckdb.sql(f"""
        select p.UPA upa, any_value(p.Estrato) estrato, {', '.join(partes)}
        from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
        left join read_parquet('{DEFLATOR.as_posix()}') d on d.ano = {ano} and d.trimestre = {tri} and d.UF = p.UF
        where p.V2009 >= 14
        group by p.UPA order by p.UPA""").df()


def estatisticas(T: np.ndarray) -> dict[str, np.ndarray]:
    """Funções dos totais (vetor de COLS ou matriz réplicas × COLS)."""
    T = np.asarray(T, float)
    g = lambda c: T[..., IX[c]]  # noqa: E731
    out = {"U": 100 * g("D") / g("F")}
    for comp, s in SUF.items():
        r1 = (g(f"S1B_{s}") / g(f"W1B_{s}")) / (g(f"S1N_{s}") / g(f"W1N_{s}"))
        r4 = (g(f"S4B_{s}") / g(f"W4B_{s}")) / (g(f"S4N_{s}") / g(f"W4N_{s}"))
        re = (g(f"W1B_{s}") / g(f"W4B_{s}")) / (g(f"W1N_{s}") / g(f"W4N_{s}"))
        out[f"P1|{comp}"] = 100 * (r1 - 1)
        out[f"P4|{comp}"] = 100 * (r4 - 1)
        out[f"L4|{comp}"] = 100 * np.log(r4)
        out[f"L1|{comp}"] = 100 * np.log(r1)
        out[f"LE|{comp}"] = 100 * np.log(re)
    return out


def gradientes(T: np.ndarray, rel: float = 1e-6) -> dict[str, np.ndarray]:
    """∂estatística/∂total por diferença central (a linearização de Taylor de cada estatística)."""
    base = estatisticas(T)
    G = {k: np.zeros(len(T)) for k in base}
    for j in range(len(T)):
        h = rel * abs(T[j]) if T[j] else rel
        up, dn = T.copy(), T.copy()
        up[j] += h; dn[j] -= h
        su, sd = estatisticas(up), estatisticas(dn)
        for k in base:
            G[k][j] = (su[k] - sd[k]) / (2 * h)
    return G


def desenho_X(qs, U: np.ndarray) -> np.ndarray:
    """Mesma matriz de `bloco_b.ciclo_ewc`: 1, t centrado, desocupação, dummy 2020–21, trimestres 2–4."""
    ano = np.array([a for a, _ in qs]); tri = np.array([t for _, t in qs])
    t = tendencia.tempo_anos(pd.Series(ano), pd.Series(tri))
    pand = ((ano >= 2020) & (ano <= 2021)).astype(float)
    saz = np.column_stack([(tri == k).astype(float) for k in (2, 3, 4)])
    return np.column_stack([np.ones(len(qs)), t - t.mean(), U, pand, saz])


def derivadas_mqo(X: np.ndarray, y: np.ndarray, k: int = 2) -> tuple[float, np.ndarray, np.ndarray]:
    """c, ∂c/∂y_t (a_t) e ∂c/∂X_{t,k} (g_t = [(X'X)⁻¹]_kk·ê_t − a_t·c)."""
    XtXi = np.linalg.inv(X.T @ X)
    a = (XtXi @ X.T)[k]
    c = float(a @ y)
    e = y - X @ (XtXi @ X.T @ y)
    return c, a, XtXi[k, k] * e - a * c


def main() -> tuple[pd.DataFrame, pd.DataFrame]:
    qs = trimestres()
    tots = {q: totais(*q) for q in qs}
    somas = {q: tots[q][COLS].sum().to_numpy(float) for q in qs}
    est = {q: estatisticas(somas[q]) for q in qs}
    grad = {q: gradientes(somas[q]) for q in qs}
    nomes = [k for k in est[qs[0]] if k != "U"]
    serie = {k: np.array([float(est[q][k]) for q in qs]) for k in est[qs[0]]}
    U = serie["U"]
    X = desenho_X(qs, U)

    # conferências B5-1 (séries publicadas) e B5-4 (identidade)
    sens = pd.read_parquet(PROC / "sensibilidade_hiato_populacao.parquet")
    deso = pd.read_parquet(PROC / "b5_taxa_desocupacao.parquet").sort_values(["ano", "trimestre"])
    dif_U = float(np.max(np.abs(deso.desocupacao.to_numpy(float) - U)))
    dif_H = {}
    for k in [n for n in nomes if n[:2] in ("P1", "P4")]:
        popn, comp = k.split("|")
        x = sens[(sens.populacao == popn) & (sens.comparacao == comp)].sort_values(["ano", "trimestre"])
        dif_H[k] = float(np.max(np.abs(x.hiato_percentual.to_numpy(float) - serie[k])))
    ident = {comp: float(np.max(np.abs((1 + serie[f"P4|{comp}"] / 100)
                                       - np.exp(serie[f"LE|{comp}"] / 100) * (1 + serie[f"P1|{comp}"] / 100))))
             for comp in SUF}

    # Método D: z por UPA = Σ_t (a_t z^y + g_t z^U)
    deriv = {k: derivadas_mqo(X, serie[k]) for k in nomes}
    partes = []
    for i, q in enumerate(qs):
        A = tots[q][COLS].to_numpy(float)
        zU = A @ grad[q]["U"]
        df = pd.DataFrame({"upa": tots[q].upa, "estrato": tots[q].estrato, "q": i})
        df["zU_q"] = zU
        for k in nomes:
            _, a, gk = deriv[k]
            df[k] = a[i] * (A @ grad[q][k]) + gk[i] * zU
        partes.append(df)
    P = pd.concat(partes, ignore_index=True)
    ep_D = {k: np.sqrt(var_taylor(P.assign(z=P[k]))) for k in nomes}
    var_U_t = np.array([var_taylor(P[P.q == i].assign(z=P.loc[P.q == i, "zU_q"])) for i in range(len(qs))])

    # Método D2: Rao–Wu conjunto, MQO reestimado em cada réplica
    upas = P[["upa", "estrato"]].drop_duplicates("upa").sort_values("upa").reset_index(drop=True)
    pos = pd.Series(np.arange(len(upas)), index=upas.upa)
    M = multiplicadores(upas, np.random.default_rng(SEMENTE))
    rep = {k: np.zeros((B, len(qs))) for k in est[qs[0]]}
    for i, q in enumerate(qs):
        A = np.zeros((len(upas), len(COLS)))
        A[pos[tots[q].upa].to_numpy()] = tots[q][COLS].to_numpy(float)
        for k, v in estatisticas(M @ A).items():
            rep[k][:, i] = v
    cb = {k: np.zeros(B) for k in nomes}
    for b in range(B):
        Xb = X.copy(); Xb[:, 2] = rep["U"][b]
        ab = np.linalg.pinv(Xb)[2]
        for k in nomes:
            cb[k][b] = ab @ rep[k][b]
    ep_D2 = {k: float(np.std(cb[k], ddof=1)) for k in nomes}

    # atenuação: λ = 1 − média var_des(U_t) ÷ var(U residualizada nos demais regressores)
    Xo = np.delete(X, 2, axis=1)
    rU = U - Xo @ np.linalg.lstsq(Xo, U, rcond=None)[0]
    lam = float(1 - var_U_t.mean() / np.mean(rU ** 2))

    pub = pd.read_parquet(PROC / "b5_ciclo_tendencia.parquet")
    ano = np.array([a for a, _ in qs]); tri = np.array([t for _, t in qs])
    linhas, canais = [], []
    for k in nomes:
        popn, comp = k.split("|")
        d = pd.DataFrame({"ano": ano, "trimestre": tri, "desocupacao": U, "y": serie[k]})
        ew = ciclo_ewc(d, "y")
        c = deriv[k][0]
        q_t = float(stats.t.ppf(0.975, ew["gl_ewc"]))
        ep_des = max(ep_D[k], ep_D2[k])
        reg = dict(populacao=popn, comparacao=comp, coef=c, coef_ewc=ew["coef_desocupacao"], ep_ewc=ew["ep_ewc"],
                   gl_ewc=ew["gl_ewc"], ep_D=ep_D[k], ep_D2=ep_D2[k], razao_D2_D=ep_D2[k] / ep_D[k], ep_des=ep_des)
        if popn in ("P1", "P4"):
            meia = max(q_t * ew["ep_ewc"], Z * ep_des)
            p_des = float(2 * stats.norm.sf(abs(c) / ep_des))
            x = pub[(pub.populacao == popn) & (pub.comparacao == comp)].iloc[0]
            reg.update(ic_ewc_inf=ew["ic_inferior"], ic_ewc_sup=ew["ic_superior"], emd_ewc=ew["emd_80pct"],
                       ic_cons_inf=c - meia, ic_cons_sup=c + meia, ic_des_maior=bool(Z * ep_des > q_t * ew["ep_ewc"]),
                       emd_cons=max(ew["emd_80pct"], (Z + Z80) * ep_des), p_ewc=ew["p_valor"], p_des=p_des,
                       p_cons=max(ew["p_valor"], p_des), confiavel_3=ew["associacao_confiavel"],
                       confiavel_4=bool(ew["associacao_confiavel"] and abs(c) > Z * ep_des),
                       lambda_=lam, coef_corrigido=c / lam,
                       dif_max_H=dif_H[k], dif_max_U=dif_U, dif_coef_publicado=abs(c - float(x.coef_desocupacao)))
            linhas.append(reg)
        else:
            canais.append(reg)
    df = pd.DataFrame(linhas)
    df["p_bh_cons"] = multipletests(df.p_cons, method="fdr_bh")[1]
    ca = pd.DataFrame(canais).rename(columns={"populacao": "canal"})
    soma = {comp: float(ca[(ca.canal == "LE") & (ca.comparacao == comp)].coef.iloc[0]
                        + ca[(ca.canal == "L1") & (ca.comparacao == comp)].coef.iloc[0]) for comp in SUF}
    l4 = {comp: float(ca[(ca.canal == "L4") & (ca.comparacao == comp)].coef.iloc[0]) for comp in SUF}
    ca["fracao_emprego"] = ca.comparacao.map({c: float(ca[(ca.canal == "LE") & (ca.comparacao == c)].coef.iloc[0]) / l4[c]
                                              for c in SUF})
    ca["dif_soma_canais"] = ca.comparacao.map({c: abs(soma[c] - l4[c]) for c in SUF})
    ca["dif_identidade"] = ca.comparacao.map(ident)
    df.to_csv(SAIDA, index=False)
    ca.to_csv(CANAIS, index=False)
    return df, ca


if __name__ == "__main__":
    d, c = main()
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(d[["populacao", "comparacao", "coef", "ep_ewc", "ep_D", "ep_D2", "ic_cons_inf", "ic_cons_sup",
                 "ic_des_maior", "confiavel_4", "p_bh_cons", "dif_max_H", "dif_max_U", "dif_coef_publicado"]])
        print("lambda", d.lambda_.iloc[0])
        print(c[["canal", "comparacao", "coef", "ep_ewc", "ep_D", "ep_D2", "fracao_emprego", "dif_soma_canais",
                 "dif_identidade"]])
