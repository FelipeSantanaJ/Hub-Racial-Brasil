"""Fase 6 (Rumo ao 8): SA1 — mortalidade por raça padronizada por idade e sexo (SIM × Censo 2022).

Leituras fixadas na §13 da ficha (commit 8a97535) antes de rodar. Saídas em docs/auditoria/r8_f6_sa1_*.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa1
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.inference import variancia

RAIZ = Path(__file__).resolve().parents[2]
EXT = RAIZ / "data" / "raw" / "externos"
SIM = (EXT / "datasus" / "sim" / "parquet_f6").as_posix() + "/sim_{ano}.parquet"
SIDRA = EXT / "sidra_9606_censo2022_uf_cor_sexo_quinquenal.json"
PNADC = (RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet").as_posix() + "/ano={ano}/trimestre=*/*.parquet"
SAIDA = RAIZ / "docs" / "auditoria"
COMPLETUDE = SAIDA / "r8_f6_q_completude.csv"
PREFIXO = "r8_f6_sa1"
Z95 = 1.959963984540054
FATOR_EMD = 2.80
MIN_OBITOS = 20
UFS = ["11", "12", "13", "14", "15", "16", "17", "21", "22", "23", "24", "25", "26", "27", "28", "29", "31", "32",
       "33", "35", "41", "42", "43", "50", "51", "52", "53"]
SIGLA = dict(zip(UFS, ["RO", "AC", "AM", "RR", "PA", "AP", "TO", "MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA",
                       "MG", "ES", "RJ", "SP", "PR", "SC", "RS", "MS", "MT", "GO", "DF"]))
RACAS = {"Branca": ("1",), "Preta": ("2",), "Parda": ("4",), "Negra": ("2", "4"), "Indigena": ("5",)}
SIDRA_RACA = {"Branca": "Branca", "Preta": "Preta", "Parda": "Parda", "Indígena": "Indigena"}
GRUPOS = {"todas": None, "circulatorias": ("I00", "I99"), "neoplasias": ("C00", "D48"), "externas": ("V01", "Y98"),
          "infecciosas": ("A00", "B99"), "respiratorias": ("J00", "J99"), "endocrinas": ("E00", "E90")}
MAL_DEFINIDAS = ("R00", "R99")
N_IDADE = 17  # 0–4 … 75–79, 80+


def out(nome: str) -> Path:
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# dados
# ===================================================================================================== #
def obitos(anos) -> pd.DataFrame:
    """Óbitos por ano × UF × grupo de idade × sexo × código de raça × capítulo (3 caracteres)."""
    arqs = str([SIM.format(ano=a) for a in anos])
    duckdb.sql(f"""
    create or replace temp view sa1_sim as
    select cast(substr(DTOBITO, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf, trim(SEXO) sexo,
           coalesce(trim(RACACOR), '') rc, substr(CAUSABAS, 1, 3) cb,
           case when length(trim(IDADE)) = 3 and substr(trim(IDADE), 1, 1) in ('0','1','2','3') then 0
                when try_cast(IDADE as int) between 400 and 499 then try_cast(IDADE as int) - 400
                when try_cast(IDADE as int) between 500 and 599 then 100 + try_cast(IDADE as int) - 500
           end idade
    from read_parquet({arqs})""")
    return duckdb.sql("""
    select ano, uf, sexo, rc, cb, least(cast(floor(idade / 5) as int), 16) a, idade is null idade_ign, count(*) n
    from sa1_sim group by all""").df()


def descartes(d: pd.DataFrame) -> pd.DataFrame:
    uf_fora = ~d["uf"].isin(UFS)
    sexo_ign = ~d["sexo"].isin(["1", "2"])
    x = pd.DataFrame({"ano": d["ano"], "obitos": d["n"], "uf_invalida": d["n"] * uf_fora,
                      "idade_ignorada": d["n"] * d["idade_ign"], "sexo_ignorado": d["n"] * sexo_ign,
                      "validos": d["n"] * ~(uf_fora | d["idade_ign"] | sexo_ign)})
    return x.groupby("ano", as_index=False).sum()


def validos(d: pd.DataFrame) -> pd.DataFrame:
    v = d[d["uf"].isin(UFS) & ~d["idade_ign"] & d["sexo"].isin(["1", "2"])].copy()
    v["a"] = v["a"].astype(int)
    return v


def no_grupo(d: pd.DataFrame, g: str) -> pd.Series:
    if GRUPOS[g] is None:
        return pd.Series(True, index=d.index)
    lo, hi = GRUPOS[g]
    return d["cb"].between(lo, hi)


def censo() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(pop UF × raça × a × s; pop Total UF × a × s) do Censo 2022 (universo)."""
    df = pd.DataFrame(json.loads(SIDRA.read_text(encoding="utf-8"))[1:])
    df["v"] = pd.to_numeric(df["V"], errors="coerce").fillna(0.0)
    df["sexo"] = df["D5N"].map({"Homens": "1", "Mulheres": "2"})
    ordem = list(dict.fromkeys(df["D6N"]))
    df["a"] = df["D6N"].map(lambda x: min(ordem.index(x), 16))
    uf = df[df["NC"] == "3"].rename(columns={"D1C": "uf"})
    tot = uf[uf["D4N"] == "Total"].groupby(["uf", "a", "sexo"], as_index=False)["v"].sum()
    r = uf[uf["D4N"].isin(SIDRA_RACA)].copy()
    r["raca"] = r["D4N"].map(SIDRA_RACA)
    pop = r.groupby(["uf", "raca", "a", "sexo"], as_index=False)["v"].sum()
    neg = pop[pop["raca"].isin(["Preta", "Parda"])].groupby(["uf", "a", "sexo"], as_index=False)["v"].sum()
    pop = pd.concat([pop, neg.assign(raca="Negra")], ignore_index=True)
    br = df[(df["NC"] == "1") & (df["D4N"] == "Total")]["v"].sum()
    assert abs(tot["v"].sum() - br) < 0.5, "soma das UFs ≠ Brasil"
    return pop, tot


def fora_sa0() -> dict[tuple[str, int], set[str]]:
    c = pd.read_csv(COMPLETUDE, dtype={"uf": str})
    c = c[(c["fonte"] == "SIM") & c["uf_acima_10"]]
    m: dict[tuple[str, int], set[str]] = {}
    for (rec, ano), g in c.groupby(["recorte", "ano"]):
        m[(rec, int(ano))] = set(g["uf"])
    return m


# ===================================================================================================== #
# taxas
# ===================================================================================================== #
CEL_AS = pd.MultiIndex.from_product([range(N_IDADE), ["1", "2"]], names=["a", "sexo"])


def cubo(d: pd.DataFrame, codigos, ufs, cel=("a", "sexo"), redistribuir=False) -> pd.Series:
    """Óbitos da raça (códigos) nas UFs, por célula. `redistribuir`: ignorados repartidos (sensibilidade ii)."""
    x = d[d["uf"].isin(ufs)]
    if not redistribuir:
        return x[x["rc"].isin(codigos)].groupby(list(cel))["n"].sum()
    k = ["uf", "a", "sexo"]
    conh = x[x["rc"].isin(["1", "2", "3", "4", "5"])]
    ign = x[~x["rc"].isin(["1", "2", "3", "4", "5"])].groupby(k)["n"].sum()
    tot_conh = conh.groupby(k)["n"].sum()
    alvo = conh[conh["rc"].isin(codigos)].groupby(k)["n"].sum().reindex(tot_conh.index, fill_value=0)
    extra = (ign.reindex(tot_conh.index, fill_value=0) * alvo / tot_conh).fillna(0.0)
    s = (alvo + extra).rename("n").reset_index()
    return s.groupby(list(cel))["n"].sum()


def taxa_padronizada(D: np.ndarray, P: np.ndarray, w: np.ndarray) -> dict:
    """TP por 100 mil (método direto), variância Poisson e IC de Fay–Feuer."""
    w = w / w.sum()
    r = np.divide(D, P, out=np.zeros_like(D, dtype=float), where=P > 0)
    y = float((w * r).sum())
    v = float((w ** 2 * np.divide(D, P ** 2, out=np.zeros_like(D, dtype=float), where=P > 0)).sum())
    wm = float(np.max(np.divide(w, P, out=np.zeros_like(w), where=P > 0)))
    lo = stats.gamma.ppf(0.025, y * y / v, scale=v / y) if y > 0 else 0.0
    hi = stats.gamma.ppf(0.975, (y + wm) ** 2 / (v + wm ** 2), scale=(v + wm ** 2) / (y + wm))
    return {"tp": 1e5 * y, "var_tp": 1e10 * v, "ic_inf": 1e5 * float(lo), "ic_sup": 1e5 * float(hi),
            "obitos": float(D.sum()), "pop": float(P.sum())}


def _wald(r: float, ep: float) -> dict:
    return {"razao": r, "ep_log": ep, "ic_inf": r * np.exp(-Z95 * ep), "ic_sup": r * np.exp(Z95 * ep),
            "p": float(2 * stats.norm.sf(abs(np.log(r) / ep)))}


def razao(a: dict, b: dict) -> dict:
    """Razão de TPs com delta do log."""
    return _wald(a["tp"] / b["tp"], float(np.sqrt(a["var_tp"] / a["tp"] ** 2 + b["var_tp"] / b["tp"] ** 2)))


def razao_bruta(d1: float, p1: float, d2: float, p2: float) -> dict:
    return _wald((d1 / p1) / (d2 / p2), float(np.sqrt(1 / d1 + 1 / d2)))


def comparar(d, pop, tot, g1, g2, ufs, estratos_uf: bool, idade_min_a=0, redistribuir=False, divisor=1.0) -> dict:
    """R_b e R_as (estratos_uf=False) ou R_asu (True) de g1 ÷ g2 nas UFs dadas."""
    cel = ["uf", "a", "sexo"] if estratos_uf else ["a", "sexo"]
    p = pop[pop["uf"].isin(ufs) & (pop["a"] >= idade_min_a)]
    P1 = p[p["raca"] == g1].groupby(cel)["v"].sum()
    P2 = p[p["raca"] == g2].groupby(cel)["v"].sum()
    t = tot[tot["uf"].isin(ufs) & (tot["a"] >= idade_min_a)]
    W = (t.groupby(cel)["v"].sum() if estratos_uf else
         tot[tot["a"] >= idade_min_a].groupby(cel)["v"].sum())  # R_as: estrutura do Brasil inteiro
    idx = W.index
    P1, P2 = P1.reindex(idx, fill_value=0.0), P2.reindex(idx, fill_value=0.0)
    dd = d[d["a"] >= idade_min_a]
    D1 = cubo(dd, RACAS[g1], ufs, cel, redistribuir).reindex(idx, fill_value=0.0) / divisor
    D2 = cubo(dd, RACAS[g2], ufs, cel, redistribuir).reindex(idx, fill_value=0.0) / divisor
    ok = (P1 > 0) & (P2 > 0)
    perdidos = float(D1[~ok].sum() + D2[~ok].sum())
    a1 = taxa_padronizada(D1[ok].to_numpy(float), P1[ok].to_numpy(float), W[ok].to_numpy(float))
    a2 = taxa_padronizada(D2[ok].to_numpy(float), P2[ok].to_numpy(float), W[ok].to_numpy(float))
    rb = razao_bruta(float(D1.sum()), float(P1.sum()), float(D2.sum()), float(P2.sum()))
    rp = razao(a1, a2)
    return {"tp1": a1, "tp2": a2, "r_b": rb, "r_p": rp, "estratos_fora": int((~ok).sum()),
            "obitos_em_estratos_fora": perdidos}


def regra(r_asu: dict, r_as: float, q: float) -> str:
    lo, hi = r_asu["ic_inf"], r_asu["ic_sup"]
    exclui = lo > 1 or hi < 1
    mesmo_lado = (r_asu["razao"] > 1) == (r_as > 1)
    if exclui and mesmo_lado and lo >= 0.95 and hi <= 1.05:  # Desvio 59 (c), decidido depois de ver o resultado
        return "persiste, dentro da margem de ±5%" if q < 0.05 else "indeterminado (FDR)"
    if exclui and mesmo_lado:
        return "persiste" if q < 0.05 else "indeterminado (FDR)"
    if lo >= 0.95 and hi <= 1.05:
        return "acompanha a composição"
    return "indeterminado"


def bh(p: np.ndarray) -> np.ndarray:
    n = len(p)
    o = np.argsort(p)
    q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1.0)


# ===================================================================================================== #
# blocos
# ===================================================================================================== #
def principal(v22, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for g in GRUPOS:
        dg = v22[no_grupo(v22, g)]
        excl = fora.get((g, 2022), set())
        ufs = [u for u in UFS if u not in excl]
        c_as = comparar(dg, pop, tot, "Negra", "Branca", ufs, False)
        c_asu = comparar(dg, pop, tot, "Negra", "Branca", ufs, True)
        lin = {"grupo": g, "ufs_fora_sa0": ",".join(SIGLA[u] for u in sorted(excl)) or "—",
               "obitos_negra": c_as["tp1"]["obitos"], "obitos_branca": c_as["tp2"]["obitos"],
               "tp_negra": c_as["tp1"]["tp"], "tp_negra_ic_inf": c_as["tp1"]["ic_inf"],
               "tp_negra_ic_sup": c_as["tp1"]["ic_sup"], "tp_branca": c_as["tp2"]["tp"],
               "tp_branca_ic_inf": c_as["tp2"]["ic_inf"], "tp_branca_ic_sup": c_as["tp2"]["ic_sup"],
               "r_b": c_as["r_b"]["razao"], "r_b_ic_inf": c_as["r_b"]["ic_inf"], "r_b_ic_sup": c_as["r_b"]["ic_sup"],
               "r_as": c_as["r_p"]["razao"], "r_as_ic_inf": c_as["r_p"]["ic_inf"],
               "r_as_ic_sup": c_as["r_p"]["ic_sup"],
               "r_asu": c_asu["r_p"]["razao"], "r_asu_ic_inf": c_asu["r_p"]["ic_inf"],
               "r_asu_ic_sup": c_asu["r_p"]["ic_sup"], "ep_log_r_asu": c_asu["r_p"]["ep_log"],
               "p_r_asu": c_asu["r_p"]["p"], "emd_log_r_asu": FATOR_EMD * c_asu["r_p"]["ep_log"],
               "estratos_fora_asu": c_asu["estratos_fora"], "obitos_estratos_fora_asu": c_asu["obitos_em_estratos_fora"],
               "lasu_sobre_lb": abs(np.log(c_asu["r_p"]["razao"])) / abs(np.log(c_as["r_b"]["razao"])),
               "troca_sinal_rb_ras": bool((c_as["r_b"]["razao"] > 1) != (c_as["r_p"]["razao"] > 1))}
        linhas.append(lin)
    df = pd.DataFrame(linhas)
    df["q_bh"] = bh(df["p_r_asu"].to_numpy())
    df["regra"] = [regra({"razao": r.r_asu, "ic_inf": r.r_asu_ic_inf, "ic_sup": r.r_asu_ic_sup}, r.r_as, r.q_bh)
                   for r in df.itertuples()]
    df["hipotese"] = np.select([(df["regra"] == "persiste") & (df["r_asu"] > 1),
                                (df["regra"] == "persiste") & (df["r_asu"] < 1),
                                df["regra"] == "acompanha a composição",
                                df["regra"].str.contains("margem")], ["H1", "H3", "H2", "nenhuma (Desvio 59)"],
                               "nenhuma (indeterminado)")
    return df


def por_raca(v22, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for g in GRUPOS:
        dg = v22[no_grupo(v22, g)]
        ufs = [u for u in UFS if u not in fora.get((g, 2022), set())]
        for r in ("Preta", "Parda", "Negra", "Indigena"):
            c = comparar(dg, pop, tot, r, "Branca", ufs, False)
            linhas.append({"grupo": g, "raca": r, "obitos": c["tp1"]["obitos"], "tp": c["tp1"]["tp"],
                           "tp_ic_inf": c["tp1"]["ic_inf"], "tp_ic_sup": c["tp1"]["ic_sup"],
                           "r_b": c["r_b"]["razao"], "r_as": c["r_p"]["razao"], "r_as_ic_inf": c["r_p"]["ic_inf"],
                           "r_as_ic_sup": c["r_p"]["ic_sup"]})
    return pd.DataFrame(linhas)


def mal_definidas(v22) -> pd.DataFrame:
    lo, hi = MAL_DEFINIDAS
    linhas = []
    for r, cod in list(RACAS.items()) + [("Ignorada", None)]:
        x = v22[~v22["rc"].isin(["1", "2", "3", "4", "5"])] if cod is None else v22[v22["rc"].isin(cod)]
        tot = x["n"].sum()
        linhas.append({"raca": r, "obitos": tot, "pct_mal_definidas": 100 * x.loc[x["cb"].between(lo, hi), "n"].sum() / tot})
    return pd.DataFrame(linhas)


def por_uf(v22, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for g in GRUPOS:
        dg = v22[no_grupo(v22, g)]
        excl = fora.get((g, 2022), set())
        for u in UFS:
            c = comparar(dg, pop, tot, "Negra", "Branca", [u], False)
            ign = dg[(dg["uf"] == u) & ~dg["rc"].isin(["1", "2", "3", "4", "5"])]["n"].sum()
            n_uf = dg[dg["uf"] == u]["n"].sum()
            pub = min(c["tp1"]["obitos"], c["tp2"]["obitos"]) >= MIN_OBITOS and u not in excl
            linhas.append({"grupo": g, "uf": u, "sigla": SIGLA[u], "fora_sa0": u in excl,
                           "pct_raca_ignorada": 100 * ign / n_uf if n_uf else np.nan,
                           "obitos_negra": c["tp1"]["obitos"], "obitos_branca": c["tp2"]["obitos"],
                           "tp_negra": c["tp1"]["tp"], "tp_branca": c["tp2"]["tp"],
                           "r_as": c["r_p"]["razao"], "r_as_ic_inf": c["r_p"]["ic_inf"],
                           "r_as_ic_sup": c["r_p"]["ic_sup"], "publicavel": bool(pub)})
    return pd.DataFrame(linhas)


def sensibilidades(v22, v_tri, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for g in GRUPOS:
        excl22 = fora.get((g, 2022), set())
        ufs22 = [u for u in UFS if u not in excl22]
        excl_tri = set().union(*(fora.get((g, a), set()) for a in (2022, 2023, 2024)))
        ufs_tri = [u for u in UFS if u not in excl_tri]
        dg = v22[no_grupo(v22, g)]
        dt = v_tri[no_grupo(v_tri, g)]
        casos = {
            "(i) óbitos 2022–2024 ÷ 3 × Censo": (dt, ufs_tri, {"divisor": 3.0}),
            "(ii) ignorados repartidos": (dg, ufs22, {"redistribuir": True}),
            "com UFs fora pela SA0": (dg, UFS, {}),
            "só 5 anos ou mais": (dg, ufs22, {"idade_min_a": 1}),
        }
        for nome, (dd, ufs, kw) in casos.items():
            a = comparar(dd, pop, tot, "Negra", "Branca", ufs, False, **kw)
            b = comparar(dd, pop, tot, "Negra", "Branca", ufs, True, **kw)
            linhas.append({"grupo": g, "sensibilidade": nome, "r_b": a["r_b"]["razao"], "r_as": a["r_p"]["razao"],
                           "r_asu": b["r_p"]["razao"], "r_asu_ic_inf": b["r_p"]["ic_inf"],
                           "r_asu_ic_sup": b["r_p"]["ic_sup"], "ep_log_r_asu": b["r_p"]["ep_log"],
                           "regra_sem_fdr": regra({"razao": b["r_p"]["razao"], "ic_inf": b["r_p"]["ic_inf"],
                                                   "ic_sup": b["r_p"]["ic_sup"]}, a["r_p"]["razao"], 0.0)})
    return pd.DataFrame(linhas)


# ------------------------------------------------------------------------------------------------- #
# série (iii): denominador PNADC
# ------------------------------------------------------------------------------------------------- #
def pnadc_ano(ano: int, ufs_fora: set[str]) -> tuple[pd.DataFrame, int]:
    excl = ",".join(f"'{u}'" for u in ufs_fora) or "''"
    q = duckdb.sql(f"""
    select count(distinct trimestre) k from read_parquet('{PNADC.format(ano=ano)}', hive_partitioning = 1)""").df()
    k = int(q["k"].iloc[0])
    df = duckdb.sql(f"""
    select Estrato estrato, UPA upa, case when V2010 = '1' then 'Branca' else 'Negra' end raca,
           least(cast(floor(V2009 / 5) as int), 16) a, V2007 sexo, sum(V1028) / {k} z
    from read_parquet('{PNADC.format(ano=ano)}', hive_partitioning = 1)
    where V2010 in ('1','2','4') and V2007 in ('1','2') and V2009 is not null and UF not in ({excl})
    group by all""").df()
    return df, k


def serie_pnadc(tot, recorte: str = "todas", filtro=None) -> pd.DataFrame:
    """Série (iii). `recorte`: chave da SA0/VI0 para as UFs fora; `filtro(d) -> máscara` restringe a causa (VI1)."""
    w = tot.groupby(["a", "sexo"])["v"].sum().reindex(CEL_AS).to_numpy(float)
    w = w / w.sum()
    fora = fora_sa0()
    linhas = []
    for ano in range(2015, 2025):
        excl = fora.get((recorte, ano), set())
        ufs = [u for u in UFS if u not in excl]
        d = validos(obitos([ano]))
        if filtro is not None:
            d = d[filtro(d)]
        m, k = pnadc_ano(ano, excl)
        m["col"] = m["raca"] + "|" + m["a"].astype(str) + "|" + m["sexo"]
        cols = [f"{r}|{a}|{s}" for r in ("Negra", "Branca") for a, s in CEL_AS]
        Zt = m.pivot_table(index=["estrato", "upa"], columns="col", values="z", aggfunc="sum",
                           fill_value=0.0).reindex(columns=cols, fill_value=0.0)
        est = Zt.index.get_level_values(0).to_numpy()
        upa = Zt.index.get_level_values(1).to_numpy()
        Z = Zt.to_numpy(float)
        P = Z.sum(axis=0)
        V, diag = variancia.variancia_linearizada(Z, upa, est)
        D = np.concatenate([cubo(d, RACAS[r], ufs).reindex(CEL_AS, fill_value=0.0).to_numpy(float)
                            for r in ("Negra", "Branca")])
        n34 = len(CEL_AS)
        tpN = float((w * D[:n34] / P[:n34]).sum())
        tpB = float((w * D[n34:] / P[n34:]).sum())
        grad = np.concatenate([-(w * D[:n34] / P[:n34] ** 2) / tpN, (w * D[n34:] / P[n34:] ** 2) / tpB])
        var_pop = float(grad @ V @ grad)
        var_poi = float((w ** 2 * D[:n34] / P[:n34] ** 2).sum()) / tpN ** 2 + \
            float((w ** 2 * D[n34:] / P[n34:] ** 2).sum()) / tpB ** 2
        r = tpN / tpB
        ep = float(np.sqrt(var_pop + var_poi))
        linhas.append({"ano": ano, "trimestres": k, "ufs_fora_sa0": ",".join(SIGLA[u] for u in sorted(excl)) or "—",
                       "tp_negra": 1e5 * tpN, "tp_branca": 1e5 * tpB, "r_as": r, "ep_log": ep,
                       "ep_log_poisson": float(np.sqrt(var_poi)), "ep_log_populacao": float(np.sqrt(var_pop)),
                       "ic_inf": r * np.exp(-Z95 * ep), "ic_sup": r * np.exp(Z95 * ep),
                       "pop_negra": float(P[:n34].sum()), "pop_branca": float(P[n34:].sum()),
                       "upas": diag.n_upas, "estratos": diag.n_estratos, "covid": ano in (2020, 2021)})
    s = pd.DataFrame(linhas)
    s.attrs["w"] = w
    return s


def main() -> None:
    pop, tot = censo()
    fora = fora_sa0()
    d_all = obitos([2022, 2023, 2024])
    descartes(d_all).to_csv(out("descartes.csv"), index=False)
    v = validos(d_all)
    v22 = v[v["ano"] == 2022]
    p = principal(v22, pop, tot, fora)
    p.to_csv(out("principal.csv"), index=False)
    por_raca(v22, pop, tot, fora).to_csv(out("por_raca.csv"), index=False)
    mal_definidas(v22).to_csv(out("mal_definidas.csv"), index=False)
    por_uf(v22, pop, tot, fora).to_csv(out("por_uf.csv"), index=False)
    sensibilidades(v22, v, pop, tot, fora).to_csv(out("sensibilidades.csv"), index=False)
    s = serie_pnadc(tot)
    s.to_csv(out("serie_pnadc.csv"), index=False)
    cols = ["grupo", "r_b", "r_as", "r_asu", "r_asu_ic_inf", "r_asu_ic_sup", "q_bh", "regra", "hipotese"]
    print(p[cols].to_string())
    print(s[["ano", "trimestres", "r_as", "ic_inf", "ic_sup"]].to_string())


if __name__ == "__main__":
    main()
