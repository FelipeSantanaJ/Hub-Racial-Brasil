"""Rumo ao 8, Fase 4, R8.4.1 e R8.4.7: G1 por identificação parcial (docs/studies/R8.4.1/ficha.md e R8.4.7).

- Contrastes θ(y, J, base) = média_J δ − média_base δ, base ∈ {média 2009–2011 (principal), 2012, 2011}; EP = maior
  entre CR1 (fator completo) e bootstrap por instituição estratificado (999, mesmas reamostragens para todos os
  desfechos). Família FDR: base média × {Y1, Y1b, Y1c, Y2, Y3} × 3 janelas (15 testes, BH).
- Regra C3 (Anexo C), base média, 2016–2019: A se LI95(Y1b) > 0; B se LS95(Y1c) < 2; C nos demais (e se A e B).
- Curva de poder da regra: (θ̂_Y1b, θ̂_Y1c) normal bivariada com a covariância bootstrap conjunta; médias
  θ_Y1c = τ − q·θ_u, θ_Y1b = τ + (1 − q)·θ_u; EPs realizados fixos na regra. CDF bivariada (scipy).
- EMD = (z₀,₉₇₅ + z₀,₈₀) × EP realizado; retrodesign de Gelman–Carlin (M por integral numérica).
- Limites de pior caso (q livre por célula) pelos pesos a = W X (X'WX)⁻¹ c do estimador linear.
- R8.4.7: 10 leave-one-out (5 maiores tratadas e 5 maiores controles por ingressantes de 2012) e 3 combinações
  de limiar (5%, 10%) × pesos (com, sem) não principais; saída C3 de cada rodada.

Uso:
    python -m src.auditoria.r8_f4_g1 [--so 41 47]
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
from scipy import integrate, stats

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.inference import multiplicidade
from src.processing import bloco_g as G
from src.processing.bloco_s import c_imbens_manski

YS = ["Y1", "Y1b", "Y1c", "Y2", "Y3"]
LIMITES = ["Y1", "Y1b", "Y1c"]
PRE = [2009, 2010, 2011]
GRADE_TAU = (0.0, 2.0, 5.0, 9.0)
GRADE_Q = (0.25, 0.5, 0.75)
D_RETRO = (0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0)
LIMIAR_B = 2.0   # C3: "não aumentaram de forma relevante" se LS95(Y1c) < 2 p.p.
LIMIAR_H4 = 3.0  # R8.4.1 §8
PODE_OCORRER = 0.05
N_SIM = 1_000_000


def saida_c3(li_y1b: float, ls_y1c: float) -> str:
    a, b = li_y1b > 0, ls_y1c < LIMIAR_B
    return "A" if a and not b else ("B" if b and not a else "C")


def contrastes(dados: pd.DataFrame, ys: list[str], pesos: bool = True, janelas: dict | None = None,
               bases: dict | None = None) -> tuple[pd.DataFrame, dict, dict]:
    janelas = janelas or G.JANELAS_G1
    bases = bases or G.BASES_G1
    boot = G.bootstrap_deltas(dados, ys, pesos)
    res = {y: G.event_study(dados, y, pesos) for y in ys}
    linhas = []
    for y in ys:
        r = res[y]
        for base, anos_b in bases.items():
            for jan, anos in janelas.items():
                c = G.pesos_contraste(r["anos"], anos, anos_b)
                est, ep_cr1 = float(c @ r["delta"]), float(np.sqrt(c @ r["V"] @ c))
                b = boot[y] @ c
                ep_boot = float(np.std(b, ddof=1))
                ep = max(ep_cr1, ep_boot)
                linhas.append({"desfecho": y, "base": base, "janela": jan, "estimativa": est, "ep_cr1": ep_cr1,
                               "ep_boot": ep_boot, "ep": ep, "ic_inferior": est - Z95 * ep, "ic_superior": est + Z95 * ep,
                               "p_valor": float(2 * stats.norm.sf(abs(est / ep))), "n": r["n"], "n_instituicoes": r["n_unid"]})
    return pd.DataFrame(linhas), res, boot


def _linha(df: pd.DataFrame, y: str, base: str = G.BASE_PRINCIPAL, jan: str = G.JANELA_PRINCIPAL) -> pd.Series:
    return df[(df["desfecho"] == y) & (df["base"] == base) & (df["janela"] == jan)].iloc[0]


def decidir(df: pd.DataFrame, base: str = G.BASE_PRINCIPAL, jan: str = G.JANELA_PRINCIPAL) -> dict:
    b, c = _linha(df, "Y1b", base, jan), _linha(df, "Y1c", base, jan)
    return {"base": base, "janela": jan, "theta_Y1b": b["estimativa"], "li_Y1b": b["ic_inferior"],
            "theta_Y1c": c["estimativa"], "ls_Y1c": c["ic_superior"], "saida": saida_c3(b["ic_inferior"], c["ic_superior"]),
            "X": c["ic_superior"]}


def imbens_manski(df: pd.DataFrame) -> dict:
    b, c = _linha(df, "Y1b"), _linha(df, "Y1c")
    (lo, s_lo), (hi, s_hi) = sorted([(b["estimativa"], b["ep"]), (c["estimativa"], c["ep"])])
    cim = c_imbens_manski(hi - lo, max(s_lo, s_hi))
    return {"c_imbens_manski": cim, "ic_im_inferior": lo - cim * s_lo, "ic_im_superior": hi + cim * s_hi}


def pesos_lineares(dados: pd.DataFrame, y: str, c: np.ndarray, pesos: bool = True) -> tuple[pd.DataFrame, np.ndarray]:
    """θ̂ = a'y com a = W X (X'WX)⁻¹ [0 … 0 c] (só as colunas tratada × ano)."""
    x = dados.dropna(subset=[y])
    X, anos_d, _ = G._desenho_es(x)
    w = x["peso"].to_numpy(float) if pesos else np.ones(len(x))
    cc = np.zeros(X.shape[1])
    cc[-len(anos_d):] = c
    return x, (X * w[:, None]) @ (np.linalg.pinv((X * w[:, None]).T @ X) @ cc)


def manski(dados: pd.DataFrame, res: dict) -> list[dict]:
    """Pior caso com q livre por célula: limite inferior usa Y1c onde a > 0 e Y1b onde a < 0; o superior, o inverso."""
    linhas = []
    for base, anos_b in G.BASES_G1.items():
        for jan, anos in G.JANELAS_G1.items():
            c = G.pesos_contraste(res["Y1b"]["anos"], anos, anos_b)
            x, a = pesos_lineares(dados, "Y1b", c)
            yb, yc = x["Y1b"].to_numpy(float), x["Y1c"].to_numpy(float)
            linhas.append({"base": base, "janela": jan, "conferencia_a_y1b": float(a @ yb), "conferencia_a_y1c": float(a @ yc),
                           "pior_caso_inferior": float(a @ np.where(a > 0, yc, yb)),
                           "pior_caso_superior": float(a @ np.where(a > 0, yb, yc))})
    return linhas


def pre_tendencia(res: dict, boot: dict) -> list[dict]:
    linhas = []
    for y in LIMITES:
        r = res[y]
        idx = [r["anos"].index(a) for a in PRE]
        d, v = r["delta"][idx], r["V"][np.ix_(idx, idx)]
        R = np.array([[1.0, -1.0, 0.0], [0.0, 1.0, -1.0]])
        w_ig = float((R @ d) @ np.linalg.pinv(R @ v @ R.T) @ (R @ d))
        c = G.pesos_contraste(r["anos"], [], PRE)  # δ_2012 (= 0) − média pré-lei
        est, ep_cr1 = float(c @ r["delta"]), float(np.sqrt(c @ r["V"] @ c))
        ep = max(ep_cr1, float(np.std(boot[y] @ c, ddof=1)))
        linhas.append({"desfecho": y, "delta_2009": d[0], "delta_2010": d[1], "delta_2011": d[2],
                       "p_wald_zero": G.wald_pre(r, PRE), "p_wald_iguais_a_media": float(stats.chi2.sf(w_ig, 2)),
                       "delta_2012_menos_media_pre": est, "ep": ep})
    return linhas


def _probs(mb: float, mc: float, cov: np.ndarray, s_b: float, s_c: float) -> tuple[float, float, float]:
    a1, a2 = Z95 * s_b, LIMIAR_B - Z95 * s_c  # A: θ̂_b > a1; B: θ̂_c < a2
    f = float(stats.multivariate_normal([mb, mc], cov).cdf([a1, a2]))  # P(θ̂_b ≤ a1, θ̂_c < a2) = P(B e não A)
    p_b_gt = float(stats.norm.sf(a1, mb, np.sqrt(cov[0, 0])))
    p_c_lt = float(stats.norm.cdf(a2, mc, np.sqrt(cov[1, 1])))
    p_a = p_b_gt - (p_c_lt - f)
    return p_a, f, 1 - p_a - f


def _probs_sim(mb: float, mc: float, cov: np.ndarray, s_b: float, s_c: float, rng) -> tuple[float, float, float]:
    z = rng.multivariate_normal([mb, mc], cov, size=N_SIM)
    a, b = z[:, 0] - Z95 * s_b > 0, z[:, 1] + Z95 * s_c < LIMIAR_B
    pa, pb = float(np.mean(a & ~b)), float(np.mean(b & ~a))
    return pa, pb, 1 - pa - pb


def curva_poder(df: pd.DataFrame, res: dict, boot: dict) -> pd.DataFrame:
    c = G.pesos_contraste(res["Y1b"]["anos"], G.JANELAS_G1[G.JANELA_PRINCIPAL], G.BASES_G1[G.BASE_PRINCIPAL])
    cov = np.cov(np.vstack([boot["Y1b"] @ c, boot["Y1c"] @ c]), ddof=1)
    s_b, s_c = _linha(df, "Y1b")["ep"], _linha(df, "Y1c")["ep"]
    th_y3 = float(_linha(df, "Y3")["estimativa"])
    rng = np.random.default_rng(G.SEMENTE)
    linhas = []
    for nome_u, th_u in (("0", 0.0), ("−10", -10.0), ("θ̂_Y3", th_y3)):
        for q in GRADE_Q:
            for tau in GRADE_TAU:
                mb, mc = tau + (1 - q) * th_u, tau - q * th_u
                pa, pb, pc = _probs(mb, mc, cov, s_b, s_c)
                sa, sb, sc = _probs_sim(mb, mc, cov, s_b, s_c, rng)
                linhas.append({"theta_u": nome_u, "theta_u_valor": th_u, "q": q, "tau": tau, "media_Y1b": mb,
                               "media_Y1c": mc, "P_A": pa, "P_B": pb, "P_C": pc, "P_A_sim": sa, "P_B_sim": sb,
                               "P_C_sim": sc, "dp_Y1b_boot": float(np.sqrt(cov[0, 0])), "dp_Y1c_boot": float(np.sqrt(cov[1, 1])),
                               "corr_boot": float(cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])), "ep_regra_Y1b": s_b,
                               "ep_regra_Y1c": s_c})
    return pd.DataFrame(linhas)


def _m_exagero(d: float, s: float) -> float:
    if d == 0:
        return np.nan
    f = lambda x: abs(x) * stats.norm.pdf(x, d, s)  # noqa: E731
    corte = Z95 * s
    num = integrate.quad(f, corte, np.inf, epsabs=1e-12)[0] + integrate.quad(f, -np.inf, -corte, epsabs=1e-12)[0]
    p = stats.norm.sf(corte, d, s) + stats.norm.cdf(-corte, d, s)
    return num / p / d


def retrodesign(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(G.SEMENTE + 1)
    linhas = []
    for y in LIMITES:
        s = float(_linha(df, y)["ep"])
        for d in D_RETRO:
            poder = stats.norm.cdf(-Z95 - d / s) + 1 - stats.norm.cdf(Z95 - d / s)
            est = d + s * rng.standard_normal(N_SIM)
            sig = np.abs(est) > Z95 * s
            linhas.append({"desfecho": y, "ep": s, "D": d, "poder": poder, "erro_sinal": stats.norm.cdf(-Z95 - d / s) / poder,
                           "exagero_M": _m_exagero(d, s), "poder_sim": float(sig.mean()),
                           "erro_sinal_sim": float(np.mean(est[sig] < 0)),
                           "exagero_M_sim": float(np.abs(est[sig]).mean() / d) if d > 0 else np.nan})
    return pd.DataFrame(linhas)


def r841() -> dict:
    g = G.painel_g1()
    x = G.amostra_principal(g)
    df, res, boot = contrastes(x, YS)
    fam = df["base"] == G.BASE_PRINCIPAL
    df["familia_fdr"] = np.where(fam, "R8.4.1 base média 2009–2011", None)
    df["p_valor_sem_fdr"] = df["p_valor"].where(~fam)
    df.loc[~fam, "p_valor"] = np.nan
    df = multiplicidade.adicionar_fdr(df, ["familia_fdr"])
    df.to_csv(SAIDA / "r8_f4_g1_contrastes.csv", index=False)
    ident = []
    for (base, jan), s in df.groupby(["base", "janela"]):
        e = s.set_index("desfecho")["estimativa"]
        ident.append(abs(e["Y1b"] - e["Y1c"] - e["Y3"]))
    pd.DataFrame(manski(x, res)).to_csv(SAIDA / "r8_f4_g1_manski.csv", index=False)
    pd.DataFrame(pre_tendencia(res, boot)).to_csv(SAIDA / "r8_f4_g1_pretendencia.csv", index=False)
    poder = curva_poder(df, res, boot)
    poder.to_csv(SAIDA / "r8_f4_g1_poder.csv", index=False)
    retro = retrodesign(df)
    retro.to_csv(SAIDA / "r8_f4_g1_retrodesign.csv", index=False)
    ocorre = {}
    for s in ("A", "B", "C"):
        p = poder[f"P_{s}"]
        ocorre[s] = {"max": float(p.max()), "pode_ocorrer": bool((p >= PODE_OCORRER).any()),
                     "so_com_theta_u_0": bool((p >= PODE_OCORRER).any() and not (p[poder["theta_u"] != "0"] >= PODE_OCORRER).any())}
    y1_m, y1_12 = _linha(df, "Y1"), _linha(df, "Y1", "2012")
    pt = pd.read_csv(SAIDA / "r8_f4_g1_pretendencia.csv").set_index("desfecho")
    h4_refutada = bool(y1_m["estimativa"] > y1_12["estimativa"] - LIMIAR_H4)
    dec = {"principal": decidir(df), **imbens_manski(df),
           "outras_bases_e_janelas": [decidir(df, b, j) for b in G.BASES_G1 for j in G.JANELAS_G1],
           "identidade_Y1b_menos_Y1c_menos_Y3_max": float(max(ident)),
           "emd": {y: float(G.Z_EMD * _linha(df, y)["ep"]) for y in LIMITES},
           "curva_poder_saidas": ocorre,
           "H4": {"theta_pre_Y1": float(y1_m["estimativa"]), "theta_2012_Y1": float(y1_12["estimativa"]),
                  "refutada": h4_refutada, "p_wald_iguais_a_media_Y1": float(pt.loc["Y1", "p_wald_iguais_a_media"])}}
    (SAIDA / "r8_f4_g1_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dec["principal"], ensure_ascii=False), flush=True)
    return dec


def r847() -> pd.DataFrame:
    x = G.amostra_principal(G.painel_g1())
    x10 = G.amostra_principal(G.painel_g1(limiar=0.10))
    maiores = x.groupby(["tratada", "CO_IES"])["peso"].first().reset_index()
    rodadas = {"principal (limiar 5%, com pesos)": (x, True)}
    for t, rot in ((1, "tratada"), (0, "controle")):
        for u in maiores[maiores["tratada"] == t].nlargest(5, "peso")["CO_IES"]:
            rodadas[f"sem {rot} {u}"] = (x[x["CO_IES"] != u], True)
    rodadas |= {"limiar 5%, sem pesos": (x, False), "limiar 10%, com pesos": (x10, True), "limiar 10%, sem pesos": (x10, False)}
    jan = {G.JANELA_PRINCIPAL: G.JANELAS_G1[G.JANELA_PRINCIPAL]}
    base = {G.BASE_PRINCIPAL: G.BASES_G1[G.BASE_PRINCIPAL]}
    linhas = []
    for nome, (dados, pesos) in rodadas.items():
        df, _, _ = contrastes(dados, LIMITES, pesos, jan, base)
        d = decidir(df)
        e = df.set_index("desfecho")
        linhas.append({"rodada": nome, "pesos": pesos, "n_instituicoes": int(e.loc["Y1", "n_instituicoes"]),
                       "n_tratadas": int(dados.groupby("CO_IES")["tratada"].first().sum()),
                       **{f"{k}_{y}": float(e.loc[y, k]) for y in LIMITES for k in ("estimativa", "ep", "ic_inferior", "ic_superior")},
                       "saida": d["saida"]})
        print(f"R8.4.7 {nome}: {d['saida']}", flush=True)
    out = pd.DataFrame(linhas)
    out["muda_saida"] = out["saida"] != out.loc[0, "saida"]
    out.to_csv(SAIDA / "r8_f4_g1_sensibilidade.csv", index=False)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", nargs="*", default=["41", "47"])
    so = set(ap.parse_args().so)
    if "41" in so:
        r841()
    if "47" in so:
        r847()


if __name__ == "__main__":
    main()
