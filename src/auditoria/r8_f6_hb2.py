"""Fase 6 (Rumo ao 8): ficha HB2 — condições do domicílio por cor/raça do responsável, Censo 2022.

Leituras fixadas na §13 da ficha; Desvios 57 (b), 58 (a), 65 (a) e 66 (a).
Parte A (amostra pública): I1–I7 por raça do responsável (domicílio, peso D0110), Brasil e UF; decomposição
entre × dentro com células UF × D0140 × D0120; EP por bootstrap de domicílios dentro de UF × D0140 (500 réplicas,
piso: sem conglomerado). Sensibilidade por pessoas (própria cor, peso P0110) para I1, I2, I7.
Parte B (universo, agregados por setor): I1, I2, I3, I4 por raça do responsável com X = 1 e X = 2 (Desvio 66);
decomposição em entre municípios / entre setores do município / dentro do setor; exposição pela população como
sensibilidade.
Saídas: docs/auditoria/r8_f6_hb2_*.csv e r8_f6_hb2_decisao.json.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb2
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parents[2]
CENSO = RAIZ / "data" / "raw" / "externos" / "censo_2022"
AUD = RAIZ / "docs" / "auditoria"
B_REP, SEMENTE = 500, 20261120
GRUPOS = ["B", "P", "Pa", "I", "A"]
COR = {"1": 0, "2": 1, "4": 2, "5": 3, "3": 4}          # P0210 → índice em GRUPOS
DCOLS = ["D0100", "D0110", "D0120", "D0130", "D0140", "D0190", "D0210", "D0240", "D0250", "D0260", "D0280",
         "D0300", "D0310"]
IND = ["I1", "I1b", "I2", "I2s", "I3", "I4", "I5", "I6", "I7", "I7b", "I7c"]
FAMILIA = ["I1", "I2", "I3", "I4", "I5", "I6", "I7"]     # 7 diferenças nacionais (I7 = próprio)
W_IND = ["I1", "I2", "I3", "I4"]


def indicadores(d: pd.DataFrame) -> dict[str, np.ndarray]:
    """Cada indicador: array float com NaN onde o quesito está em branco (fora do denominador, contado)."""
    def cat(col, sim, validos=None):
        v = d[col].astype("string").fillna("").str.strip()
        y = np.array(v.isin(sim).to_numpy(dtype=bool), dtype=float)
        ok = (v != "") if validos is None else v.isin(validos)
        y[~ok.to_numpy(dtype=bool)] = np.nan
        return y

    out = {"I1": cat("D0260", ["1"]), "I1b": cat("D0300", ["1"]),
           "I2": cat("D0250", ["1", "2"]), "I2s": cat("D0250", ["1", "2"], [str(i) for i in range(1, 8)]),
           "I4": cat("D0310", ["1", "2"]), "I5": cat("D0210", ["1"]),
           "I7": cat("D0190", ["1", "2"]), "I7b": cat("D0190", ["3"]), "I7c": cat("D0190", ["4", "5", "6", "7"])}
    for nome, col, lim in (("I3", "D0280", 1), ("I6", "D0240", None)):
        x = pd.to_numeric(d[col].astype("string").str.strip().str.replace(",", "."), errors="coerce").to_numpy(float)
        out[nome] = np.where(np.isnan(x), np.nan, (x >= 1) if lim else (x > 2)).astype(float)
    return out


def ler_amostra() -> tuple[pd.DataFrame, pd.DataFrame]:
    doms, pess = [], []
    for zp in sorted((CENSO / "microdados").glob("*.zip")):
        z = zipfile.ZipFile(zp)
        nd = next(n for n in z.namelist() if n.startswith("Domicilios_"))
        npes = next(n for n in z.namelist() if n.startswith("Pessoas_"))
        d = pd.read_csv(z.open(nd), sep=";", usecols=DCOLS, dtype=str)
        d = d[d["D0130"] == "01"].copy()
        p = pd.read_csv(z.open(npes), sep=";", usecols=["P0100", "P0110", "P0170", "P0210"], dtype=str)
        p = p[p["P0100"].isin(set(d["D0100"]))]
        resp = p[p["P0170"] == "01"].drop_duplicates("P0100").set_index("P0100")["P0210"]
        d["cor"] = d["D0100"].map(resp)
        d["uf"] = zp.name[:2]
        d["D0110"] = d["D0110"].astype(float)
        d["D0100"] = pd.to_numeric(d["D0100"], errors="raise").astype("int64")
        for col in DCOLS[2:] + ["cor", "uf"]:
            d[col] = d[col].astype("category")
        doms.append(d)
        pess.append(pd.DataFrame({"D0100": pd.to_numeric(p["P0100"], errors="raise").astype("int64").to_numpy(),
                                  "w": p["P0110"].astype(float).to_numpy(),
                                  "cor": pd.Categorical(p["P0210"]), "uf": zp.name[:2]}))
        print(zp.name, len(d), flush=True)
    return pd.concat(doms, ignore_index=True), pd.concat(pess, ignore_index=True)


class Painel:
    """Totais por célula × grupo; todas as estatísticas da Parte A saem de `estat(Tw, Ty)`."""

    def __init__(self, d: pd.DataFrame):
        cel = (d["uf"].astype(str) + "_" + d["D0140"].astype("string").fillna("") + "_"
               + d["D0120"].astype("string").fillna("")).to_numpy()
        self.cel_cod, self.cel_nomes = pd.factorize(cel, sort=True)
        self.nc = len(self.cel_nomes)
        self.uf_da_cel = np.array([c[:2] for c in self.cel_nomes])
        self.ufs = sorted(set(self.uf_da_cel))
        g = d["cor"].astype("string").map(COR)
        self.ok = g.notna().to_numpy()
        self.key = (self.cel_cod * 5 + g.fillna(0).astype(int).to_numpy())[self.ok]
        w = d["D0110"].astype(float).to_numpy()[self.ok]
        y = indicadores(d)
        self.wv = {j: w * ~np.isnan(y[j][self.ok]) for j in IND}
        self.wy = {j: w * np.nan_to_num(y[j][self.ok]) for j in IND}
        self.w = w
        estr = (d["uf"].astype(str) + "_" + d["D0140"].astype("string").fillna("")).to_numpy()[self.ok]
        ordem = np.argsort(estr, kind="stable")
        self.ordem = ordem
        _, ini, n = np.unique(estr[ordem], return_index=True, return_counts=True)
        self.ini, self.n = ini, n

    def totais(self, idx: np.ndarray | None) -> tuple[dict, dict]:
        k = self.key if idx is None else self.key[idx]
        m = self.nc * 5
        f = (lambda a: a) if idx is None else (lambda a: a[idx])
        return ({j: np.bincount(k, f(self.wv[j]), m) for j in IND}, {j: np.bincount(k, f(self.wy[j]), m) for j in IND})

    def replica(self, rng: np.random.Generator) -> np.ndarray:
        """Bootstrap de domicílios dentro de UF × situação (n_h sorteios com reposição)."""
        tam = np.repeat(self.n, self.n)
        base = np.repeat(self.ini, self.n)
        return self.ordem[base + (rng.random(len(tam)) * tam).astype(np.int64)]


def p_grupo(Tw, Ty, mask_cel=None):
    """Proporção por grupo (B, P, Pa, I, A, N) somando as células em mask_cel."""
    tw, ty = Tw.reshape(-1, 5), Ty.reshape(-1, 5)
    if mask_cel is not None:
        tw, ty = tw[mask_cel], ty[mask_cel]
    sw, sy = tw.sum(0), ty.sum(0)
    p = sy / np.where(sw > 0, sw, np.nan)
    pn = (sy[1] + sy[2]) / (sw[1] + sw[2]) if sw[1] + sw[2] > 0 else np.nan
    return np.append(p, pn)


def decomp(cN, cB, yN, yB):
    """Decomposição simétrica entre × dentro sobre unidades (arrays alinhados). Grupo ausente numa unidade:
    p do ausente := p do presente (termo dentro = 0; a identidade se mantém). Retorna (Δ, entre, dentro, d_u)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        pN, pB = yN / cN, yB / cB
    pN = np.where(cN > 0, pN, pB)
    pB = np.where(cB > 0, pB, pN)
    pN, pB = np.nan_to_num(pN), np.nan_to_num(pB)
    sN, sB = cN / cN.sum(), cB / cB.sum()
    entre = np.sum((sN - sB) * (pN + pB) / 2)
    dentro = np.sum((sN + sB) / 2 * (pN - pB))
    delta = yN.sum() / cN.sum() - yB.sum() / cB.sum()
    return delta, entre, dentro, pN - pB


def estat(P: Painel, Tw: dict, Ty: dict) -> dict[str, float]:
    s = {}
    for j in IND:
        pg = p_grupo(Tw[j], Ty[j])
        for gi, g in enumerate(GRUPOS + ["N"]):
            s[f"BR|{j}|{g}"] = pg[gi]
        s[f"BR|{j}|dif"] = pg[5] - pg[0]
        for uf in P.ufs:
            pu = p_grupo(Tw[j], Ty[j], P.uf_da_cel == uf)
            for gi, g in ((0, "B"), (1, "P"), (2, "Pa"), (5, "N")):
                s[f"{uf}|{j}|{g}"] = pu[gi]
            s[f"{uf}|{j}|dif"] = pu[5] - pu[0]
    for j in W_IND:
        tw, ty = Tw[j].reshape(-1, 5), Ty[j].reshape(-1, 5)
        delta, entre, dentro, _ = decomp(tw[:, 1] + tw[:, 2], tw[:, 0], ty[:, 1] + ty[:, 2], ty[:, 0])
        s[f"BR|{j}|delta"], s[f"BR|{j}|entre"], s[f"BR|{j}|dentro"] = delta, entre, dentro
        s[f"BR|{j}|W"] = dentro / delta
    return s


def parte_a(d: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    P = Painel(d)
    Tw, Ty = P.totais(None)
    ponto = estat(P, Tw, Ty)
    rng = np.random.default_rng(SEMENTE)
    reps = []
    for b in range(B_REP):
        reps.append(estat(P, *P.totais(P.replica(rng))))
        if b % 50 == 0:
            print("réplica", b, flush=True)
    R = pd.DataFrame(reps)
    out = pd.DataFrame({"chave": list(ponto), "valor": list(ponto.values())})
    out["ep"] = out["chave"].map(R.std(ddof=1))
    out[["nivel", "ind", "est"]] = out["chave"].str.split("|", expand=True)
    # n_kish por UF × grupo e Brasil × grupo (domicílios do responsável)
    g = pd.Series(P.key % 5)
    uf = pd.Series(P.uf_da_cel[P.key // 5])
    nk = {}
    for nivel, sel in [("BR", np.ones(len(g), bool))] + [(u, (uf == u).to_numpy()) for u in P.ufs]:
        for gi, gn in enumerate(GRUPOS):
            m = sel & (g.to_numpy() == gi)
            ww = P.w[m]
            nk[(nivel, gn)] = ww.sum() ** 2 / (ww ** 2).sum() if m.any() else 0.0
        m = sel & np.isin(g.to_numpy(), [1, 2])
        nk[(nivel, "N")] = P.w[m].sum() ** 2 / (P.w[m] ** 2).sum()
    out["n_kish"] = [nk.get((r.nivel, r.est), np.nan) for r in out.itertuples()]
    meta = {"celulas": P.nc, "dom_amostra": int(len(d)), "dom_com_cor_resp": int(P.ok.sum()),
            "celulas_sem_N_ou_B": {j: int(((Tw[j].reshape(-1, 5)[:, [1, 2]].sum(1) == 0)
                                           | (Tw[j].reshape(-1, 5)[:, 0] == 0)).sum()) for j in W_IND},
            "brancos_por_indicador": {j: int(np.isnan(indicadores(d)[j]).sum()) for j in IND}}
    return out, meta


def parte_pessoas(d: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    y = indicadores(d)
    dd = pd.DataFrame({"D0100": d["D0100"].to_numpy(), "uf": d["uf"].astype(str).to_numpy(),
                       **{j: y[j] for j in ("I1", "I2", "I7")}})
    x = p.merge(dd, on=["D0100", "uf"], how="inner")
    x["cor"] = x["cor"].astype(str)
    x = x[x["cor"].isin(list("12345"))]
    lin = []
    for nivel, g in [("BR", x)] + list(x.groupby("uf")):
        for cor, gc in g.groupby("cor"):
            for j in ("I1", "I2", "I7"):
                ok = gc[j].notna()
                lin.append({"nivel": nivel, "cor": cor, "ind": j,
                            "p": (gc.loc[ok, "w"] * gc.loc[ok, j]).sum() / gc.loc[ok, "w"].sum(),
                            "w": gc.loc[ok, "w"].sum()})
    return pd.DataFrame(lin)


# ---------------------------------------------------------------- Parte B (universo, agregados por setor)
BLOCOS = {"I1": ([143, 148, 153, 158, 163, 168, 173, 178], [143]),
          "I2": ([341, 346, 351, 356, 361, 366, 371, 376], [341, 346]),
          "I3": ([260, 265, 270, 275, 280, 285, 290], [260, 265, 270, 275]),
          "I4": ([421, 426, 431, 436, 441, 446], [421, 426])}
POS = {"B": 0, "P": 1, "Pa": 3}


def ler_setores() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    cols = sorted({f"V{b + k:05d}" for blocos, _ in BLOCOS.values() for b in blocos for k in range(5)})
    z = zipfile.ZipFile(CENSO / "Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip")
    x = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str, encoding="latin1", usecols=["setor"] + cols)
    x = x.rename(columns={"setor": "CD_SETOR"}).set_index("CD_SETOR")
    z = zipfile.ZipFile(CENSO / "Agregados_por_setores_cor_ou_raca_BR.zip")
    c = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str, encoding="latin1",
                    usecols=["CD_SETOR", "V01317", "V01318", "V01320"]).set_index("CD_SETOR")
    z = zipfile.ZipFile(CENSO / "Agregados_por_setores_basico_BR_20260520.zip")
    b = pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str, encoding="latin1",
                    usecols=["CD_SETOR", "CD_UF", "CD_MUN"]).set_index("CD_SETOR")
    return x, c, b


def num(s: pd.Series, v: int) -> np.ndarray:
    return pd.to_numeric(s.where(s != "X", str(v)), errors="raise").to_numpy(float)


def tres_niveis(cN, cB, yN, yB, mun):
    """Entre municípios / entre setores do município / dentro do setor (decomposição simétrica aninhada)."""
    df = pd.DataFrame({"m": mun, "cN": cN, "cB": cB, "yN": yN, "yB": yB})
    M = df.groupby("m")[["cN", "cB", "yN", "yB"]].sum()
    delta, entre_m, dentro_m, d_m = decomp(M.cN.to_numpy(), M.cB.to_numpy(), M.yN.to_numpy(), M.yB.to_numpy())
    sbar_m = pd.Series((M.cN / M.cN.sum() + M.cB / M.cB.sum()).to_numpy() / 2, index=M.index)
    entre_s = dentro_s = 0.0
    for m, g in df.groupby("m", sort=False):
        if g.cN.sum() == 0 or g.cB.sum() == 0:
            continue
        _, e, w, _ = decomp(g.cN.to_numpy(), g.cB.to_numpy(), g.yN.to_numpy(), g.yB.to_numpy())
        entre_s += sbar_m[m] * e
        dentro_s += sbar_m[m] * w
    assert abs(entre_m + entre_s + dentro_s - delta) < 1e-9, "identidade da decomposição"
    assert abs(dentro_m - (entre_s + dentro_s)) < 1e-9
    return {"delta": delta, "entre_mun": entre_m, "entre_setor": entre_s, "dentro_setor": dentro_s,
            "W_mun": (entre_s + dentro_s) / delta}


def parte_b() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    x, c, b = ler_setores()
    idx = x.index.intersection(b.index)
    x, b = x.loc[idx], b.loc[idx]
    c = c.reindex(idx)
    mun = b["CD_MUN"].to_numpy()
    lin, dec = [], []
    meta = {"setores": int(len(idx)), "setores_sem_cor_ou_raca": int(c["V01317"].isna().sum())}
    for v in (1, 2):
        for j, (blocos, numer) in BLOCOS.items():
            cnt, yy = {}, {}
            for g, k in POS.items():
                cnt[g] = sum(num(x[f"V{bl + k:05d}"], v) for bl in blocos)
                yy[g] = sum(num(x[f"V{bl + k:05d}"], v) for bl in numer)
            cN, yN = cnt["P"] + cnt["Pa"], yy["P"] + yy["Pa"]
            for nivel, sel in [("BR", np.ones(len(idx), bool))] + [(u, (b["CD_UF"] == u).to_numpy())
                                                                   for u in sorted(b["CD_UF"].unique())]:
                r = {"X": v, "ind": j, "nivel": nivel}
                for g in POS:
                    r[f"p_{g}"] = yy[g][sel].sum() / cnt[g][sel].sum()
                    r[f"dom_{g}"] = cnt[g][sel].sum()
                r["p_N"] = yN[sel].sum() / cN[sel].sum()
                r["dif"] = r["p_N"] - r["p_B"]
                lin.append(r)
            dec.append({"X": v, "ind": j, "versao": "responsavel", **tres_niveis(cN, cnt["B"], yN, yy["B"], mun)})
            # sensibilidade (pré-registrada): exposição ao indicador do setor ponderada pela população
            tot_c = sum(sum(num(x[f"V{bl + k:05d}"], v) for bl in blocos) for k in range(5))
            tot_y = sum(sum(num(x[f"V{bl + k:05d}"], v) for bl in numer) for k in range(5))
            with np.errstate(invalid="ignore", divide="ignore"):
                ps = np.where(tot_c > 0, tot_y / tot_c, 0.0)
            ok = c["V01317"].notna().to_numpy() & (tot_c > 0)
            popB = np.where(ok, num(c["V01317"].fillna("0"), v), 0.0)
            popN = np.where(ok, num(c["V01318"].fillna("0"), v) + num(c["V01320"].fillna("0"), v), 0.0)
            dec.append({"X": v, "ind": j, "versao": "exposicao_pop",
                        **tres_niveis(popN, popB, popN * ps, popB * ps, mun)})
    return pd.DataFrame(lin), pd.DataFrame(dec), meta


def classe_w(lo, hi):
    return "a maior parte é dentro" if lo > 0.5 else ("a maior parte é entre" if hi < 0.5 else "indeterminado")


def bh(p: np.ndarray) -> np.ndarray:
    n = len(p)
    o = np.argsort(p)
    q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)


def main() -> None:
    d, p = ler_amostra()
    a, meta_a = parte_a(d)
    a["ic_lo"], a["ic_hi"] = a.valor - 1.96 * a.ep, a.valor + 1.96 * a.ep
    a["cv"] = a.ep / a.valor.abs()
    a["publicavel"] = True
    m_uf = (a.nivel != "BR") & a.est.isin(["B", "P", "Pa", "N"])
    a.loc[m_uf, "publicavel"] = (a.loc[m_uf, "n_kish"] >= 30) & (a.loc[m_uf, "cv"] <= 0.30)
    a.loc[(a.est == "I") & (a.nivel != "BR"), "publicavel"] = False
    pub = a[a.est.isin(["B", "N"])].set_index(["nivel", "ind", "est"])["publicavel"]
    for i, r in a[a.est == "dif"].iterrows():
        if r.nivel != "BR":
            a.at[i, "publicavel"] = bool(pub.get((r.nivel, r.ind, "B"), False) and pub.get((r.nivel, r.ind, "N"), False))
    # família FDR: 7 diferenças nacionais + 4 W contra 0,5
    fam = []
    for j in FAMILIA:
        r = a[(a.nivel == "BR") & (a.ind == j) & (a.est == "dif")].iloc[0]
        fam.append({"teste": f"dif {j}", "z": r.valor / r.ep})
    for j in W_IND:
        r = a[(a.nivel == "BR") & (a.ind == j) & (a.est == "W")].iloc[0]
        fam.append({"teste": f"W {j}", "z": (r.valor - 0.5) / r.ep})
    fam = pd.DataFrame(fam)
    fam["p"] = 2 * norm.sf(fam.z.abs())
    fam["q"] = bh(fam.p.to_numpy())
    a.to_csv(AUD / "r8_f6_hb2_amostra.csv", index=False)
    fam.to_csv(AUD / "r8_f6_hb2_fdr.csv", index=False)
    ps = parte_pessoas(d, p)
    ps.to_csv(AUD / "r8_f6_hb2_pessoas.csv", index=False)
    u, dec, meta_b = parte_b()
    u.to_csv(AUD / "r8_f6_hb2_universo.csv", index=False)
    dec.to_csv(AUD / "r8_f6_hb2_universo_decomp.csv", index=False)
    # regras
    br = a[a.nivel == "BR"].set_index(["ind", "est"])
    dec_w = {j: {"W": br.loc[(j, "W"), "valor"], "lo": br.loc[(j, "W"), "ic_lo"], "hi": br.loc[(j, "W"), "ic_hi"],
                 "classe": classe_w(br.loc[(j, "W"), "ic_lo"], br.loc[(j, "W"), "ic_hi"])} for j in W_IND}
    dif_det = {j: bool(br.loc[(j, "dif"), "ic_lo"] > 0 or br.loc[(j, "dif"), "ic_hi"] < 0) for j in FAMILIA}
    h4 = (not dif_det["I7"]) and all(dif_det[j] for j in FAMILIA if j != "I7")
    ecol = {}
    for j in BLOCOS:
        r = dec[(dec.ind == j) & (dec.versao == "responsavel")].set_index("X")
        cls = ["dentro do município" if r.loc[v, "W_mun"] > 0.5 else "entre municípios" for v in (1, 2)]
        ecol[j] = {"W_mun_X1": r.loc[1, "W_mun"], "W_mun_X2": r.loc[2, "W_mun"],
                   "classe": cls[0] if cls[0] == cls[1] else "indeterminado"}
    decisao = {"W": dec_w, "H1": "não refutada" if dec_w["I2"]["classe"] == "a maior parte é entre" else
               ("refutada" if dec_w["I2"]["classe"] == "a maior parte é dentro" else "não decidida"),
               "H2": "não refutada" if dec_w["I2"]["classe"] == "a maior parte é dentro" else
               ("refutada" if dec_w["I2"]["classe"] == "a maior parte é entre" else "não decidida"),
               "H3_ecologico": ecol, "H4": "não refutada" if h4 else "refutada", "dif_detectada": dif_det,
               "meta_amostra": meta_a, "meta_universo": meta_b, "B_REP": B_REP, "semente": SEMENTE}
    (AUD / "r8_f6_hb2_decisao.json").write_text(json.dumps(decisao, ensure_ascii=False, indent=1, default=float),
                                               encoding="utf-8")
    print(json.dumps({k: decisao[k] for k in ("W", "H1", "H2", "H3_ecologico", "H4")}, ensure_ascii=False,
                     indent=1, default=float))


if __name__ == "__main__":
    main()
