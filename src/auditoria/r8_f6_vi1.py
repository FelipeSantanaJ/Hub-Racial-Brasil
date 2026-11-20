"""Fase 6 (Rumo ao 8): VI1 — homicídio por raça, idade e UF (SIM × Censo 2022); óbitos registrados como intervenção
legal (Y35).

Leituras fixadas na §13 da ficha (commit 6c9b426) antes de rodar. Reaproveita a SA1 (leitura do SIM, Censo, taxa
padronizada, razões, BH, série PNADC). Saídas em docs/auditoria/r8_f6_vi1_*.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_vi1
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria import r8_f6_sa1 as sa1

SAIDA = sa1.SAIDA
PREFIXO = "r8_f6_vi1"
UFS, SIGLA = sa1.UFS, sa1.SIGLA
PESO_INDET = SAIDA / "r8_f6_q_vi0_peso_indeterminada.csv"
EF5 = SAIDA / "r8_f5_ef5_decisao.json"
REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
FAIXAS = {"0-14": (0, 2), "15-29": (3, 5), "30-49": (6, 9), "50+": (10, 16)}
REGRAS = {"homicidio": ("homicidio", None), "homicidio 15-29": ("homicidio 15-29", (3, 5))}


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


def hom(d: pd.DataFrame) -> pd.Series:
    cb = d["cb"]
    return cb.between("X85", "X99") | cb.between("Y00", "Y09") | cb.isin(["Y35", "Y36"])


def indet(d: pd.DataFrame) -> pd.Series:
    return d["cb"].between("Y10", "Y34")


def y35(d: pd.DataFrame) -> pd.Series:
    return d["cb"] == "Y35"


def faixa(d, pop, tot, lim):
    """Restringe óbitos, população e pesos aos grupos quinquenais [lo, hi]."""
    if lim is None:
        return d, pop, tot
    lo, hi = lim
    return (d[d["a"].between(lo, hi)], pop[pop["a"].between(lo, hi)], tot[tot["a"].between(lo, hi)])


def ic_poisson(n: float) -> tuple[float, float]:
    lo = stats.chi2.ppf(0.025, 2 * n) / 2 if n > 0 else 0.0
    return float(lo), float(stats.chi2.ppf(0.975, 2 * n + 2) / 2)


def regra(r: dict, lim: dict, q: float) -> str:
    exclui = r["ic_inf"] > 1 or r["ic_sup"] < 1
    mesmo_lado = (r["ic_inf"] > 1 and lim["ic_inf"] > 1) or (r["ic_sup"] < 1 and lim["ic_sup"] < 1)
    if exclui and mesmo_lado:
        return "persiste" if q < 0.05 else "indeterminado (FDR)"
    if r["ic_inf"] >= 0.95 and r["ic_sup"] <= 1.05:
        return "acompanha a composição"
    return "indeterminado"


def hipotese(regra_: str, r: dict, lim: dict) -> str:
    if regra_ == "persiste":
        return "H1" if r["razao"] > 1 else "nenhuma (R_asu < 1)"
    if regra_ == "acompanha a composição":
        return "H2"
    lado_r = 1 if r["ic_inf"] > 1 else (-1 if r["ic_sup"] < 1 else 0)
    lado_l = 1 if lim["ic_inf"] > 1 else (-1 if lim["ic_sup"] < 1 else 0)
    return "H3" if lado_r != lado_l else "nenhuma (indeterminado)"


# ===================================================================================================== #
# blocos
# ===================================================================================================== #
def principal(v22, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for nome, (rec, lim) in REGRAS.items():
        dd, pp, tt = faixa(v22, pop, tot, lim)
        excl = fora.get((rec, 2022), set())
        ufs = [u for u in UFS if u not in excl]
        h, hl = dd[hom(dd)], dd[hom(dd) | indet(dd)]
        c_as = sa1.comparar(h, pp, tt, "Negra", "Branca", ufs, False)
        c_asu = sa1.comparar(h, pp, tt, "Negra", "Branca", ufs, True)
        l_as = sa1.comparar(hl, pp, tt, "Negra", "Branca", ufs, False)
        l_asu = sa1.comparar(hl, pp, tt, "Negra", "Branca", ufs, True)
        n_tot = dd[hom(dd) & dd["uf"].isin(ufs)]["n"].sum()
        n_ign = dd[hom(dd) & dd["uf"].isin(ufs) & ~dd["rc"].isin(["1", "2", "3", "4", "5"])]["n"].sum()
        n_ind = dd[indet(dd) & dd["uf"].isin(ufs)]["n"].sum()
        linhas.append({
            "regra_id": nome, "ufs_fora_vi0": ",".join(SIGLA[u] for u in sorted(excl)) or "—",
            "pct_cor_ignorada": 100 * n_ign / n_tot, "peso_indeterminada_pct": 100 * n_ind / (n_tot + n_ind),
            "obitos_negra": c_as["tp1"]["obitos"], "obitos_branca": c_as["tp2"]["obitos"],
            "tp_negra": c_as["tp1"]["tp"], "tp_negra_ic_inf": c_as["tp1"]["ic_inf"],
            "tp_negra_ic_sup": c_as["tp1"]["ic_sup"], "tp_branca": c_as["tp2"]["tp"],
            "tp_branca_ic_inf": c_as["tp2"]["ic_inf"], "tp_branca_ic_sup": c_as["tp2"]["ic_sup"],
            "r_b": c_as["r_b"]["razao"], "r_b_ic_inf": c_as["r_b"]["ic_inf"], "r_b_ic_sup": c_as["r_b"]["ic_sup"],
            "r_as": c_as["r_p"]["razao"], "r_as_ic_inf": c_as["r_p"]["ic_inf"], "r_as_ic_sup": c_as["r_p"]["ic_sup"],
            "r_asu": c_asu["r_p"]["razao"], "r_asu_ic_inf": c_asu["r_p"]["ic_inf"],
            "r_asu_ic_sup": c_asu["r_p"]["ic_sup"], "ep_log_r_asu": c_asu["r_p"]["ep_log"], "p_r_asu": c_asu["r_p"]["p"],
            "emd_log_r_asu": sa1.FATOR_EMD * c_asu["r_p"]["ep_log"],
            "estratos_fora_asu": c_asu["estratos_fora"], "obitos_estratos_fora_asu": c_asu["obitos_em_estratos_fora"],
            "lim_r_b": l_as["r_b"]["razao"], "lim_r_as": l_as["r_p"]["razao"], "lim_r_asu": l_asu["r_p"]["razao"],
            "lim_r_asu_ic_inf": l_asu["r_p"]["ic_inf"], "lim_r_asu_ic_sup": l_asu["r_p"]["ic_sup"],
            "lim_tp_negra": l_as["tp1"]["tp"], "lim_tp_branca": l_as["tp2"]["tp"]})
    df = pd.DataFrame(linhas)
    df["q_bh"] = sa1.bh(df["p_r_asu"].to_numpy())
    regs, hips = [], []
    for r in df.itertuples():
        a = {"razao": r.r_asu, "ic_inf": r.r_asu_ic_inf, "ic_sup": r.r_asu_ic_sup}
        b = {"razao": r.lim_r_asu, "ic_inf": r.lim_r_asu_ic_inf, "ic_sup": r.lim_r_asu_ic_sup}
        regs.append(regra(a, b, r.q_bh))
        hips.append(hipotese(regs[-1], a, b))
    df["regra"], df["hipotese"] = regs, hips
    return df


def por_raca(v22, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for nome, (rec, lim) in REGRAS.items():
        dd, pp, tt = faixa(v22, pop, tot, lim)
        ufs = [u for u in UFS if u not in fora.get((rec, 2022), set())]
        h = dd[hom(dd)]
        for r in ("Preta", "Parda", "Negra", "Indigena", "Branca"):
            c = sa1.comparar(h, pp, tt, r, "Branca", ufs, False)
            linhas.append({"regra_id": nome, "raca": r, "obitos": c["tp1"]["obitos"], "tp": c["tp1"]["tp"],
                           "tp_ic_inf": c["tp1"]["ic_inf"], "tp_ic_sup": c["tp1"]["ic_sup"],
                           "r_b": c["r_b"]["razao"], "r_as": c["r_p"]["razao"], "r_as_ic_inf": c["r_p"]["ic_inf"],
                           "r_as_ic_sup": c["r_p"]["ic_sup"], "publicavel": bool(c["tp1"]["obitos"] >= sa1.MIN_OBITOS)})
    return pd.DataFrame(linhas)


def por_faixa_sexo(v22, pop, tot, fora) -> pd.DataFrame:
    """Faixas descritivas (padronizadas por idade quinquenal × sexo dentro da faixa) e por sexo (descritivo)."""
    ufs = [u for u in UFS if u not in fora.get(("homicidio", 2022), set())]
    linhas = []
    for fx, lim in FAIXAS.items():
        for sx in ("ambos", "1", "2"):
            dd, pp, tt = faixa(v22, pop, tot, lim)
            if sx != "ambos":
                dd, pp, tt = dd[dd["sexo"] == sx], pp[pp["sexo"] == sx], tt[tt["sexo"] == sx]
            c = sa1.comparar(dd[hom(dd)], pp, tt, "Negra", "Branca", ufs, False)
            linhas.append({"faixa": fx, "sexo": {"ambos": "ambos", "1": "homens", "2": "mulheres"}[sx],
                           "obitos_negra": c["tp1"]["obitos"], "obitos_branca": c["tp2"]["obitos"],
                           "tp_negra": c["tp1"]["tp"], "tp_branca": c["tp2"]["tp"], "r_as": c["r_p"]["razao"],
                           "r_as_ic_inf": c["r_p"]["ic_inf"], "r_as_ic_sup": c["r_p"]["ic_sup"],
                           "publicavel": bool(min(c["tp1"]["obitos"], c["tp2"]["obitos"]) >= sa1.MIN_OBITOS)})
    return pd.DataFrame(linhas)


def por_uf(v22, pop, tot, fora) -> pd.DataFrame:
    peso = pd.read_csv(PESO_INDET, dtype={"uf": str})
    peso = peso[peso["ano"] == 2022].set_index("uf")
    excl = fora.get(("homicidio", 2022), set())
    linhas = []
    for u in UFS:
        du = v22[v22["uf"] == u]
        c = sa1.comparar(du[hom(du)], pop, tot, "Negra", "Branca", [u], False)
        cl = sa1.comparar(du[hom(du) | indet(du)], pop, tot, "Negra", "Branca", [u], False)
        n_h = du[hom(du)]["n"].sum()
        ign = du[hom(du) & ~du["rc"].isin(["1", "2", "3", "4", "5"])]["n"].sum()
        pub = min(c["tp1"]["obitos"], c["tp2"]["obitos"]) >= sa1.MIN_OBITOS and u not in excl
        linhas.append({"uf": u, "sigla": SIGLA[u], "fora_vi0": u in excl, "pct_cor_ignorada": 100 * ign / n_h,
                       "peso_indeterminada_pct": 100 * float(peso.loc[u, "peso_indet"]),
                       "peso_acima_20": bool(peso.loc[u, "acima_20"]),
                       "obitos_negra": c["tp1"]["obitos"], "obitos_branca": c["tp2"]["obitos"],
                       "tp_negra": c["tp1"]["tp"], "tp_branca": c["tp2"]["tp"],
                       "r_as": c["r_p"]["razao"], "r_as_ic_inf": c["r_p"]["ic_inf"], "r_as_ic_sup": c["r_p"]["ic_sup"],
                       "lim_r_as": cl["r_p"]["razao"], "lim_r_as_ic_inf": cl["r_p"]["ic_inf"],
                       "lim_r_as_ic_sup": cl["r_p"]["ic_sup"], "publicavel": bool(pub)})
    return pd.DataFrame(linhas)


def sensibilidade_trienio(v, pop, tot, fora) -> pd.DataFrame:
    linhas = []
    for nome, (rec, lim) in REGRAS.items():
        excl = set().union(*(fora.get((rec, a), set()) for a in (2022, 2023, 2024)))
        ufs = [u for u in UFS if u not in excl]
        dd, pp, tt = faixa(v, pop, tot, lim)
        for rot, msk in (("homicídio", hom), ("+ 100% dos Y10–Y34", lambda d: hom(d) | indet(d))):
            a = sa1.comparar(dd[msk(dd)], pp, tt, "Negra", "Branca", ufs, False, divisor=3.0)
            b = sa1.comparar(dd[msk(dd)], pp, tt, "Negra", "Branca", ufs, True, divisor=3.0)
            linhas.append({"regra_id": nome, "numerador": rot, "ufs_fora_vi0": ",".join(SIGLA[u] for u in sorted(excl))
                           or "—", "r_b": a["r_b"]["razao"], "r_as": a["r_p"]["razao"], "r_asu": b["r_p"]["razao"],
                           "r_asu_ic_inf": b["r_p"]["ic_inf"], "r_asu_ic_sup": b["r_p"]["ic_sup"]})
    return pd.DataFrame(linhas)


def y35_taxas(v, pop, fora) -> pd.DataFrame:
    excl = set().union(*(fora.get(("intervencao legal Y35", a), set()) for a in (2022, 2023, 2024)))
    x = v[y35(v) & v["ano"].between(2022, 2024) & ~v["uf"].isin(excl)]
    p = pop[~pop["uf"].isin(excl)]
    linhas = []
    for reg_cod, reg_nome in [(None, "Brasil")] + list(REGIAO.items()):
        xr = x if reg_cod is None else x[x["uf"].str[0] == reg_cod]
        pr = p if reg_cod is None else p[p["uf"].str[0] == reg_cod]
        for r in ("Branca", "Preta", "Parda", "Negra", "Indigena"):
            n = float(xr[xr["rc"].isin(sa1.RACAS[r])]["n"].sum())
            pp = float(pr[pr["raca"] == r]["v"].sum())
            lo, hi = ic_poisson(n)
            pub = n >= sa1.MIN_OBITOS and (reg_cod is None or r != "Indigena")
            linhas.append({"regiao": reg_nome, "raca": r, "obitos_2022_2024": n, "pop_censo2022": pp,
                           "taxa_anual_100mil": 1e5 * n / 3 / pp, "ic_inf": 1e5 * lo / 3 / pp,
                           "ic_sup": 1e5 * hi / 3 / pp, "publicavel": bool(pub),
                           "ufs_fora_vi0": ",".join(SIGLA[u] for u in sorted(excl)) or "—"})
    df = pd.DataFrame(linhas)
    rz = []
    for reg_nome, g in df.groupby("regiao", sort=False):
        g = g.set_index("raca")
        rb = sa1.razao_bruta(g.loc["Negra", "obitos_2022_2024"], g.loc["Negra", "pop_censo2022"],
                             g.loc["Branca", "obitos_2022_2024"], g.loc["Branca", "pop_censo2022"]) \
            if min(g.loc["Negra", "obitos_2022_2024"], g.loc["Branca", "obitos_2022_2024"]) > 0 else \
            {"razao": np.nan, "ic_inf": np.nan, "ic_sup": np.nan}
        rz.append({"regiao": reg_nome, "r_b_negra_branca": rb["razao"], "r_b_ic_inf": rb["ic_inf"],
                   "r_b_ic_sup": rb["ic_sup"]})
    return df.merge(pd.DataFrame(rz), on="regiao")


def y35_serie(d_raw) -> pd.DataFrame:
    """Contagens 2015–2024 de todos os registros Y35 (UF válida), por cor."""
    x = d_raw[y35(d_raw) & d_raw["uf"].isin(UFS)]
    cods = {"branca": ["1"], "preta": ["2"], "parda": ["4"], "negra": ["2", "4"], "indigena": ["5"], "amarela": ["3"]}
    linhas = []
    for ano, g in x.groupby("ano"):
        lin = {"ano": ano, **{k: int(g[g["rc"].isin(c)]["n"].sum()) for k, c in cods.items()}}
        lin["ignorada"] = int(g[~g["rc"].isin(["1", "2", "3", "4", "5"])]["n"].sum())
        lin["total"] = int(g["n"].sum())
        linhas.append(lin)
    return pd.DataFrame(linhas)


def ancora_ef5(d22_raw, pop) -> dict:
    """Taxa bruta 15–29, universo do EF5 (UF válida, idade 15–29, sexo qualquer) e com sexo conhecido."""
    x = d22_raw[d22_raw["uf"].isin(UFS) & ~d22_raw["idade_ign"] & d22_raw["a"].between(3, 5)]
    x = x[hom(x)]
    p = pop[pop["a"].between(3, 5)]
    res = {}
    for univ, xx in (("ef5", x), ("sexo_conhecido", x[x["sexo"].isin(["1", "2"])])):
        for r in ("Negra", "Branca"):
            n = float(xx[xx["rc"].isin(sa1.RACAS[r])]["n"].sum())
            pp = float(p[p["raca"] == r]["v"].sum())
            res[f"{univ}_obitos_{r.lower()}"] = n
            res[f"{univ}_pop_{r.lower()}"] = pp
            res[f"{univ}_taxa_{r.lower()}"] = 1e5 * n / pp
    ef5 = json.loads(EF5.read_text(encoding="utf-8"))["R2"]["nacional"]
    res["ef5_publicado_taxa_negra"] = ef5["taxa_negra_100mil"]
    res["ef5_publicado_taxa_branca"] = ef5["taxa_branca_100mil"]
    return res


def main() -> None:
    pop, tot = sa1.censo()
    fora = sa1.fora_sa0()
    d_all = sa1.obitos(range(2015, 2025))
    sa1.descartes(d_all[hom(d_all)]).to_csv(out("descartes.csv"), index=False)
    v = sa1.validos(d_all[d_all["ano"].between(2022, 2024)])
    v22 = v[v["ano"] == 2022]
    p = principal(v22, pop, tot, fora)
    p.to_csv(out("principal.csv"), index=False)
    por_raca(v22, pop, tot, fora).to_csv(out("por_raca.csv"), index=False)
    por_faixa_sexo(v22, pop, tot, fora).to_csv(out("faixas.csv"), index=False)
    por_uf(v22, pop, tot, fora).to_csv(out("por_uf.csv"), index=False)
    sensibilidade_trienio(v, pop, tot, fora).to_csv(out("sens_trienio.csv"), index=False)
    y35_taxas(v, pop, fora).to_csv(out("y35_taxas.csv"), index=False)
    y35_serie(d_all).to_csv(out("y35_serie.csv"), index=False)
    anc = ancora_ef5(d_all[d_all["ano"] == 2022], pop)
    out("ancora_ef5.json").write_text(json.dumps(anc, indent=1, ensure_ascii=False), encoding="utf-8")
    s = sa1.serie_pnadc(tot, recorte="homicidio", filtro=hom)
    s.to_csv(out("serie_pnadc.csv"), index=False)
    cols = ["regra_id", "r_b", "r_as", "r_asu", "r_asu_ic_inf", "r_asu_ic_sup", "lim_r_asu", "lim_r_asu_ic_inf",
            "lim_r_asu_ic_sup", "q_bh", "regra", "hipotese"]
    print(p[cols].to_string())
    print(json.dumps(anc, indent=1))
    print(s[["ano", "r_as", "ic_inf", "ic_sup"]].to_string())


if __name__ == "__main__":
    main()
