"""Revisão 6, Fase B: recálculo do N4 (% associada log − PPML) e do N11 (parte não associada em % da renda média, PPML)
da D1, janela 2025T3–2026T2, direto do extrato da PNAD Contínua.

Não importa nada de `src/`. Leitura em `docs/auditoria/revisao6_verificacao.md` (seção 3, N4 e N11):
P1, Branca × Negra (Indígena como dummy à parte; Amarela e Ignorado fora), 4 trimestres empilhados com o V1028 de
cada um; E0 = raça; E8 = raça + faixas de idade (18–24, 25–29, …, 60–64, 65+), sexo, VD3004, UF, V1022, V1023,
ln V4039, VD4009, VD4012, VD4011, VD4010. Linhas com covariável faltante saem (contadas).
log-OLS: WLS em ln(renda real). PPML: Poisson ponderado (IRLS) na renda real. β = −coef(Negra).
% associada = 100 (1 − β_E8/β_E0). N4 = % log − % PPML. N11 = exp(β_E8 PPML) − 1.
Sensibilidade: com efeito fixo de trimestre.

Uso: .venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_d1.py
Saída: docs/auditoria/revisao6_d1.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = RAIZ / "data/raw/pnadc_extraido_v2/parquet"
DEFLATOR = RAIZ / "data/raw/pnadc_extraido/_tmp/deflatores/deflator_PNADC_2026_trimestral_040506.xls"
TRIM = {"01-02-03": 1, "04-05-06": 2, "07-08-09": 3, "10-11-12": 4}
JANELA = [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
CAT = ["faixa", "V2007", "VD3004", "UF", "V1022", "V1023", "VD4009", "VD4012", "VD4011", "VD4010"]
COLS = ["UF", "V1028", "V2007", "V2009", "V2010", "VD4002", "VD4016", "VD3004", "V1022", "V1023", "V4039",
        "VD4009", "VD4012", "VD4011", "VD4010"]


def base() -> pd.DataFrame:
    x = pd.read_excel(DEFLATOR)
    x = x[x["trim"].isin(TRIM)].assign(tri=lambda z: z["trim"].map(TRIM))
    partes = []
    for ano, tri in JANELA:
        d = pd.read_parquet(EXTRATO / f"ano={ano}" / f"trimestre={tri}", columns=COLS)
        f = x[(x.Ano == ano) & (x.tri == tri)].set_index("UF")["Habitual"]
        d["defl"] = d["UF"].astype(int).map(f)
        d = d[(d.VD4002 == "1") & (d.V2009 >= 18) & (d.VD4016 > 0) & d.V2010.isin(["1", "2", "4", "5"])].copy()
        d["trimestre"] = f"{ano}T{tri}"
        partes.append(d)
    d = pd.concat(partes, ignore_index=True)
    d["y"] = d["VD4016"] * d["defl"]
    d["faixa"] = pd.cut(d["V2009"], [17, 24, 29, 34, 39, 44, 49, 54, 59, 64, np.inf]).astype(str)
    d["negra"] = d["V2010"].isin(["2", "4"]).astype(float)
    d["indigena"] = (d["V2010"] == "5").astype(float)
    n0 = len(d)
    ok = d["V4039"].notna() & (d["V4039"] > 0) & d[CAT].notna().all(axis=1)
    d = d[ok].reset_index(drop=True)
    d["lnh"] = np.log(d["V4039"])
    print(f"P1 B/N/I na janela: {n0}; sem covariável faltante: {len(d)} (saem {n0 - len(d)})", flush=True)
    return d


def matriz(d: pd.DataFrame, completo: bool, fe_tri: bool) -> np.ndarray:
    cols = [np.ones(len(d)), d["negra"].to_numpy(), d["indigena"].to_numpy()]
    if completo:
        cols.append(d["lnh"].to_numpy())
        dummies = pd.get_dummies(d[CAT + (["trimestre"] if fe_tri else [])].astype(str), drop_first=True, dtype=float)
        return np.column_stack(cols + [dummies.to_numpy()])
    if fe_tri:
        return np.column_stack(cols + [pd.get_dummies(d["trimestre"], drop_first=True, dtype=float).to_numpy()])
    return np.column_stack(cols)


def sem_colineares(X: np.ndarray) -> np.ndarray:
    """Tira colunas que são combinação exata das outras (QR com pivô em X'X). Na E8, as domésticas (VD4009 03 e 04)
    são exatamente a atividade 'serviços domésticos' (VD4010 11). Tirar a coluna redundante não muda o coeficiente
    de raça. As 3 primeiras colunas (constante, negra, indígena) nunca saem."""
    import scipy.linalg as sl
    _, R, P = sl.qr(X.T @ X, pivoting=True)
    d = np.abs(np.diag(R))
    posto = int(np.sum(d > d[0] * 1e-10))
    fora = sorted(set(P[posto:]))
    if any(c < 3 for c in fora):
        raise RuntimeError("coluna de raça colinear")
    if fora:
        print(f"colunas colineares retiradas: {fora}", flush=True)
    return np.delete(X, fora, axis=1)


def wls(X, y, w):
    Xw = X * w[:, None]
    return np.linalg.solve(X.T @ Xw, Xw.T @ y)


def ppml(X, y, w, it=200, tol=1e-9):
    """IRLS do Poisson ponderado. Pesos normalizados (média 1) e y em unidades de média 1: muda só o intercepto, não
    os coeficientes de raça, e evita somas da ordem de 1e14 que travam o critério de parada."""
    w = w / w.mean()
    esc = np.average(y, weights=w)
    y = y / esc
    def desvio(eta):     # −log-verossimilhança do Poisson ponderado (sem constante)
        return float(np.sum(w * (np.exp(eta) - y * eta)))

    b = np.zeros(X.shape[1])                 # início: mu = média (y já em unidades de média 1)
    dv = desvio(X @ b)
    dif = np.inf
    for k in range(it):
        eta = X @ b
        mu = np.exp(eta)
        z = eta + (y - mu) / mu
        passo = wls(X, z, w * mu) - b
        t = 1.0
        while True:                          # meio-passo se a função objetivo piorar
            novo = b + t * passo
            dv_novo = desvio(X @ novo)
            if dv_novo <= dv or t < 1e-6:
                break
            t /= 2
        dif = np.max(np.abs(novo - b))
        b, dv = novo, dv_novo
        if dif < tol:
            return b
    raise RuntimeError(f"PPML não convergiu (última mudança {dif:.2e})")


def main() -> int:
    d = base()
    y, w = d["y"].to_numpy(), d["V1028"].to_numpy()
    res = {"n": int(len(d))}
    for fe in (False, True):
        r = {}
        for nome, comp in (("E0", False), ("E8", True)):
            X = sem_colineares(matriz(d, comp, fe))
            r[f"log_{nome}"] = float(-wls(X, np.log(y), w)[1])
            r[f"ppml_{nome}"] = float(-ppml(X, y, w)[1])
        r["pct_assoc_log"] = 100 * (1 - r["log_E8"] / r["log_E0"])
        r["pct_assoc_ppml"] = 100 * (1 - r["ppml_E8"] / r["ppml_E0"])
        r["N4_log_menos_ppml"] = r["pct_assoc_log"] - r["pct_assoc_ppml"]
        r["N11_exp_beta_E8_ppml_menos_1_pct"] = 100 * (np.exp(r["ppml_E8"]) - 1)
        res["com_fe_trimestre" if fe else "principal"] = r
        print("FE trimestre" if fe else "principal", r, flush=True)
    (RAIZ / "docs/auditoria/revisao6_d1.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
