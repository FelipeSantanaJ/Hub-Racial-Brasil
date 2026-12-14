"""EF4 — Origem e território (Fase 5, Rumo ao 8). Ficha: `docs/studies/EF4/ficha.md` (seções 1–9, 12 e as leituras
da seção 13, fixadas antes de rodar; Desvios 46 e 47).

EF4.1 — PNAD 2014, Suplemento de Mobilidade (`src/ingestion/pnad2014_mobilidade.py`): diferença Branca − Negra de
médio completo, superior completo e anos de estudo aos 25–64, bruta (Δ0) e condicional pelos conjuntos aninhados
S1 (escolaridade dos pais aos 15) ⊂ S2 (+ ocupação) ⊂ S3 (+ UF e área aos 15) ⊂ S4 (+ idade e sexo). DFL (logit de
Pr(Branca | X), efeitos principais) e MQO; códigos "máximo dos dois" e "pai e mãe separados"; versões A (morava com ao
menos um aos 15) e B (todos, "não morava" como categoria). EP: Rao–Wu (200; estrato `V4617`, PSU `V4618`) para a DFL;
linearização para as brutas; cluster por PSU no MQO. Viés de corresidência atual (2014): Δ_S1 entre todos × entre
filhos (`V0402` = 3), nas idades do H1.

EF4.2 — PNADC Visita 5 (Desvio 47 (a)), 2016 e 2025: corresidentes, desfechos do H1, DFL e MQO com origem, décimo T4
da renda sem o jovem, UF, área, idade e sexo (desenho "iii" do EF2). Descritivo.

Δ em p.p. = Branca − Negra. Saídas em `docs/auditoria/r8_f5_ef4_*`.

Uso:
    python -m src.auditoria.r8_f5_ef4 [ef41|ef42|decisao]   (sem argumento: tudo)
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f3_ppml import SAIDA
from src.auditoria.r8_f5_ef2 import (B_RAO_WU, FATOR_EMD, SEMENTE, Z95, RaoWu, desenho, logit_irls, publicavel,
                                     razoes, upa_ids)
from src.ingestion.pnad2014_mobilidade import SAIDA as PARQUET_2014

PREFIXO = "r8_f5_ef4"
DESFECHOS = {"médio completo": "medio", "superior completo": "superior", "anos de estudo": "anos"}
REGRA = ["medio", "superior"]
VERSOES = {"A": "morava com ao menos um aos 15", "B": "todos (não morava = categoria)"}
CODIGOS = {"max": "máximo dos dois", "sep": "pai e mãe separados"}
S_SETS = ["S1", "S2", "S3", "S4"]
MIN_CELULA = 30
CORRES = {"medio": (19, 24), "superior": (25, 29)}  # idades do H1


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# PNAD 2014 — codificação (seção 13 da ficha)
# ===================================================================================================== #
def esc_um(c: pd.Series, k: pd.Series, s: pd.Series, morava: pd.Series) -> pd.Series:
    """Escolaridade de um dos pais em G1–G5; 'nm' se não morava com ele(a) aos 15."""
    c = pd.to_numeric(c, errors="coerce")
    conc = pd.to_numeric(k, errors="coerce").eq(1)
    s2 = pd.to_numeric(s, errors="coerce").eq(2)
    g = pd.Series(np.nan, index=c.index, dtype=float)
    g[c.isin([1, 2, 3, 11, 12])] = 1
    g[c.isin([4, 7]) & s2] = 1
    g[g.isna() & c.eq(4)] = 2
    g[g.isna() & c.isin([5, 7]) & ~conc] = 2
    g[g.isna() & c.isin([5, 7]) & conc] = 3
    g[g.isna() & c.isin([6, 8]) & ~conc] = 3
    g[g.isna() & c.isin([6, 8]) & conc] = 4
    g[g.isna() & c.eq(9) & ~conc] = 4
    g[g.isna() & (c.eq(9) & conc | c.eq(10))] = 5
    if (morava & g.isna()).any():
        raise ValueError(f"{int((morava & g.isna()).sum())} pais com quem morava sem grupo de escolaridade")
    return g.where(morava)


def ocup_um(trab: pd.Series, cod: pd.Series, morava: pd.Series) -> pd.Series:
    d1 = cod.fillna("").str[:1]
    gg = d1.map({"0": "GG0-2", "1": "GG0-2", "2": "GG0-2", "3": "GG3", "4": "GG4", "5": "GG5", "6": "GG6",
                 "7": "GG7-8", "8": "GG7-8", "9": "GG9"}).fillna("ignorada")
    o = gg.where(trab.eq("1"), "sem trabalho")
    return o.where(morava, "nm")


def micro_2014() -> pd.DataFrame:
    m = pd.read_parquet(PARQUET_2014)
    m = m[(m["V0305"] == "2") & (m["V32000"] == "01")].copy()
    m["idade"] = m["V8005"].astype(int)
    m["raca"] = m["V0404"].map({"2": "Branca", "4": "Preta", "8": "Parda", "0": "Indígena"})
    nivel = m["V4745"].astype(int)
    m = m[m["raca"].notna() & nivel.ne(8)].copy()
    nivel = m["V4745"].astype(int)
    m["medio"] = (nivel >= 5).astype(float)
    m["superior"] = (nivel == 7).astype(float)
    anos = pd.to_numeric(m["V4803"], errors="coerce")
    m["anos"] = (anos - 1).where(anos.between(1, 16))
    mp, mm = m["V32010"].eq("1"), m["V32024"].eq("1")
    m["morava_algum"] = mp | mm
    m["esc_pai"] = esc_um(m["V32012"], m["V32013"], m["V32014"], mp)
    m["esc_mae"] = esc_um(m["V32026"], m["V32027"], m["V32028"], mm)
    mx = m[["esc_pai", "esc_mae"]].max(axis=1)
    m["esc_max"] = mx.map(lambda v: f"G{int(v)}" if pd.notna(v) else "nenhum")
    for c in ("esc_pai", "esc_mae"):
        m[c] = m[c].map(lambda v: f"G{int(v)}" if pd.notna(v) else "nm")
    m["ocup_pai"] = ocup_um(m["V32015"], m["V32019"], mp)
    m["ocup_mae"] = ocup_um(m["V32029"], m["V32033"], mm)
    m["uf15"] = np.where(m["V32001"].eq("1"), m["UF"], m["V32002"].fillna("ign"))
    m["uf15"] = m["uf15"].replace({"98": "exterior"})
    m["area15"] = m["V32004"].fillna("ignorada")
    m["idade5"] = (m["idade"] // 5 * 5).astype(str)
    m["sexo"] = m["V0302"]
    m["filho"] = m["V0402"].eq("3")
    m["w"] = m["V32039"].astype(float)
    m["estrato"], m["upa"] = m["V4617"], m["V4618"]
    return m.reset_index(drop=True)


def colunas(codigo: str, s: str) -> list[str]:
    c = ["esc_max"] if codigo == "max" else ["esc_pai", "esc_mae"]
    if s in ("S2", "S3", "S4"):
        c += ["ocup_pai", "ocup_mae"]
    if s in ("S3", "S4"):
        c += ["uf15", "area15"]
    if s == "S4":
        c += ["idade5", "sexo"]
    return c


def matriz_bruta(d: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """Intercepto + dummies (drop_first) de cada coluna; pode ter colunas linearmente dependentes (Desvio 48)."""
    blocos = [np.ones((len(d), 1))]
    for c in cols:
        if d[c].nunique() > 1:
            blocos.append(pd.get_dummies(d[c].astype(str), drop_first=True, dtype=float).to_numpy())
    return np.column_stack(blocos)


def posto_completo(X: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    """Desvio 48 (a): remove colunas linearmente dependentes por QR com pivoteamento, antes do ajuste. O espaço de
    colunas (e, portanto, as probabilidades ajustadas e o estimando) não muda; a ordem original das colunas mantidas
    é preservada."""
    from scipy.linalg import qr
    _, R, piv = qr(X, mode="economic", pivoting=True)
    d = np.abs(np.diag(R))
    posto = int((d > tol * d[0]).sum())
    return X[:, np.sort(piv[:posto])]


def matriz(d: pd.DataFrame, cols: list[str]) -> np.ndarray:
    return posto_completo(matriz_bruta(d, cols))


def suporte(d: pd.DataFrame, codigo: str) -> np.ndarray:
    """Células de S1 com ≥ 30 brancos e ≥ 30 negros (n não ponderado)."""
    cel = d["esc_max"] if codigo == "max" else d["esc_pai"] + "|" + d["esc_mae"]
    b = d["raca"].eq("Branca")
    nb = b.groupby(cel).transform("sum")
    nn = (~b).groupby(cel).transform("sum")
    return ((nb >= MIN_CELULA) & (nn >= MIN_CELULA)).to_numpy()


# ===================================================================================================== #
# estimadores
# ===================================================================================================== #
def irls(X, y, w, beta0=None, tol=1e-10):
    try:
        return logit_irls(X, y, w, beta0, tol=tol)
    except np.linalg.LinAlgError:  # coluna sem peso numa réplica: pseudo-inversa
        beta = np.zeros(X.shape[1]) if beta0 is None else beta0.copy()
        for _ in range(100):
            p = 1 / (1 + np.exp(-np.clip(X @ beta, -35, 35)))
            H = (X * (w * p * (1 - p))[:, None]).T @ X
            passo = np.linalg.pinv(H) @ (X.T @ (w * (y - p)))
            beta += passo
            if np.max(np.abs(passo)) < tol:
                break
        return beta


def psi_dfl(X, branca, w, beta):
    p = 1 / (1 + np.exp(-np.clip(X @ beta, -35, 35)))
    PB = w[branca].sum() / w.sum()
    return (p / (1 - p)) * ((1 - PB) / PB)


def deltas(Y: np.ndarray, branca: np.ndarray, w: np.ndarray, psi: np.ndarray | None):
    """Δ = média Branca − média Negra (reponderada por psi se dado), por coluna de Y (NaN fora)."""
    res = []
    for j in range(Y.shape[1]):
        y = Y[:, j]
        ok = np.isfinite(y)
        b, n = ok & branca, ok & ~branca
        mb = np.sum(w[b] * y[b]) / w[b].sum()
        wn = w[n] * (psi[n] if psi is not None else 1.0)
        res.append(mb - np.sum(wn * y[n]) / wn.sum())
    return np.array(res)


def fit_sm(X, branca, w):
    wn = w / w.mean()
    f = sm.GLM(branca.astype(float), X, family=sm.families.Binomial(), freq_weights=wn).fit(tol=1e-13, maxiter=200)
    return np.asarray(f.params)


def mqo(X, branca, y, w, cluster):
    ok = np.isfinite(y)
    f = sm.WLS(y[ok], np.column_stack([X[ok], branca[ok].astype(float)]), weights=w[ok]).fit(
        cov_type="cluster", cov_kwds={"groups": cluster[ok]})
    return float(f.params[-1]), float(f.bse[-1])


def ic(est, ep):
    return est - Z95 * ep, est + Z95 * ep


def pval(est, ep):
    return float(2 * stats.norm.sf(abs(est / ep))) if ep > 0 else np.nan


# ===================================================================================================== #
# EF4.1
# ===================================================================================================== #
class Replicas:
    """Multiplicadores Rao–Wu de toda a amostra do suplemento (mesmas réplicas para todas as especificações)."""

    def __init__(self, m: pd.DataFrame):
        rw = RaoWu(m["estrato"].astype(str).to_numpy(), m["upa"].astype(str).to_numpy())
        rng = np.random.default_rng(SEMENTE)
        self.M = np.vstack([rw.mult(rng) for _ in range(B_RAO_WU)])


def bloco(d: pd.DataFrame, idx: np.ndarray, reps: Replicas, specs: list[tuple[str, list[str]]], ys: list[str],
          tag: dict, mqo_tambem: bool = True) -> tuple[list[dict], dict]:
    """Bruta (Taylor e Rao–Wu) e DFL por spec na subamostra idx; devolve linhas e réplicas por spec."""
    s = d.iloc[idx].reset_index(drop=True)
    w = s["w"].to_numpy(float)
    br = s["raca"].eq("Branca").to_numpy()
    Y = s[ys].to_numpy(float)
    up, est = upa_ids(s), s["estrato"].astype(str).to_numpy()
    cl = up
    Mloc = reps.M[:, idx]
    linhas, rep_out = [], {}
    # bruta
    R, V, nk = razoes([np.nan_to_num(Y[:, j]) for j in range(len(ys))] * 2,
                      [np.isfinite(Y[:, j]) & br for j in range(len(ys))] +
                      [np.isfinite(Y[:, j]) & ~br for j in range(len(ys))], w, up, est)
    k = len(ys)
    d0 = deltas(Y, br, w, None)
    rb = np.array([deltas(Y, br, w * Mloc[b], None) for b in range(B_RAO_WU)])
    rep_out["bruta"] = rb
    for j, yv in enumerate(ys):
        c = np.zeros(2 * k); c[j], c[k + j] = 1.0, -1.0
        ep_t = float(np.sqrt(max(c @ V @ c, 0.0)))
        ep_rw = float(np.sqrt(np.mean((rb[:, j] - d0[j]) ** 2)))
        esc = 1.0 if yv == "anos" else 100.0
        lo, hi = ic(d0[j], ep_t)
        linhas.append({**tag, "desfecho": yv, "spec": "Δ0", "estimador": "bruta", "n": int(np.isfinite(Y[:, j]).sum()),
                       "n_branca": int((np.isfinite(Y[:, j]) & br).sum()),
                       "n_negra": int((np.isfinite(Y[:, j]) & ~br).sum()),
                       "branca": esc * R[j], "negra": esc * R[k + j], "nk_branca": nk[j], "nk_negra": nk[k + j],
                       "delta": esc * d0[j], "ep": esc * ep_t, "ep_rao_wu": esc * ep_rw, "ic_inf": esc * lo,
                       "ic_sup": esc * hi, "emd": esc * FATOR_EMD * ep_t, "p": pval(d0[j], ep_t)})
    for nome, cols in specs:
        X = matriz(s, cols)
        beta = fit_sm(X, br, w)
        beta_np = irls(X, br.astype(float), w / w.mean(), tol=1e-13)
        psi = psi_dfl(X, br, w, beta)
        dd = deltas(Y, br, w, psi)
        dd_np = deltas(Y, br, w, psi_dfl(X, br, w, beta_np))
        lo_, hi_ = np.quantile(psi[~br], [0.01, 0.99])
        dd_tr = deltas(Y, br, w, np.clip(psi, lo_, hi_))
        rr = np.empty((B_RAO_WU, k))
        for b in range(B_RAO_WU):
            wb = w * Mloc[b]
            bb = irls(X, br.astype(float), wb / wb.mean(), beta0=beta)
            rr[b] = deltas(Y, br, wb, psi_dfl(X, br, wb, bb))
        rep_out[nome] = rr
        for j, yv in enumerate(ys):
            esc = 1.0 if yv == "anos" else 100.0
            ep = float(np.sqrt(np.mean((rr[:, j] - dd[j]) ** 2)))
            lo, hi = ic(dd[j], ep)
            linha = {**tag, "desfecho": yv, "spec": nome, "estimador": "DFL", "n": int(np.isfinite(Y[:, j]).sum()),
                     "k_covariaveis": X.shape[1] - 1, "delta": esc * dd[j], "ep": esc * ep, "ic_inf": esc * lo,
                     "ic_sup": esc * hi, "emd": esc * FATOR_EMD * ep, "p": pval(dd[j], ep),
                     "R": dd[j] / d0[j] if d0[j] else np.nan, "dfl_irls": esc * dd_np[j],
                     "dif_impl": abs(dd[j] - dd_np[j]), "dfl_aparado_1_99": esc * dd_tr[j]}
            linhas.append(linha)
            if mqo_tambem:
                b_m, e_m = mqo(X, br, Y[:, j], w, cl)
                lo, hi = ic(b_m, e_m)
                linhas.append({**tag, "desfecho": yv, "spec": nome, "estimador": "MQO",
                               "n": int(np.isfinite(Y[:, j]).sum()), "k_covariaveis": X.shape[1] - 1,
                               "delta": esc * b_m, "ep": esc * e_m, "ic_inf": esc * lo, "ic_sup": esc * hi,
                               "emd": esc * FATOR_EMD * e_m, "p": pval(b_m, e_m),
                               "R": b_m / d0[j] if d0[j] else np.nan})
    return linhas, rep_out


def ef41() -> None:
    m = micro_2014()
    reps = Replicas(m)
    print("EF4.1: selecionados", len(m), flush=True)
    ys = list(DESFECHOS.values())
    linhas, sup_rows, rep_rows, corr = [], [], [], []
    base = (m["idade"].between(25, 64)).to_numpy()
    for ver in VERSOES:
        univ = base & (m["morava_algum"].to_numpy() if ver == "A" else True)
        # bruta no universo inteiro da versão (antes do suporte)
        bn = m["raca"].isin(["Branca", "Preta", "Parda"]).to_numpy()
        l0, _ = bloco(m, np.flatnonzero(univ & bn), reps, [], ys, {"versao": ver, "codigo": "—", "grupo": "universo",
                                                                     "comparacao": "Branca − Negra"})
        linhas += l0
        for cod in CODIGOS:
            for comp, rs in (("Branca − Negra", ["Preta", "Parda"]), ("Branca − Preta", ["Preta"]),
                             ("Branca − Parda", ["Parda"])):
                dm = univ & m["raca"].isin(["Branca"] + rs).to_numpy()
                sub = m[dm]
                sp = suporte(sub, cod)
                idx = np.flatnonzero(dm)[sp]
                w_all, br_all = sub["w"].to_numpy(float), sub["raca"].eq("Branca").to_numpy()
                sup_rows.append({"versao": ver, "codigo": cod, "comparacao": comp,
                                 "pct_peso_fora_branca": 100 * w_all[br_all & ~sp].sum() / w_all[br_all].sum(),
                                 "pct_peso_fora_negra": 100 * w_all[~br_all & ~sp].sum() / w_all[~br_all].sum(),
                                 "n_fora": int((~sp).sum()), "n_dentro": int(sp.sum())})
                principal = comp == "Branca − Negra"
                specs = [(s, colunas(cod, s)) for s in (S_SETS if principal else ["S4"])]
                tag = {"versao": ver, "codigo": cod, "grupo": "25–64", "comparacao": comp}
                l, rr = bloco(m, idx, reps, specs, ys, tag, mqo_tambem=principal)
                linhas += l
                for nome, arr in rr.items():
                    rep_rows.append(pd.DataFrame(arr, columns=ys).assign(versao=ver, codigo=cod, comparacao=comp,
                                                                          spec=nome, rep=range(B_RAO_WU)))
                print("  ", ver, cod, comp, flush=True)
                if principal and cod == "max":
                    for coorte, (lo, hi) in (("25–34", (25, 34)), ("35–44", (35, 44)), ("45–64", (45, 64))):
                        ic_ = idx[m["idade"].to_numpy()[idx] >= lo]
                        ic_ = ic_[m["idade"].to_numpy()[ic_] <= hi]
                        l, _ = bloco(m, ic_, reps, [("S4", colunas(cod, "S4"))], ys,
                                     {**tag, "grupo": coorte}, mqo_tambem=False)
                        linhas += l
        # viés de corresidência atual (idades do H1), S1 com "máximo"
        for yv, (lo, hi) in CORRES.items():
            faixa = m["idade"].between(lo, hi).to_numpy() & (m["morava_algum"].to_numpy() if ver == "A" else True) \
                & m["raca"].isin(["Branca", "Preta", "Parda"]).to_numpy()
            res = {}
            for quem, extra in (("todos", np.ones(len(m), bool)), ("filhos", m["filho"].to_numpy())):
                dm = faixa & extra
                sub = m[dm]
                idx = np.flatnonzero(dm)[suporte(sub, "max")]
                l, rr = bloco(m, idx, reps, [("S1", colunas("max", "S1"))], [yv],
                              {"versao": ver, "codigo": "max", "grupo": f"{lo}–{hi} {quem}",
                               "comparacao": "Branca − Negra"}, mqo_tambem=False)
                linhas += l
                ponto = [x for x in l if x["spec"] == "S1"][0]["delta"] / 100
                res[quem] = (ponto, rr["S1"][:, 0])
            dif = res["filhos"][0] - res["todos"][0]
            ep = float(np.sqrt(np.mean(((res["filhos"][1] - res["todos"][1]) - dif) ** 2)))
            lo_, hi_ = ic(dif, ep)
            corr.append({"versao": ver, "desfecho": yv, "idades": f"{lo}–{hi}", "delta_s1_todos": 100 * res["todos"][0],
                         "delta_s1_filhos": 100 * res["filhos"][0], "dif_filhos_menos_todos": 100 * dif,
                         "ep": 100 * ep, "ic_inf": 100 * lo_, "ic_sup": 100 * hi_, "emd": 100 * FATOR_EMD * ep,
                         "p": pval(dif, ep)})
    # Indígena (descritivo, só níveis)
    ind = []
    d = m[base & m["raca"].eq("Indígena").to_numpy()]
    if len(d):
        R, V, nk = razoes([np.nan_to_num(d[y].to_numpy(float)) for y in ys], [d[y].notna().to_numpy() for y in ys],
                          d["w"].to_numpy(float), upa_ids(d), d["estrato"].astype(str).to_numpy())
        for j, y in enumerate(ys):
            e = (1 if y == "anos" else 100)
            ind.append({"desfecho": y, "indigena": e * R[j], "ep": e * np.sqrt(V[j, j]), "n_kish": nk[j],
                        "publicavel": publicavel(e * R[j], e * np.sqrt(V[j, j]), nk[j])})
    pd.DataFrame(linhas).to_csv(out("41_resultados.csv"), index=False, encoding="utf-8")
    pd.DataFrame(sup_rows).to_csv(out("41_suporte.csv"), index=False, encoding="utf-8")
    pd.DataFrame(corr).to_csv(out("41_corresidencia.csv"), index=False, encoding="utf-8")
    pd.DataFrame(ind).to_csv(out("41_indigena.csv"), index=False, encoding="utf-8")
    pd.concat(rep_rows).to_csv(out("41_replicas.csv.gz"), index=False, encoding="utf-8")


# ===================================================================================================== #
# EF4.2 — PNADC Visita 5 (Desvio 47 (a))
# ===================================================================================================== #
def micro_v5_faixa(ano: int, imin: int, imax: int) -> pd.DataFrame:
    """Mesma construção do `micro_v5` do EF2 (renda per capita sem o jovem, origem = maior `VD3004` de responsável e
    cônjuge, limiares T4 sobre os não-filhos), para `imin`–`imax` e com o `VD3004` do próprio jovem."""
    import duckdb
    from src.auditoria.r8_f5_ef2 import RACAS_SQL, V5_GLOB
    dom = "PARTITION BY m.UPA, m.V1008, m.V1014"
    pais = "m.V2005 IN ('01','02','03')"
    proprio = " + ".join(f"COALESCE(m.V500{k}A2, 0)" for k in range(1, 9))
    base = f"read_parquet('{V5_GLOB}', hive_partitioning = 1) m WHERE m.ano = {ano}"
    thr = duckdb.sql(f"SELECT m.VD5008 AS x, m.V1032 AS w FROM {base} AND m.VD5008 IS NOT NULL "
                     f"AND m.V2005 NOT IN ('17','18','19')").df()
    o = np.argsort(thr["x"].to_numpy())
    x, cw = thr["x"].to_numpy()[o], np.cumsum(thr["w"].to_numpy()[o])
    limiares = np.array([x[np.searchsorted(cw, q * cw[-1])] for q in np.arange(1, 10) / 10])
    m = duckdb.sql(f"""
        WITH t AS (
          SELECT m.*, MAX(CASE WHEN {pais} THEN TRY_CAST(m.VD3004 AS INTEGER) END) OVER ({dom}) AS educ_pais,
                 SUM(CASE WHEN m.V2005 NOT IN ('17','18','19') THEN 1 ELSE 0 END) OVER ({dom}) AS n_dom
          FROM {base})
        SELECT {RACAS_SQL} AS raca, m.V2007 AS sexo, CAST(m.V2009 AS INTEGER) AS idade, m.V2005 AS condicao,
               TRY_CAST(m.VD3004 AS INTEGER) AS nivel, m.UF AS uf, m.V1022 AS urbano, m.V1023 AS area,
               m.VD5007 AS renda_dom, m.n_dom, COALESCE(m.VD4019, 0) + {proprio} AS renda_propria,
               m.V2005 IN ('04','05','06') AND m.educ_pais IS NOT NULL AS corresidente,
               CASE WHEN m.V2005 IN ('04','05','06') THEN m.educ_pais END AS educ_pais,
               m.V1032 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM t m
        WHERE m.V2009 BETWEEN {imin} AND {imax} AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
          AND m.VD5008 IS NOT NULL AND m.VD3004 IS NOT NULL
        ORDER BY m.UPA, m.V1008, m.V1014, m.V2003""").df()  # ordem fixa (r25 A1)
    m["rpc_sem"] = np.maximum(m["renda_dom"] - m["renda_propria"], 0.0) / m["n_dom"]
    m["decil"] = np.clip(np.searchsorted(limiares, m["rpc_sem"].to_numpy(), side="right") + 1, 1, 10)
    m["origem"] = pd.cut(m["educ_pais"], [0, 2, 4, 6, 7], labels=["G1", "G2", "G3", "G4"]).astype(object)
    m["medio"] = (m["nivel"] >= 5).astype(float)
    m["superior"] = (m["nivel"] == 7).astype(float)
    return m


def ef42() -> None:
    linhas, rng = [], np.random.default_rng(SEMENTE)
    for ano in (2016, 2025):
        m0 = micro_v5_faixa(ano, 19, 29)
        for yv, (lo, hi) in CORRES.items():
            m = m0[(m0["idade"] >= lo) & (m0["idade"] <= hi)].reset_index(drop=True)
            br = (m["raca"] == "Branca").to_numpy()
            y = m[yv].to_numpy(float)
            w, up, est = m["w"].to_numpy(float), upa_ids(m), m["estrato"].astype(str).to_numpy()
            cor = m["corresidente"].fillna(False).to_numpy(bool)
            for univ, mk in (("todos", np.ones(len(m), bool)), ("corresidentes", cor)):
                R, V, nk = razoes([y, y], [mk & br, mk & ~br], w, up, est)
                c = np.array([1.0, -1.0]); dd = R[0] - R[1]; ep = float(np.sqrt(c @ V @ c))
                lo_, hi_ = ic(dd, ep)
                linhas.append({"ano": ano, "desfecho": yv, "idades": f"{lo}–{hi}", "universo": univ, "spec": "Δ0",
                               "estimador": "bruta", "n": int(mk.sum()), "branca": 100 * R[0], "negra": 100 * R[1],
                               "delta": 100 * dd, "ep": 100 * ep, "ic_inf": 100 * lo_, "ic_sup": 100 * hi_})
            s = m[cor].reset_index(drop=True)
            X = posto_completo(desenho(s, "iii"))
            bs, ws, ys_ = (s["raca"] == "Branca").to_numpy(), s["w"].to_numpy(float), s[yv].to_numpy(float)
            beta = fit_sm(X, bs, ws)
            dd = deltas(ys_[:, None], bs, ws, psi_dfl(X, bs, ws, beta))[0]
            d0 = deltas(ys_[:, None], bs, ws, None)[0]
            rw = RaoWu(s["estrato"].astype(str).to_numpy(), s["upa"].to_numpy())
            reps = []
            for _ in range(B_RAO_WU):
                wb = ws * rw.mult(rng)
                bb = irls(X, bs.astype(float), wb / wb.mean(), beta0=beta)
                reps.append(deltas(ys_[:, None], bs, wb, psi_dfl(X, bs, wb, bb))[0])
            ep = float(np.sqrt(np.mean((np.array(reps) - dd) ** 2)))
            lo_, hi_ = ic(dd, ep)
            b_m, e_m = mqo(X, bs, ys_, ws, upa_ids(s))
            linhas.append({"ano": ano, "desfecho": yv, "idades": f"{lo}–{hi}", "universo": "corresidentes",
                           "spec": "origem + T4 + UF + área + idade + sexo", "estimador": "DFL", "n": len(s),
                           "delta": 100 * dd, "ep": 100 * ep, "ic_inf": 100 * lo_, "ic_sup": 100 * hi_,
                           "R": dd / d0 if d0 else np.nan, "mqo": 100 * b_m, "mqo_ep": 100 * e_m,
                           "k_covariaveis": X.shape[1] - 1})
            print("EF4.2", ano, yv, f"{100*dd:.2f} ({100*ep:.2f})", flush=True)
    pd.DataFrame(linhas).to_csv(out("42_pnadc.csv"), index=False, encoding="utf-8")


# ===================================================================================================== #
# regras (seção 5 + seção 13)
# ===================================================================================================== #
def classe(row_s4: pd.Series) -> str:
    inclui0 = row_s4["ic_inf"] <= 0 <= row_s4["ic_sup"]
    if inclui0 and row_s4["R"] <= 0.25:
        return "some com origem e território"
    if not inclui0 and row_s4["R"] >= 0.5:
        return "persiste"
    return "parcial"


def decisao() -> None:
    r = pd.read_csv(out("41_resultados.csv"))
    c = pd.read_csv(out("41_corresidencia.csv"))
    p = r[(r["grupo"] == "25–64") & (r["comparacao"] == "Branca − Negra")]
    dec = {"regra": {}, "sobra_limites": {}, "corresidencia": {}, "fdr": {}}
    for y in REGRA:
        por_versao = {}
        for v in VERSOES:
            s4 = p[(p["versao"] == v) & (p["codigo"] == "max") & (p["spec"] == "S4") & (p["estimador"] == "DFL")
                   & (p["desfecho"] == y)].iloc[0]
            por_versao[v] = {"delta_s4": s4["delta"], "ic": [s4["ic_inf"], s4["ic_sup"]], "R": s4["R"],
                             "classe": classe(s4)}
        cls = {x["classe"] for x in por_versao.values()}
        final = cls.pop() if len(cls) == 1 else "parcial"
        hip = {"some com origem e território": "H1 não refutada; H2 refutada",
               "persiste": "H2 não refutada; H1 refutada", "parcial": "nenhuma refutada"}[final]
        dec["regra"][y] = {"por_versao": por_versao, "classe_final": final, "hipoteses": hip}
        s4all = p[(p["spec"] == "S4") & (p["desfecho"] == y) & p["estimador"].isin(["DFL", "MQO"])]
        dec["sobra_limites"][y] = {"min": float(s4all["ic_inf"].min()), "max": float(s4all["ic_sup"].max()),
                                   "n_estimativas": int(len(s4all))}
    for v in VERSOES:
        cv = c[c["versao"] == v]
        for _, row in cv.iterrows():
            inclui0 = row["ic_inf"] <= 0 <= row["ic_sup"]
            if inclui0:
                cl = "não detectado" + (" (refuta H3: EMD ≤ 2)" if row["emd"] <= 2 else " (não refuta: EMD > 2)")
            elif abs(row["dif_filhos_menos_todos"]) >= 2:
                cl = "relevante (H3 não refutada)"
            else:
                cl = "detectado, < 2 p.p."
            dec["corresidencia"][f"{v}|{row['desfecho']}"] = {"dif": row["dif_filhos_menos_todos"],
                                                             "ic": [row["ic_inf"], row["ic_sup"]],
                                                             "emd": row["emd"], "classe": cl}
        ps, nomes = [], []
        for y in REGRA:
            for spec, est in (("Δ0", "bruta"), ("S4", "DFL")):
                q = p[(p["versao"] == v) & (p["desfecho"] == y) & (p["spec"] == spec) & (p["estimador"] == est)
                      & (p["codigo"] == "max")].iloc[0]
                ps.append(q["p"]); nomes.append(f"{spec} {y}")
            q = cv[cv["desfecho"] == y].iloc[0]
            ps.append(q["p"]); nomes.append(f"corresidência {y}")
        rej, qv, _, _ = multipletests(ps, method="fdr_bh")
        dec["fdr"][v] = {n: {"p": float(a), "q": float(b), "rejeita": bool(c_)} for n, a, b, c_ in zip(nomes, ps, qv, rej)}
    out("decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(json.dumps(dec["regra"], ensure_ascii=False, indent=1, default=float))


def main() -> None:
    etapas = sys.argv[1:] or ["ef41", "ef42", "decisao"]
    for e in etapas:
        {"ef41": ef41, "ef42": ef42, "decisao": decisao}[e]()


if __name__ == "__main__":
    main()
