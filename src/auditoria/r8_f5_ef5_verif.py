"""Rumo ao 8, Fase 5, EF5: verificação independente (regra 3; ficha EF5 §5 e §13).

(a) R1(a) e R2: contagens, taxas e razões (nacional e por UF) em DuckDB SQL direto dos parquets e do JSON do SIDRA
    (lido pelo `read_json` do DuckDB, filtrado por código), sem passar por `r8_f5_ef5`. Tolerância 1e-9 relativa.
    (Contagens SIM/SINASC 2022 × TabNet: feitas em 696fd64, 648 células, 0 diferenças.)
(b) R1(b) e R1(c): proporções e médias por raça em SQL (1e-9); EP da diferença Negra − Branca por linearização
    reescrita (pandas groupby Estrato/UPA; estrato de UPA única centrado na média geral), 1e-6 relativa.
(c) R3 (janela principal): 8 proporções em SQL (1e-9); D e EP(D) por linearização analítica reescrita (1e-6 rel.).
(d) R4 (2025, π conjunta): τ por raça × terço em SQL com os limiares recalculados aqui (1e-9); bruta, dentro e W ÷ B
    recompostos; EP de W ÷ B por linearização analítica (1e-6 rel.; o publicado usa gradiente numérico).
(e) R2: correlação ponderada por fórmula própria × `statsmodels` WLS (r = sinal(β)·√R²), 1e-9.

Uso: python -X utf8 -m src.auditoria.r8_f5_ef5_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria import r8_f5_ef5 as EF
from src.auditoria.r8_f3_ppml import SAIDA
from src.processing.agregacoes_pnadc import PARQUET_GLOB

LINHAS: list[dict] = []
TOL_P, TOL_EP = 1e-9, 1e-6
NEGRA = "('2','4')"


def registrar(item: str, pub: float, ind: float, tol: float, tipo: str = "relativa") -> None:
    dif = abs(pub - ind) if tipo == "absoluta" else abs(pub - ind) / max(abs(ind), 1e-300)
    LINHAS.append({"item": item, "publicado": pub, "independente": ind, "diferenca": dif, "tolerancia": tol,
                   "tipo": tipo, "passa": bool(dif <= tol)})


def ep_taylor(z: np.ndarray, estrato, upa) -> float:
    t = pd.DataFrame({"h": pd.Series(estrato).astype(str).to_numpy(), "j": pd.Series(upa).astype(str).to_numpy(),
                      "z": z}).groupby(["h", "j"])["z"].sum().reset_index()
    nh = t.groupby("h")["z"].transform("size")
    mh = t.groupby("h")["z"].transform("mean")
    dev = np.where(nh > 1, t["z"] - mh, t["z"] - t["z"].mean())
    f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
    return float(np.sqrt(np.sum(f * dev ** 2)))


def lin_prop(y, d, w):
    """(proporção, variável linearizada) de Σ w y d / Σ w d."""
    T = np.sum(w[d])
    p = float(np.sum(w[d] * y[d]) / T)
    return p, np.where(d, w * (y - p), 0.0) / T


# ===================================================================================================== #
def censo_sql(filtro: str) -> pd.DataFrame:
    return duckdb.sql(f"""
        SELECT D1C AS uf, CASE WHEN D4N = 'Branca' THEN 'B' ELSE 'N' END AS g, SUM(TRY_CAST(V AS DOUBLE)) AS p
        FROM read_json('{EF.SIDRA_9606.as_posix()}', format = 'array')
        WHERE NC = '3' AND D4N IN ('Branca','Preta','Parda') AND {filtro}
        GROUP BY 1, 2""").df().pivot(index="uf", columns="g", values="p")


def verif_r1a_r2() -> None:
    # R1(a)
    pop = censo_sql("D5N = 'Mulheres' AND D6N = '15 a 19 anos'")
    nas = duckdb.sql(f"""
        SELECT substr(CODMUNRES,1,2) AS uf, SUM(CASE WHEN RACACORMAE = '1' THEN 1 ELSE 0 END) AS B,
               SUM(CASE WHEN RACACORMAE IN {NEGRA} THEN 1 ELSE 0 END) AS N
        FROM read_parquet('{EF.SINASC.format(ano=2022)}')
        WHERE IDADEMAE IN ('15','16','17','18','19') OR TRY_CAST(IDADEMAE AS INTEGER) BETWEEN 15 AND 19
        GROUP BY 1""").df().set_index("uf")
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r1a_uf.csv", dtype={"uf": str}).set_index("uf")
    ok = [u for u in pub.index if u not in EF.UF_FORA_SINASC]
    for u in ok:
        rz = (nas.loc[u, "N"] / pop.loc[u, "N"]) / (nas.loc[u, "B"] / pop.loc[u, "B"])
        registrar(f"R1(a) razão N÷B {EF.SIGLA[u]}", pub.loc[u, "razao"], rz, TOL_P)
    tn = 1000 * nas.loc[ok, "N"].sum() / pop.loc[ok, "N"].sum()
    tb = 1000 * nas.loc[ok, "B"].sum() / pop.loc[ok, "B"].sum()
    dec = pd.read_json(SAIDA / "r8_f5_ef5_decisao.json", typ="series")
    a = dec["R1"]["a"]
    registrar("R1(a) taxa Negra por mil (25 UFs)", a["taxa_negra_por_mil"], tn, TOL_P)
    registrar("R1(a) taxa Branca por mil (25 UFs)", a["taxa_branca_por_mil"], tb, TOL_P)
    registrar("R1(a) razão N÷B nacional", a["razao"], tn / tb, TOL_P)
    # R2
    pop = censo_sql("true")
    hom = duckdb.sql(f"""
        SELECT substr(CODMUNRES,1,2) AS uf, SUM(CASE WHEN RACACOR = '1' THEN 1 ELSE 0 END) AS B,
               SUM(CASE WHEN RACACOR IN {NEGRA} THEN 1 ELSE 0 END) AS N
        FROM read_parquet('{EF.SIM.format(ano=2022)}')
        WHERE IDADE >= '415' AND IDADE <= '429' AND length(IDADE) = 3
          AND (CAUSABAS[1:3] IN ('Y35','Y36') OR (CAUSABAS[1:1] = 'X' AND CAST(CAUSABAS[2:3] AS INTEGER) >= 85)
               OR (CAUSABAS[1:1] = 'Y' AND CAST(CAUSABAS[2:3] AS INTEGER) <= 9))
        GROUP BY 1""").df().set_index("uf")
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r2_uf.csv", dtype={"uf": str}).set_index("uf")
    for u in pub.index:
        registrar(f"R2 taxa Negra 100 mil {EF.SIGLA[u]}", pub.loc[u, "taxa_negra_100mil"],
                  1e5 * hom.loc[u, "N"] / pop.loc[u, "N"], TOL_P)
        if hom.loc[u, "B"] > 0:
            registrar(f"R2 razão N÷B {EF.SIGLA[u]}", pub.loc[u, "razao"],
                      (hom.loc[u, "N"] / pop.loc[u, "N"]) / (hom.loc[u, "B"] / pop.loc[u, "B"]), TOL_P)
    n = dec["R2"]["nacional"]
    tn, tb = 1e5 * hom["N"].sum() / pop["N"].sum(), 1e5 * hom["B"].sum() / pop["B"].sum()
    registrar("R2 taxa Negra nacional", n["taxa_negra_100mil"], tn, TOL_P)
    registrar("R2 taxa Branca nacional", n["taxa_branca_100mil"], tb, TOL_P)
    registrar("R2 razão N÷B nacional", n["razao"], tn / tb, TOL_P)
    # (e) correlações
    cor = pd.read_csv(SAIDA / "r8_f5_ef5_r2_correlacoes.csv")
    a = pub[pub["publicavel"] & pub["n2_publicavel"]]
    for i, (dfx, col) in enumerate(((a, "dif_b_n_pp"), (pub[pub["publicavel"]], "D_res_menos_aleatorio"))):
        X = sm.add_constant(dfx[col].to_numpy(float))
        f = sm.WLS(dfx["razao"].to_numpy(float), X, weights=dfx["pop_negra"].to_numpy(float)).fit()
        registrar(f"R2 correlação {i + 1} (WLS)", cor.loc[i, "r_ponderado"], np.sign(f.params[1]) * np.sqrt(f.rsquared),
                  TOL_P)


# ===================================================================================================== #
def verif_r1b_r1c() -> None:
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r1b.csv")
    l = pub[pub["papel"] == "principal"].iloc[0]
    m = duckdb.sql(f"""
        SELECT ano, Estrato, UPA, V1028 AS w, CASE WHEN V2010 = '1' THEN 'B' WHEN V2010 = '5' THEN 'I' ELSE 'N' END AS g,
               CASE WHEN V3034C IN ('06','07') THEN 1.0 ELSE 0.0 END AS y
        FROM read_parquet('{EF.REPO_ROOT.as_posix()}/data/raw/pnadc_f5/trimestre2/parquet/*/*.parquet',
                          hive_partitioning = 1)
        WHERE CAST(ano AS INTEGER) IN (2019, 2022, 2023, 2024, 2025) AND V2007 = '2' AND V2009 BETWEEN 15 AND 29
          AND V3002 = '2' AND COALESCE(TRY_CAST(VD3004 AS INTEGER), 0) < 5 AND V3034C IS NOT NULL
          AND V2010 IN ('1','2','4','5')""").df()  # mesmo universo de linhas do publicado (inclui Indígena)
    w, y = m["w"].to_numpy(float) / 5, m["y"].to_numpy(float)
    pb, zb = lin_prop(y, (m["g"] == "B").to_numpy(), w)
    pn, zn = lin_prop(y, (m["g"] == "N").to_numpy(), w)
    registrar("R1(b) Branca", l["branca"] / 100, pb, TOL_P)
    registrar("R1(b) Negra", l["negra"] / 100, pn, TOL_P)
    registrar("R1(b) EP dif.", l["ep_dif"] / 100, ep_taylor(zn - zb, m["Estrato"], m["UPA"]), TOL_EP)
    # R1(c) total
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r1c.csv")
    hs = " + ".join(f"COALESCE(TRY_CAST({v} AS DOUBLE), 0)" for v in EF.HORAS_V5)
    r = duckdb.sql(f"""
        SELECT CASE WHEN V2010 = '1' THEN 'B' ELSE 'N' END AS g, SUM(V1032 * ({hs})) / SUM(V1032) AS h,
               SUM(CASE WHEN V4117C = '1' OR V4119A = '1' OR V4120A = '1' OR V4121C = '1' THEN V1032 ELSE 0 END)
                 / SUM(V1032) AS f
        FROM read_parquet('{EF.V5_GLOB}', hive_partitioning = 1)
        WHERE ano = 2025 AND V2009 BETWEEN 14 AND 17 AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
          AND V4120A IS NOT NULL GROUP BY 1""").df().set_index("g")
    t = pub[pub["sexo"] == "Total"].set_index("indicador")
    registrar("R1(c) horas Negra", t.loc["horas semanais (todos)", "negra"], r.loc["N", "h"], TOL_P)
    registrar("R1(c) horas Branca", t.loc["horas semanais (todos)", "branca"], r.loc["B", "h"], TOL_P)
    registrar("R1(c) % fez Negra", t.loc["% fez afazeres/cuidados", "negra"] / 100, r.loc["N", "f"], TOL_P)


# ===================================================================================================== #
def verif_r3() -> None:
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r3.csv")
    pub = pub[pub["papel"] == "principal"].set_index("desfecho")
    m = duckdb.sql(f"""
        SELECT Estrato, UPA, V1028 AS w, CAST(V2009 AS INTEGER) AS idade, V1022 AS area,
               CASE WHEN V2010 = '1' THEN 'B' ELSE 'N' END AS g,
               COALESCE(TRY_CAST(VD3004 AS INTEGER), -1) AS ins, V3002 = '1' AND V3003A IN ('06','07','08','09','10','11')
                 AS freq_em
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
        WHERE ((ano = 2025 AND trimestre IN (3,4)) OR (ano = 2026 AND trimestre IN (1,2)))
          AND V2009 BETWEEN 15 AND 19 AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')""").df()
    w = m["w"].to_numpy(float)
    ins, idade = m["ins"].to_numpy(), m["idade"].to_numpy()
    fr = m["freq_em"].fillna(False).to_numpy(bool)
    desf = {"transição EF→EM (15–17)": ((ins >= 5) | fr, (idade <= 17) & (ins >= 3)),
            "N2 EM completo aos 19": (ins >= 5, idade == 19)}
    for dn, (y, den) in desf.items():
        z = np.zeros(len(m))
        ps = {}
        for g, a in (("B", "1"), ("N", "1"), ("B", "2"), ("N", "2")):
            d = den & (m["g"] == g).to_numpy() & (m["area"] == a).to_numpy()
            ps[(g, a)], zz = lin_prop(y.astype(float), d, w)
            sinal = (1 if g == "B" else -1) * (1 if a == "2" else -1)
            z += sinal * zz
        l = pub.loc[dn]
        for g, a, col in (("B", "1", "branca_urbana"), ("N", "1", "negra_urbana"), ("B", "2", "branca_rural"),
                          ("N", "2", "negra_rural")):
            registrar(f"R3 {dn} {col}", l[col] / 100, ps[(g, a)], TOL_P)
        D = (ps[("B", "2")] - ps[("N", "2")]) - (ps[("B", "1")] - ps[("N", "1")])
        registrar(f"R3 {dn} D", l["D_rural_menos_urbano"] / 100, D, TOL_P)
        registrar(f"R3 {dn} EP(D)", l["ep_D"] / 100, ep_taylor(z, m["Estrato"], m["UPA"]), TOL_EP)


# ===================================================================================================== #
def verif_r4() -> None:
    pub = pd.read_csv(SAIDA / "r8_f5_ef5_r4.csv")
    pub = pub[pub["papel"] == "principal"].set_index("elo")
    thr = duckdb.sql(f"""SELECT VD5008 AS x, V1032 AS w FROM read_parquet('{EF.V5_GLOB}', hive_partitioning = 1)
                         WHERE ano = 2025 AND VD5008 IS NOT NULL AND V2005 NOT IN ('17','18','19')
                         ORDER BY VD5008""").df()
    cw = thr["w"].cumsum().to_numpy()
    lim = [float(thr["x"].iloc[int(np.argmax(cw >= q * cw[-1]))]) for q in (1 / 3, 2 / 3)]
    m = duckdb.sql(f"""
        SELECT Estrato, UPA, V1032 AS w, CAST(V2009 AS INTEGER) AS idade, CASE WHEN V2010 = '1' THEN 'B' ELSE 'N' END
               AS g, COALESCE(TRY_CAST(VD3004 AS INTEGER), -1) AS ins, V3002 = '1' AND V3003A IN ('08','09','10','11')
               AS freq_sup, CASE WHEN VD5008 < {lim[0]} THEN 1 WHEN VD5008 < {lim[1]} THEN 2 ELSE 3 END AS t
        FROM read_parquet('{EF.V5_GLOB}', hive_partitioning = 1)
        WHERE ano = 2025 AND V2009 BETWEEN 16 AND 24 AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
          AND VD5008 IS NOT NULL""").df()
    w, ins, idade = m["w"].to_numpy(float), m["ins"].to_numpy(), m["idade"].to_numpy()
    fs = m["freq_sup"].fillna(False).to_numpy(bool)
    g, t = m["g"].to_numpy(), m["t"].to_numpy()
    elos = {"τ1 EF completo aos 16": (ins >= 3, idade == 16),
            "τ2 EM | EF, aos 19": (ins >= 5, (idade == 19) & (ins >= 3)),
            "τ3 ingresso | EM, 18–24": ((ins >= 6) | fs, (idade >= 18) & (ins >= 5))}
    for elo, (y, base) in elos.items():
        y = y.astype(float)
        l = pub.loc[elo]
        # bruta
        pB, zB = lin_prop(y, base & (g == "B"), w)
        pN, zN = lin_prop(y, base & (g == "N"), w)
        Bv, zBr = pB - pN, zB - zN
        # dentro
        Dtot = np.sum(w[base])
        W, zW = 0.0, np.zeros(len(m))
        for k in (1, 2, 3):
            pbk, zbk = lin_prop(y, base & (g == "B") & (t == k), w)
            pnk, znk = lin_prop(y, base & (g == "N") & (t == k), w)
            registrar(f"R4 {elo} τ Branca t{k}", l[f"tau_branca_t{k}"] / 100, pbk, TOL_P)
            registrar(f"R4 {elo} τ Negra t{k}", l[f"tau_negra_t{k}"] / 100, pnk, TOL_P)
            pik = np.sum(w[base & (t == k)]) / Dtot
            zpi = np.where(base, w * ((t == k).astype(float) - pik), 0.0) / Dtot
            W += pik * (pbk - pnk)
            zW += pik * (zbk - znk) + (pbk - pnk) * zpi
        q = W / Bv
        zq = (zW - q * zBr) / Bv
        registrar(f"R4 {elo} bruta", l["bruta_pp"] / 100, Bv, TOL_P)
        registrar(f"R4 {elo} dentro", l["dentro_pp"] / 100, W, TOL_P)
        registrar(f"R4 {elo} W÷B", l["razao_W_B"], q, TOL_P)
        registrar(f"R4 {elo} EP(W÷B)", l["ep_razao"], ep_taylor(zq, m["Estrato"], m["UPA"]), TOL_EP)


def main() -> None:
    verif_r1a_r2()
    verif_r1b_r1c()
    verif_r3()
    verif_r4()
    df = pd.DataFrame(LINHAS)
    df.to_csv(SAIDA / "r8_f5_ef5_verificacao.csv", index=False, encoding="utf-8")
    print(f"{int(df['passa'].sum())} de {len(df)} passam")
    print(df[~df["passa"]].to_string())


if __name__ == "__main__":
    main()
