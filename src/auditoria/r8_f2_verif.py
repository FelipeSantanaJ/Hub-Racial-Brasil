"""Rumo ao 8, Fase 2, regra 3 do mestre: segundo cálculo, em SQL (DuckDB), dos números publicáveis das fichas R8.2.x.

Reescrita sem importar os módulos r8_f2_* nem `variancia`: compara com os CSV/JSON gravados por eles. Tolerância 1e-9 em
pontuais. EP: não há segunda implementação da mesma fórmula para o bootstrap; o EP de Taylor da queda é comparado à parte.

Uso: python -m src.auditoria.r8_f2_verif
Saída: docs/auditoria/r8_f2_verificacoes.csv
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
PQ = (R / "data" / "raw" / "pnadc_extraido_v2" / "parquet" / "**" / "*.parquet").as_posix()
DF = (R / "data" / "processed" / "deflator_ibge.parquet").as_posix()
PAR = (R / "data" / "raw" / "pnadc_pares_r824" / "*.parquet").as_posix()
CEN = (R / "data" / "raw" / "externos" / "parquet" / "censo2022_r829" / "*.parquet").as_posix()
con = duckdb.connect()
con.execute("SET memory_limit = '6GB'")
LINHAS: list[dict] = []


def conf(nome: str, publicado: float, independente: float, tol: float = 1e-9) -> None:
    d = abs(float(publicado) - float(independente))
    LINHAS.append({"numero": nome, "publicado": float(publicado), "independente": float(independente), "dif_abs": d, "tolerancia": tol, "resultado": "ok" if d <= tol else "DIVERGE"})
    print(("ok      " if d <= tol else "DIVERGE ") + f"{nome}: {float(publicado):.10f} × {float(independente):.10f}", flush=True)


def base(tris: str, nome: str = "t") -> None:
    """Tabela temporária: 18+, grupo racial, renda real, células, flag P1 e ausente elegível."""
    con.execute(f"""CREATE OR REPLACE TEMP TABLE {nome} AS
      SELECT m.ano, m.trimestre, m.UF, CAST(m.UF AS VARCHAR)[1] AS reg, m.V2007 AS sx, m.V2010 AS cor,
        CASE WHEN m.V2010 = '1' THEN 'B' WHEN m.V2010 IN ('2','4') THEN 'N' END AS g, m.V1028 AS w, m.V1027 AS w0,
        CASE WHEN m.V2009 < 30 THEN 0 WHEN m.V2009 < 40 THEN 1 WHEN m.V2009 < 50 THEN 2 WHEN m.V2009 < 60 THEN 3 ELSE 4 END AS fx,
        CASE WHEN m.VD3004 IN ('1','2') THEN 1 WHEN m.VD3004 IN ('3','4') THEN 2 WHEN m.VD3004 IN ('5','6') THEN 3 WHEN m.VD3004 = '7' THEN 4 ELSE 0 END AS ins,
        m.VD4016 * d.deflator_habitual AS y, coalesce(m.VD4002 = '1' AND m.VD4016 > 0, FALSE) AS p1,
        coalesce(m.VD4002 = '1' AND m.V4010 IS NOT NULL AND m.V4010 NOT IN ('0000','0','') AND m.VD4009 <> '10', FALSE) AS eleg
      FROM read_parquet('{PQ}', hive_partitioning = 1) m
      LEFT JOIN read_parquet('{DF}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
      WHERE ({tris}) AND m.V2009 >= 18""")


def hiato(nome: str = "t", peso: str = "w", g2: str = "N") -> float:
    return con.execute(f"""SELECT 100 * ((sum({peso} * y) FILTER (WHERE g = 'B') / sum({peso}) FILTER (WHERE g = 'B'))
        / (sum({peso} * y) FILTER (WHERE g = '{g2}') / sum({peso}) FILTER (WHERE g = '{g2}')) - 1) FROM {nome} WHERE p1""").fetchone()[0]


def lim_nr(tab: str) -> tuple[float, float]:
    """H nos limites de não resposta (P10–P90 da célula; colapso UF → região → Brasil → grupo racial, como na ficha R8.2.0)."""
    v = _medias_lim(tab)
    return 100 * (v["B"][0] / v["N"][1] - 1), 100 * (v["B"][1] / v["N"][0] - 1)


def h_fixa(q: str) -> float:
    """H de q com a composição de P1 de 2019, por raça: Σ s19 × ȳ_q (média sem região se a célula estiver vazia)."""
    return con.execute(f"""WITH c19 AS (SELECT g, sx, fx, ins, reg, sum(w) / sum(sum(w)) OVER (PARTITION BY g) AS s FROM t19 WHERE p1 AND g IS NOT NULL GROUP BY g, sx, fx, ins, reg),
       cq AS (SELECT g, sx, fx, ins, reg, sum(w * y) / sum(w) AS yb FROM {q} WHERE p1 AND g IS NOT NULL GROUP BY g, sx, fx, ins, reg),
       pa AS (SELECT g, sx, fx, ins, sum(w * y) / sum(w) AS yp FROM {q} WHERE p1 AND g IS NOT NULL GROUP BY g, sx, fx, ins),
       ge AS (SELECT g, sum(w * y) / sum(w) AS yg FROM {q} WHERE p1 AND g IS NOT NULL GROUP BY g),
       r AS (SELECT g, sum(s * coalesce(yb, yp, yg)) AS m FROM c19 LEFT JOIN cq USING (g, sx, fx, ins, reg) LEFT JOIN pa USING (g, sx, fx, ins) JOIN ge USING (g) GROUP BY g)
       SELECT 100 * ((SELECT m FROM r WHERE g = 'B') / (SELECT m FROM r WHERE g = 'N') - 1)""").fetchone()[0]


def quantil_sql(tab: str, g: str, q: float) -> float:
    return con.execute(f"""SELECT min(y) FROM (SELECT y, sum(w) OVER (ORDER BY y ROWS UNBOUNDED PRECEDING) / sum(w) OVER () AS f FROM {tab} WHERE p1 AND g = '{g}') WHERE f >= {q} - 1e-12""").fetchone()[0]


def main() -> None:
    c1 = pd.read_csv(A / "r8_f2_c1.csv").set_index("cenario")
    bs = json.loads((A / "r8_f2_c1_base.json").read_text(encoding="utf-8"))
    base("m.ano = 2012 AND m.trimestre = 1", "t12")
    base("m.ano = 2026 AND m.trimestre = 2", "t26")
    h12, h26 = hiato("t12"), hiato("t26")
    conf("H 2012T1", bs["H_2012T1"], h12)
    conf("H 2026T2", bs["H_2026T2"], h26)
    so = c1.loc["só não resposta P10–P90 (sem troca, V1028)"]
    l12, u12 = lim_nr("t12")
    l26, u26 = lim_nr("t26")
    conf("C1 H_2012_L (P10–P90)", so["H_2012_L"], l12)
    conf("C1 H_2012_U (P10–P90)", so["H_2012_U"], u12)
    conf("C1 H_2026_L (P10–P90, t = 0)", so["H_2026_L"], l26)
    conf("C1 H_2026_U (P10–P90, t = 0)", so["H_2026_U"], u26)
    conf("C1 D_L (só V1028)", c1.loc["(só V1028) P10–P90, t medido, ρ medido", "D_L"], l12 - u26)

    # H_2026_L, reescrita fechada da troca na ponta: Branca no piso e Negra no teto da não resposta, maior t, menor/maior ρ
    tt, rr = bs["t_ic"][1], bs["rho_ic"]
    r = con.execute("""WITH m AS (SELECT g, sum(w) W, sum(w * y) S FROM t26 WHERE p1 AND g IS NOT NULL GROUP BY g),
        n AS (SELECT g, sum(w) Wn FROM t26 WHERE eleg AND NOT p1 AND g IS NOT NULL GROUP BY g) SELECT g, W + Wn, S / W, Wn FROM m JOIN n USING (g)""").fetchall()
    W = {a: x for a, x, _, _ in r}
    h_cf = []
    con.execute("CREATE OR REPLACE TEMP TABLE _x AS SELECT 1")
    lim = _medias_lim("t26")
    for ro in rr:
        for lado in ("L", "U"):
            mb, mn = (lim["B"][0], lim["N"][1]) if lado == "L" else (lim["B"][1], lim["N"][0])
            tau = tt / 100 * (W["B"] + W["N"])
            ms = ro * mn
            h_cf.append(100 * (((W["B"] * mb + tau * ms) / (W["B"] + tau)) / ((W["N"] * mn - tau * ms) / (W["N"] - tau)) - 1))
    conf("C1 H_2026_L (só V1028, grade)", c1.loc["(só V1028) P10–P90, t medido, ρ medido", "H_2026_L"], min(h_cf))

    # V1027: pior caso
    base("m.ano = 2012 AND m.trimestre = 1", "x12")
    conf("Vintage H 2012T1 com V1027", pd.read_csv(A / "r8_f2_vintage_v1027.csv").set_index("trimestre").loc["2012T1", "H_v1027"], hiato("x12", "w0"))

    # R8.2.3
    tris19 = "m.ano = 2019"
    base(tris19, "t19")
    base("m.ano = 2020 AND m.trimestre = 3", "t203")
    base("m.ano = 2021 AND m.trimestre = 4", "t214")
    cp = pd.read_csv(A / "r8_f2_composicao.csv").iloc[0]
    f0, f1, o0, o1 = h_fixa("t203"), h_fixa("t214"), hiato("t203"), hiato("t214")
    conf("R8.2.3 H 2020T3", cp["H_inicio"], o0)
    conf("R8.2.3 H 2021T4", cp["H_fim"], o1)
    conf("R8.2.3 H* 2020T3 (composição 2019)", cp["H_fixa_inicio"], f0)
    conf("R8.2.3 H* 2021T4 (composição 2019)", cp["H_fixa_fim"], f1)
    conf("R8.2.3 parcela de composição", cp["parcela_composicao"], 100 * ((o0 - o1) - (f0 - f1)) / (o0 - o1))

    # R8.2.4
    lq = pd.read_csv(A / "r8_f2_troca_liquida.csv").set_index(["fluxo_liquido", "universo"])
    v = con.execute(f"""SELECT sum(x) FROM (SELECT ano, trimestre, 100 * (sum(w) FILTER (WHERE r0 = '1' AND r1 IN ('2','4')) - sum(w) FILTER (WHERE r0 IN ('2','4') AND r1 = '1')) / sum(w) AS x
        FROM read_parquet('{PAR}') WHERE r0 IN ('1','2','3','4','5') AND r1 IN ('1','2','3','4','5') GROUP BY 1, 2)""").fetchone()[0]
    conf("R8.2.4 t acumulado, adultos", lq.loc[("B→N", "adultos"), "t_acumulado_pp"], v)
    v = con.execute(f"""SELECT sum(x) FROM (SELECT ano, trimestre, 100 * (sum(w) FILTER (WHERE r0 = '1' AND r1 IN ('2','4')) - sum(w) FILTER (WHERE r0 IN ('2','4') AND r1 = '1')) / sum(w) AS x
        FROM read_parquet('{PAR}') WHERE r0 IN ('1','2','3','4','5') AND r1 IN ('1','2','3','4','5') AND y0 IS NOT NULL AND y1 IS NOT NULL GROUP BY 1, 2)""").fetchone()[0]
    conf("R8.2.4 t acumulado, P1", lq.loc[("B→N", "P1 nos dois"), "t_acumulado_pp"], v)

    # ρ de B→N, relativo à média Negra de P1 do trimestre da segunda entrevista
    rh = pd.read_csv(A / "r8_f2_troca_rho.csv").set_index(["transicao", "referencia"])
    v = con.execute(f"""WITH q AS (SELECT ano, trimestre, row_number() OVER (ORDER BY ano, trimestre) AS i, 100 * 0 AS z FROM (SELECT DISTINCT ano, trimestre FROM read_parquet('{PQ}', hive_partitioning = 1))),
        n AS (SELECT q.i, sum(m.V1028 * m.VD4016 * d.deflator_habitual) / sum(m.V1028) AS mn FROM read_parquet('{PQ}', hive_partitioning = 1) m
              JOIN q ON m.ano = q.ano AND m.trimestre = q.trimestre LEFT JOIN read_parquet('{DF}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
              WHERE m.VD4002 = '1' AND m.V2009 >= 18 AND m.VD4016 > 0 AND m.V2010 IN ('2','4') GROUP BY q.i)
        SELECT sum(p.w * p.y1 / n.mn) / sum(p.w) FROM read_parquet('{PAR}') p JOIN q ON p.ano = q.ano AND p.trimestre = q.trimestre JOIN n ON n.i = q.i + 1
        WHERE p.r0 = '1' AND p.r1 IN ('2','4') AND p.y1 IS NOT NULL""").fetchone()[0]
    conf("R8.2.4 ρ B→N (destino)", rh.loc[("B→N", "destino"), "rho"], v)

    # R8.2.6
    nv = pd.read_csv(A / "r8_f2_nivelamento.csv").set_index("estatistica")["valor"]
    m = {g: con.execute(f"SELECT (SELECT sum(w * y) / sum(w) FROM t203 WHERE p1 AND g = '{g}'), (SELECT sum(w * y) / sum(w) FROM t214 WHERE p1 AND g = '{g}')").fetchone() for g in "BN"}
    conf("R8.2.6 Δ% média Branca", nv["dM_Branca_pct"], 100 * (m["B"][1] / m["B"][0] - 1))
    conf("R8.2.6 Δ% média Negra", nv["dM_Negra_pct"], 100 * (m["N"][1] / m["N"][0] - 1))
    conf("R8.2.6 H na mediana 2020T3", nv["P50_H_ini"], 100 * (quantil_sql("t203", "B", .5) / quantil_sql("t203", "N", .5) - 1))
    conf("R8.2.6 H no P90 2021T4", nv["P90_H_fim"], 100 * (quantil_sql("t214", "B", .9) / quantil_sql("t214", "N", .9) - 1))

    # R8.2.9
    ps = pd.read_csv(A / "r8_f2_indigena_passos.csv")
    ps = ps[ps["ordem"] == "direta"].reset_index(drop=True)
    hc = lambda f="TRUE", t="c": con.execute(f"""SELECT 100 * ((sum(w * y) FILTER (WHERE r = 1) / sum(w) FILTER (WHERE r = 1)) / (sum(w * y) FILTER (WHERE r = 5) / sum(w) FILTER (WHERE r = 5)) - 1) FROM {t} WHERE {f}""").fetchone()[0]  # noqa: E731
    con.execute(f"""CREATE OR REPLACE TEMP TABLE c AS SELECT CAST(P0020 AS INTEGER) uf, CAST(P0210 AS INTEGER) r, CAST(P0110 AS DOUBLE) w, CAST(P1080 AS DOUBLE) y, MP1080 = '0' AS ni, trim(D0140) AS sit, P0150 sx,
        CASE WHEN P0180 IN ('05','06') THEN 0 WHEN P0180 IN ('07','08') THEN 1 WHEN P0180 IN ('09','10') THEN 2 WHEN P0180 IN ('11','12') THEN 3 ELSE 4 END ida FROM read_parquet('{CEN}')""")
    conf("R8.2.9 H Censo, base", ps.loc[0, "H_censo"], hc())
    conf("R8.2.9 H Censo, só não imputada", ps.loc[2, "H_censo"], hc("ni"))
    con.execute(f"""CREATE OR REPLACE TEMP TABLE p AS SELECT m.ano, CAST(m.UF AS INTEGER) uf, CASE m.V2010 WHEN '1' THEN 1 ELSE 5 END r, m.V1028 / 1.0 AS w, m.VD4019 AS yn, m.VD4019 * d.deflator_habitual AS y, trim(m.V1022) AS sit, m.V2007 sx,
        CASE WHEN m.V2009 < 30 THEN 0 WHEN m.V2009 < 40 THEN 1 WHEN m.V2009 < 50 THEN 2 WHEN m.V2009 < 60 THEN 3 ELSE 4 END ida, m.ano = 2022 AND m.trimestre = 3 AS q223
        FROM read_parquet('{PQ}', hive_partitioning = 1) m LEFT JOIN read_parquet('{DF}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE m.ano BETWEEN 2021 AND 2023 AND m.V2009 >= 20 AND m.V2010 IN ('1','5') AND m.VD4002 = '1' AND m.VD4019 > 0""")
    conf("R8.2.9 H PNADC 12 trimestres", ps.loc[1, "H_pnadc"], hc("TRUE", "p"))
    v = con.execute("SELECT 100 * ((sum(w * yn) FILTER (WHERE r = 1) / sum(w) FILTER (WHERE r = 1)) / (sum(w * yn) FILTER (WHERE r = 5) / sum(w) FILTER (WHERE r = 5)) - 1) FROM p WHERE q223").fetchone()[0]
    conf("R8.2.9 H PNADC 2022T3", ps.loc[0, "H_pnadc"], v)
    c0 = con.execute("SELECT y, w FROM c WHERE ni").df()
    corte_c = float(np.quantile(c0["y"], .999, method="inverted_cdf", weights=c0["w"]))
    p0 = con.execute("SELECT y, w FROM p").df()
    corte_p = float(np.quantile(p0["y"], .999, method="inverted_cdf", weights=p0["w"]))
    f_c, f_p = f"ni AND y <= {corte_c}", f"y <= {corte_p}"
    conf("R8.2.9 H Censo até P99,9", ps.loc[3, "H_censo"], hc(f_c))
    conf("R8.2.9 H PNADC até P99,9", ps.loc[3, "H_pnadc"], hc(f_p, "p"))
    con.execute(f"""CREATE OR REPLACE TEMP TABLE c2 AS WITH cs AS (SELECT r, uf, sit, sum(w) / sum(sum(w)) OVER (PARTITION BY r) AS sc FROM c WHERE {f_c} GROUP BY r, uf, sit),
        ps AS (SELECT r, uf, sit, sum(w) / sum(sum(w)) OVER (PARTITION BY r) AS sp FROM p WHERE {f_p} GROUP BY r, uf, sit)
        SELECT c.r, c.y, c.sx, c.ida, c.uf, c.w * coalesce(sp, 0) / sc AS w FROM c JOIN cs USING (r, uf, sit) LEFT JOIN ps USING (r, uf, sit) WHERE {f_c}""")
    conf("R8.2.9 H Censo, UF × situação", ps.loc[4, "H_censo"], hc("w > 0", "c2"))
    con.execute(f"""CREATE OR REPLACE TEMP TABLE c3 AS WITH cs AS (SELECT r, uf, sx, ida, sum(w) / sum(sum(w)) OVER (PARTITION BY r) AS sc FROM c2 WHERE w > 0 GROUP BY r, uf, sx, ida),
        ps AS (SELECT r, uf, sx, ida, sum(w) / sum(sum(w)) OVER (PARTITION BY r) AS sp FROM p WHERE {f_p} GROUP BY r, uf, sx, ida)
        SELECT c2.r, c2.y, c2.w * coalesce(sp, 0) / sc AS w FROM c2 JOIN cs USING (r, uf, sx, ida) LEFT JOIN ps USING (r, uf, sx, ida) WHERE c2.w > 0""")
    conf("R8.2.9 H Censo, final", ps.loc[5, "H_censo"], hc("w > 0", "c3"))

    # R8.2.7 e R8.2.10
    if (A / "r8_f2_preta_parda.csv").exists():
        pp = pd.read_csv(A / "r8_f2_preta_parda.csv").set_index("estatistica")["valor"]
        def hc2(tab, cod):
            return con.execute(f"""SELECT 100 * ((sum(w * y) FILTER (WHERE cor = '1') / sum(w) FILTER (WHERE cor = '1')) / (sum(w * y) FILTER (WHERE cor = '{cod}') / sum(w) FILTER (WHERE cor = '{cod}')) - 1) FROM {tab} WHERE p1""").fetchone()[0]
        conf("R8.2.10 H Preta 2012T1", pp["H_Preta 2012T1"], hc2("t12", "2"))
        conf("R8.2.10 H Parda 2012T1", pp["H_Parda 2012T1"], hc2("t12", "4"))
        conf("R8.2.10 H Preta 2026T2", pp["H_Preta 2026T2"], hc2("t26", "2"))
        conf("R8.2.10 H Parda 2026T2", pp["H_Parda 2026T2"], hc2("t26", "4"))
    if (A / "r8_f2_medida_renda.csv").exists():
        md = pd.read_csv(A / "r8_f2_medida_renda.csv")
        for rot, v_, de in (("b VD4017 efetiva principal", "VD4017", "deflator_efetivo"), ("c VD4019 habitual todos", "VD4019", "deflator_habitual"), ("d VD4020 efetiva todos", "VD4020", "deflator_efetivo")):
            for a, t in ((2012, 1), (2026, 2)):
                x = con.execute(f"""SELECT 100 * ((sum(m.V1028 * m.{v_} * d.{de}) FILTER (WHERE m.V2010 = '1') / sum(m.V1028) FILTER (WHERE m.V2010 = '1'))
                    / (sum(m.V1028 * m.{v_} * d.{de}) FILTER (WHERE m.V2010 IN ('2','4')) / sum(m.V1028) FILTER (WHERE m.V2010 IN ('2','4'))) - 1)
                    FROM read_parquet('{PQ}', hive_partitioning = 1) m LEFT JOIN read_parquet('{DF}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
                    WHERE m.ano = {a} AND m.trimestre = {t} AND m.V2009 >= 18 AND m.VD4002 = '1' AND m.{v_} > 0""").fetchone()[0]
                pub = md[(md["medida"] == rot) & (md["estatistica"] == f"H {a}T{t}")]["valor"].iloc[0]
                conf(f"R8.2.7 H {a}T{t}, {rot}", pub, x)
    r_ = pd.DataFrame(LINHAS)
    r_.to_csv(A / "r8_f2_verificacoes.csv", index=False)
    print(r_["resultado"].value_counts().to_dict())


def _medias_lim(tab: str) -> dict:
    """Médias de cada grupo nos limites de não resposta (mesma SQL de `lim_nr`, devolvendo por grupo)."""
    def cel(chave: str, sufixo: str) -> str:
        return f"""q{sufixo} AS (SELECT {chave}, min(y) FILTER (WHERE f >= 0.1 - 1e-12) AS ql, min(y) FILTER (WHERE f >= 0.9 - 1e-12) AS qu FROM (
            SELECT {chave}, y, sum(w) OVER (PARTITION BY {chave} ORDER BY y ROWS UNBOUNDED PRECEDING) / sum(w) OVER (PARTITION BY {chave}) AS f,
                   count(*) OVER (PARTITION BY {chave}) AS n FROM {tab} WHERE p1 AND g IS NOT NULL) WHERE n >= 30 GROUP BY {chave})"""
    x = "cor, sx, fx, ins"
    r = con.execute(f"""WITH {cel(x + ', UF', 'u')}, {cel(x + ', reg', 'r')}, {cel(x, 'b')}, {cel('g', 'g')},
      nr AS (SELECT a.g, a.w, coalesce(u.ql, r.ql, b.ql, gg.ql) AS ql, coalesce(u.qu, r.qu, b.qu, gg.qu) AS qu
             FROM {tab} a LEFT JOIN qu u USING (cor, sx, fx, ins, UF) LEFT JOIN qr r USING (cor, sx, fx, ins, reg) LEFT JOIN qb b USING (cor, sx, fx, ins) LEFT JOIN qg gg USING (g)
             WHERE a.eleg AND NOT a.p1 AND a.g IS NOT NULL),
      m AS (SELECT g, sum(w) AS W, sum(w * y) AS S FROM {tab} WHERE p1 AND g IS NOT NULL GROUP BY g),
      n AS (SELECT g, sum(w) AS Wn, sum(w * ql) AS Sl, sum(w * qu) AS Su FROM nr GROUP BY g)
      SELECT g, (S + Sl) / (W + Wn), (S + Su) / (W + Wn) FROM m JOIN n USING (g)""").fetchall()
    return {a: (l_, u_) for a, l_, u_ in r}


if __name__ == "__main__":
    main()
