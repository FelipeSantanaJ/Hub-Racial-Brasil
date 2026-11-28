"""Roteiro 2, R2.1: data e forma da queda do hiato com o erro amostral entre trimestres.
Desenho e critérios fixados antes em `docs/auditoria/faseR2_r21_desenho.md`.

- Σ_desenho (58 × 58): Taylor conjunto (método D da F1) sobre os totais por UPA e trimestre.
- T1: sup-Wald de patamar (estatística da R8.1.3) sob H0 linear + s, s ~ N(0, Σ_desenho).
- T2: IC da data (argmin SSR) por bootstrap paramétrico do modelo v (tendência + degrau em τ̂) + s.
- T3: D = AIC_min(degrau) − AIC_min(rampa/segmentos), modelos re-estimados em cada réplica como na R8.1.3, sob H0
  degrau (modelo v + s); poder sob o joinpoint ajustado + s.

Uso: python -m src.auditoria.faseR2_r21_quebra          → faseR2_r21.csv, faseR2_r21_sigma.csv
     python -m src.auditoria.faseR2_r21_quebra --relatorio → faseR2_r21.md
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.auditoria import r8_quebra as Q
from src.auditoria.faseR_f1_tendencia import totais, trimestres, z_upa

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
SAIDA, SIGMA, RELATORIO = AUD / "faseR2_r21.csv", AUD / "faseR2_r21_sigma.csv", AUD / "faseR2_r21.md"
B, SEMENTE = 2000, 20261128


# ----------------------------------------------------------------------------------------------------------------- #
def sigma_desenho() -> np.ndarray:
    qs = trimestres()
    partes = []
    for j, (a, t) in enumerate(qs):
        T = totais(a, t)
        partes.append(pd.DataFrame({"upa": T.upa, "estrato": T.estrato, "j": j, "z": z_upa(T)}))
    p = pd.concat(partes)
    Z = p.pivot_table(index=["estrato", "upa"], columns="j", values="z", aggfunc="sum", fill_value=0.0)
    Z = Z.reindex(columns=range(len(qs)), fill_value=0.0)
    S = np.zeros((len(qs), len(qs)))
    for _, g in Z.groupby(level="estrato"):
        n = len(g)
        if n < 2:
            continue
        d = g.to_numpy() - g.to_numpy().mean(0)
        S += n / (n - 1) * d.T @ d
    return S


# ----------------------------------------------------------------------------------------------------------------- #
def aic(ssr, T, k):
    return T * np.log(ssr / T) + 2 * k


def bic(ssr, T, k):
    return T * np.log(ssr / T) + k * np.log(T)


def formas_mat(Y: np.ndarray, ano, tri) -> dict[str, np.ndarray]:
    """AIC de cada modelo da R8.1.3, re-estimado em cada coluna de Y (T × B). Mesmas grades e regras de escolha."""
    T = Y.shape[0]
    t = np.arange(T, dtype=float); um = np.ones(T)
    lo, hi = Q._indices_aparados(T)[0], Q._indices_aparados(T)[-1]
    out = {"i": aic(Q.ols_ssr(Q.x_degraus(ano, tri, Q.DEGRAUS), Y), T, 5)}
    for mod, com_t in (("ii", True), ("ii-b", False)):
        best = np.full(Y.shape[1], np.inf)
        for t1 in range(lo, hi + 1):
            for t2 in range(t1 + 2, hi + 1):
                X = np.column_stack([um, t, Q._rampa(T, t1, t2)] if com_t else [um, Q._rampa(T, t1, t2)])
                best = np.minimum(best, Q.ols_ssr(X, Y))
        out[mod] = aic(best, T, (3 if com_t else 2) + 2)
    ssr0 = Q.ols_ssr(np.column_stack([um, t]), Y)
    out["iii"] = aic(ssr0, T, 2)
    # joinpoint: melhor SSR por J, J por BIC, AIC com k = 2 + 2J
    ssrJ = {}
    for J in (1, 2, 3):
        best = np.full(Y.shape[1], np.inf)
        for ks in itertools.combinations(range(4, T - 4), J):
            if any(b_ - a_ < 4 for a_, b_ in zip(ks[:-1], ks[1:])):
                continue
            best = np.minimum(best, Q.ols_ssr(np.column_stack([um, t] + [np.maximum(t - k, 0) for k in ks]), Y))
        ssrJ[J] = best
    bics = np.vstack([bic(ssrJ[J], T, 2 + 2 * J) for J in (1, 2, 3)])
    Jc = bics.argmin(0) + 1
    out["iv"] = np.choose(Jc - 1, [aic(ssrJ[J], T, 2 + 2 * J) for J in (1, 2, 3)])
    # v: tendência + 1 degrau na data argmin SSR
    sv = np.min(np.vstack([Q.ols_ssr(Q._x_patamar(T, tau), Y) for tau in Q._indices_aparados(T)]), axis=0)
    out["v"] = aic(sv, T, 4)
    # vi: Bai-Perron, m por BIC (m = 0 → sem modelo vi)
    ssr_m = {0: ssr0, **{m: Q.bp_busca_mat(Y, m)[0] for m in (1, 2, 3)}}
    bm = np.vstack([bic(ssr_m[m], T, 2 + 2 * m) for m in (0, 1, 2, 3)])
    mc = bm.argmin(0)
    vi = np.choose(mc, [np.full(Y.shape[1], np.inf)] + [aic(ssr_m[m], T, 2 + 2 * m) for m in (1, 2, 3)])
    out["vi"] = vi
    out["D"] = np.minimum.reduce([out["i"], out["v"], out["vi"]]) - np.minimum.reduce([out["ii"], out["ii-b"], out["iv"]])
    return out


def main() -> pd.DataFrame:
    s = Q.series()["P1 · Branca × Negra · hiato_pct"]
    y = s.valor.to_numpy(float); ano, tri = s.ano.to_numpy(), s.trimestre.to_numpy()
    T = len(y); t = np.arange(T, dtype=float)
    lab = [Q.rotulo(a, b) for a, b in zip(ano, tri)]
    S = sigma_desenho()
    pd.DataFrame(S, index=lab, columns=lab).to_csv(SIGMA, float_format="%.10g")
    C = np.linalg.cholesky(S + 1e-10 * np.eye(T))
    rng = np.random.default_rng(SEMENTE)
    ruido = lambda: C @ rng.standard_normal((T, B))  # noqa: E731
    rz = json.loads((AUD / "r8_quebra_resumo.json").read_text(encoding="utf-8"))["P1 · Branca × Negra · hiato_pct"]
    linhas = []
    # conferência: estatísticas observadas = R8.1.3
    w_obs, tau_obs = Q.sup_wald(y[:, None])
    f_obs = formas_mat(y[:, None], ano, tri)
    linhas += [dict(item="sup-Wald observado", valor=float(w_obs[0]), referencia=rz["data"]["patamar"]["sup_wald"]),
               dict(item="τ̂ observado", valor=float(tau_obs[0]), rotulo=lab[int(tau_obs[0])],
                    referencia=rz["data"]["patamar"]["tau_idx"]),
               dict(item="D observado (AIC degrau − AIC rampa)", valor=float(f_obs["D"][0]),
                    referencia=float(rz["forma"]["delta_aic"]))]
    # T1
    X0 = np.column_stack([np.ones(T), t]); b0 = np.linalg.lstsq(X0, y, rcond=None)[0]
    w0 = Q.sup_wald((X0 @ b0)[:, None] + ruido())[0]
    p_des = float((w0 >= w_obs[0]).mean())
    p_ar1 = float(rz["data"]["patamar"]["p_conservador"])
    linhas += [dict(item="T1 p_desenho", valor=p_des), dict(item="T1 crítico 95% (desenho)", valor=float(np.quantile(w0, 0.95))),
               dict(item="T1 p usado (máx. desenho, AR1)", valor=max(p_des, p_ar1)),
               dict(item="T1 existe mudança de patamar", valor=float(max(p_des, p_ar1) < 0.05))]
    # T2 e T3 sob H0 degrau (modelo v)
    Xv = Q._x_patamar(T, int(tau_obs[0])); bv = np.linalg.lstsq(Xv, y, rcond=None)[0]
    Yv = (Xv @ bv)[:, None] + ruido()
    taus = Q.sup_wald(Yv)[1]
    lo, hi = np.quantile(taus, [0.025, 0.975])
    i2022 = lab.index("2022T1")
    linhas += [dict(item="T2 IC95 data início", valor=float(np.floor(lo)), rotulo=lab[int(np.floor(lo))]),
               dict(item="T2 IC95 data fim", valor=float(np.ceil(hi)), rotulo=lab[int(np.ceil(hi))]),
               dict(item="T2 IC contém 2022T1", valor=float(np.floor(lo) <= i2022 <= np.ceil(hi))),
               dict(item="T2 fração no τ̂ observado", valor=float((taus == tau_obs[0]).mean()))]
    D0 = formas_mat(Yv, ano, tri)["D"]
    lim = max(2.0, float(np.quantile(D0, 0.95)))
    linhas += [dict(item="T3 quantil 95% de D sob degrau", valor=float(np.quantile(D0, 0.95))),
               dict(item="T3 limiar", valor=lim),
               dict(item="T3 rampa identificada", valor=float(f_obs["D"][0] >= lim)),
               dict(item="T3 p (D ≥ D_obs sob degrau)", valor=float((D0 >= f_obs["D"][0]).mean()))]
    # poder: joinpoint ajustado (nós da R8.1.3)
    desc = rz["forma"]["descricao"]
    nos = [lab.index(x.strip()) for x in desc.split(" em ")[1].split(",")]
    Xj = np.column_stack([np.ones(T), t] + [np.maximum(t - k, 0) for k in nos]); bj = np.linalg.lstsq(Xj, y, rcond=None)[0]
    D1 = formas_mat((Xj @ bj)[:, None] + ruido(), ano, tri)["D"]
    linhas.append(dict(item="Poder: P(D ≥ limiar | joinpoint)", valor=float((D1 >= lim).mean())))
    out = pd.DataFrame(linhas)
    out.to_csv(SAIDA, index=False, float_format="%.8g")
    return out


def br(x: float, c: int = 1) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def relatorio() -> str:
    r = pd.read_csv(SAIDA).set_index("item")
    v = lambda k: float(r.loc[k, "valor"])  # noqa: E731
    rot = lambda k: r.loc[k, "rotulo"]  # noqa: E731
    L = [
        "# Roteiro 2, R2.1 — data e forma da queda com o erro amostral entre trimestres",
        "",
        "Gerado por `python -m src.auditoria.faseR2_r21_quebra --relatorio` a partir de `faseR2_r21.csv`. Desenho e",
        "critérios fixados antes em `faseR2_r21_desenho.md`. Ruído simulado: s ~ N(0, Σ_desenho), Σ_desenho 58 × 58 por",
        f"Taylor conjunto (`faseR2_r21_sigma.csv`); {B} réplicas por simulação.",
        "",
        "Conferência: sup-Wald, τ̂ e ΔAIC observados reproduzem a R8.1.3 "
        f"({br(v('sup-Wald observado'))}; {rot('τ̂ observado')}; {br(v('D observado (AIC degrau − AIC rampa)'))}).",
        "",
        "| Teste | Resultado | Regra | Conclusão |", "|---|---|---|---|",
        f"| T1 mudança de patamar | p_desenho = {br(v('T1 p_desenho'), 3)} (crítico 95% {br(v('T1 crítico 95% (desenho)'))} × "
        f"observado {br(v('sup-Wald observado'))}) | máx(p_desenho; p_AR1) < 0,05 | "
        + ("**existe**" if v("T1 existe mudança de patamar") else "**não detectada**") + " |",
        f"| T2 data | τ̂ = {rot('τ̂ observado')} em {br(100 * v('T2 fração no τ̂ observado'), 0)}% das réplicas; IC 95% "
        f"{rot('T2 IC95 data início')} a {rot('T2 IC95 data fim')} | 2022T1 no IC? | "
        + ("2022T1 **dentro** (H6 reabre)" if v("T2 IC contém 2022T1") else "2022T1 fora (H6 segue refutada)") + " |",
        f"| T3 forma | D_obs = {br(v('D observado (AIC degrau − AIC rampa)'))}; quantil 95% sob degrau = "
        f"{br(v('T3 quantil 95% de D sob degrau'))} (p = {br(v('T3 p (D ≥ D_obs sob degrau)'), 3)}) | D_obs ≥ máx(2; q95) | "
        + ("**rampa identificada**" if v("T3 rampa identificada") else "**forma não identificada** (rampa × degrau)") + " |",
        "",
        f"Poder do T3 (P(D ≥ limiar) se a verdade for o joinpoint ajustado): {br(100 * v('Poder: P(D ≥ limiar | joinpoint)'), 0)}%: "
        "com este erro amostral, a série quase nunca distinguiria uma rampa de um degrau.",
        "",
        "## Leitura",
        "",
        "- A mudança de patamar de 2021 resiste ao erro amostral persistente (a queda ponta a ponta e a de 2020T3→2021T4,",
        "  com EP de desenho, já não dependiam deste teste).",
        "- A data estimada continua 2021T2, mas o IC deixa de ser um trimestre só: o erro amostral persistente permite",
        "  degraus aparentes anos antes. 2022T1 (a data do modelo antigo) segue fora.",
        "- \"Queda gradual\" deixa de ser afirmável pela regra: a R8.1.3 escolheu rampa pelo AIC tratando o ruído como AR(1);",
        "  com o ruído de desenho, ΔAIC de 12,8 acontece em mais de 5% das séries geradas por um degrau. O gráfico",
        "  `onda2_b1_rampa_hiato.png` mostra o ajuste da rampa: segue como descrição, não como forma identificada.",
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    if "--relatorio" in sys.argv:
        print(relatorio())
    else:
        print(main().to_string())
