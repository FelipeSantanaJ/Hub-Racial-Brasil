"""Rumo ao 8, Fase 5, EF3: verificação independente (regra 3; ficha §5 e Desvio 45).

A1  % em distorção de 3 séries (1º EF, 6º EF, 1ª EM) × 2 raças × 2 janelas, reescrito inteiro em DuckDB SQL a partir
    do parquet (idade em 31/03, série, exclusões) — tolerância 1e-9.
A2  EP da diferença Negra − Branca nessas séries por influência pessoa a pessoa (`variancia.diferenca_medias_design`),
    contra o delta sobre totais por UPA do script principal — tolerância relativa 1e-6.
A3  D_dentro (rede × área × UF) por agregação em pandas (groupby), 3 etapas × 2 janelas — tolerância 1e-9.
B1  β e EP de b2 (6 combinações): efeito fixo absorvido por mínimos quadrados esparsos com as dummies de município
    (scipy.sparse.linalg.lsqr) e WLS do statsmodels com EP de cluster (fator de graus de liberdade reescalado para k
    com as dummies) — ponto 1e-9 relativo, EP 1e-6 relativo. (A ficha pede statsmodels com dummies densas; com ~5,5 mil
    municípios a matriz não cabe na memória livre: Desvio 45.)
B2  % não declarada por UF recalculada em DuckDB direto do CSV do Censo Escolar 2024 — tolerância 1e-9.

Uso:
    python -m src.auditoria.r8_f5_ef3_verif
"""
from __future__ import annotations

import tempfile
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import scipy.sparse as sp
import statsmodels.api as sm
from scipy.sparse.linalg import lsqr

from src.auditoria import r8_f5_ef3 as ef3
from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB

SERIES_VERIF = {1: ("04", 1), 6: ("04", 6), 10: ("06", 1)}

SQL_A1 = """
WITH base AS (
  SELECT V1028 AS w,
         CASE WHEN V2010 = '1' THEN 'Branca' ELSE 'Negra' END AS raca,
         ano - CAST(V20082 AS INTEGER) - CASE WHEN CAST(V20081 AS INTEGER) > 3 THEN 1 ELSE 0 END AS idade31,
         CAST(V3006 AS INTEGER) AS serie
  FROM read_parquet('{glob}', hive_partitioning = 1)
  WHERE ({filtro}) AND V2009 BETWEEN 6 AND 19 AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
    AND V3002 = '1' AND V3003A = '{curso}' AND V3006 = '{serie:02d}'
    AND COALESCE(V3004, '') <> '1'
    AND V2008 <> '99' AND V20081 <> '99' AND V20082 <> '9999'
)
SELECT raca, SUM(w * CASE WHEN idade31 >= {esperada} + 2 THEN 1 ELSE 0 END) / SUM(w) AS p
FROM base GROUP BY raca
"""


def filtro(tris):
    return " OR ".join(f"(ano = {a} AND trimestre = {t})" for a, t in tris)


def verif_a(lin: list[dict]) -> None:
    ser = pd.read_csv(SAIDA / "r8_f5_ef3_series.csv")
    dent = pd.read_csv(SAIDA / "r8_f5_ef3_dentro.csv")
    for jan, tris in ef3.JANELAS.items():
        for s, (curso, serie) in SERIES_VERIF.items():
            r = duckdb.sql(SQL_A1.format(glob=PARQUET_GLOB, filtro=filtro(tris), curso=curso, serie=serie,
                                         esperada=5 + s)).df().set_index("raca")["p"]
            pub = ser[(ser["janela"] == jan) & (ser["s"] == s)].iloc[0]
            for raca, col in (("Branca", "p_branca"), ("Negra", "p_negra")):
                lin.append(item(f"A1 % distorção {ef3.ROT_SERIE[s]} {raca} {jan}", pub[col], r[raca], 1e-9,
                                "DuckDB SQL reescrito"))
        m = ef3.micro(tris)
        d = ef3.variaveis(m)
        base = d["dn_ok"] & d["s"].notna()
        y = d["dist"].astype(float).to_numpy()
        for s in (6, 10):
            res = variancia.diferenca_medias_design(y, m["w"], m["upa"].astype(str), m["estrato"].astype(str),
                                                    base & (d["s"] == s) & (d["raca"] == "Negra"),
                                                    base & (d["s"] == s) & (d["raca"] == "Branca"))
            pub = ser[(ser["janela"] == jan) & (ser["s"] == s)].iloc[0]
            lin.append(item(f"A2 EP dif. {ef3.ROT_SERIE[s]} {jan}", pub["ep"], res["ep_diferenca"], 1e-6,
                            "influência por pessoa (diferenca_medias_design)", relativa=True))
        # A3: D_dentro por groupby
        b = d[base].assign(w=m.loc[base, "w"])
        for et in ef3.ETAPAS:
            g = b[(b["etapa"] == et) & b["rede"].notna()]
            c = g.groupby(["celula", "raca"]).apply(lambda x: pd.Series({"p": np.average(x["dist"], weights=x["w"]),
                                                                         "W": x["w"].sum()}), include_groups=False)
            c = c.unstack("raca").dropna()
            val = float(np.sum(c[("W", "Negra")] * (c[("p", "Negra")] - c[("p", "Branca")])) / c[("W", "Negra")].sum())
            pub = dent[(dent["janela"] == jan) & (dent["etapa"] == et)].iloc[0]
            lin.append(item(f"A3 D_dentro {et} {jan}", pub["dentro"], val, 1e-9, "pandas groupby"))
        del m, d


def absorve(s: pd.DataFrame, fe: str, v: np.ndarray) -> np.ndarray:
    """Resíduo ponderado de v nas dummies de `fe` por LSQR esparso (√w·D β ≈ √w·v)."""
    g, u = pd.factorize(s[fe])
    rw = np.sqrt(s["w"].to_numpy(float))
    D = sp.csr_matrix((rw, (np.arange(len(s)), g)), shape=(len(s), len(u)))
    coef = lsqr(D, rw * v, atol=1e-16, btol=1e-16, conlim=0, iter_lim=1000)[0]
    return v - coef[g]


def verif_b(lin: list[dict]) -> None:
    eco = pd.read_csv(SAIDA / "r8_f5_ef3_ecologico.csv")
    e = ef3.escolas()
    for etapa in ef3.ETAPAS_B:
        for desf in ef3.DESFECHOS:
            s = ef3.amostra(e, etapa, desf, 0.5)
            xt = absorve(s, "fe_mun", s["x"].to_numpy(float))
            yt = absorve(s, "fe_mun", s["y"].to_numpy(float))
            k = s["fe_mun"].nunique() + 1
            r = sm.WLS(yt, xt[:, None], weights=s["w"].to_numpy(float)).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(s["CO_MUNICIPIO"])[0]})
            n = len(s)
            ep = float(r.bse[0]) * np.sqrt((n - 1) / (n - k) / ((n - 1) / (n - 1)))
            pub = eco[(eco["amostra"] == "principal (≥ 50% declaradas)") & (eco["etapa"] == etapa) &
                      (eco["desfecho"] == desf) & (eco["especificacao"] == "b2")].iloc[0]
            lin.append(item(f"B1 β b2 {desf} {etapa}", pub["beta"], float(r.params[0]), 1e-9,
                            "LSQR esparso + statsmodels WLS", relativa=True))
            lin.append(item(f"B1 EP b2 {desf} {etapa}", pub["ep"], ep, 1e-6,
                            "LSQR esparso + statsmodels cluster (k com dummies)", relativa=True))
    # B2: % não declarada por UF em DuckDB, direto do CSV
    nd = pd.read_csv(SAIDA / "r8_f5_ef3_nd_uf.csv").set_index("CO_UF")["pct_nd"]
    with tempfile.TemporaryDirectory() as tmp:
        z = zipfile.ZipFile(ef3.INEP / "microdados_censo_escolar_2024.zip")
        nome = next(n for n in z.namelist() if n.lower().endswith("microdados_ed_basica_2024.csv"))
        csv = Path(z.extract(nome, tmp))
        q = duckdb.sql(f"""
            SELECT CO_UF,
                   100 * SUM(COALESCE(TRY_CAST(QT_MAT_BAS_ND AS DOUBLE), 0))
                       / SUM(TRY_CAST(QT_MAT_BAS AS DOUBLE)) AS p
            FROM read_csv('{csv.as_posix()}', delim = ';', header = true, encoding = 'latin-1', all_varchar = true)
            WHERE TP_SITUACAO_FUNCIONAMENTO = '1' AND TRY_CAST(QT_MAT_BAS AS DOUBLE) > 0
            GROUP BY CO_UF""").df()
        q["CO_UF"] = q["CO_UF"].astype(int)
        for uf, p in q.set_index("CO_UF")["p"].items():
            lin.append(item(f"B2 % não declarada UF {uf}", nd[uf], p, 1e-9, "DuckDB direto do CSV"))
        del z


def item(nome, pub, ind, tol, caminho, relativa=False) -> dict:
    dif = abs(pub - ind) / abs(pub) if relativa and pub != 0 else abs(pub - ind)
    return {"item": nome, "publicado": float(pub), "independente": float(ind), "diferenca": float(dif),
            "tolerancia": tol, "tipo": "relativa" if relativa else "absoluta", "caminho": caminho,
            "resultado": "ok" if dif <= tol else "FALHA"}


def main() -> None:
    lin: list[dict] = []
    verif_a(lin)
    verif_b(lin)
    v = pd.DataFrame(lin)
    v.to_csv(SAIDA / "r8_f5_ef3_verif.csv", index=False)
    print(f"{(v['resultado'] == 'ok').sum()} de {len(v)} ok")
    print(v[v["resultado"] != "ok"].to_string())


if __name__ == "__main__":
    main()
