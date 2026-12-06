"""Fase R, F4: benchmark externo de `src.inference.honestdid` contra os números impressos no README do pacote R
HonestDiD (exemplo do Medicaid; github.com/asheshrambachan/HonestDiD, lido em 28/11/2026).

Dados: ehec_data.dta (Mixtape Sessions, Advanced-DID). Réplica do README:
  df_nonstaggered = ano < 2016 e (yexp2 ausente ou ≠ 2015); D = (yexp2 == 2014);
  fixest::feols(dins ~ i(year, D, ref = 2013) | stfips + year, cluster = "stfips")   (CR1 do fixest)
  numPrePeriods = 5, numPostPeriods = 2; l = 1º período pós (padrão do pacote).

Uso: python -m src.auditoria.faseR_f4_benchmark   → docs/auditoria/faseR_f4_benchmark.csv
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from src.auditoria.faseR_f4_honestdid import intervalo
from src.inference import honestdid as hd

RAIZ = Path(__file__).resolve().parents[2]
URL = "https://raw.githubusercontent.com/Mixtape-Sessions/Advanced-DID/main/Exercises/Data/ehec_data.dta"
ARQ = RAIZ / "data" / "raw" / "externos" / "honestdid" / "ehec_data.dta"
SAIDA = RAIZ / "docs" / "auditoria" / "faseR_f4_benchmark.csv"
ENTRADA = RAIZ / "docs" / "auditoria" / "faseR_f4_benchmark_entrada.csv"   # β̂ e V (Desvio 84: o teste recalcula)
# README do HonestDiD (impresso): RM com método C-LF, SD com FLCI
README_RM = {0.5: (0.0241, 0.0673), 1.0: (0.0171, 0.0720), 1.5: (0.00859, 0.0796), 2.0: (-0.00107, 0.0883)}
README_SD0 = (0.0259, 0.0607)


def dados() -> pd.DataFrame:
    if not ARQ.exists():
        ARQ.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as r:
            ARQ.write_bytes(r.read())
        (ARQ.parent / "_fonte.json").write_text(json.dumps(
            {"url": URL, "sha256": hashlib.sha256(ARQ.read_bytes()).hexdigest(), "bytes": ARQ.stat().st_size}, indent=2),
            encoding="utf-8")
    return pd.read_stata(ARQ, convert_categoricals=False)


def twfe(df: pd.DataFrame):
    d = df[(df.year < 2016) & (df.yexp2.isna() | (df.yexp2 != 2015))].copy()
    d["D"] = (d.yexp2 == 2014).astype(float)
    anos = sorted(int(a) for a in d.year.unique() if a != 2013)
    X = np.column_stack([((d.year == a) & (d.D == 1)).astype(float) for a in anos])
    # within (estado e ano; painel balanceado → dupla subtração exata)
    def dm(v):
        s = pd.Series(v, index=d.index)
        return (s - s.groupby(d.stfips).transform("mean") - s.groupby(d.year).transform("mean") + s.mean()).to_numpy()
    y = dm(d.dins.to_numpy(float))
    Xd = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])])
    b = np.linalg.lstsq(Xd, y, rcond=None)[0]
    e = y - Xd @ b
    cl = pd.factorize(d.stfips)[0]
    G, n = cl.max() + 1, len(y)
    K = X.shape[1] + d.stfips.nunique() + d.year.nunique() - 1       # fixest conta os EF no K (cluster com EF aninhados:
    K_ef_aninhado = X.shape[1] + d.year.nunique() - 1                 # os EF de estado, aninhados no cluster, não contam)
    sc = np.zeros((G, X.shape[1])); np.add.at(sc, cl, Xd * e[:, None])
    Ai = np.linalg.inv(Xd.T @ Xd)
    V = Ai @ (sc.T @ sc) @ Ai * G / (G - 1) * (n - 1) / (n - K_ef_aninhado)
    return b, V, anos, dict(n=n, G=G, K_total=K)


def gravar_entrada(b, V, anos) -> None:
    """β̂ e V do event study do Medicaid (7 coeficientes), versionados para o teste recalcular o benchmark sem o .dta."""
    e = pd.DataFrame(V, columns=[f"V_{a}" for a in anos]); e.insert(0, "beta", b); e.insert(0, "ano", anos)
    e.to_csv(ENTRADA, index=False, float_format="%.17g")


def ler_entrada():
    e = pd.read_csv(ENTRADA)
    return e.beta.to_numpy(), e.filter(like="V_").to_numpy(), e.ano.tolist()


def main() -> pd.DataFrame:
    b, V, anos, info = twfe(dados())
    gravar_entrada(b, V, anos)
    n_pre = sum(a < 2013 for a in anos)
    l = np.r_[1.0, 0.0]
    linhas = []
    e0, s0, lo, hi = hd.ic_sd0(b, V, n_pre, l)
    linhas.append(dict(restricao="SD", M=0.0, metodo="forma fechada (FLCI)", lb=lo, ub=hi,
                       readme_lb=README_SD0[0], readme_ub=README_SD0[1]))
    for mb, (rl, ru) in README_RM.items():
        comps = []
        for A, d in hd.poliedros_rm(n_pre, 2, mb):
            m0 = hd._momentos(b, V, A, d, l, n_pre, 0.0)
            comps.append((A, d, hd._cv_lf(m0, 0.005, 1000, np.random.default_rng(0))))
        aceita = lambda t: any(not hd.rejeita(b, V, A, d, l, n_pre, t, cv_lf=cv) for A, d, cv in comps)  # noqa: E731
        lo, hi = intervalo(aceita, -0.05, 0.15)
        linhas.append(dict(restricao="RM", M=mb, metodo="ARP C-LF", lb=lo, ub=hi, readme_lb=rl, readme_ub=ru))
        print(linhas[-1], flush=True)
    out = pd.DataFrame(linhas)
    out["dif_lb"], out["dif_ub"] = out.lb - out.readme_lb, out.ub - out.readme_ub
    out["n"], out["G"] = info["n"], info["G"]
    out.to_csv(SAIDA, index=False, float_format="%.6g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(main().to_string())
