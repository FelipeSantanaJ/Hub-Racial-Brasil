"""R2.4 (reavaliação final): números do README refeitos do microdado extraído, sem importar nada de `src/`.

A lista de alvos (ALVOS) foi fixada antes do primeiro cálculo (06/12/2026), a partir do README e das definições das
fichas. Tolerância = arredondamento do texto publicado. Entrada: `data/raw` (extratos parquet do projeto, não os zips)
e o deflator versionado. Saída: `docs/auditoria/faseR2_r24_recalculo.csv`.

Uso: python -m src.auditoria.faseR2_r24_recalculo
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
SAIDA = RAIZ / "docs" / "auditoria" / "faseR2_r24_recalculo.csv"

# (chave, afirmação do README, valor publicado, tolerância)
ALVOS = [
    ("H_2012T1", "hiato % 2012T1", 74.2, 0.05),
    ("H_2026T2", "hiato % 2026T2", 65.7, 0.05),
    ("z_min", "menor z dos 58 trimestres", 19.5, 0.05),
    ("z_max", "maior z dos 58 trimestres", 37.2, 0.05),
    ("H_2020T4", "hiato no fim de 2020 (~75)", 75, 0.5),
    ("H_2021T4", "hiato no fim de 2021 (~63)", 63, 0.5),
    ("queda21_preta", "queda 2020T3-2021T4, pretas", 14.1, 0.05),
    ("queda21_parda", "queda 2020T3-2021T4, pardas", 13.9, 0.05),
    ("queda_parda", "queda 2012T1-2026T2, pardas", 10.7, 0.05),
    ("queda_preta", "queda 2012T1-2026T2, pretas", -0.2, 0.05),
    ("queda_nac", "queda com deflator nacional (= nominal)", 8.1, 0.05),
    ("queda21_nac", "queda 2020T3-2021T4 com deflator nacional", 13.4, 0.05),
    ("mn_hb", "mulher negra / homem branco, % (2026T2)", 47, 0.5),
    ("domest_n", "% domésticas entre mulheres negras (2026T2)", 14, 0.5),
    ("domest_b", "% domésticas entre mulheres brancas (2026T2)", 8, 0.5),
    ("pub_min", "hiato setor público, mínimo", 42, 0.5),
    ("pub_max", "hiato setor público, máximo", 59, 0.5),
    ("pub_med", "hiato setor público, mediana", 48, 0.5),
    ("priv_min", "hiato setor privado, mínimo", 55, 0.5),
    ("priv_max", "hiato setor privado, máximo", 67, 0.5),
    ("priv_med", "hiato setor privado, mediana", 60, 0.5),
    ("pub_menor", "trimestres com público < privado (todos)", 58, 0),
    ("theil_t", "Theil T, % entre raças (2026T2)", 7.0, 0.05),
    ("theil_l", "Theil L, % entre raças (2026T2)", 7.9, 0.05),
    ("em19_2012", "hiato médio completo aos 19, 2012", 21, 0.5),
    ("em19_rec", "hiato médio completo aos 19, recente", 13, 0.5),
    ("sup_2012", "hiato superior 25-29, 2012", 15, 0.5),
    ("sup_rec", "hiato superior 25-29, recente", 19, 0.5),
    ("freq_2012", "hiato de frequência 18-24, 2012", 6.9, 0.05),
    ("freq_rec", "hiato de frequência 18-24, recente", 11.8, 0.05),
    ("ols_sobra", "sobra em médias geométricas, %", 10, 0.5),
    ("ols_assoc", "parte associada em log, %", 78, 0.5),
    ("ppml_sobra", "sobra na razão de médias, %", 16, 0.5),
    ("ppml_assoc", "parte associada na razão de médias, %", 71, 0.5),
    ("dpc_2012", "hiato renda domiciliar per capita 2012", 99, 0.5),
    ("dpc_2025", "hiato renda domiciliar per capita 2025", 82, 0.5),
    ("pob_n", "% negras abaixo de 1/2 SM (2025)", 29, 0.5),
    ("pob_b", "% brancas abaixo de 1/2 SM (2025)", 15, 0.5),
    ("rais_2019", "hiato RAIS dezembro 2019", 44.8, 0.05),
    ("rais_2022", "hiato RAIS dezembro 2022", 47.2, 0.05),
    ("pnadc_formal", "queda PNADC formal 2019T4-2022T4", 2.9, 0.05),
    ("troca", "troca líquida B->N em P1, soma dos 57 pares, p.p.", 6.1, 0.06),
    # Acrescentados depois da primeira rodada (declarado no relatório): cenário "quem troca ganha como a média branca".
    ("adv_3", "queda com 3 p.p. de troca, média branca", 2.1, 0.05),
    ("adv_t", "queda com a troca medida, média branca", -5.9, 0.05),
]

COLS = ["UF", "UPA", "Estrato", "V1022", "V1023", "V1028", "V2007", "V2009", "V2010", "V3002", "V4039", "VD3004",
        "VD4002", "VD4009", "VD4010", "VD4011", "VD4012", "VD4016"]
TRIS = [(a, t) for a in range(2012, 2027) for t in range(1, 5) if (a, t) <= (2026, 2)]
RECENTE = [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
A2012 = [(2012, t) for t in range(1, 5)]
DEF = pd.read_parquet(RAIZ / "data/processed/deflator_ibge.parquet")
DEF["UF"] = DEF["UF"].astype(str)


def ler(a, t):
    fs = sorted(glob.glob(str(RAW / f"pnadc_extraido_v2/parquet/ano={a}/trimestre={t}/*.parquet")))
    d = pd.concat([pd.read_parquet(f, columns=COLS) for f in fs], ignore_index=True)
    for c in ("V1028", "V2009", "V4039", "VD4016"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    for c in ("V2010", "V2007", "VD3004", "V3002", "VD4002", "VD4012", "V1022", "V1023", "UF"):
        d[c] = d[c].astype(object).where(d[c].notna(), "").astype(str).str.strip().astype(object)
    g = DEF[(DEF.ano == a) & (DEF.trimestre == t)].set_index("UF")["deflator_habitual"]
    d["y"] = d["VD4016"] * d["UF"].map(g).astype(float)
    d["neg"] = d["V2010"].isin(["2", "4"]).to_numpy(bool)
    d["br"] = (d["V2010"] == "1").to_numpy(bool)
    return d


def p1(d):
    return d[(d.V2009 >= 18) & (d.VD4002 == "1") & (d.VD4016 > 0)]


def media(d, m, y="y"):
    return np.average(d.loc[m, y], weights=d.loc[m, "V1028"])


def hiato(d, g, y="y"):
    return 100 * (media(d, d.br, y) / media(d, g, y) - 1)


def z_dif(tot, d):
    """z da diferença de médias (linearização Estrato/UPA, UPAs sem P1 entram com zero)."""
    u = np.zeros(len(d))
    dif = 0.0
    for m, s in ((d.br, 1), (d.neg, -1)):
        w = d.V1028 * m.astype(float)
        mu = (w * d.y).sum() / w.sum()
        u += (s * w * (d.y - mu) / w.sum()).to_numpy()
        dif += s * mu
    soma = pd.Series(u, index=pd.MultiIndex.from_arrays([d.Estrato, d.UPA])).groupby(level=[0, 1]).sum()
    todas = pd.MultiIndex.from_frame(tot[["Estrato", "UPA"]].drop_duplicates())
    soma = soma.reindex(todas, fill_value=0.0)
    g = soma.groupby(level=0)
    n = g.transform("size")
    v = (n / (n - 1).clip(lower=1) * (soma - g.transform("mean")) ** 2)[n > 1].sum()
    return dif / np.sqrt(v)


def theil(d):
    r = d.V2010.map({"1": "B", "2": "N", "4": "N", "3": "A", "5": "I"})
    d = d[r.notna()].assign(r=r)
    w = d.V1028 / d.V1028.sum()
    mu = (w * d.y).sum()
    t = (w * d.y / mu * np.log(d.y / mu)).sum()
    ell = (w * np.log(mu / d.y)).sum()
    s = w.groupby(d.r).sum()
    m = (w * d.y).groupby(d.r).sum() / s
    return 100 * (s * m / mu * np.log(m / mu)).sum() / t, 100 * (s * np.log(mu / m)).sum() / ell


def decomposicao(ds):
    """E0 e E8 em log-MQO e PPML (Newton), Branca x Negra x Indígena, janela recente."""
    d = pd.concat(ds, ignore_index=True)
    d = d[d.V2010.isin(["1", "2", "4", "5"]) & (d.V4039 > 0)].reset_index(drop=True)
    raca = np.column_stack([np.ones(len(d)), d.neg, d.V2010 == "5"]).astype("float32")
    idade = (d.V2009.clip(upper=80) // 5).astype(int).astype(str)
    blocos = [raca, np.log(d.V4039.to_numpy())[:, None].astype("float32")]
    for c in (idade, d.V2007, d.VD3004, d.UF, d.V1022, d.V1023, d.VD4009, d.VD4012, d.VD4011, d.VD4010):
        blocos.append(pd.get_dummies(c.astype(str), drop_first=True).to_numpy("float32"))
    X8 = np.hstack(blocos)
    w = (d.V1028 / d.V1028.mean()).to_numpy()
    y = (d.y / d.y.mean()).to_numpy()

    def xtwx(X, v):
        S = np.zeros((X.shape[1],) * 2)
        for i in range(0, len(X), 100_000):
            b = X[i:i + 100_000].astype(float)
            S += b.T @ (b * v[i:i + 100_000, None])
        return S

    def xtv(X, v):
        return sum(X[i:i + 100_000].astype(float).T @ v[i:i + 100_000] for i in range(0, len(X), 100_000))

    def ols(X):
        return np.linalg.lstsq(xtwx(X, w), xtv(X, w * np.log(y)), rcond=None)[0]

    def ppml(X):
        b = ols(X)
        for _ in range(50):
            mu = np.exp(X @ b)
            passo = np.linalg.lstsq(xtwx(X, w * mu), xtv(X, w * (y - mu)), rcond=None)[0]
            b = b + passo
            if np.abs(passo).max() < 1e-9:
                return b
        raise RuntimeError("PPML não convergiu")

    r = {}
    for nome, f in (("ols", ols), ("ppml", ppml)):
        e0, e8 = -f(raca)[1], -f(X8)[1]
        r[f"{nome}_sobra"] = 100 * (np.exp(e8) - 1)
        r[f"{nome}_assoc"] = 100 * (1 - e8 / e0)
    return r


def educacao(ds):
    d = pd.concat(ds, ignore_index=True)
    n = pd.to_numeric(d.VD3004, errors="coerce")

    def dif(faixa, ind):
        x = d[faixa].assign(y=ind[faixa].astype(float) * 100)
        return media(x, x.br) - media(x, x.neg)

    return (dif(d.V2009 == 19, n >= 5), dif(d.V2009.between(25, 29), n == 7),
            dif(d.V2009.between(18, 24), d.V3002 == "1"))


def anual(ano):
    fs = sorted(glob.glob(str(RAW / f"pnadc_anual_v2/visita1/parquet/ano={ano}/*.parquet")))
    d = pd.concat([pd.read_parquet(f, columns=["V1032", "V2005", "V2010", "VD5008"]) for f in fs])
    d["y"] = pd.to_numeric(d.VD5008, errors="coerce")
    d["V1028"] = pd.to_numeric(d.V1032)
    d = d[~d.V2005.astype(str).isin(["17", "18", "19"]) & d.y.notna()]
    raca = d.V2010.astype(str).astype(object)
    d["br"], d["neg"] = (raca == "1").to_numpy(bool), raca.isin(["2", "4"]).to_numpy(bool)
    return d


def rais(ano):
    s = {}
    for f in sorted(glob.glob(str(RAW / f"externos/rais/{ano}/*.parquet"))):
        d = pd.read_parquet(f, columns=["raca", "dez"])
        d = d[d.dez > 0]
        for k, v in d.groupby("raca").dez.agg(["sum", "count"]).iterrows():
            s[k] = s.get(k, 0) + v.to_numpy()
    return s


def calcular():
    r, z, pub, priv, H = {}, [], [], [], {}
    edu = {"2012": [], "rec": []}
    dec = []
    for a, t in TRIS:
        tot = ler(a, t)
        d = p1(tot)
        H[a, t] = {"n": hiato(d, d.neg), "preta": hiato(d, d.V2010 == "2"), "parda": hiato(d, d.V2010 == "4"),
                   "nom": hiato(d, d.neg, "VD4016")}
        z.append(z_dif(tot, d))
        s = d.VD4009.astype(str).str.zfill(2)
        x, v = d[s.isin(["05", "06", "07"])], d[s.isin(["01", "02", "03", "04"])]
        pub.append(hiato(x, x.neg))
        priv.append(hiato(v, v.neg))
        if (a, t) in ((2019, 4), (2022, 4)):
            f = d[s.isin(["01", "03", "05", "07"])]
            H[a, t]["formal"] = hiato(f, f.neg, "VD4016")
        if (a, t) in A2012 + RECENTE:
            edu["2012" if a == 2012 else "rec"].append(
                tot.loc[tot.V2009.between(18, 29), ["V1028", "V2009", "VD3004", "V3002", "br", "neg"]])
        if (a, t) in RECENTE:
            dec.append(d.drop(columns=["UPA", "Estrato", "V3002"]))
        if (a, t) == (2026, 2):
            hom, mul = d.V2007 == "1", d.V2007 == "2"
            r["mn_hb"] = 100 * media(d, mul & d.neg) / media(d, hom & d.br)
            dom = d.assign(y=100.0 * s.isin(["03", "04"]).to_numpy(float))
            r["domest_n"], r["domest_b"] = media(dom, mul & d.neg), media(dom, mul & d.br)
            r["theil_t"], r["theil_l"] = theil(d)
            fim = media(d, d.br), media(d, d.neg), d.V1028[d.neg].sum() / d.V1028.sum()
        print(a, t, round(H[a, t]["n"], 2), round(z[-1], 2), flush=True)
    r.update(H_2012T1=H[2012, 1]["n"], H_2026T2=H[2026, 2]["n"], z_min=min(z), z_max=max(z),
             H_2020T4=H[2020, 4]["n"], H_2021T4=H[2021, 4]["n"])
    for g in ("preta", "parda"):
        r[f"queda21_{g}"] = H[2020, 3][g] - H[2021, 4][g]
        r[f"queda_{g}"] = H[2012, 1][g] - H[2026, 2][g]
    r["queda_nac"] = H[2012, 1]["nom"] - H[2026, 2]["nom"]
    r["queda21_nac"] = H[2020, 3]["nom"] - H[2021, 4]["nom"]
    r["pnadc_formal"] = H[2019, 4]["formal"] - H[2022, 4]["formal"]
    for nome, v in (("pub", pub), ("priv", priv)):
        r[f"{nome}_min"], r[f"{nome}_max"], r[f"{nome}_med"] = min(v), max(v), float(np.median(v))
    r["pub_menor"] = int(sum(np.array(pub) < np.array(priv)))
    for k, ds in edu.items():
        r[f"em19_{k}"], r[f"sup_{k}"], r[f"freq_{k}"] = educacao(ds)
    r.update(decomposicao(dec))
    for ano in (2012, 2025):
        d = anual(ano)
        r[f"dpc_{ano}"] = hiato(d, d.neg)
    d = d.assign(y=100.0 * (d.y < 1518 / 2).to_numpy(float))
    r["pob_n"], r["pob_b"] = media(d, d.neg), media(d, d.br)
    for ano in (2019, 2022):
        s = rais(ano)
        print("RAIS", ano, {k: int(v[1]) for k, v in s.items()}, flush=True)
        n = [v for k, v in s.items() if str(k).lower() in ("negra", "preta", "parda", "n", "4", "8", "04", "08")]
        b = [v for k, v in s.items() if str(k).lower() in ("branca", "b", "2", "02")]
        n, b = np.sum(n, axis=0), np.sum(b, axis=0)
        r[f"rais_{ano}"] = 100 * ((b[0] / b[1]) / (n[0] / n[1]) - 1)
    t = 0.0
    for f in sorted(glob.glob(str(RAW / "pnadc_pares_r824/*.parquet"))):
        d = pd.read_parquet(f, columns=["w", "idade", "r0", "r1", "y0", "y1"])
        d = d[(d.idade >= 18) & (d.y0 > 0) & (d.y1 > 0)]
        d["r0"], d["r1"] = (pd.to_numeric(d[c], errors="coerce") for c in ("r0", "r1"))
        n0, n1 = d.r0.isin([2, 4]), d.r1.isin([2, 4])
        t += (d.w[(d.r0 == 1) & n1].sum() - d.w[n0 & (d.r1 == 1)].sum()) / d.w.sum()
    r["troca"] = 100 * t
    mb, mn, sn = fim
    for nome, x in (("adv_3", 0.03), ("adv_t", t)):  # devolve x da população à Branca, com renda = média branca
        r[nome] = r["H_2012T1"] - 100 * (mb * (sn - x) / (sn * mn - x * mb) - 1)
    return r


def main():
    r = calcular()
    t = pd.DataFrame(ALVOS, columns=["chave", "afirmacao", "publicado", "tolerancia"])
    t["recalculado"] = [float(r[k]) for k in t.chave]
    t["diferenca"] = t.recalculado - t.publicado
    t["bate"] = t.diferenca.abs() <= t.tolerancia + 1e-9
    t.round(4).to_csv(SAIDA, index=False, lineterminator="\n", encoding="utf-8")
    print(t.drop(columns="chave").round(3).to_string())
    print(f"{int(t.bate.sum())} de {len(t)} batem")


if __name__ == "__main__":
    main()
