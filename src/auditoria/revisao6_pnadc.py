"""Revisão 6, Fase B: recálculo dos números N1, N2, N3, N5, N9, N10, N12, N13, N14 e N15 do extrato da PNAD Contínua.

Não importa nada de `src/`. Lê só `data/raw` (extrato trimestral v2, pesos replicados e a planilha oficial do deflator).
As leituras e as tolerâncias estão em `docs/auditoria/revisao6_verificacao.md` (seção 3), escritas antes de rodar.

Uso: .venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_pnadc.py
Saída: docs/auditoria/revisao6_pnadc.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = RAIZ / "data/raw/pnadc_extraido_v2/parquet"
REPLICADOS = RAIZ / "data/raw/pnadc_extraido_v2/pesos_replicados"
DEFLATOR = RAIZ / "data/raw/pnadc_extraido/_tmp/deflatores/deflator_PNADC_2026_trimestral_040506.xls"
SAIDA = RAIZ / "docs/auditoria/revisao6_pnadc.json"

COLS = ["UF", "UPA", "Estrato", "V1028", "V2007", "V2009", "V2010", "VD4001", "VD4002", "VD4009", "VD4016",
        "VD3004"]
TRIM = {"01-02-03": 1, "04-05-06": 2, "07-08-09": 3, "10-11-12": 4}


def trimestres() -> list[tuple[int, int]]:
    out = []
    for a in sorted(EXTRATO.glob("ano=*")):
        for t in sorted(a.glob("trimestre=*")):
            out.append((int(a.name.split("=")[1]), int(t.name.split("=")[1])))
    return out


def deflator() -> pd.DataFrame:
    x = pd.read_excel(DEFLATOR)
    x = x[x["trim"].isin(TRIM)].copy()
    x["tri"] = x["trim"].map(TRIM)
    return x.rename(columns={"Ano": "ano", "Habitual": "defl"})[["ano", "tri", "UF", "defl"]]


def ler(ano: int, tri: int, defl: pd.DataFrame) -> pd.DataFrame:
    d = pd.read_parquet(EXTRATO / f"ano={ano}" / f"trimestre={tri}", columns=COLS)
    f = defl[(defl.ano == ano) & (defl.tri == tri)].set_index("UF")["defl"]
    d["defl"] = d["UF"].astype(int).map(f).to_numpy()
    if d["defl"].isna().any():
        raise RuntimeError(f"deflator ausente em {ano}T{tri}")
    d["idade"] = d["V2009"]
    d["branca"] = d["V2010"] == "1"
    d["negra"] = d["V2010"].isin(["2", "4"])
    d["p1"] = (d["VD4002"] == "1") & (d["idade"] >= 18) & (d["VD4016"] > 0)
    d["real"] = np.where(d["p1"], d["VD4016"] * d["defl"], 0.0)
    return d


def media(y, w, m):
    return float(np.sum(w[m] * y[m]) / np.sum(w[m]))


def hiato(y, w, mb, mn):
    return 100 * (media(y, w, mb) / media(y, w, mn) - 1)


def infl_hiato(y, w, mb, mn):
    """Influência linearizada de H = 100 (M_B/M_N − 1), por pessoa."""
    Wb, Wn = w[mb].sum(), w[mn].sum()
    Mb, Mn = media(y, w, mb), media(y, w, mn)
    zb = np.where(mb, w * (y - Mb) / Wb, 0.0)
    zn = np.where(mn, w * (y - Mn) / Wn, 0.0)
    return 100 * (zb / Mn - Mb * zn / Mn**2)


def theil_entre(y, w, grupo):
    """% da desigualdade (Theil T) entre grupos."""
    mu = np.sum(w * y) / w.sum()
    tt = np.sum(w * (y / mu) * np.log(y / mu)) / w.sum()
    tb = 0.0
    for g in np.unique(grupo):
        m = grupo == g
        sg, mug = w[m].sum() / w.sum(), np.sum(w[m] * y[m]) / w[m].sum()
        tb += sg * (mug / mu) * np.log(mug / mu)
    return 100 * tb / tt


def n2_theil(defl) -> dict:
    out = {}
    for ano, tri in [(2012, 1), (2019, 4), (2025, 2), (2026, 2)]:
        d = pd.read_parquet(EXTRATO / f"ano={ano}" / f"trimestre={tri}",
                            columns=COLS + ["V1008", "V1014", "V2003"])
        r = pd.read_parquet(REPLICADOS / f"ano={ano}" / f"trimestre={tri}")
        chave = ["UPA", "V1008", "V1014", "V2003"]
        if r.duplicated(chave).any() or d.duplicated(chave).any():
            raise RuntimeError("chave das réplicas não é única")
        d = d.merge(r.drop(columns=["V1028"]), on=chave, how="left", validate="1:1")
        f = defl[(defl.ano == ano) & (defl.tri == tri)].set_index("UF")["defl"]
        d["defl"] = d["UF"].astype(int).map(f)
        m = (d["VD4002"] == "1") & (d["V2009"] >= 18) & (d["VD4016"] > 0) & d["V2010"].isin(["1", "2", "3", "4", "5"])
        d = d[m]
        y = (d["VD4016"] * d["defl"]).to_numpy()
        g = d["V2010"].map({"1": "B", "2": "N", "4": "N", "3": "A", "5": "I"}).to_numpy()
        th = theil_entre(y, d["V1028"].to_numpy(), g)
        reps = [c for c in d.columns if c.startswith("V1028") and c != "V1028"]
        if len(reps) != 200 or d[reps].isna().any().any():
            raise RuntimeError(f"réplicas incompletas em {ano}T{tri}")
        tr = np.array([theil_entre(y, d[c].to_numpy(), g) for c in reps])
        ep = float(np.sqrt(np.sum((tr - th) ** 2) / (len(reps) - 1)))
        out[f"{ano}T{tri}"] = {"theil_entre_pct": th, "ep_replicas": ep}
        print(f"N2 {ano}T{tri}: Theil entre = {th:.3f}%, EP réplicas = {ep:.4f}", flush=True)
    return out


def main() -> int:
    defl = deflator()
    qs = trimestres()
    print(f"{len(qs)} trimestres: {qs[0]} a {qs[-1]}", flush=True)
    serie = []
    upa_zH, upa_zd = {}, {}          # N15: influência por (Estrato, UPA), uma coluna por trimestre
    janelas = {"2012": [], "2025T3-2026T2": []}
    res = {}
    for k, (ano, tri) in enumerate(qs):
        d = ler(ano, tri, defl)
        w = d["V1028"].to_numpy()
        y = d["real"].to_numpy()
        b, n = d["branca"].to_numpy(), d["negra"].to_numpy()
        p1 = d["p1"].to_numpy()
        mulher = (d["V2007"] == "2").to_numpy()
        adulto = (d["idade"] >= 18).to_numpy()
        lin = {"ano": ano, "tri": tri}
        lin["H_P1"] = hiato(y, w, b & p1, n & p1)
        lin["H_P1_mulher"] = hiato(y, w, b & p1 & mulher, n & p1 & mulher)
        lin["H_P4_mulher"] = hiato(y, w, b & adulto & mulher, n & adulto & mulher)
        lin["H_P4"] = hiato(y, w, b & adulto, n & adulto)
        pub = d["VD4009"].isin(["05", "06", "07"]).to_numpy()
        lin["H_publico"] = hiato(y, w, b & p1 & pub, n & p1 & pub)
        # desocupação 14+ (p.p.)
        ft = ((d["VD4001"] == "1") & (d["idade"] >= 14)).to_numpy()
        des = ft & (d["VD4002"] == "2").to_numpy()
        dq = 100 * w[des].sum() / w[ft].sum()
        lin["desoc"] = dq
        serie.append(lin)
        # influências por UPA (N15)
        zH = np.where(adulto, infl_hiato(y, w, b & adulto, n & adulto), 0.0)
        zd = np.where(ft, 100 * w * (des.astype(float) - dq / 100) / w[ft].sum(), 0.0)
        chave = d["Estrato"].astype(str) + "|" + d["UPA"].astype(str)
        sH = pd.Series(zH).groupby(chave.to_numpy()).sum()
        sd = pd.Series(zd).groupby(chave.to_numpy()).sum()
        upa_zH[k], upa_zd[k] = sH, sd
        # pontos isolados
        if (ano, tri) == (2012, 1):
            res["N14_H_P1_2012T1"] = lin["H_P1"]
        if (ano, tri) == (2020, 4):
            res["N9_H_P1_2020T4"] = lin["H_P1"]
        if (ano, tri) == (2026, 2):
            fem_p1 = mulher & p1 & b
            dom = d["VD4009"].isin(["03", "04"]).to_numpy()
            res["N10_pct_domesticas_brancas_2026T2"] = 100 * w[fem_p1 & dom].sum() / w[fem_p1].sum()
            fem_n = mulher & p1 & n
            res["N10_controle_negras"] = 100 * w[fem_n & dom].sum() / w[fem_n].sum()
        if (ano, tri) in [(2019, 4), (2022, 4)]:
            nom = d["VD4016"].to_numpy()
            form = d["VD4009"].isin(["01", "03", "05", "07"]).to_numpy()
            pf = (d["VD4002"] == "1").to_numpy() & adulto & (nom > 0) & form
            res[f"N1_H_formal_{ano}T4"] = hiato(np.nan_to_num(nom), w, b & pf, n & pf)
        # E1: superior completo aos 25–29 (todas as pessoas)
        jan = "2012" if ano == 2012 else ("2025T3-2026T2" if (ano, tri) >= (2025, 3) else None)
        if jan:
            m = ((d["idade"] >= 25) & (d["idade"] <= 29)).to_numpy()
            janelas[jan].append(pd.DataFrame({"w": w[m], "sup": (d["VD3004"] == "7").to_numpy()[m],
                                              "b": b[m], "n": n[m]}))
        print(f"{ano}T{tri}: H_P1 {lin['H_P1']:.3f} H_P4 {lin['H_P4']:.3f} pub {lin['H_publico']:.2f} "
              f"desoc {dq:.2f}", flush=True)

    s = pd.DataFrame(serie)
    res["N1_delta"] = res["N1_H_formal_2019T4"] - res["N1_H_formal_2022T4"]
    res["N3_mediana_publico"] = float(s["H_publico"].median())
    res["N3_min_max_publico"] = [float(s["H_publico"].min()), float(s["H_publico"].max())]
    s["delta_mulher"] = s["H_P4_mulher"] - s["H_P1_mulher"]
    res["N5_media_delta_mulher"] = float(s["delta_mulher"].mean())
    res["N5_min_max"] = [float(s["delta_mulher"].min()), float(s["delta_mulher"].max())]
    for jan, nome in [("2012", "N12"), ("2025T3-2026T2", "N13")]:
        e = pd.concat(janelas[jan])
        pb = 100 * e.w[e.b & e.sup].sum() / e.w[e.b].sum()
        pn = 100 * e.w[e.n & e.sup].sum() / e.w[e.n].sum()
        res[f"{nome}_dif_superior_25_29"] = pb - pn
        res[f"{nome}_branca_negra"] = [pb, pn]

    # N15: OLS e EP de desenho conjunto
    for rotulo, pand in [("pand_2020T1_2021T4", lambda a, t: 2020 <= a <= 2021),
                         ("pand_2020T2_2021T4", lambda a, t: (a == 2020 and t >= 2) or a == 2021)]:
        T = len(s)
        X = np.column_stack([np.ones(T), np.arange(T), s["desoc"].to_numpy(),
                             [1.0 if pand(a, t) else 0.0 for a, t in zip(s.ano, s.tri)],
                             (s.tri == 2).astype(float), (s.tri == 3).astype(float), (s.tri == 4).astype(float)])
        yv = s["H_P4"].to_numpy()
        A_inv = np.linalg.inv(X.T @ X)
        beta = A_inv @ X.T @ yv
        r = yv - X @ beta
        kc = 2
        a = (A_inv @ X.T)[kc]                       # ∂c/∂y_q
        g = np.array([(A_inv @ (np.eye(X.shape[1])[kc] * r[q] - X[q] * beta[kc]))[kc] for q in range(T)])
        ZH = pd.DataFrame(upa_zH).fillna(0.0)
        Zd = pd.DataFrame(upa_zd).reindex(ZH.index.union(pd.DataFrame(upa_zd).index)).fillna(0.0)
        ZH = ZH.reindex(Zd.index).fillna(0.0)
        zc = ZH.to_numpy() @ a + Zd.to_numpy() @ g
        estr = pd.Series(ZH.index.str.split("|").str[0])
        zs = pd.Series(zc)
        nh = estr.map(estr.value_counts())
        dev = zs - zs.groupby(estr).transform("mean")
        unica = nh == 1
        dev[unica] = zs[unica] - zs.mean()
        fator = np.where(unica, 1.0, nh / (nh - 1).clip(lower=1))
        ep = float(np.sqrt(np.sum(fator * dev**2)))
        res[f"N15_{rotulo}"] = {"c": float(beta[kc]), "ep_desenho": ep, "ic": [float(beta[kc] - 1.96 * ep),
                                float(beta[kc] + 1.96 * ep)], "n_upas": int(len(zs)), "estratos_upa_unica": int(unica.sum())}
    res["N2"] = n2_theil(defl)
    res["serie"] = s.to_dict(orient="records")
    SAIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for k, v in res.items():
        if k != "serie":
            print(k, v)
    return 0


if __name__ == "__main__":
    sys.exit(main())
