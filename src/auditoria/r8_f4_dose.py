"""Rumo ao 8, Fase 4, R8.4.6: dose-resposta entre as 73 tratadas (docs/studies/R8.4.6/ficha.md).

- Por tratada: ΔY = média(2016–2019) − média(2009–2011), com ≥ 2 anos válidos em cada janela; S = Σ QT_ING_RVETNICO
  / Σ QT_ING em 2016–2019 (p.p.).
- M1: ΔY1 ~ ΔY3; M2: ΔY1 ~ S; M3 (principal): ΔY1 ~ ΔY3 + S; secundário com ΔY1b. MQO ponderado pelos ingressantes
  de 2012, EP HC1; coeficientes por 10 p.p.; sensibilidade sem pesos.
- Separabilidade: correlação ponderada S × ΔY3 e VIF; |r| > 0,8 → "não separáveis".
- Regra (M3): artefato / efeito real / ambos / indeterminado. FDR: {β_ΔY3, β_S} × {ΔY1, ΔY1b} (BH).

Uso:
    python -m src.auditoria.r8_f4_dose
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.inference import multiplicidade
from src.processing import bloco_g as G

ANTES, DEPOIS = [2009, 2010, 2011], [2016, 2017, 2018, 2019]
MIN_ANOS = 2
LIMIAR_SEP = 0.8
MODELOS = {"M1": ["dY3"], "M2": ["S"], "M3": ["dY3", "S"]}


def base_dose() -> pd.DataFrame:
    g = G.painel_g1()
    t = g[g["grupo"] == "tratada"]
    linhas = []
    for u, x in t.groupby("CO_IES"):
        a, d = x[x["ano"].isin(ANTES)], x[x["ano"].isin(DEPOIS)]
        lin = {"CO_IES": u, "peso": float(x["peso"].iloc[0]),
               "S": 100 * d["QT_ING_RVETNICO"].sum() / d["QT_ING"].sum()}
        for y in ("Y1", "Y1b", "Y3"):
            ok = a[y].notna().sum() >= MIN_ANOS and d[y].notna().sum() >= MIN_ANOS
            lin[f"d{y}"] = float(d[y].mean() - a[y].mean()) if ok else np.nan
        linhas.append(lin)
    return pd.DataFrame(linhas)


def wls_hc1(X: np.ndarray, y: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    xtwx_inv = np.linalg.inv((X * w[:, None]).T @ X)
    b = xtwx_inv @ ((X * w[:, None]).T @ y)
    u = y - X @ b
    meio = (X * (w * u)[:, None]).T @ (X * (w * u)[:, None])
    n, k = X.shape
    return b, xtwx_inv @ meio @ xtwx_inv * n / (n - k)


def corr_ponderada(a: np.ndarray, b: np.ndarray, w: np.ndarray) -> float:
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    return float(np.average((a - ma) * (b - mb), weights=w)
                 / np.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w)))


def ajustar(d: pd.DataFrame, y: str, pesos: bool) -> list[dict]:
    linhas = []
    for m, xs in MODELOS.items():
        x = d.dropna(subset=[y, *xs])
        X = np.column_stack([np.ones(len(x)), *[x[c].to_numpy(float) for c in xs]])
        w = x["peso"].to_numpy(float) if pesos else np.ones(len(x))
        b, v = wls_hc1(X, x[y].to_numpy(float), w)
        for j, c in enumerate(xs, start=1):
            est, ep = 10 * b[j], 10 * np.sqrt(v[j, j])
            linhas.append({"desfecho": y, "modelo": m, "pesos": pesos, "regressor": c, "beta_por_10pp": est,
                           "ep": ep, "ic_inferior": est - Z95 * ep, "ic_superior": est + Z95 * ep,
                           "p_valor": float(2 * stats.norm.sf(abs(est / ep))), "emd": float(G.Z_EMD * ep), "n": len(x)})
    return linhas


def regra(r: pd.DataFrame, y: str) -> str:
    m = r[(r["desfecho"] == y) & (r["modelo"] == "M3") & r["pesos"]].set_index("regressor")
    art = m.loc["dY3", "ic_superior"] < 0
    efe = m.loc["S", "ic_inferior"] > 0
    zero_y3 = m.loc["dY3", "ic_inferior"] <= 0 <= m.loc["dY3", "ic_superior"]
    zero_s = m.loc["S", "ic_inferior"] <= 0 <= m.loc["S", "ic_superior"]
    if art and efe:
        return "ambos"
    if art and zero_s:
        return "artefato"
    if efe and zero_y3:
        return "efeito real"
    return "indeterminado"


def main() -> None:
    d = base_dose()
    d.to_csv(SAIDA / "r8_f4_dose_base.csv", index=False)
    r = pd.DataFrame([lin for y in ("dY1", "dY1b") for p in (True, False) for lin in ajustar(d, y, p)])
    fam = (r["modelo"] == "M3") & r["pesos"]
    r["familia_fdr"] = np.where(fam, "R8.4.6 M3", None)
    r["p_valor_sem_fdr"] = r["p_valor"].where(~fam)
    r.loc[~fam, "p_valor"] = np.nan
    r = multiplicidade.adicionar_fdr(r, ["familia_fdr"])
    r.to_csv(SAIDA / "r8_f4_dose_modelos.csv", index=False)
    x = d.dropna(subset=["dY1", "dY3", "S"])
    rw = corr_ponderada(x["S"].to_numpy(), x["dY3"].to_numpy(), x["peso"].to_numpy())
    sep = abs(rw) <= LIMIAR_SEP
    dec = {"n_tratadas": len(d), "n_modelo": len(x), "corr_ponderada_S_dY3": rw, "vif_M3": 1 / (1 - rw ** 2),
           "corr_sem_pesos": float(np.corrcoef(x["S"], x["dY3"])[0, 1]), "separaveis": bool(sep),
           "saida_Y1": regra(r, "dY1") if sep else "S e ΔY3 não são separáveis com estes dados",
           "saida_Y1b": regra(r, "dY1b") if sep else "S e ΔY3 não são separáveis com estes dados",
           "descritivas": {c: {"media_ponderada": float(np.average(x[c], weights=x["peso"])), "min": float(x[c].min()),
                               "max": float(x[c].max())} for c in ("dY1", "dY1b", "dY3", "S")}}
    (SAIDA / "r8_f4_dose_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: dec[k] for k in ("corr_ponderada_S_dY3", "saida_Y1", "saida_Y1b")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
