"""Rumo ao 8, ficha R8.2.4: troca de V2010 entre entrevistas da mesma pessoa, renda de quem troca e tabela de limites.

Pareamento com as chaves do H4.2 (`bloco_integracao._parear`), sem filtro de raça na origem. Grava um parquet de pares por
trimestre em data/raw/pnadc_pares_r824 (não versionado) e, em docs/auditoria, r8_f2_troca_*.csv.

Uso: python -m src.auditoria.r8_f2_painel [pares|medir|tudo]
"""
from __future__ import annotations

import sys

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.inference import variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB

PARES = b.REPO_ROOT / "data" / "raw" / "pnadc_pares_r824"
ROT = {"1": "B", "2": "Pr", "4": "Pa", "5": "I", "3": "A", "9": "X"}


def _tri(a: int, t: int) -> str:
    return f"""SELECT m.UF, m.Estrato, m.UPA, m.V1008, m.V1014, CAST(m.V1016 AS INTEGER) AS visita, m.V2003, m.V2007,
        m.V2008, m.V20081, m.V20082, m.V2009 AS idade, m.V2010, m.V1028, m.VD4002,
        CASE WHEN m.VD4002 = '1' AND m.VD4016 > 0 THEN m.VD4016 * d.deflator_habitual END AS renda
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        LEFT JOIN read_parquet('{b.DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE m.ano = {a} AND m.trimestre = {t}"""


def gerar_pares() -> None:
    PARES.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET memory_limit = '4GB'")
    tri = b.pares_trimestres()
    for (a0, t0), (a1, t1) in zip(tri[:-1], tri[1:]):
        con.execute(f"CREATE OR REPLACE TABLE b0 AS {_tri(a0, t0)}")
        con.execute(f"CREATE OR REPLACE TABLE b1 AS {_tri(a1, t1)}")
        con.execute(f"""CREATE OR REPLACE TABLE p AS
            SELECT {a0} AS ano, {t0} AS trimestre, b0.UF AS uf, b0.Estrato AS estrato, b0.UPA AS upa, b0.V1028 AS w,
                   b0.visita, b0.idade, b0.V2010 AS r0, b1.V2010 AS r1, b0.renda AS y0, b1.renda AS y1, b0.V1008, b0.V2003
            FROM b0 JOIN b1
              ON b0.UPA = b1.UPA AND b0.V1008 = b1.V1008 AND b0.V1014 = b1.V1014 AND b0.V2003 = b1.V2003
             AND b0.V2007 = b1.V2007 AND b1.visita = b0.visita + 1
             AND ((b0.V20082 <> '9999' AND b0.V2008 = b1.V2008 AND b0.V20081 = b1.V20081 AND b0.V20082 = b1.V20082)
                  OR (b0.V20082 = '9999' AND b1.idade - b0.idade BETWEEN 0 AND 1))
            WHERE b0.idade >= 18""")
        con.execute(f"""COPY (SELECT * EXCLUDE (V1008, V2003) FROM p
                        QUALIFY count(*) OVER (PARTITION BY upa, V1008, V2003) = 1)
                        TO '{(PARES / f'{a0}_{t0}.parquet').as_posix()}' (FORMAT parquet)""")
        print(f"pares {a0}T{t0}", flush=True)


def _carrega() -> pd.DataFrame:
    con = duckdb.connect()
    d = con.execute(f"""SELECT ano, trimestre, CAST(estrato AS BIGINT) AS estrato, CAST(upa AS BIGINT) AS upa, w, visita, idade,
        r0, r1, y0, y1 FROM read_parquet('{(PARES / '*.parquet').as_posix()}')
        WHERE r0 IN ('1','2','3','4','5') AND r1 IN ('1','2','3','4','5')""").df()
    d["q"] = d["ano"] * 10 + d["trimestre"]
    return d


def _soma_liquida(d: pd.DataFrame, de: list[str], para: list[str], dominio=None) -> tuple[float, float, pd.Series]:
    """t = Σ_q (F_BN,q − F_NB,q)/W_q em p.p., com EP de Taylor por UPA em todo o período (ficha R8.2.4)."""
    m = np.ones(len(d), bool) if dominio is None else dominio
    w, r0, r1 = d["w"].to_numpy(float), d["r0"].to_numpy(object), d["r1"].to_numpy(object)
    sinal = np.isin(r0, de).astype(float) * np.isin(r1, para) - np.isin(r0, para).astype(float) * np.isin(r1, de)
    sinal = 100.0 * sinal * m
    q = d["q"].to_numpy()
    uq, qi = np.unique(q, return_inverse=True)
    W = np.bincount(qi, weights=w * m)
    S = np.bincount(qi, weights=w * sinal)
    taxas = S / W
    z = (w * m) * (sinal - taxas[qi]) / W[qi]
    v, _ = variancia.variancia_linearizada(z, d["upa"].to_numpy(), d["estrato"].to_numpy())
    return float(taxas.sum()), float(np.sqrt(v)), pd.Series(taxas, index=uq)


def _rho(d: pd.DataFrame, medias: pd.DataFrame) -> pd.DataFrame:
    """Renda em t+1 de quem troca, relativa à média em t+1 da raça de destino e da raça de origem (R8.2.4)."""
    linhas = []
    tri = sorted(d["q"].unique())
    prox = {q: tri[i + 1] if i + 1 < len(tri) else q + 1 for i, q in enumerate(tri)}
    d = d[d["y1"].notna()].copy()
    d["q1"] = d["q"].map(prox)
    for g, c in (("B", ["1"]), ("N", ["2", "4"]), ("Pr", ["2"]), ("Pa", ["4"])):
        d[f"m_{g}"] = d["q1"].map(medias[g])
    for nome, de, para, md, mo in [("B→N", ["1"], ["2", "4"], "m_N", "m_B"), ("N→B", ["2", "4"], ["1"], "m_B", "m_N"),
                                   ("B→Pa", ["1"], ["4"], "m_Pa", "m_B"), ("B→Pr", ["1"], ["2"], "m_Pr", "m_B"),
                                   ("Pa→B", ["4"], ["1"], "m_B", "m_Pa"), ("Pr→B", ["2"], ["1"], "m_B", "m_Pr"),
                                   ("Pa→Pr", ["4"], ["2"], "m_Pr", "m_Pa"), ("Pr→Pa", ["2"], ["4"], "m_Pa", "m_Pr")]:
        s = d["r0"].isin(de).to_numpy(bool) & d["r1"].isin(para).to_numpy(bool)
        w, y = d["w"].to_numpy(float), d["y1"].to_numpy(float)
        upa, est = d["upa"].to_numpy(), d["estrato"].to_numpy()
        for rotulo, ref in (("destino", md), ("origem", mo)):
            rel = y / d[ref].to_numpy(float)
            zz, r = variancia.influencia_media(rel, w, s)
            v, _ = variancia.variancia_linearizada(zz, upa, est)
            linhas.append({"transicao": nome, "referencia": rotulo, "rho": r, "ep": float(np.sqrt(v)),
                           "ic_inf": r - b.Z95 * np.sqrt(v), "ic_sup": r + b.Z95 * np.sqrt(v), "n": int(s.sum())})
    return pd.DataFrame(linhas)


def _medias_trimestre() -> pd.DataFrame:
    """Média de P1 por raça e trimestre (renda real), e massa de P1 (para os limites)."""
    con = duckdb.connect()
    return con.execute(f"""
        SELECT m.ano * 10 + m.trimestre AS q,
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 = '1') / sum(m.V1028) FILTER (WHERE m.V2010 = '1') AS B,
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 IN ('2','4')) / sum(m.V1028) FILTER (WHERE m.V2010 IN ('2','4')) AS N,
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 = '2') / sum(m.V1028) FILTER (WHERE m.V2010 = '2') AS Pr,
          sum(m.V1028 * m.VD4016 * d.deflator_habitual) FILTER (WHERE m.V2010 = '4') / sum(m.V1028) FILTER (WHERE m.V2010 = '4') AS Pa
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        LEFT JOIN read_parquet('{b.DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE m.VD4002 = '1' AND m.V2009 >= 18 AND m.VD4016 > 0
        GROUP BY 1""").df().set_index("q")


def coorte() -> pd.DataFrame:
    """t_coorte: variação de % Branca por coorte de nascimento (5 anos, 1950–1990), 2012 × 2025T3–2026T2."""
    con = duckdb.connect()
    jan = {"2012": "m.ano = 2012", "recente": "((m.ano = 2025 AND m.trimestre >= 3) OR m.ano = 2026)"}
    partes = []
    for nome, f in jan.items():
        x = con.execute(f"""SELECT floor((m.ano - m.V2009) / 5) * 5 AS coorte, m.V2010 AS r, sum(m.V1028) AS w
            FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
            WHERE {f} AND m.V2010 IN ('1','2','3','4','5') AND m.ano - m.V2009 BETWEEN 1950 AND 1994 GROUP BY ALL""").df()
        x["janela"] = nome
        partes.append(x)
    x = pd.concat(partes)
    t = x.pivot_table(index=["coorte", "janela"], columns="r", values="w", aggfunc="sum").fillna(0)
    tot = t.sum(axis=1)
    p = pd.DataFrame({"pct_branca": 100 * t["1"] / tot, "pct_preta": 100 * t["2"] / tot, "pct_parda": 100 * t["4"] / tot,
                      "massa": tot}).reset_index().pivot(index="coorte", columns="janela")
    out = pd.DataFrame({f"dif_{g}": p[(f"pct_{g}", "recente")] - p[(f"pct_{g}", "2012")] for g in ("branca", "preta", "parda")})
    out["massa"] = p[("massa", "recente")]
    return out.reset_index()


def massa_p1(a: int, t: int) -> dict:
    d = b.micro(a, t)
    y, w = d["renda"].to_numpy(float), d["w"].to_numpy(float)
    p = d["p1"].to_numpy(bool) & np.isfinite(y)
    out = {}
    for g in ("Branca", "Negra"):
        m = b.dominio(d, g) & p
        out[f"W_{g}"], out[f"M_{g}"] = float(w[m].sum()), float(np.average(y[m], weights=w[m]))
    out["W_P1"] = float(w[p].sum())
    return out


def hiato_cf(m: dict, t: float, ms: float, modo: str = "N→B") -> float:
    """H com massa τ = t% de P1, de renda média `ms` em R$, devolvida de Negra para Branca (`N→B`) ou o inverso (`B→N`)."""
    tau = t / 100 * m["W_P1"]
    if modo == "N→B":
        mn = (m["W_Negra"] * m["M_Negra"] - tau * ms) / (m["W_Negra"] - tau)
        mb = (m["W_Branca"] * m["M_Branca"] + tau * ms) / (m["W_Branca"] + tau)
    else:
        mb = (m["W_Branca"] * m["M_Branca"] - tau * ms) / (m["W_Branca"] - tau)
        mn = (m["W_Negra"] * m["M_Negra"] + tau * ms) / (m["W_Negra"] + tau)
    return 100 * (mb / mn - 1)


def media_extrema(d: pd.DataFrame, grupo: str, t: float, lado: str) -> float:
    """Média real da massa τ = t% de P1 tirada da base ou do topo do `grupo` (seleção extrema da ficha)."""
    if t <= 0:
        return 0.0
    y, w = d["renda"].to_numpy(float), d["w"].to_numpy(float)
    p = d["p1"].to_numpy(bool) & np.isfinite(y)
    tau = t / 100 * w[p].sum()
    i = np.flatnonzero(p & b.dominio(d, grupo))
    i = i[np.argsort(y[i], kind="stable")]
    if lado == "topo":
        i = i[::-1]
    usa = np.clip(tau - (np.cumsum(w[i]) - w[i]), 0.0, w[i])
    return float((usa * y[i]).sum() / usa.sum())


def renda_liquida(d: pd.DataFrame, medias: pd.DataFrame) -> pd.DataFrame:
    """EXPLORATÓRIO (fora da ficha e do C1): renda da massa LÍQUIDA que muda, (Σw·y|B→N − Σw·y|N→B)/(Σw|B→N − Σw|N→B),
    relativa à média Negra em t+1. O ρ pré-registrado descreve os que trocam em bruto, dominados pelos dois sentidos."""
    tri = sorted(d["q"].unique())
    prox = {q: tri[i + 1] if i + 1 < len(tri) else q + 1 for i, q in enumerate(tri)}
    x = d[d["y0"].notna() & d["y1"].notna()].copy()
    x["rel"] = x["y1"] / x["q"].map(prox).map(medias["N"])
    bn = x["r0"].isin(["1"]).to_numpy(bool) & x["r1"].isin(["2", "4"]).to_numpy(bool)
    nb = x["r0"].isin(["2", "4"]).to_numpy(bool) & x["r1"].isin(["1"]).to_numpy(bool)
    w, rel = x["w"].to_numpy(float), x["rel"].to_numpy(float)
    num, den = (w * rel * bn).sum() - (w * rel * nb).sum(), (w * bn).sum() - (w * nb).sum()
    r = num / den
    z = (w * rel * (bn.astype(float) - nb) - r * w * (bn.astype(float) - nb)) / den
    v, _ = variancia.variancia_linearizada(z, x["upa"].to_numpy(), x["estrato"].to_numpy())
    return pd.DataFrame([{"estatistica": "ρ_liquido (renda da massa líquida B→N / média Negra)", "valor": r, "ep": float(np.sqrt(v)),
                          "ic_inf": r - b.Z95 * np.sqrt(v), "ic_sup": r + b.Z95 * np.sqrt(v)}])


def efeito_visita() -> pd.DataFrame:
    """EXPLORATÓRIO: % de cada raça por visita (18+), em todo o período e em 3 janelas. Se a parcela muda com a visita dentro
    do mesmo trimestre, os fluxos do painel acumulam um efeito de visita que os domicílios novos reiniciam, e a soma t não é
    deslocamento da população."""
    con = duckdb.connect()
    x = con.execute(f"""SELECT CASE WHEN m.ano = 2012 THEN '2012' WHEN m.ano BETWEEN 2018 AND 2019 THEN '2018–19'
             WHEN m.ano >= 2025 THEN '2025–26' ELSE 'outros' END AS periodo,
           CAST(m.V1016 AS INTEGER) AS visita, m.V2010 AS r, sum(m.V1028) AS w
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        WHERE m.V2009 >= 18 AND m.V2010 IN ('1','2','3','4','5') GROUP BY ALL""").df()
    t = x.pivot_table(index=["periodo", "visita"], columns="r", values="w", aggfunc="sum")
    tot = t.sum(axis=1)
    return pd.DataFrame({"pct_branca": 100 * t["1"] / tot, "pct_preta": 100 * t["2"] / tot, "pct_parda": 100 * t["4"] / tot}).reset_index()


def medir() -> None:
    d = _carrega()
    print("pares", len(d), flush=True)
    med = _medias_trimestre()
    dmat = pd.DataFrame({"r0": d["r0"].map(ROT), "r1": d["r1"].map(ROT), "ano": d["ano"], "w": d["w"]})
    bruto = dmat.groupby(["ano", "r0", "r1"], as_index=False)["w"].sum()
    bruto["pct_da_origem"] = 100 * bruto["w"] / bruto.groupby(["ano", "r0"])["w"].transform("sum")
    bruto.to_csv(b.SAIDA / "r8_f2_troca_bruta_ano.csv", index=False)
    tot = dmat.groupby(["r0", "r1"], as_index=False)["w"].sum()
    tot["pct_da_origem"] = 100 * tot["w"] / tot.groupby("r0")["w"].transform("sum")
    tot.to_csv(b.SAIDA / "r8_f2_troca_bruta_total.csv", index=False)

    p1_ambos = d["y0"].notna().to_numpy(bool) & d["y1"].notna().to_numpy(bool)
    linhas, anual = [], []
    for nome, de, para in (("B→N", ["1"], ["2", "4"]), ("B→Pr", ["1"], ["2"]), ("B→Pa", ["1"], ["4"]), ("Pa→Pr", ["4"], ["2"])):
        for univ, dom in (("adultos", None), ("P1 nos dois", p1_ambos)):
            t, ep, tx = _soma_liquida(d, de, para, dom)
            linhas.append({"fluxo_liquido": nome, "universo": univ, "t_acumulado_pp": t, "ep": ep, "ic_inf": t - b.Z95 * ep,
                           "ic_sup": t + b.Z95 * ep})
            x = tx.reset_index()
            x.columns = ["q", "taxa"]
            x["ano"], x["fluxo"], x["universo"] = x["q"] // 10, nome, univ
            anual.append(x)
    liq = pd.DataFrame(linhas)
    liq.to_csv(b.SAIDA / "r8_f2_troca_liquida.csv", index=False)
    pd.concat(anual).to_csv(b.SAIDA / "r8_f2_troca_liquida_trimestre.csv", index=False)
    faixas = []
    y0 = d["y0"].to_numpy(float)
    q = d["q"].to_numpy()
    fx = np.full(len(d), "fora de P1", dtype=object)
    for qq in np.unique(q):
        s = (q == qq) & np.isfinite(y0)
        c = np.quantile(y0[s], [0.25, 0.5, 0.75])
        i = np.flatnonzero(s)
        fx[i] = np.array(["Q1", "Q2", "Q3", "Q4"], dtype=object)[np.searchsorted(c, y0[i], side="left")]
    for f in ("Q1", "Q2", "Q3", "Q4", "fora de P1"):
        t, ep, _ = _soma_liquida(d, ["1"], ["2", "4"], fx == f)
        faixas.append({"faixa_renda_t": f, "t_B_para_N": t, "ep": ep})
    pd.DataFrame(faixas).to_csv(b.SAIDA / "r8_f2_troca_liquida_faixa.csv", index=False)
    rho = _rho(d, med)
    rho.to_csv(b.SAIDA / "r8_f2_troca_rho.csv", index=False)
    c = coorte()
    c.to_csv(b.SAIDA / "r8_f2_troca_coorte.csv", index=False)
    t_coorte = float(np.average(c.loc[c["coorte"] <= 1990, "dif_branca"], weights=c.loc[c["coorte"] <= 1990, "massa"]))

    m26, m12 = massa_p1(2026, 2), massa_p1(2012, 1)
    d26, d12 = b.micro(2026, 2), b.micro(2012, 1)
    r_row = rho[(rho.transicao == "B→N") & (rho.referencia == "destino")].iloc[0]
    rl = renda_liquida(d, med)
    rl.to_csv(b.SAIDA / "r8_f2_troca_rho_liquido.csv", index=False)
    ev = efeito_visita()
    ev.to_csv(b.SAIDA / "r8_f2_troca_efeito_visita.csv", index=False)
    tab = []
    tt = liq[(liq.fluxo_liquido == "B→N") & (liq.universo == "P1 nos dois")].iloc[0]
    cenarios = [(x, f"{x:g}") for x in (0, .5, 1, 1.5, 2, 2.5, 3)] + [
        (tt.t_acumulado_pp, "t medido"), (tt.ic_sup, "t medido, IC sup"), (-t_coorte, "t coorte")]
    for t, nome in cenarios:
        # direção 2026: quem volta de Negra para Branca; direção 2012: quem sai de Branca para Negra
        sel = {"ρ medido": (r_row.rho * m26["M_Negra"], r_row.rho * m12["M_Negra"]),
               "ρ IC inf": (r_row.ic_inf * m26["M_Negra"], r_row.ic_inf * m12["M_Negra"]),
               "ρ IC sup": (r_row.ic_sup * m26["M_Negra"], r_row.ic_sup * m12["M_Negra"]),
               "aleatória (média da origem, Branca)": (m26["M_Branca"], m12["M_Branca"]),
               "mais pobres": (media_extrema(d26, "Negra", t, "base"), media_extrema(d12, "Branca", t, "base")),
               "mais ricos": (media_extrema(d26, "Negra", t, "topo"), media_extrema(d12, "Branca", t, "topo"))}
        for s, (ms26, ms12) in sel.items():
            h26 = hiato_cf(m26, t, ms26, "N→B")
            h12 = hiato_cf(m12, t, ms12, "B→N")
            tab.append({"cenario_t": nome, "t_pp": t, "selecao": s, "ms_2026": ms26, "ms_2012": ms12, "H_2026T2_com_class_2012": h26,
                        "queda_com_class_2012": b_h(m12) - h26, "H_2012T1_com_class_2026": h12, "queda_com_class_2026": h12 - b_h(m26)})
    pd.DataFrame(tab).to_csv(b.SAIDA / "r8_f2_limites_troca_selecao.csv", index=False)
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200, "display.max_colwidth", 60)
    print(rl.round(3).to_string())
    print(ev[ev.periodo != "outros"].round(2).to_string())
    print(liq.round(3).to_string())
    print(pd.DataFrame(faixas).round(3).to_string())
    print(rho.round(3).to_string())
    print("t_coorte (dif % Branca, 1950–1990)", round(t_coorte, 3))
    print(tot[tot.r0.isin(["B", "Pr", "Pa"])].round(3).to_string())
    print(pd.DataFrame(tab).drop(columns=["ms_2026", "ms_2012"]).round(2).to_string())


def b_h(m: dict) -> float:
    return 100 * (m["M_Branca"] / m["M_Negra"] - 1)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if modo in ("pares", "tudo"):
        gerar_pares()
    if modo in ("medir", "tudo"):
        medir()
