"""Verificação independente do EF4.3 (regra 3; leituras na seção 13 da ficha do EF4).

Caminhos distintos: DuckDB SQL direto dos parquets (D residencial, renda, D escolar, Δ0), `numpy.linalg.lstsq`
contra a solução QR (coeficiente do MQO), Taylor reescrito em pandas (EP do Δ0) e os totais nacionais publicados
(D4.4 0,2126; E7 0,264) contra a média ponderada das UFs.

    python -m src.auditoria.r8_f5_ef43_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.r8_f5_ef43 import JANELA, delta_uf, micro, out
from src.ingestion.censo_2022 import SETORES
from src.ingestion.externos_educacao import DESTINO as PQ
from src.processing.agregacoes_pnadc import OUTPUT_DIR, PARQUET_GLOB

TOL, TOL_EP = 1e-9, 1e-6
linhas: list[dict] = []


def reg(item: str, pub: float, ind: float, tol: float = TOL, rel: bool = False) -> None:
    dif = abs(pub - ind) / (abs(ind) if rel and ind != 0 else 1.0)
    linhas.append({"item": item, "publicado": pub, "independente": ind, "tolerancia": tol,
                   "diferenca": dif, "resultado": "ok" if dif <= tol else "FALHOU"})


SQL_RES = f"""
WITH s AS (
  SELECT CAST(CD_UF AS INTEGER) uf, CD_MUN mun, branca b, preta + parda n, renda_media_resp r
  FROM read_parquet('{SETORES.as_posix()}') WHERE branca IS NOT NULL AND preta IS NOT NULL AND parda IS NOT NULL),
m AS (SELECT uf, mun, SUM(b) bm, SUM(n) nm FROM s GROUP BY uf, mun HAVING SUM(b) > 0 AND SUM(n) > 0),
d AS (SELECT s.uf, s.mun, 0.5 * SUM(ABS(s.b / m.bm - s.n / m.nm)) dm, ANY_VALUE(m.bm + m.nm) p
      FROM s JOIN m USING (uf, mun) GROUP BY s.uf, s.mun)
SELECT uf, SUM(dm * p) / SUM(p) D, SUM(p) p FROM d GROUP BY uf ORDER BY uf
"""

SQL_RENDA = f"""
WITH s AS (
  SELECT CAST(CD_UF AS INTEGER) uf, CD_MUN mun, branca b, preta + parda n, renda_media_resp r
  FROM read_parquet('{SETORES.as_posix()}')
  WHERE branca IS NOT NULL AND preta IS NOT NULL AND parda IS NOT NULL AND isfinite(renda_media_resp) AND renda_media_resp > 0),
m AS (SELECT uf, mun, SUM(b * r) / SUM(b) rb, SUM(n * r) / SUM(n) rn, SUM(b) + SUM(n) p
      FROM s GROUP BY uf, mun HAVING SUM(b) > 0 AND SUM(n) > 0 AND SUM(n * r) > 0)
SELECT uf, 100 * (SUM(rb / rn * p) / SUM(p) - 1) R FROM m GROUP BY uf ORDER BY uf
"""

SQL_ESC = f"""
WITH e AS (
  SELECT CAST(SUBSTR(CAST(CO_MUNICIPIO AS VARCHAR), 1, 2) AS INTEGER) uf, CO_MUNICIPIO mun,
         COALESCE(TRY_CAST(QT_MAT_BAS_BRANCA AS DOUBLE), 0) b,
         COALESCE(TRY_CAST(QT_MAT_BAS_PRETA AS DOUBLE), 0) + COALESCE(TRY_CAST(QT_MAT_BAS_PARDA AS DOUBLE), 0) n
  FROM read_parquet('{(PQ / "censo_escolar_2024.parquet").as_posix()}')
  WHERE TP_SITUACAO_FUNCIONAMENTO = '1' AND COALESCE(TRY_CAST(QT_MAT_BAS AS DOUBLE), 0) > 0),
e2 AS (SELECT * FROM e WHERE b + n > 0),
m AS (SELECT uf, mun, SUM(b) bm, SUM(n) nm FROM e2 GROUP BY uf, mun HAVING SUM(b) > 0 AND SUM(n) > 0),
d AS (SELECT e2.uf, e2.mun, 0.5 * SUM(ABS(e2.b / m.bm - e2.n / m.nm)) dm, ANY_VALUE(m.nm) p
      FROM e2 JOIN m USING (uf, mun) GROUP BY e2.uf, e2.mun)
SELECT uf, SUM(dm * p) / SUM(p) D, SUM(p) p FROM d GROUP BY uf ORDER BY uf
"""


def sql_delta0() -> pd.DataFrame:
    filtro = " OR ".join(f"(ano = {a} AND trimestre = {t})" for a, t in JANELA)
    q = f"""
    WITH p AS (SELECT CAST(UF AS INTEGER) uf, V2010 cor, TRY_CAST(VD3004 AS DOUBLE) x, V1028 / 4.0 w
               FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
               WHERE ({filtro}) AND V2009 BETWEEN 25 AND 64 AND V2010 IN ('1','2','4'))
    SELECT uf,
      100 * SUM(CASE WHEN cor = '1' AND x >= 5 THEN w ELSE 0 END) / SUM(CASE WHEN cor = '1' THEN w END)
    - 100 * SUM(CASE WHEN cor <> '1' AND x >= 5 THEN w ELSE 0 END) / SUM(CASE WHEN cor <> '1' THEN w END) medio,
      100 * SUM(CASE WHEN cor = '1' AND x = 7 THEN w ELSE 0 END) / SUM(CASE WHEN cor = '1' THEN w END)
    - 100 * SUM(CASE WHEN cor <> '1' AND x = 7 THEN w ELSE 0 END) / SUM(CASE WHEN cor <> '1' THEN w END) superior
    FROM p WHERE x IS NOT NULL GROUP BY uf ORDER BY uf"""
    return duckdb.sql(q).df()


def taylor_pandas(a: pd.DataFrame, y: np.ndarray) -> float:
    """EP de p_B − p_N por Taylor, reescrito: totais por (estrato, UPA), desvio da média do estrato."""
    w, br = a["w"].to_numpy(float), a["branca"].to_numpy(float) == 1
    u = np.zeros(len(a))
    for g in (br, ~br):
        W = w[g].sum()
        p = np.sum(w[g] * y[g]) / W
        u[g] += (1 if g is br else -1) * w[g] * (y[g] - p) / W
    t = pd.DataFrame({"h": a["estrato"].astype(str).to_numpy(), "c": a["upa"].astype(str).to_numpy(), "u": u})
    t = t.groupby(["h", "c"], as_index=False)["u"].sum()
    g = t.groupby("h")["u"]
    nh = g.transform("count")
    dev2 = (t["u"] - g.transform("mean")) ** 2
    f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
    return float(np.sqrt(np.sum(f * dev2)))


def main() -> None:
    res = pd.read_csv(out("residencial.csv")).set_index("uf")
    esc = pd.read_csv(out("escolar.csv")).set_index("uf")
    dlt = pd.read_csv(out("delta_uf.csv"))

    r = duckdb.sql(SQL_RES).df().set_index("uf")
    for uf in res.index:
        reg(f"D residencial UF {uf}", res.at[uf, "D_res"], r.at[uf, "D"])
    rr = duckdb.sql(SQL_RENDA).df().set_index("uf")
    for uf in res.index:
        reg(f"renda do setor dentro do mun. UF {uf}", res.at[uf, "renda_setor_dentro_mun_pct"], rr.at[uf, "R"])
    d44 = pd.read_parquet(OUTPUT_DIR / "d44_segregacao_residencial.parquet")
    nac = d44[(d44["amostra"] == "todos os setores") & (d44["comparacao"] == "Branca × Negra") & (d44["recorte"] == "Brasil")
              & (d44["medida"] == "Duncan D dentro do município (média ponderada)")]["valor"].iloc[0]
    reg("D residencial nacional = média das UFs (D4.4 publicado)",
        float(np.average(res["D_res"], weights=res["pop_branca_negra"])), float(nac))

    e = duckdb.sql(SQL_ESC).df().set_index("uf")
    for uf in esc.index:
        reg(f"D escolar UF {uf}", esc.at[uf, "D_esc"], e.at[uf, "D"])
    e7 = pd.read_parquet(OUTPUT_DIR / "e7_escolas_segregacao.parquet")
    e7n = e7[(e7["amostra"] == "todas as escolas") & (e7["indicador"] == "segregação entre escolas")]["duncan_D_medio_municipios"].iloc[0]
    reg("D escolar nacional = média das UFs (E7 publicado)",
        float(np.average(esc["D_esc"], weights=esc["mat_negras_peso"])), float(e7n))

    s = sql_delta0().set_index("uf")
    for _, x in dlt.iterrows():
        col = "medio" if x["desfecho"].startswith("médio") else "superior"
        reg(f"Δ0 {col} UF {x['uf']}", x["delta0"], s.at[x["uf"], col])

    m = micro()
    _, guard = delta_uf(m)
    for (nome, uf), (X, y, w, b) in guard.items():
        sw = np.sqrt(w)
        bl = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0][0]
        reg(f"Δ cond. {nome} UF {uf} (lstsq)", b, float(bl))
    for nome, corte in (("médio completo", 5), ("superior completo", 7)):
        mm = m[m["instr"].notna()]
        for uf in (11, 29, 35, 43, 53):  # amostra de 5 UFs, uma por região
            a = mm[mm["uf"] == uf].reset_index(drop=True)
            y = 100.0 * ((a["instr"] >= corte) if corte == 5 else (a["instr"] == corte)).to_numpy(float)
            ep = dlt[(dlt["desfecho"] == nome) & (dlt["uf"] == uf)]["ep_delta0"].iloc[0]
            reg(f"EP Δ0 {nome} UF {uf} (Taylor reescrito)", float(ep), taylor_pandas(a, y), TOL_EP, rel=True)

    v = pd.DataFrame(linhas)
    v.to_csv(out("verificacao.csv"), index=False, encoding="utf-8")
    print(f"{(v['resultado'] == 'ok').sum()} de {len(v)} dentro da tolerância")
    print(v[v["resultado"] != "ok"].to_string(index=False))


if __name__ == "__main__":
    main()
