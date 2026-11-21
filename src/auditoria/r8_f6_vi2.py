"""Fase 6 (Rumo ao 8): VI2 — homicídio de jovens 15–29 por raça dentro do nível de escolaridade (SIM 2022–2024 ×
Censo 2022, amostra pública); ligação descritiva com o EF5 R2.

Leituras fixadas na §13 da ficha (commit b9579dd) antes de rodar; Desvios 68 (a) e 69 (a). Reaproveita a SA1/VI1
(caminhos, UFs, exclusão da VI0, definição de homicídio). Saídas em docs/auditoria/r8_f6_vi2_*.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_vi2
"""
from __future__ import annotations

import json
import zipfile

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f6_sa1 as sa1

SAIDA = sa1.SAIDA
PREFIXO = "r8_f6_vi2"
CENSO = sa1.RAIZ / "data" / "raw" / "externos" / "censo_2022" / "microdados"
UFS, SIGLA = sa1.UFS, sa1.SIGLA
ANOS = (2022, 2023, 2024)
NIVEIS = ["L1", "L2", "L3"]
NOME_NIVEL = {"L1": "até fundamental incompleto", "L2": "fundamental completo a médio completo",
              "L3": "superior incompleto ou completo"}
ESC_NIVEL = {"1": "L1", "2": "L1", "3": "L1", "4": "L2", "5": "L3"}
P0760_NIVEL = {"1": "L1", "2": "L1", "3": "L2", "4": "L2", "5": "L2", "6": "L3", "7": "L3"}
RACAS = ["Negra", "Branca"]
RC = {"1": "Branca", "2": "Negra", "4": "Negra"}
P0210 = {"1": "Branca", "2": "Negra", "4": "Negra"}
A_15_29 = (3, 4, 5)
P0180_A = {"04": 3, "05": 4, "06": 5}
CENARIOS = ["principal", "limite_baixo", "limite_alto"]
B_REP, SEMENTE = 500, 20261120
MIN_OBITOS = sa1.MIN_OBITOS
Z = sa1.Z95
ESC_LIMIAR = 30.0


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# numerador
# ===================================================================================================== #
def ufs_fora() -> set[str]:
    fora = sa1.fora_sa0()
    return set().union(*(fora.get(("homicidio 15-29", a), set()) for a in ANOS))


def obitos() -> pd.DataFrame:
    """Homicídios 15–29, 2022–2024, por ano × UF × raça (N/B/outra) × grupo quinquenal × código ESC."""
    arqs = str([sa1.SIM.format(ano=a) for a in ANOS])
    return duckdb.sql(f"""
    with x as (
      select cast(substr(DTOBITO, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf, trim(SEXO) sexo,
             coalesce(trim(RACACOR), '') rc, substr(CAUSABAS, 1, 3) cb, coalesce(trim(ESC), '') esc,
             try_cast(IDADE as int) idade
      from read_parquet({arqs}))
    select ano, uf, sexo, rc, esc, cast(floor((idade - 400) / 5) as int) a, count(*) n
    from x
    where idade between 415 and 429
      and (cb between 'X85' and 'X99' or cb between 'Y00' and 'Y09' or cb in ('Y35', 'Y36'))
    group by all""").df()


def cubo_obitos(d: pd.DataFrame, fora: set[str]) -> tuple[dict[str, pd.DataFrame], dict]:
    """Óbitos por raça × nível × a nos 3 cenários (Desvio 68 (a)), e contagens de controle."""
    v = d[d["uf"].isin(UFS) & d["sexo"].isin(["1", "2"]) & ~d["uf"].isin(fora)].copy()
    ctrl = {"obitos_15_29_total": int(d["n"].sum()),
            "excluidos_uf_ou_sexo": int(d[~(d["uf"].isin(UFS) & d["sexo"].isin(["1", "2"]))]["n"].sum()),
            "excluidos_uf_fora_vi0": int(d[d["uf"].isin(fora) & d["sexo"].isin(["1", "2"])]["n"].sum()),
            "cor_ignorada_ou_outra": int(v[~v["rc"].isin(RC)]["n"].sum())}
    v = v[v["rc"].isin(RC)]
    v["raca"] = v["rc"].map(RC)
    v["nivel"] = v["esc"].map(ESC_NIVEL).fillna("IGN")
    ctrl["obitos_validos_cor_conhecida"] = int(v["n"].sum())
    ctrl["esc_ignorada_pct"] = 100 * v[v["nivel"] == "IGN"]["n"].sum() / v["n"].sum()
    ctrl["esc_ignorada_pct_por_raca"] = {r: 100 * v[(v["raca"] == r) & (v["nivel"] == "IGN")]["n"].sum()
                                         / v[v["raca"] == r]["n"].sum() for r in RACAS}
    ctrl["esc_ignorada_pct_por_ano"] = {int(a): 100 * g[g["nivel"] == "IGN"]["n"].sum() / g["n"].sum()
                                        for a, g in v.groupby("ano")}
    k = ["raca", "uf", "a"]
    t = v.pivot_table(index=k, columns="nivel", values="n", aggfunc="sum", fill_value=0)
    for c in NIVEIS + ["IGN"]:
        if c not in t:
            t[c] = 0
    conh = t[NIVEIS].sum(axis=1)
    prop = t[NIVEIS].div(conh.where(conh > 0), axis=0)
    # fallback: raça × a no Brasil
    nac = t[NIVEIS].groupby(level=["raca", "a"]).sum()
    nac = nac.div(nac.sum(axis=1), axis=0)
    sem = conh == 0
    ctrl["celulas_sem_conhecido"] = int((sem & (t["IGN"] > 0)).sum())
    ctrl["ignorados_em_celulas_sem_conhecido"] = int(t.loc[sem, "IGN"].sum())
    for idx in t.index[sem]:
        prop.loc[idx] = nac.loc[(idx[0], idx[2])].to_numpy()
    cen = {"principal": t[NIVEIS] + prop.mul(t["IGN"], axis=0),
           "limite_baixo": t[NIVEIS].assign(L1=t["L1"] + t["IGN"]),
           "limite_alto": t[NIVEIS].assign(L3=t["L3"] + t["IGN"])}
    res = {}
    for c, m in cen.items():
        s = m.groupby(level=["raca", "a"]).sum().stack().rename("obitos").reset_index().rename(columns={"level_2": "nivel"})
        s.columns = ["raca", "a", "nivel", "obitos"]
        s["obitos"] = s["obitos"] / 1.0
        res[c] = s
        assert abs(s["obitos"].sum() - ctrl["obitos_validos_cor_conhecida"]) < 1e-6, c
    tot = v.groupby(["raca", "a"])["n"].sum().rename("obitos").reset_index()
    return res, {**ctrl, "_tot": tot}


# ===================================================================================================== #
# denominador
# ===================================================================================================== #
def censo(fora: set[str]):
    """Pessoas 15–29 Negra/Branca (com domicílio e estrato) e todos os domicílios (para o bootstrap)."""
    pess, doms = [], []
    ctrl = {"pessoas_15_29_nb": 0, "p0760_fora_1_7": 0, "pessoas_sem_domicilio": 0}
    for zp in sorted(CENSO.glob("*.zip")):
        uf = zp.name[:2]
        if uf in fora:
            continue
        z = zipfile.ZipFile(zp)
        nd = next(n for n in z.namelist() if n.startswith("Domicilios_"))
        npes = next(n for n in z.namelist() if n.startswith("Pessoas_"))
        d = pd.read_csv(z.open(nd), sep=";", usecols=["D0100", "D0140"], dtype=str)
        d = d.drop_duplicates("D0100")
        d["estr"] = uf + "_" + d["D0140"].fillna("").str.strip()
        p = pd.read_csv(z.open(npes), sep=";", usecols=["P0100", "P0110", "P0180", "P0210", "P0760"], dtype=str)
        p = p[p["P0180"].isin(P0180_A) & p["P0210"].isin(P0210)].copy()
        ctrl["pessoas_15_29_nb"] += len(p)
        p["nivel"] = p["P0760"].fillna("").str.strip().map(P0760_NIVEL)
        ctrl["p0760_fora_1_7"] += int(p["nivel"].isna().sum())
        p["nivel"] = p["nivel"].fillna("X")
        faltam = ~p["P0100"].isin(set(d["D0100"]))
        ctrl["pessoas_sem_domicilio"] += int(faltam.sum())
        if faltam.any():  # domicílio ausente vira domicílio próprio no estrato "sem situação" da UF
            extra = pd.DataFrame({"D0100": p.loc[faltam, "P0100"].unique()})
            extra["D0140"], extra["estr"] = "", uf + "_"
            d = pd.concat([d, extra], ignore_index=True)
        doms.append(pd.DataFrame({"chave": uf + "_" + d["D0100"], "estr": d["estr"]}))
        pess.append(pd.DataFrame({"chave": uf + "_" + p["P0100"], "w": p["P0110"].astype(float),
                                  "raca": p["P0210"].map(P0210), "a": p["P0180"].map(P0180_A),
                                  "nivel": p["nivel"], "uf": uf}))
        print(zp.name, len(p), flush=True)
    return pd.concat(pess, ignore_index=True), pd.concat(doms, ignore_index=True), ctrl


CELS = [(r, n, a) for r in RACAS for n in NIVEIS + ["X"] for a in A_15_29]


class Boot:
    """Totais ponderados por célula raça × nível × a, no ponto e em réplicas de domicílios dentro de UF × D0140."""

    def __init__(self, pess: pd.DataFrame, doms: pd.DataFrame):
        doms = doms.sort_values("estr", kind="stable").reset_index(drop=True)
        self.nd = len(doms)
        pos = pd.Series(np.arange(self.nd), index=doms["chave"].to_numpy())
        self.hh = pos.reindex(pess["chave"].to_numpy()).to_numpy()
        assert not np.isnan(self.hh.astype(float)).any()
        self.hh = self.hh.astype(np.int64)
        cel = {c: i for i, c in enumerate(CELS)}
        self.k = np.array([cel[c] for c in zip(pess["raca"], pess["nivel"], pess["a"])], dtype=np.int64)
        self.w = pess["w"].to_numpy(float)
        _, self.ini, self.n = np.unique(doms["estr"].to_numpy(), return_index=True, return_counts=True)

    def totais(self, mult: np.ndarray | None = None) -> np.ndarray:
        w = self.w if mult is None else self.w * mult[self.hh]
        return np.bincount(self.k, w, len(CELS))

    def replica(self, rng) -> np.ndarray:
        tam = np.repeat(self.n, self.n)
        base = np.repeat(self.ini, self.n)
        sorteio = base + (rng.random(self.nd) * tam).astype(np.int64)
        return np.bincount(sorteio, minlength=self.nd).astype(float)


def pop_df(tot: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame([{"raca": r, "nivel": n, "a": a, "pop": tot[i]} for i, (r, n, a) in enumerate(CELS)])


# ===================================================================================================== #
# estimativas
# ===================================================================================================== #
def lnpop(tot: np.ndarray) -> dict[str, float]:
    p = pop_df(tot)
    s = {}
    for r in RACAS:
        pr = p[p["raca"] == r]
        for n in NIVEIS:
            s[f"{r}|{n}"] = float(np.log(pr[pr["nivel"] == n]["pop"].sum()))
        s[f"{r}|bruta"] = float(np.log(pr["pop"].sum()))
    return s


def taxas(ob: pd.DataFrame, pop: pd.DataFrame, var_ln: dict[str, float], tot_ob: pd.DataFrame) -> list[dict]:
    """Taxas, razões e IC por nível (e bruta) num cenário. `pop` inclui o nível "X" (P0760 fora de 1–7), que só
    entra na bruta."""
    linhas = []
    grupos = [(n, ob[ob["nivel"] == n].groupby("raca")["obitos"].sum(),
               pop[pop["nivel"] == n].groupby("raca")["pop"].sum()) for n in NIVEIS]
    grupos.append(("bruta", tot_ob.groupby("raca")["obitos"].sum(), pop.groupby("raca")["pop"].sum()))
    for n, D, P in grupos:
        lin = {"nivel": n}
        for r in RACAS:
            d, p = float(D.get(r, 0.0)), float(P.get(r, 0.0))
            t = 1e5 * d / len(ANOS) / p
            ep = np.sqrt(1 / d + var_ln[f"{r}|{n}"]) if d > 0 else np.nan
            lin.update({f"obitos_{r.lower()}": d, f"pop_{r.lower()}": p, f"taxa_{r.lower()}": t,
                        f"taxa_{r.lower()}_ic_inf": t * np.exp(-Z * ep), f"taxa_{r.lower()}_ic_sup": t * np.exp(Z * ep)})
        dn, db = lin["obitos_negra"], lin["obitos_branca"]
        rz = lin["taxa_negra"] / lin["taxa_branca"]
        ep = float(np.sqrt(1 / dn + 1 / db + var_ln[f"dif|{n}"]))
        lin.update({"razao": rz, "ep_log": ep, "ep_log_poisson": float(np.sqrt(1 / dn + 1 / db)),
                    "var_ln_pop_dif": var_ln[f"dif|{n}"], "ic_inf": rz * np.exp(-Z * ep),
                    "ic_sup": rz * np.exp(Z * ep), "publicavel": bool(min(dn, db) >= MIN_OBITOS)})
        linhas.append(lin)
    return linhas


def padronizada(ob: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    """Descritivo (fora da regra): razão padronizada pelos 3 grupos quinquenais dentro do nível."""
    linhas = []
    for n in NIVEIS:
        o = ob[ob["nivel"] == n].pivot_table(index="a", columns="raca", values="obitos", aggfunc="sum")
        p = pop[pop["nivel"] == n].pivot_table(index="a", columns="raca", values="pop", aggfunc="sum")
        w = p[RACAS].sum(axis=1)
        w = w / w.sum()
        tp = {r: float(1e5 / len(ANOS) * (w * o[r] / p[r]).sum()) for r in RACAS}
        linhas.append({"nivel": n, "tp_negra": tp["Negra"], "tp_branca": tp["Branca"],
                       "razao_padronizada": tp["Negra"] / tp["Branca"]})
    return pd.DataFrame(linhas)


def regra(tab: pd.DataFrame) -> dict:
    t = tab[tab["nivel"].isin(NIVEIS)]
    princ = t[t["cenario"] == "principal"]
    suprimidos = princ[~princ["publicavel"]]["nivel"].tolist()
    por_nivel = {}
    for n in NIVEIS:
        x = t[t["nivel"] == n].set_index("cenario")
        por_nivel[n] = {c: bool(x.loc[c, "ic_inf"] > 1) for c in CENARIOS}
    if suprimidos:
        res, hip = "indeterminado (célula suprimida)", "nenhuma"
    elif all(all(v.values()) for v in por_nivel.values()):
        res, hip = "acima de 1 dentro de cada nível", "H1"
    else:
        res, hip = "não acima de 1 em algum nível", "H2"
    return {"regra": res, "hipotese": hip, "ic_inf_acima_de_1": por_nivel, "niveis_suprimidos": suprimidos}


def por_uf() -> pd.DataFrame:
    e = pd.read_csv(SAIDA / "r8_f5_ef5_r2_uf.csv", dtype={"uf": str})
    v = pd.read_csv(SAIDA / "r8_f6_vi1_por_uf.csv", dtype={"uf": str})
    e = e[["uf", "sigla", "taxa_negra_100mil", "taxa_branca_100mil", "razao", "razao_ic_inf", "razao_ic_sup",
           "publicavel"]].rename(columns={"taxa_negra_100mil": "ef5r2_taxa_negra", "taxa_branca_100mil":
                                          "ef5r2_taxa_branca", "razao": "ef5r2_razao", "razao_ic_inf":
                                          "ef5r2_razao_ic_inf", "razao_ic_sup": "ef5r2_razao_ic_sup",
                                          "publicavel": "ef5r2_publicavel"})
    v = v[["uf", "r_as", "r_as_ic_inf", "r_as_ic_sup", "publicavel", "fora_vi0"]].rename(
        columns={"r_as": "vi1_r_as", "r_as_ic_inf": "vi1_r_as_ic_inf", "r_as_ic_sup": "vi1_r_as_ic_sup",
                 "publicavel": "vi1_publicavel", "fora_vi0": "vi1_fora_vi0"})
    return e.merge(v, on="uf", how="outer")


def main() -> None:
    fora = ufs_fora()
    d = obitos()
    cen, ctrl = cubo_obitos(d, fora)
    tot_ob = ctrl.pop("_tot")
    pess, doms, cc = censo(fora)
    ctrl.update(cc)
    B = Boot(pess, doms)
    ponto = B.totais()
    pop = pop_df(ponto)
    pop_ok = pop[pop["nivel"] != "X"]
    rng = np.random.default_rng(SEMENTE)
    reps = []
    for b in range(B_REP):
        reps.append(lnpop(B.totais(B.replica(rng))))
        if b % 50 == 0:
            print("réplica", b, flush=True)
    R = pd.DataFrame(reps)
    for n in NIVEIS + ["bruta"]:
        R[f"dif|{n}"] = R[f"Negra|{n}"] - R[f"Branca|{n}"]
    R.to_csv(out("replicas_lnpop.csv"), index=False)
    var_ln = R.var(ddof=1).to_dict()
    tab = []
    for c in CENARIOS:
        for lin in taxas(cen[c], pop, var_ln, tot_ob):
            tab.append({"cenario": c, **lin})
    tab = pd.DataFrame(tab)
    tab.to_csv(out("taxas.csv"), index=False)
    padronizada(cen["principal"], pop_ok).to_csv(out("padronizada.csv"), index=False)
    pop.to_csv(out("pop.csv"), index=False)
    for c in CENARIOS:
        cen[c].assign(cenario=c).to_csv(out(f"obitos_{c}.csv"), index=False)
    por_uf().to_csv(out("por_uf.csv"), index=False)
    dec = regra(tab)
    esc_ok = ctrl["esc_ignorada_pct"] <= ESC_LIMIAR
    anc = json.loads((SAIDA / "r8_f6_vi1_ancora_ef5.json").read_text(encoding="utf-8"))
    dec.update({"esc_ignorada_abaixo_de_30": bool(esc_ok), "ufs_fora_vi0": sorted(SIGLA[u] for u in fora),
                "controle": ctrl, "ancora_ef5_r2": {k: anc[k] for k in ("ef5_taxa_negra", "ef5_taxa_branca",
                                                                         "ef5_publicado_taxa_negra",
                                                                         "ef5_publicado_taxa_branca")},
                "bootstrap": {"replicas": B_REP, "semente": SEMENTE, "domicilios": int(B.nd),
                              "estratos": int(len(B.n))}})
    if not esc_ok:
        dec["regra"], dec["hipotese"] = "Bloqueado (por dado)", "nenhuma"
    out("decisao.json").write_text(json.dumps(dec, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(tab[["cenario", "nivel", "obitos_negra", "obitos_branca", "taxa_negra", "taxa_branca", "razao", "ic_inf",
               "ic_sup", "publicavel"]].to_string())
    print(json.dumps({k: dec[k] for k in ("regra", "hipotese", "ic_inf_acima_de_1")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
