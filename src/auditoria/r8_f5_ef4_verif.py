"""Verificação independente do EF4 (regra 3; ficha EF4 §5 e §13).

1. Δ0 (universo e suporte) e Δ_S1 "máximo" (DFL saturada = células), versões A e B, médio e superior, e Δ_S1 do viés de
   corresidência (todos × filhos): DuckDB SQL lendo `PES2014.txt`/`DOM2014.txt` (extraídos para pasta temporária),
   com a codificação reescrita em CASE — caminho distinto do pandas `read_fwf` + logit do script principal. Tol. 1e-9.
2. DFL de S2–S4: logit do `statsmodels` × Newton–Raphson próprio (coluna `dif_impl` do resultado). Tol. 1e-9.
3. MQO de S4 ("máximo", A e B): coeficiente por equações normais em numpy (1e-9) e EP de cluster CR1 reescrito (1e-6).
4. População residente por cor (`V4729`, todas as pessoas) × SIDRA 262 (PNAD 2014, mil pessoas). Tol. 0,5%.
5. EF4.2: Δ0 (todos e corresidentes) por SQL direto sobre o parquet da Visita 5. Tol. 1e-9.

Saída: `docs/auditoria/r8_f5_ef4_verificacao.csv`.
"""
from __future__ import annotations

import json
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria.r8_f5_ef4 import CORRES, colunas, matriz_bruta, micro_2014, micro_v5_faixa, out, suporte
from src.ingestion.pnad2014_mobilidade import VARS_DOM, VARS_PES, Z_DADOS, layout

TOL_P, TOL_EP, TOL_SIDRA = 1e-9, 1e-6, 0.005
linhas: list[dict] = []


def reg(item, publicado, independente, tol, rel=False):
    dif = abs(publicado - independente) / (abs(independente) if rel else 1.0)
    linhas.append({"item": item, "publicado": publicado, "independente": independente, "tolerancia": tol,
                   "diferenca": dif, "resultado": "ok" if dif <= tol else "FALHA"})


def sql_base(tmp: Path) -> str:
    with zipfile.ZipFile(Z_DADOS) as z:
        for n in z.namelist():
            if n.upper().endswith(("PES2014.TXT", "DOM2014.TXT")):
                (tmp / Path(n).name.upper()).write_bytes(z.read(n))
    pp, pd_ = layout("PES", VARS_PES), layout("DOM", VARS_DOM)

    def cols(pos):
        return ", ".join(f"TRIM(SUBSTR(l, {a + 1}, {b - a})) AS {v}" for v, (a, b) in pos.items())
    rd = "read_csv('{}', columns = {{'l': 'VARCHAR'}}, delim = '|', quote = '', header = false)"
    duckdb.sql(f"CREATE OR REPLACE TABLE pes AS SELECT {cols(pp)} FROM {rd.format((tmp / 'PES2014.TXT').as_posix())}")
    duckdb.sql(f"CREATE OR REPLACE TABLE dom AS SELECT {cols(pd_)} FROM {rd.format((tmp / 'DOM2014.TXT').as_posix())}")

    def g(c, k, s):  # grupos da §13, reescritos
        return f"""CASE WHEN TRY_CAST({c} AS INT) IN (1,2,3,11,12) THEN 1
                        WHEN TRY_CAST({c} AS INT) IN (4,7) AND {s} = '2' THEN 1
                        WHEN TRY_CAST({c} AS INT) = 4 THEN 2
                        WHEN TRY_CAST({c} AS INT) IN (5,7) THEN CASE WHEN {k} = '1' THEN 3 ELSE 2 END
                        WHEN TRY_CAST({c} AS INT) IN (6,8) THEN CASE WHEN {k} = '1' THEN 4 ELSE 3 END
                        WHEN TRY_CAST({c} AS INT) = 9 THEN CASE WHEN {k} = '1' THEN 5 ELSE 4 END
                        WHEN TRY_CAST({c} AS INT) = 10 THEN 5 END"""
    duckdb.sql(f"""CREATE OR REPLACE TABLE s AS
        SELECT CAST(p.V8005 AS INT) AS idade, CASE WHEN p.V0404 = '2' THEN 1 ELSE 0 END AS branca,
               CASE WHEN TRY_CAST(p.V4745 AS INT) >= 5 THEN 1.0 ELSE 0.0 END AS medio,
               CASE WHEN p.V4745 = '7' THEN 1.0 ELSE 0.0 END AS superior,
               CAST(p.V32039 AS DOUBLE) AS w, p.V0402 = '3' AS filho,
               (p.V32010 = '1' OR p.V32024 = '1') AS morava_algum,
               COALESCE(GREATEST(CASE WHEN p.V32010 = '1' THEN {g('p.V32012', 'p.V32013', 'p.V32014')} END,
                                 CASE WHEN p.V32024 = '1' THEN {g('p.V32026', 'p.V32027', 'p.V32028')} END), 0) AS cel
        FROM pes p JOIN dom d USING (V0102, V0103)
        WHERE p.V0305 = '2' AND p.V32000 = '01' AND p.V0404 IN ('2','4','8') AND p.V4745 <> '8'""")
    return "s"


def delta_sql(filtro: str, y: str, s1: bool, com_suporte: bool) -> float:
    sup = """AND cel IN (SELECT cel FROM base GROUP BY cel HAVING SUM(branca) >= 30 AND SUM(1 - branca) >= 30)"""
    q = f"""WITH base AS (SELECT * FROM s WHERE {filtro}),
            a AS (SELECT * FROM base WHERE TRUE {sup if com_suporte else ''}),
            mb AS (SELECT SUM(w * {y}) / SUM(w) AS v FROM a WHERE branca = 1),
            mn AS (SELECT SUM(w * {y}) / SUM(w) AS v FROM a WHERE branca = 0),
            c AS (SELECT cel, SUM(CASE WHEN branca = 1 THEN w END) AS wb,
                             SUM(CASE WHEN branca = 0 THEN w * {y} END) / SUM(CASE WHEN branca = 0 THEN w END) AS yn
                  FROM a GROUP BY cel),
            cf AS (SELECT SUM(wb * yn) / SUM(wb) AS v FROM c)
        SELECT (SELECT v FROM mb) - {'(SELECT v FROM cf)' if s1 else '(SELECT v FROM mn)'}"""
    return float(duckdb.sql(q).fetchone()[0])


def parte1(r: pd.DataFrame, c: pd.DataFrame) -> None:
    with tempfile.TemporaryDirectory() as t:
        sql_base(Path(t))
        p = r[r["comparacao"] == "Branca − Negra"]
        for v in ("A", "B"):
            fa = "idade BETWEEN 25 AND 64" + (" AND morava_algum" if v == "A" else "")
            for y in ("medio", "superior"):
                q = p[(p["versao"] == v) & (p["desfecho"] == y)]
                pub = q[(q["grupo"] == "universo") & (q["spec"] == "Δ0")]["delta"].iloc[0] / 100
                reg(f"EF4.1 {v} {y} Δ0 universo", pub, delta_sql(fa, y, False, False), TOL_P)
                qq = q[(q["grupo"] == "25–64") & (q["codigo"] == "max")]
                pub = qq[qq["spec"] == "Δ0"]["delta"].iloc[0] / 100
                reg(f"EF4.1 {v} {y} Δ0 suporte", pub, delta_sql(fa, y, False, True), TOL_P)
                pub = qq[(qq["spec"] == "S1") & (qq["estimador"] == "DFL")]["delta"].iloc[0] / 100
                reg(f"EF4.1 {v} {y} Δ_S1 (DFL = células)", pub, delta_sql(fa, y, True, True), TOL_P)
                lo, hi = CORRES[y]
                for quem, extra in (("todos", ""), ("filhos", " AND filho")):
                    fc = f"idade BETWEEN {lo} AND {hi}" + (" AND morava_algum" if v == "A" else "") + extra
                    col = "delta_s1_todos" if quem == "todos" else "delta_s1_filhos"
                    pub = c[(c["versao"] == v) & (c["desfecho"] == y)][col].iloc[0] / 100
                    reg(f"EF4.1 corresidência {v} {y} Δ_S1 {quem}", pub, delta_sql(fc, y, True, True), TOL_P)


def parte2_3(r: pd.DataFrame) -> None:
    d = r[(r["estimador"] == "DFL") & r["spec"].isin(["S2", "S3", "S4"]) & (r["grupo"] == "25–64")
          & (r["comparacao"] == "Branca − Negra") & r["desfecho"].isin(["medio", "superior"])]
    for _, q in d.iterrows():
        reg(f"EF4.1 {q['versao']} {q['codigo']} {q['desfecho']} {q['spec']} DFL statsmodels × NR", q["dif_impl"], 0.0,
            TOL_P)
    m = micro_2014()
    for v in ("A", "B"):
        dm = m["idade"].between(25, 64).to_numpy() & (m["morava_algum"].to_numpy() if v == "A" else True)
        dm &= m["raca"].isin(["Branca", "Preta", "Parda"]).to_numpy()
        s = m[dm]
        s = s[suporte(s, "max")].reset_index(drop=True)
        # Desvio 48 (a): matriz SEM a redução de posto do script principal; coeficiente por lstsq (norma mínima; o
        # coeficiente de "branca" é identificado porque "branca" não está no espaço das dummies) e CR1 com pseudo-inversa
        # e k = posto numérico — caminho distinto do QR com pivoteamento + statsmodels.
        X = matriz_bruta(s, colunas("max", "S4"))
        b = s["raca"].eq("Branca").to_numpy(float)
        Z = np.column_stack([X, b])
        w = s["w"].to_numpy(float)
        g = pd.factorize(s["estrato"].astype(str) + "|" + s["upa"].astype(str))[0]
        sw = np.sqrt(w)
        for y in ("medio", "superior"):
            yy = s[y].to_numpy(float)
            A = Z.T @ (Z * w[:, None])
            beta = np.linalg.lstsq(Z * sw[:, None], yy * sw, rcond=None)[0]
            e = yy - Z @ beta
            U = np.zeros((g.max() + 1, Z.shape[1]))
            np.add.at(U, g, Z * (w * e)[:, None])
            Ainv = np.linalg.pinv(A, hermitian=True)
            G, n, k = g.max() + 1, len(yy), int(np.linalg.matrix_rank(Z))
            V = Ainv @ (U.T @ U) @ Ainv * (G / (G - 1)) * ((n - 1) / (n - k))
            q = r[(r["versao"] == v) & (r["codigo"] == "max") & (r["spec"] == "S4") & (r["estimador"] == "MQO")
                  & (r["desfecho"] == y) & (r["grupo"] == "25–64") & (r["comparacao"] == "Branca − Negra")].iloc[0]
            reg(f"EF4.1 {v} {y} MQO S4 coef.", q["delta"] / 100, beta[-1], TOL_P)
            reg(f"EF4.1 {v} {y} MQO S4 EP (CR1)", q["ep"] / 100, float(np.sqrt(V[-1, -1])), TOL_EP)
    # Totais × SIDRA 262
    with tempfile.TemporaryDirectory() as t:
        sql_base(Path(t))
        tot = duckdb.sql("""SELECT V0404, SUM(CAST(V4729 AS DOUBLE)) / 1000 AS mil FROM pes GROUP BY V0404""").df()
    url = "https://apisidra.ibge.gov.br/values/t/262/n1/all/p/2014/v/93/c86/all/c1/0/c2/0"
    sid = json.loads(urllib.request.urlopen(url, timeout=60).read())[1:]
    mapa = {"Branca": "2", "Preta": "4", "Parda": "8", "Total": None}
    for it in sid:
        cor = it["D4N"]
        if cor not in mapa:
            continue
        nosso = tot["mil"].sum() if mapa[cor] is None else tot.loc[tot["V0404"] == mapa[cor], "mil"].sum()
        reg(f"PNAD 2014 população {cor} (mil) × SIDRA 262", nosso, float(it["V"]), TOL_SIDRA, rel=True)


def parte5() -> None:
    e = pd.read_csv(out("42_pnadc.csv"))
    for ano in (2016, 2025):
        m = micro_v5_faixa(ano, 19, 29)
        duckdb.register("v", m)
        for y, (lo, hi) in CORRES.items():
            for univ, f in (("todos", "TRUE"), ("corresidentes", "corresidente")):
                ind = duckdb.sql(f"""SELECT SUM(CASE WHEN raca = 'Branca' THEN w * {y} END) /
                                            SUM(CASE WHEN raca = 'Branca' THEN w END) -
                                            SUM(CASE WHEN raca IN ('Preta','Parda') THEN w * {y} END) /
                                            SUM(CASE WHEN raca IN ('Preta','Parda') THEN w END)
                                     FROM v WHERE idade BETWEEN {lo} AND {hi} AND {f}""").fetchone()[0]
                pub = e[(e["ano"] == ano) & (e["desfecho"] == y) & (e["universo"] == univ) & (e["spec"] == "Δ0")]
                reg(f"EF4.2 {ano} {y} Δ0 {univ}", pub["delta"].iloc[0] / 100, float(ind), TOL_P)


def main() -> None:
    r = pd.read_csv(out("41_resultados.csv"))
    c = pd.read_csv(out("41_corresidencia.csv"))
    parte1(r, c)
    parte2_3(r)
    parte5()
    v = pd.DataFrame(linhas)
    v.to_csv(out("verificacao.csv"), index=False, encoding="utf-8")
    print(f"{(v['resultado'] == 'ok').sum()} de {len(v)} ok")
    print(v[v["resultado"] != "ok"].to_string())


if __name__ == "__main__":
    main()
