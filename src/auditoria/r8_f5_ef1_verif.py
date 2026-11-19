"""Rumo ao 8, Fase 5, EF1: verificação independente (regra 3; ficha EF1 §5).

(a) Níveis N_k, transições τ_k e ln-razões Branca/Negra de 2016 e 2025T3–2026T2 em DuckDB SQL direto do parquet, com
    os códigos brutos (VD3004 '1'…'7', V3002, V3003A/V3003), sem passar por `r8_f5_ef1.indicadores`. Tolerância 1e-9.
(b) Parcelas da partição 25–29 a partir dos mesmos totais SQL. Tolerância 1e-9.
(c) EP das 10 ln-razões confirmatórias por linearização reescrita linha a linha (pandas groupby por Estrato/UPA, estrato
    de UPA única centrado na média geral), contra o EP publicado (matriz de covariância dos totais). Tolerância 1e-6
    relativa.
(d) EP por pesos replicados do IBGE (200, `V1028001`…) contra Taylor em 2025T2, como a ficha pede (replicados
    baixados em 19/11/2026 pela decisão (b) do Desvio 41), e em 2026T2 (a 1ª rodada, mantida ao lado): razão em
    [0,9; 1,1], como na R8.1.1.

Uso:
    python -m src.auditoria.r8_f5_ef1_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f5_ef1 as EF
from src.auditoria.r8_f3_ppml import SAIDA
from src.ingestion import extrator_pnadc as ext
from src.processing.agregacoes_pnadc import PARQUET_GLOB

LINHAS: list[dict] = []
TOL_P, TOL_EP = 1e-9, 1e-6
GRUPO = "CASE WHEN V2010 = '1' THEN 'Branca' WHEN V2010 IN ('2','4') THEN 'Negra' END"
# condições escritas de novo a partir do dicionário (VD3004: 3 = fund. completo, 5 = médio completo, 6 = sup. incompl.,
# 7 = sup. completo; V3003A 08 graduação, 09–11 pós; V3003 07 graduação, 08–09 pós)
VD = "CAST(VD3004 AS VARCHAR)"
SUPF = ("(V3002 = '1' AND ((V3003A IS NOT NULL AND V3003A IN ('08','09','10','11')) OR "
        "(V3003A IS NULL AND V3003 IN ('07','08','09'))))")
COND = {
    "c0": "TRUE", "c1": f"{VD} IN ('3','4','5','6','7')", "c2": f"{VD} IN ('5','6','7')",
    "c3": f"({VD} IN ('6','7') OR ({VD} = '5' AND {SUPF}))", "c4": f"{VD} = '7'",
    "freq": "V3002 = '1'", "p_den": f"{VD} IN ('3','4')", "p_num": f"{VD} IN ('3','4') AND V3002 = '1'",
}
ELOS = {"T0": ("6–14", 6, 14, "freq", "c0"), "τ1": ("16", 16, 16, "c1", "c0"), "τ2": ("19", 19, 19, "c2", "c1"),
        "τ3": ("18–24", 18, 24, "c3", "c2"), "τ4": ("25–29", 25, 29, "c4", "c3"), "P": ("15–17", 15, 17, "p_num", "p_den")}
NIV = {"N1 EF completo aos 16": (16, 16, "c1"), "N2 EM completo aos 19": (19, 19, "c2"),
       "N3 ingressou no superior, 18–24": (18, 24, "c3"), "N4 superior completo aos 25–29": (25, 29, "c4")}


def registrar(item: str, pub: float, ind: float, tol: float, tipo: str = "absoluta") -> None:
    dif = abs(pub - ind) if tipo == "absoluta" else abs(pub - ind) / max(abs(ind), 1e-300)
    LINHAS.append({"item": item, "publicado": pub, "independente": ind, "diferenca": dif, "tolerancia": tol,
                   "tipo": tipo, "passa": bool(dif <= tol)})


def filtro(tris) -> str:
    return " OR ".join(f"(ano = {a} AND trimestre = {t})" for a, t in tris)


def soma_sql(tris, lo: int, hi: int, cond: str) -> dict[str, float]:
    r = duckdb.sql(f"""
        SELECT {GRUPO} AS g, SUM(V1028) AS s FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
        WHERE ({filtro(tris)}) AND V2009 BETWEEN {lo} AND {hi} AND V2010 IN ('1','2','4') AND V2007 IN ('1','2')
              AND ({cond})
        GROUP BY 1""").df()
    return dict(zip(r["g"], r["s"]))


def verif_pontos(tab: pd.DataFrame, part: pd.DataFrame) -> None:
    for jan in EF.CONFIRMATORIAS:
        tris = EF.JANELAS[jan]
        t = tab[tab["janela"] == jan]
        for nome, (lo, hi, c) in NIV.items():
            num, den = soma_sql(tris, lo, hi, COND[c]), soma_sql(tris, lo, hi, "TRUE")
            for g in ("Branca", "Negra"):
                pub = float(t[(t["medida"] == nome) & (t["comparacao"] == g)]["estimativa"].iloc[0])
                registrar(f"EF1 {jan} {nome} {g} (%)", pub, 100 * num[g] / den[g], TOL_P)
        for k, (f, lo, hi, cn, cd) in ELOS.items():
            num, den = soma_sql(tris, lo, hi, COND[cn]), soma_sql(tris, lo, hi, COND[cd])
            linha = t[(t["tipo"] == "elo no tempo") & (t["elo_id"] == k)]
            for g in ("Branca", "Negra"):
                pub = float(linha[linha["comparacao"] == g]["estimativa"].iloc[0])
                registrar(f"EF1 {jan} {k} {g} (%)", pub, 100 * num[g] / den[g], TOL_P)
            lr = np.log(num["Branca"] / den["Branca"]) - np.log(num["Negra"] / den["Negra"])
            pub = float(linha[linha["comparacao"] == "Branca / Negra"]["estimativa"].iloc[0])
            registrar(f"EF1 {jan} {k} ln(τ_B/τ_N)", pub, float(lr), TOL_P)
        # partição 25–29
        s = {c: soma_sql(tris, 25, 29, COND[c]) for c in ("c0", "c1", "c2", "c3", "c4")}
        L = {k: np.log(s[a]["Branca"] / s[b]["Branca"]) - np.log(s[a]["Negra"] / s[b]["Negra"])
             for k, a, b in (("τ1", "c1", "c0"), ("τ2", "c2", "c1"), ("τ3", "c3", "c2"), ("τ4", "c4", "c3"))}
        tot = sum(L.values())
        p = part[(part["janela"] == jan) & (part["rival"] == "Negra") & (part["faixa"] == "25–29") &
                 (part["def_ingresso"] == "c3")]
        for k in L:
            registrar(f"EF1 {jan} parcela {k} (25–29)", float(p[p["elo"] == k]["parcela"].iloc[0]), L[k] / tot, TOL_P)


def micro_sql(tris, lo: int, hi: int, extra: str = "") -> pd.DataFrame:
    cols = ", ".join(f"({v})::BOOLEAN AS {k}" for k, v in COND.items())
    return duckdb.sql(f"""
        SELECT ano, trimestre, UPA, Estrato, V1008, V1014, V2003, V1028, V2009, {GRUPO} AS g, {cols}
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
        WHERE ({filtro(tris)}) AND V2009 BETWEEN {lo} AND {hi} AND V2010 IN ('1','2','4','5') AND V2007 IN ('1','2')
        {extra}""").df()


def ep_linha_a_linha(m: pd.DataFrame, lo: int, hi: int, cn: str, cd: str) -> float:
    """Linearização reescrita: z_i da ln-razão, totais por (Estrato, UPA), Σ_h n_h/(n_h−1) Σ (t_hj − t̄_h)²."""
    w = m["V1028"].to_numpy(float)
    a = (m["V2009"] >= lo).to_numpy() & (m["V2009"] <= hi).to_numpy()
    z = np.zeros(len(m))
    for g, sinal in (("Branca", 1.0), ("Negra", -1.0)):
        dg = a & (m["g"] == g).to_numpy()
        for c, s2 in ((cn, 1.0), (cd, -1.0)):
            mk = dg & m[c].to_numpy(bool)
            z += sinal * s2 * np.where(mk, w, 0.0) / w[mk].sum()
    t = pd.DataFrame({"h": m["Estrato"].astype(str), "j": m["UPA"].astype(str), "z": z}).groupby(["h", "j"])["z"].sum()
    t = t.reset_index()
    nh = t.groupby("h")["z"].transform("size")
    mh = t.groupby("h")["z"].transform("mean")
    dev = np.where(nh > 1, t["z"] - mh, t["z"] - t["z"].mean())
    f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
    return float(np.sqrt(np.sum(f * dev ** 2)))


def verif_ep(tab: pd.DataFrame) -> pd.DataFrame:
    """Mesmo universo de linhas do EF1 (6–34, Branca/Preta/Parda/Indígena): o conjunto de UPAs por estrato entra em
    n_h e na média das UPAs únicas. A diferença com o universo 15–29 sem Indígena fica registrada à parte."""
    sens = []
    for jan in EF.CONFIRMATORIAS:
        m = micro_sql(EF.JANELAS[jan], 6, 34)
        m_estreito = m[(m["V2009"] >= 15) & (m["V2009"] <= 29) & m["g"].notna()].reset_index(drop=True)
        t = tab[(tab["janela"] == jan) & (tab["tipo"] == "elo no tempo") & (tab["comparacao"] == "Branca / Negra")]
        for k in EF.FAMILIA_ELOS:
            f, lo, hi, cn, cd = ELOS[k]
            pub = float(t[t["elo_id"] == k]["ep"].iloc[0])
            ind = ep_linha_a_linha(m, lo, hi, cn, cd)
            registrar(f"EF1 {jan} {k} EP ln-razão (Taylor reescrito)", pub, ind, TOL_EP, "relativa")
            est = ep_linha_a_linha(m_estreito, lo, hi, cn, cd)
            sens.append({"janela": jan, "elo": k, "ep_universo_6_34": ind, "ep_universo_15_29_sem_indigena": est,
                         "dif_relativa": abs(est - ind) / ind})
        del m, m_estreito
    return pd.DataFrame(sens)


def verif_replicados(ano: int, tri: int) -> pd.DataFrame:
    tris = [(ano, tri)]
    rep_glob = (ext.OUTPUT_DIR_REPLICADOS / f"ano={ano}" / f"trimestre={tri}" / "*.parquet").as_posix()
    m = micro_sql(tris, 15, 29)
    r = duckdb.sql(f"SELECT * FROM read_parquet('{rep_glob}')").df()
    x = m.merge(r.rename(columns={"V1028": "V1028_zip"}), on=ext.CHAVES_LIGACAO, how="left", validate="1:1")
    assert x["V1028_zip"].notna().all() and np.allclose(x["V1028"], x["V1028_zip"], rtol=1e-12, atol=0)
    W = x[["V1028"] + ext.PESOS_REPLICADOS].to_numpy(float)
    R = len(ext.PESOS_REPLICADOS)
    # Taylor do Hub (mesmo código do EF1) no trimestre único, idades 15–29
    mm = EF.micro(tris, 6, 34)
    tt = EF.totais_janela(mm)
    out = []
    itens = {k: ELOS[k] for k in EF.FAMILIA_ELOS} | {"N4": ("25–29", 25, 29, "c4", "c0")}
    for k, (f, lo, hi, cn, cd) in itens.items():
        a = (x["V2009"] >= lo).to_numpy() & (x["V2009"] <= hi).to_numpy()
        lnT = {}
        for g in ("Branca", "Negra"):
            for c in (cn, cd):
                mk = (a & (x["g"] == g).to_numpy() & x[c].to_numpy(bool)).astype(float)
                lnT[(g, c)] = np.log(mk @ W)
        th = lnT[("Branca", cn)] - lnT[("Branca", cd)] - lnT[("Negra", cn)] + lnT[("Negra", cd)]
        ep_rep = float(np.sqrt(np.sum((th[1:] - th[0]) ** 2) / (R - 1)))
        lr, ep_t = tt.comb({("Branca", f, cn): 1, ("Branca", f, cd): -1, ("Negra", f, cn): -1, ("Negra", f, cd): 1})
        registrar(f"EF1 {ano}T{tri} {k} ln(τ_B/τ_N): ponto replicados (r = 0) × Hub", lr, float(th[0]), TOL_P)
        out.append({"trimestre": f"{ano}T{tri}", "elo": k, "ln_razao": lr, "ep_taylor": ep_t, "ep_replicados": ep_rep, "razao": ep_rep / ep_t,
                    "dentro_10pct": bool(0.9 <= ep_rep / ep_t <= 1.1)})
    return pd.DataFrame(out)


def main() -> None:
    tab = pd.read_csv(SAIDA / "r8_f5_ef1_niveis_elos.csv")
    part = pd.read_csv(SAIDA / "r8_f5_ef1_particao.csv")
    verif_pontos(tab, part)
    verif_ep(tab).to_csv(SAIDA / "r8_f5_ef1_ep_universo.csv", index=False)
    rep = pd.concat([verif_replicados(2025, 2), verif_replicados(2026, 2)], ignore_index=True)
    rep.to_csv(SAIDA / "r8_f5_ef1_replicados.csv", index=False)
    v = pd.DataFrame(LINHAS)
    v.to_csv(SAIDA / "r8_f5_ef1_verif.csv", index=False)
    print(f"verificações: {int(v['passa'].sum())} de {len(v)}; máx. dif. pontual "
          f"{v[v['tolerancia'] == TOL_P]['diferenca'].max():.2e}; máx. dif. EP (rel.) "
          f"{v[v['tolerancia'] == TOL_EP]['diferenca'].max():.2e}")
    print(v[~v["passa"]].to_string())
    print(rep.to_string())


if __name__ == "__main__":
    main()
