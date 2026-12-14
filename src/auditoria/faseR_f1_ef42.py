"""Fase R, roteiro F1 (b): segundo cálculo independente do DFL da EF4.2 (ficha EF4; PNADC Visita 5, corresidentes).

Reescrito a partir da ficha, sem importar `r8_f5_ef4` nem `r8_f5_ef2`:
- amostra por SQL próprio (décimo da renda per capita sem o jovem, limiares sobre os não-filhos da 17/18/19; origem =
  maior `VD3004` de responsável/cônjuge; corresidentes `V2005` 04/05/06);
- covariáveis = décimo, origem (4 grupos), UF, situação, área, idade e sexo, em dummies próprias (posto completo por QR);
- logit ponderado por Newton próprio; Δ_DFL, Δ0 e R = Δ_DFL/Δ0;
- EP do DFL por **linearização** (função de influência com a etapa do logit; Estrato/UPA, com reposição), método
  distinto do Rao–Wu publicado; MQO por equações normais e EP CR1 próprios.

Uso: python -m src.auditoria.faseR_f1_ef42   → docs/auditoria/faseR_f1_ef42.csv
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
V5 = (RAIZ / "data" / "raw" / "pnadc_f5" / "visita5" / "parquet").as_posix() + "/*/*.parquet"
AUD = RAIZ / "docs" / "auditoria"
SAIDA = AUD / "faseR_f1_ef42.csv"
IDADES = {"medio": (19, 24), "superior": (25, 29)}


def amostra(ano: int) -> pd.DataFrame:
    base = f"read_parquet('{V5}', hive_partitioning = 1) WHERE ano = {ano}"
    fora = "V2005 NOT IN ('17', '18', '19')"
    lim = duckdb.sql(f"SELECT VD5008 x, V1032 w FROM {base} AND VD5008 IS NOT NULL AND {fora} ORDER BY VD5008").df()
    cw = lim.w.cumsum().to_numpy()
    cortes = lim.x.to_numpy()[np.searchsorted(cw, np.arange(1, 10) / 10 * cw[-1])]
    proprio = " + ".join(f"coalesce(V500{k}A2, 0)" for k in range(1, 9))
    d = duckdb.sql(f"""
        WITH b AS (SELECT * FROM {base}),
        dom AS (SELECT UPA, V1008, V1014,
                       max(CASE WHEN V2005 IN ('01', '02', '03') THEN CAST(VD3004 AS INTEGER) END) pais,
                       sum(CASE WHEN {fora} THEN 1 ELSE 0 END) n_dom
                FROM b GROUP BY UPA, V1008, V1014)
        SELECT b.V2010 = '1' branca, b.V2007 sexo, CAST(b.V2009 AS INTEGER) idade, CAST(b.VD3004 AS INTEGER) nivel,
               b.UF uf, b.V1022 urbano, b.V1023 area, b.V1032 w, b.Estrato estrato, b.UPA upa, dom.pais,
               greatest(b.VD5007 - (coalesce(b.VD4019, 0) + {proprio}), 0) / dom.n_dom rpc_sem
        FROM b JOIN dom USING (UPA, V1008, V1014)
        WHERE b.V2009 BETWEEN 19 AND 29 AND b.V2010 IN ('1', '2', '4') AND b.V2007 IN ('1', '2')
          AND b.VD5008 IS NOT NULL AND b.VD3004 IS NOT NULL
          AND b.V2005 IN ('04', '05', '06') AND dom.pais IS NOT NULL
        ORDER BY b.UPA, b.V1008, b.V1014, b.V2003""").df()  # ordem fixa (r25 A1)
    d["decil"] = np.clip(np.searchsorted(cortes, d.rpc_sem.to_numpy(), side="right") + 1, 1, 10)
    d["origem"] = np.select([d.pais <= 2, d.pais <= 4, d.pais <= 6], ["G1", "G2", "G3"], "G4")
    d["medio"] = (d.nivel >= 5).astype(float)
    d["superior"] = (d.nivel == 7).astype(float)
    return d


def matriz(d: pd.DataFrame) -> np.ndarray:
    cols = [np.ones(len(d))]
    for c in ("decil", "origem", "uf", "urbano", "area", "idade", "sexo"):
        v = d[c].astype(str).to_numpy()
        for k in sorted(set(v))[1:]:
            cols.append((v == k).astype(float))
    X = np.column_stack(cols)
    q, r = np.linalg.qr(X)
    keep = np.abs(np.diag(r)) > 1e-9 * np.abs(np.diag(r)).max()
    return X[:, keep]


def logit(X, y, w):
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-(X @ b)))
        passo = np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X, X.T @ (w * (y - p)))
        b += passo
        if np.abs(passo).max() < 1e-12:
            break
    return b


def var_desenho(z, estrato, upa) -> float:
    t = pd.DataFrame({"e": estrato, "u": upa, "z": z}).groupby(["e", "u"]).z.sum().reset_index()
    g = t.groupby("e").z
    n = g.transform("size")
    return float((((t.z - g.transform("mean")) ** 2) * n / (n - 1))[n > 1].sum())


def calcula(d: pd.DataFrame, yv: str) -> dict:
    X, y, w = matriz(d), d[yv].to_numpy(float), d.w.to_numpy(float)
    bb = d.branca.to_numpy(bool); dd = bb.astype(float)
    beta = logit(X, dd, w / w.mean())
    e = np.exp(X @ beta); p = e / (1 + e)
    WB = w[bb].sum(); mB = (w[bb] * y[bb]).sum() / WB
    nn = ~bb
    S = (w[nn] * e[nn]).sum(); mN = (w[nn] * e[nn] * y[nn]).sum() / S
    m0 = (w[nn] * y[nn]).sum() / w[nn].sum()
    delta, d0 = mB - mN, mB - m0
    # função de influência (por unidade de peso)
    H = (X * (w * p * (1 - p))[:, None]).T @ X
    g = ((w[nn] * e[nn] * (y[nn] - mN))[:, None] * X[nn]).sum(0) / S
    u = np.where(bb, (y - mB) / WB, 0.0) - (np.where(nn, e * (y - mN) / S, 0.0) + (X @ np.linalg.solve(H, g)) * (dd - p))
    ep = np.sqrt(var_desenho(w * u, d.estrato.astype(str).to_numpy(), d.upa.astype(str).to_numpy()))
    # MQO: y em [X, branca], CR1 por UPA
    Z = np.column_stack([X, dd]); A = (Z * w[:, None]).T @ Z
    coef = np.linalg.solve(A, (Z * w[:, None]).T @ y)
    res = y - Z @ coef
    cl = pd.factorize(d.estrato.astype(str) + "|" + d.upa.astype(str), sort=True)[0]
    sc = np.zeros((cl.max() + 1, Z.shape[1])); np.add.at(sc, cl, Z * (w * res)[:, None])
    Ai = np.linalg.inv(A); G, N, K = cl.max() + 1, len(y), Z.shape[1]
    V = Ai @ (sc.T @ sc) @ Ai * G / (G - 1) * (N - 1) / (N - K)
    return dict(n=len(d), delta=100 * delta, ep_linearizacao=100 * ep, R=delta / d0, mqo=100 * coef[-1],
                mqo_ep=100 * np.sqrt(V[-1, -1]), k_covariaveis=X.shape[1] - 1)


def main() -> pd.DataFrame:
    pub = pd.read_csv(AUD / "r8_f5_ef4_42_pnadc.csv").query("estimador == 'DFL'")
    linhas = []
    for ano in (2016, 2025):
        m = amostra(ano)
        for yv, (lo, hi) in IDADES.items():
            r = calcula(m[(m.idade >= lo) & (m.idade <= hi)].reset_index(drop=True), yv)
            p = pub[(pub.ano == ano) & (pub.desfecho == yv)].iloc[0]
            linhas.append(dict(ano=ano, desfecho=yv, **r, pub_n=p.n, pub_delta=p.delta, pub_ep_raowu=p.ep, pub_R=p.R,
                               pub_mqo=p.mqo, pub_mqo_ep=p.mqo_ep, pub_k=p.k_covariaveis))
    out = pd.DataFrame(linhas)
    out["dif_delta_prop"] = (out.delta - out.pub_delta).abs() / 100
    out["dif_R"] = (out.R - out.pub_R).abs()
    out["dif_mqo_prop"] = (out.mqo - out.pub_mqo).abs() / 100
    out["dif_mqo_ep_prop"] = (out.mqo_ep - out.pub_mqo_ep).abs() / 100
    out["razao_ep"] = out.ep_linearizacao / out.pub_ep_raowu
    out.to_csv(SAIDA, index=False, float_format="%.12g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(main().to_string())
