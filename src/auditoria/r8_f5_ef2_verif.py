"""Rumo ao 8, Fase 5, EF2: verificação independente (regra 3; ficha EF2 §5).

(a) EF2.1, janela 2025T3–2026T2, sexo total: 4 situações × 2 raças × {14–17, 18–19, 14–19} em DuckDB SQL direto do
    parquet, com os códigos brutos, sem passar por `r8_f5_ef2`. Tolerância 1e-9 (proporção).
(b) EP das 12 diferenças Negra − Branca de (a) por linearização reescrita linha a linha (pandas groupby por
    Estrato/UPA; estrato de UPA única centrado na média geral) no mesmo universo de linhas. Tolerância 1e-6 relativa.
(c) EF2.2: ponto do DFL em statsmodels × segunda implementação (Newton–Raphson em numpy). Tolerância 1e-9.
    Pr(trabalha) bruta por raça (Visita 5, todos) em SQL. Tolerância 1e-9.
(d) EF2.3: a, b1, b0, c por raça e janela em SQL a partir dos pares. Tolerância 1e-9.
(e) EF2.4: % "trabalho" por raça em cada série, em SQL. EF2.5: % de trabalho infantil 5–17 por raça e ano, em SQL.
    Tolerância 1e-9.
(f) Informativo: EP da bruta (corresidentes) por Rao–Wu ÷ linearização.

Uso:
    python -m src.auditoria.r8_f5_ef2_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f5_ef2 as EF
from src.auditoria.r8_f3_ppml import SAIDA
from src.processing.agregacoes_pnadc import PARQUET_GLOB

LINHAS: list[dict] = []
TOL_P, TOL_EP = 1e-9, 1e-6
GRUPO = "CASE WHEN V2010 = '1' THEN 'Branca' WHEN V2010 IN ('2','4') THEN 'Negra' END"
SIT = {"só estuda": "V3002 = '1' AND (VD4002 IS NULL OR VD4002 <> '1')",
       "estuda e trabalha": "V3002 = '1' AND VD4002 = '1'",
       "só trabalha": "V3002 = '2' AND VD4002 = '1'",
       "nem estuda nem trabalha": "V3002 = '2' AND (VD4002 IS NULL OR VD4002 <> '1')"}


def registrar(item: str, pub: float, ind: float, tol: float, tipo: str = "absoluta") -> None:
    dif = abs(pub - ind) if tipo == "absoluta" else abs(pub - ind) / max(abs(ind), 1e-300)
    LINHAS.append({"item": item, "publicado": pub, "independente": ind, "diferenca": dif, "tolerancia": tol,
                   "tipo": tipo, "passa": bool(dif <= tol)})


def verif_ef21() -> None:
    tab = pd.read_csv(SAIDA / "r8_f5_ef2_situacao.csv")
    tab = tab[(tab["janela"] == "2025T3-2026T2") & (tab["sexo"] == "Total") & tab["secundaria"].isna()]
    filtro = "(ano = 2025 AND trimestre IN (3,4)) OR (ano = 2026 AND trimestre IN (1,2))"
    univ = "V2010 IN ('1','2','4','5') AND V2007 IN ('1','2') AND V3002 IN ('1','2')"
    m = duckdb.sql(f"""SELECT Estrato, UPA, V1028, CAST(V2009 AS INTEGER) AS idade, {GRUPO} AS g, V3002, VD4002
                       FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
                       WHERE ({filtro}) AND V2009 BETWEEN 14 AND 19 AND {univ}""").df()
    for fx, (lo, hi) in (("14–17", (14, 17)), ("18–19", (18, 19)), ("14–19", (14, 19))):
        for cat, cond in SIT.items():
            r = duckdb.sql(f"""
                SELECT {GRUPO} AS g, SUM(CASE WHEN {cond} THEN V1028 ELSE 0 END) / SUM(V1028) AS p
                FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
                WHERE ({filtro}) AND V2009 BETWEEN {lo} AND {hi} AND {univ} AND V2010 IN ('1','2','4')
                GROUP BY 1""").df().set_index("g")["p"]
            l = tab[(tab["idade"] == fx) & (tab["medida"] == cat)].iloc[0]
            registrar(f"EF2.1 {cat} {fx} Branca", l["branca"] / 100, r["Branca"], TOL_P)
            registrar(f"EF2.1 {cat} {fx} Negra", l["negra"] / 100, r["Negra"], TOL_P)
            # (b) EP da diferença, linearização reescrita
            a = ((m["idade"] >= lo) & (m["idade"] <= hi)).to_numpy()
            v3, v4 = m["V3002"].to_numpy(object), m["VD4002"].to_numpy(object)
            ftr, trb = v3 == "1", v4 == "1"
            y = {"só estuda": ftr & ~trb, "estuda e trabalha": ftr & trb, "só trabalha": ~ftr & trb,
                 "nem estuda nem trabalha": ~ftr & ~trb}[cat].astype(float)
            w = m["V1028"].to_numpy(float)
            z = np.zeros(len(m))
            for g, s in (("Negra", 1.0), ("Branca", -1.0)):
                d = a & (m["g"] == g).to_numpy()
                p = np.sum(w[d] * y[d]) / w[d].sum()
                z += s * np.where(d, w * (y - p), 0.0) / w[d].sum()
            t = pd.DataFrame({"h": m["Estrato"].astype(str), "j": m["UPA"].astype(str), "z": z})
            t = t.groupby(["h", "j"])["z"].sum().reset_index()
            nh = t.groupby("h")["z"].transform("size")
            mh = t.groupby("h")["z"].transform("mean")
            dev = np.where(nh > 1, t["z"] - mh, t["z"] - t["z"].mean())
            f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
            registrar(f"EF2.1 EP dif. {cat} {fx}", l["ep_dif"] / 100, float(np.sqrt(np.sum(f * dev ** 2))), TOL_EP,
                      "relativa")


def verif_ef22() -> pd.DataFrame:
    c = pd.read_csv(SAIDA / "r8_f5_ef2_condicional.csv", dtype={"janela": str})
    for _, l in c[c["estimador"] == "DFL"].iterrows():
        registrar(f"EF2.2 DFL {l['especificacao']} {l['idade']} {l['janela']} (statsmodels × numpy)",
                  l["dif_n_b"] / 100, l["dfl_numpy"] / 100, TOL_P)
    for jan, ano in EF.ANOS_V5.items():
        for fx, (lo, hi) in (("14–17", (14, 17)), ("18–19", (18, 19))):
            r = duckdb.sql(f"""
                SELECT {GRUPO} AS g, SUM(CASE WHEN VD4002 = '1' THEN V1032 ELSE 0 END) / SUM(V1032) AS p
                FROM read_parquet('{EF.V5_GLOB}', hive_partitioning = 1)
                WHERE ano = {ano} AND V2009 BETWEEN {lo} AND {hi} AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
                  AND VD5008 IS NOT NULL GROUP BY 1""").df().set_index("g")["p"]
            l = c[(c["janela"] == jan) & (c["idade"] == fx) & (c["universo"] == "todos") &
                  (c["especificacao"] == "bruta")].iloc[0]
            registrar(f"EF2.2 Pr(trabalha) {fx} {jan} Branca", l["branca"] / 100, r["Branca"], TOL_P)
            registrar(f"EF2.2 Pr(trabalha) {fx} {jan} Negra", l["negra"] / 100, r["Negra"], TOL_P)
    b = c[(c["universo"] == "corresidentes") & (c["especificacao"] == "bruta")]
    return b[["janela", "idade", "ep_dif", "ep_dif_rao_wu"]].assign(razao_rw_taylor=lambda x: x["ep_dif_rao_wu"] / x["ep_dif"])


def verif_ef23() -> None:
    p = pd.read_csv(SAIDA / "r8_f5_ef2_painel.csv")
    src = (EF.PARES / "*.parquet").as_posix()
    for jan, ((a0, t0), (a1, t1)) in EF.JANELA_PAR.items():
        q0, q1 = a0 * 10 + t0, a1 * 10 + t1
        r = duckdb.sql(f"""
            SELECT CASE WHEN cor = '1' THEN 'Branca' ELSE 'Negra' END AS g,
              SUM(CASE WHEN freq0 AND NOT trab0 AND trab1 THEN w ELSE 0 END) / SUM(CASE WHEN freq0 AND NOT trab0 THEN w ELSE 0 END) AS a,
              SUM(CASE WHEN freq0 AND trab0 AND NOT freq1 THEN w ELSE 0 END) / SUM(CASE WHEN freq0 AND trab0 THEN w ELSE 0 END) AS b1,
              SUM(CASE WHEN freq0 AND NOT trab0 AND NOT freq1 THEN w ELSE 0 END) / SUM(CASE WHEN freq0 AND NOT trab0 THEN w ELSE 0 END) AS b0,
              SUM(CASE WHEN NOT freq0 AND NOT trab0 AND trab1 THEN w ELSE 0 END) / SUM(CASE WHEN NOT freq0 AND NOT trab0 THEN w ELSE 0 END) AS c
            FROM read_parquet('{src}') WHERE cor IN ('1','2','4') AND ano * 10 + trimestre BETWEEN {q0} AND {q1}
            GROUP BY 1""").df().set_index("g")
        for g in ("Branca", "Negra"):
            for k in ("a", "b1", "b0", "c"):
                l = p[(p["janela"] == jan) & (p["raca"] == g) & p["medida"].str.startswith(f"{k}:")].iloc[0]
                registrar(f"EF2.3 {k} {g} {jan}", l["estimativa"] / 100, r.loc[g, k], TOL_P)


def verif_ef24_25() -> None:
    mo = pd.read_csv(SAIDA / "r8_f5_ef2_motivo.csv")
    for serie, anos in EF.SERIES_MOTIVO.items():
        var, cod = ("V3034", "'01'") if "V3034)" in serie else ("V3034C", "'01'")
        r = duckdb.sql(f"""
            SELECT {GRUPO} AS g, SUM(CASE WHEN {var} = {cod} THEN V1028 ELSE 0 END) / SUM(V1028) AS p
            FROM read_parquet('{EF.T2_GLOB}', hive_partitioning = 1)
            WHERE ano IN ({','.join(map(str, anos))}) AND V2009 BETWEEN 14 AND 29 AND V3002 = '2'
              AND COALESCE(TRY_CAST(VD3004 AS INTEGER), 0) < 5 AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
              AND {var} IS NOT NULL GROUP BY 1""").df().set_index("g")["p"]
        l = mo[(mo["serie"] == serie) & (mo["sexo"] == "Total") & (mo["motivo"] == "trabalho") &
               mo["secundaria"].isna()].iloc[0]
        registrar(f"EF2.4 trabalho {serie} Branca", l["branca"] / 100, r["Branca"], TOL_P)
        registrar(f"EF2.4 trabalho {serie} Negra", l["negra"] / 100, r["Negra"], TOL_P)
    ti = pd.read_csv(SAIDA / "r8_f5_ef2_trabalho_infantil.csv")
    r = duckdb.sql(f"""
        SELECT CAST(ano AS INTEGER) AS ano, {GRUPO} AS g,
               SUM(CASE WHEN SD06004 = '1' THEN V1032 ELSE 0 END) / SUM(V1032) AS p
        FROM read_parquet('{EF.V5_GLOB}', hive_partitioning = 1)
        WHERE V2009 BETWEEN 5 AND 17 AND V2010 IN ('1','2','4') AND SD06004 IS NOT NULL GROUP BY 1, 2""").df()
    for _, x in r.iterrows():
        l = ti[(ti["ano"] == x["ano"]) & (ti["idade"] == "5–17") & ti["secundaria"].isna()].iloc[0]
        registrar(f"EF2.5 trabalho infantil 5–17 {x['ano']} {x['g']}", l["branca" if x["g"] == "Branca" else "negra"] / 100,
                  x["p"], TOL_P)


def main() -> None:
    verif_ef21()
    rw = verif_ef22()
    verif_ef23()
    verif_ef24_25()
    v = pd.DataFrame(LINHAS)
    v.to_csv(SAIDA / "r8_f5_ef2_verif.csv", index=False)
    rw.to_csv(SAIDA / "r8_f5_ef2_ep_rao_wu.csv", index=False)
    print(f"verificações: {int(v['passa'].sum())} de {len(v)}; máx. dif. pontual "
          f"{v[v['tolerancia'] == TOL_P]['diferenca'].max():.2e}; máx. dif. EP (rel.) "
          f"{v[v['tolerancia'] == TOL_EP]['diferenca'].max():.2e}")
    print(v[~v["passa"]].to_string())
    print(rw.to_string())


if __name__ == "__main__":
    main()
