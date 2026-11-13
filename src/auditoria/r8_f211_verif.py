"""Rumo ao 8, ficha R8.2.11: segundo cálculo, por caminho distinto, dos números de `r8_f211_regime`.

Pontuais (tolerância 1e-9): E1 em SQL direto sobre os pares; H por visita, H anual agregado e % Branca em SQL sobre o
microdado (sem `r8_f2_base.micro`). EP (1e-6): D_v1 − D anual por laço de réplicas com peso replicado pessoa a pessoa,
em vez de somas por UPA × matriz. Grava docs/auditoria/r8_f211_verif.csv.

Uso: python -m src.auditoria.r8_f211_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.auditoria import r8_f211_regime as r
from src.processing.agregacoes_pnadc import PARQUET_GLOB

TOL, TOL_EP = 1e-9, 1e-6
FONTE = f"""read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
    LEFT JOIN read_parquet('{b.DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF"""


def e1_sql() -> pd.DataFrame:
    con = duckdb.connect()
    return con.execute(f"""
        WITH p AS (SELECT *, o0 = '1' AND o1 = '1' AND y0 > 0 AND y1 > 0 AS bp1,
                          o0 = '1' AND o1 = '1' AND coalesce(c0, '0000') NOT IN ('0000', '0', '')
                                                AND coalesce(c1, '0000') NOT IN ('0000', '0', '') AS boc,
                          r0 IN ('1','2','3','4','5') AND r1 IN ('1','2','3','4','5') AS brc
                   FROM read_parquet('{(r.PARES / '*.parquet').as_posix()}'))
        SELECT ano, trimestre AS tri,
               100 * sum(w) FILTER (WHERE bp1 AND y0 = y1) / sum(w) FILTER (WHERE bp1) AS renda_igual,
               100 * sum(w) FILTER (WHERE boc AND c0 = c1) / sum(w) FILTER (WHERE boc) AS ocup_igual,
               100 * sum(w) FILTER (WHERE brc AND r0 = r1) / sum(w) FILTER (WHERE brc) AS raca_igual
        FROM p GROUP BY ALL""").df()


def _h_sql(filtro_vis: str, filtro_tri: str) -> float:
    con = duckdb.connect()
    x = con.execute(f"""SELECT
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 = '1') / sum(m.V1028) FILTER (WHERE m.V2010 = '1') AS mb,
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 IN ('2','4'))
            / sum(m.V1028) FILTER (WHERE m.V2010 IN ('2','4')) AS mn
        FROM {FONTE}
        WHERE ({filtro_tri}) AND m.V2009 >= 18 AND m.VD4002 = '1' AND m.VD4016 > 0 AND d.deflator_habitual IS NOT NULL
          AND {filtro_vis}""").fetchone()
    return 100 * (x[0] / x[1] - 1)


def _pct_sql(filtro_vis: str, a: int, t: int) -> float:
    con = duckdb.connect()
    return con.execute(f"""SELECT 100 * sum(V1028) FILTER (WHERE V2010 = '1') / sum(V1028)
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
        WHERE ano = {a} AND trimestre = {t} AND V2009 >= 18 AND V2010 IN ('1','2','3','4','5') AND {filtro_vis}""").fetchone()[0]


VIS_SQL = {"v1": "m.V1016 = '1'", "v25": "m.V1016 <> '1'", "todas": "TRUE"}


def _tri_sql(qs) -> str:
    return " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in qs)


def ep_laco(qs_a, qs_z) -> float:
    """EP de D_v1 − D por réplica, pesos replicados por pessoa (mesmos multiplicadores, outro caminho de soma)."""
    u, mult = r._multiplicadores()
    chave = u.set_index(["Estrato", "UPA"])["linha"]
    ds = {}
    for nome, qs in (("a", qs_a), ("z", qs_z)):
        d = pd.concat([b.micro(a, t) for a, t in qs], ignore_index=True)
        d = d[d["p1"] & np.isfinite(d["renda"]) & d["raca"].isin(["Branca", "Preta", "Parda"])]
        ds[nome] = (d["renda"].to_numpy(float), d["w"].to_numpy(float), (d["raca"] == "Branca").to_numpy(),
                    pd.to_numeric(d["V1016"]).to_numpy() == 1,
                    chave.reindex(pd.MultiIndex.from_arrays([d["Estrato"], d["UPA"]])).to_numpy().astype(int))
    out = []
    for k in range(r.N_BOOT):
        h = {}
        for nome, (y, w, br, v1, ln) in ds.items():
            wk = w * mult[ln, k]
            for vis, m in (("v1", v1), ("t", np.ones_like(v1))):
                mb = np.average(y[br & m], weights=wk[br & m])
                mn = np.average(y[~br & m], weights=wk[~br & m])
                h[(nome, vis)] = 100 * (mb / mn - 1)
        out.append((h[("a", "v1")] - h[("z", "v1")]) - (h[("a", "t")] - h[("z", "t")]))
    return float(np.std(out, ddof=1))


def main() -> None:
    linhas = []

    def reg(item, pub, ind, tol):
        linhas.append({"item": item, "publicado": pub, "independente": ind, "dif_abs": abs(pub - ind), "tolerancia": tol,
                       "resultado": "ok" if abs(pub - ind) <= tol else "DIVERGE"})

    e = pd.read_csv(b.SAIDA / "r8_f211_e1_regime.csv")
    e = e[e["grupo"] == "total"].set_index(["ano", "tri"])
    s = e1_sql().set_index(["ano", "tri"])
    for c in ("renda_igual", "ocup_igual", "raca_igual"):
        reg(f"E1 {c} (57 pares, máx. dif.)", 0.0, float((e[c] - s.loc[e.index, c]).abs().max()), TOL)

    serie = pd.read_csv(b.SAIDA / "r8_f211_serie.csv").set_index(["ano", "tri"])
    for q in [(2012, 1), (2016, 3), (2020, 3), (2021, 1), (2021, 4), (2026, 2)]:
        f = _tri_sql([q])
        for vis, col in (("v1", "H_v1"), ("v25", "H_v25"), ("todas", "H_todas")):
            reg(f"{col} {b.nome_q(*q)}", serie.loc[q, col], _h_sql(VIS_SQL[vis], f), TOL)
        for vis in ("v1", "v25"):
            reg(f"% Branca {vis} {b.nome_q(*q)}", serie.loc[q, f"pct_branca_{vis}"], _pct_sql(VIS_SQL[vis].replace("m.", ""), *q), TOL)

    res = pd.read_csv(b.SAIDA / "r8_f211_resultados.csv").set_index("estatistica")
    a12 = [(2012, t) for t in (1, 2, 3, 4)]
    a26 = [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
    for vis, nome in (("v1", "E3 D_v1 anual 2012 × 2025T3–2026T2"), ("todas", "E3 D anual 2012 × 2025T3–2026T2")):
        ind = _h_sql(VIS_SQL[vis], _tri_sql(a12)) - _h_sql(VIS_SQL[vis], _tri_sql(a26))
        reg(nome, res.loc[nome, "valor"], ind, TOL)
    for vis, nome in (("v1", "E5 D_v1 2020T3 × 2021T4"), ("todas", "E5 D 2020T3 × 2021T4")):
        ind = _h_sql(VIS_SQL[vis], _tri_sql([(2020, 3)])) - _h_sql(VIS_SQL[vis], _tri_sql([(2021, 4)]))
        reg(nome, res.loc[nome, "valor"], ind, TOL)
    nome = "E3 D_v1 − D anual 2012 × 2025T3–2026T2"
    reg(f"EP {nome}", res.loc[nome, "ep"], ep_laco(a12, a26), TOL_EP)

    out = pd.DataFrame(linhas)
    out.to_csv(b.SAIDA / "r8_f211_verif.csv", index=False)
    print(out.to_string())


if __name__ == "__main__":
    main()
