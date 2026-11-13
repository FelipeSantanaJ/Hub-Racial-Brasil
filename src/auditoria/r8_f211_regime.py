"""Rumo ao 8, ficha R8.2.11 (exploratória): quebra de regime na coleta de 2020–2021 e a queda do hiato.

E1 (regime) sai de pares de entrevistas consecutivas, com as chaves da R8.2.4 e a renda nominal e a ocupação dos dois lados
(data/raw/pnadc_pares_r8211, não versionado). E2–E5 saem do microdado trimestral, com multiplicadores de Rao-Wu comuns a
todos os trimestres (chave Estrato × UPA), para que médias de trimestres e diferenças entre pontas tenham a covariância certa.
As regras operacionais estão na ficha, §10 ("fixadas antes de rodar").

Uso: python -m src.auditoria.r8_f211_regime [pares|e1|somas|analise|tudo]
"""
from __future__ import annotations

import json
import sys

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.processing.agregacoes_pnadc import PARQUET_GLOB
from src.processing.bloco_a import multiplicadores_rao_wu

PARES = b.REPO_ROOT / "data" / "raw" / "pnadc_pares_r8211"
SOMAS = b.REPO_ROOT / "data" / "raw" / "r8211_somas.npz"
N_BOOT = 500
SEED = 8211
LIMIAR_PP = 10.0
MIN_KISH = 30
VIS = {"v1": lambda v: v == 1, "v25": lambda v: v >= 2, "todas": lambda v: v >= 1}
SAIDA = b.SAIDA


def _tri(a: int, t: int) -> str:
    return f"""SELECT m.Estrato, m.UPA, m.V1008, m.V1014, CAST(m.V1016 AS INTEGER) AS visita, m.V2003, m.V2007, m.V2008,
        m.V20081, m.V20082, m.V2009 AS idade, m.V2010, m.V1028, m.VD4002, m.VD4016, m.V4010
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m WHERE m.ano = {a} AND m.trimestre = {t}"""


def gerar_pares() -> None:
    """Mesmas chaves e mesmo descarte de duplicatas de `r8_f2_painel.gerar_pares`; guarda VD4002, VD4016 e V4010 dos dois lados."""
    PARES.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET memory_limit = '4GB'")
    tri = b.pares_trimestres()
    for (a0, t0), (a1, t1) in zip(tri[:-1], tri[1:]):
        con.execute(f"CREATE OR REPLACE TABLE b0 AS {_tri(a0, t0)}")
        con.execute(f"CREATE OR REPLACE TABLE b1 AS {_tri(a1, t1)}")
        con.execute(f"""CREATE OR REPLACE TABLE p AS
            SELECT {a0} AS ano, {t0} AS trimestre, b0.Estrato AS estrato, b0.UPA AS upa, b0.V1028 AS w, b0.visita,
                   b0.V2010 AS r0, b1.V2010 AS r1, b0.VD4002 AS o0, b1.VD4002 AS o1, b0.VD4016 AS y0, b1.VD4016 AS y1,
                   b0.V4010 AS c0, b1.V4010 AS c1, b0.V1008, b0.V2003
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


def _pct(w: np.ndarray, igual: np.ndarray, base: np.ndarray) -> float:
    return 100 * float((w * (igual & base)).sum() / (w * base).sum())


def e1() -> pd.DataFrame:
    """% de pares com renda nominal, ocupação e cor/raça idênticas, por trimestre de origem, total e por grupo de origem."""
    linhas = []
    for a, t in b.pares_trimestres(ate=(2026, 1)):
        p = pd.read_parquet(PARES / f"{a}_{t}.parquet")
        w = p["w"].to_numpy(float)
        racas_ok = p["r0"].isin(list("12345")).to_numpy(bool) & p["r1"].isin(list("12345")).to_numpy(bool)
        y0, y1 = p["y0"].to_numpy(float), p["y1"].to_numpy(float)
        p1 = ((p["o0"] == "1") & (p["o1"] == "1")).to_numpy(bool) & (np.nan_to_num(y0) > 0) & (np.nan_to_num(y1) > 0)
        c0, c1 = p["c0"].astype("string"), p["c1"].astype("string")
        cdef = lambda c: c.notna().to_numpy(bool) & ~c.fillna("0000").isin(["0000", "0", ""]).to_numpy(bool)  # noqa: E731
        oc = ((p["o0"] == "1") & (p["o1"] == "1")).to_numpy(bool) & cdef(c0) & cdef(c1)
        ren_ig = p1 & (y0 == y1)
        oc_ig = oc & (c0.fillna("").to_numpy(object) == c1.fillna("").to_numpy(object))
        rac_ig = racas_ok & (p["r0"].to_numpy(object) == p["r1"].to_numpy(object))
        dom = {"total": np.ones(len(p), bool), "Branca": p["r0"].isin(["1"]).to_numpy(bool),
               "Negra": p["r0"].isin(["2", "4"]).to_numpy(bool)}
        for g, m in dom.items():
            linhas.append({"ano": a, "tri": t, "grupo": g, "n_renda": int((p1 & m).sum()), "renda_igual": _pct(w, ren_ig, p1 & m),
                           "n_ocup": int((oc & m).sum()), "ocup_igual": _pct(w, oc_ig, oc & m),
                           "n_raca": int((racas_ok & m).sum()), "raca_igual": _pct(w, rac_ig, racas_ok & m)})
    return pd.DataFrame(linhas)


def janela(e: pd.DataFrame) -> dict:
    """Regra da ficha: pares com renda idêntica (total) acima da média de 2012–2019 + 10 p.p. Trimestres "dentro" = de
    destino do primeiro ao do último par da janela (§10)."""
    tot = e[e["grupo"] == "total"]
    ref = float(tot.loc[tot["ano"] <= 2019, "renda_igual"].mean())
    dentro = tot[tot["renda_igual"] > ref + LIMIAR_PP]
    tri = b.pares_trimestres()
    pos = [tri.index((int(a), int(t))) for a, t in zip(dentro["ano"], dentro["tri"])]
    ini, fim = tri[min(pos) + 1], tri[max(pos) + 1]
    return {"media_2012_2019": ref, "limiar": ref + LIMIAR_PP,
            "pares_na_janela": [b.nome_q(int(a), int(t)) for a, t in zip(dentro["ano"], dentro["tri"])],
            "contigua": max(pos) - min(pos) + 1 == len(pos), "tri_ini": list(ini), "tri_fim": list(fim)}


def _multiplicadores() -> tuple[pd.DataFrame, np.ndarray]:
    con = duckdb.connect()
    u = con.execute(f"""SELECT DISTINCT Estrato, UPA FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
                        ORDER BY Estrato, UPA""").df()
    cod, mult = multiplicadores_rao_wu(u["UPA"].to_numpy(), u["Estrato"].to_numpy(), N_BOOT, SEED)
    u["linha"] = cod
    return u, mult


def _colunas(d: pd.DataFrame) -> tuple[list[str], np.ndarray]:
    """Colunas cuja soma por UPA basta para todos os estimandos: Σw·y e Σw em P1 por visita × grupo; Σw de 18+ por visita
    × (Branca, raça válida)."""
    v = pd.to_numeric(d["V1016"]).to_numpy()
    y, w = d["renda"].to_numpy(float), d["w"].to_numpy(float)
    p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
    yy = np.nan_to_num(y)
    gb, gn = b.dominio(d, "Branca"), b.dominio(d, "Negra")
    valida = d["raca"].notna().to_numpy(bool)
    nomes, cols = [], []
    for nv, f in VIS.items():
        mv = f(v)
        for g, mg in (("B", gb), ("N", gn)):
            m = mv & mg & p1
            nomes += [f"wy_{nv}_{g}", f"w_{nv}_{g}"]
            cols += [w * yy * m, w * m]
        nomes += [f"pop_{nv}_B", f"pop_{nv}_T"]
        cols += [w * (mv & gb), w * (mv & valida)]
    return nomes, np.column_stack(cols)


def somas() -> None:
    """Somas pontuais e replicadas (Rao-Wu comum) por trimestre; n e n de Kish por visita × grupo em P1."""
    u, mult = _multiplicadores()
    chave = u.set_index(["Estrato", "UPA"])["linha"]
    tri = b.pares_trimestres()
    pontos, reps, diag = [], [], []
    for a, t in tri:
        d = b.micro(a, t)
        nomes, X = _colunas(d)
        linha = chave.reindex(pd.MultiIndex.from_arrays([d["Estrato"], d["UPA"]])).to_numpy()
        assert not np.isnan(linha.astype(float)).any()
        ul, inv = np.unique(linha.astype(int), return_inverse=True)
        agg = np.zeros((len(ul), X.shape[1]))
        np.add.at(agg, inv, X)
        pontos.append(X.sum(axis=0))
        reps.append(agg.T @ mult[ul])  # k × N_BOOT
        v = pd.to_numeric(d["V1016"]).to_numpy()
        p1 = d["p1"].to_numpy(bool) & np.isfinite(d["renda"].to_numpy(float))
        w = d["w"].to_numpy(float)
        for nv, f in VIS.items():
            for g in ("Branca", "Negra"):
                m = f(v) & b.dominio(d, g) & p1
                diag.append({"ano": a, "tri": t, "visita": nv, "grupo": g, "n": int(m.sum()),
                             "n_kish": float(w[m].sum() ** 2 / (w[m] ** 2).sum()) if m.any() else 0.0})
        print(f"somas {a}T{t}", flush=True)
    np.savez_compressed(SOMAS, nomes=np.array(nomes), pontos=np.stack(pontos), reps=np.stack(reps),
                        tri=np.array(tri))
    pd.DataFrame(diag).to_csv(SAIDA / "r8_f211_n_visita.csv", index=False)


class Somas:
    """Acesso às somas: `s(nome, tris)` devolve (ponto, réplicas) somados nos trimestres dados (H anual = agregado)."""

    def __init__(self):
        z = np.load(SOMAS)
        self.nomes = list(z["nomes"])
        self.pontos, self.reps = z["pontos"], z["reps"]
        self.tri = [tuple(int(x) for x in q) for q in z["tri"]]

    def s(self, nome: str, tris) -> tuple[float, np.ndarray]:
        i = [self.tri.index(tuple(q)) for q in tris]
        k = self.nomes.index(nome)
        return float(self.pontos[i, k].sum()), self.reps[i, k, :].sum(axis=0)

    def h(self, vis: str, tris) -> tuple[float, np.ndarray]:
        (sb, rb), (wb, rwb) = self.s(f"wy_{vis}_B", tris), self.s(f"w_{vis}_B", tris)
        (sn, rn), (wn, rwn) = self.s(f"wy_{vis}_N", tris), self.s(f"w_{vis}_N", tris)
        return 100 * ((sb / wb) / (sn / wn) - 1), 100 * ((rb / rwb) / (rn / rwn) - 1)

    def pct_branca(self, vis: str, tris) -> tuple[float, np.ndarray]:
        (p, r), (pt, rt) = self.s(f"pop_{vis}_B", tris), self.s(f"pop_{vis}_T", tris)
        return 100 * p / pt, 100 * r / rt


def _linha(nome: str, ponto: float, rep: np.ndarray, **extra) -> dict:
    ep = float(np.std(rep, ddof=1))
    return {"estatistica": nome, "valor": ponto, "ep": ep, "ic_inf": ponto - b.Z95 * ep, "ic_sup": ponto + b.Z95 * ep, **extra}


def _inclinacao(xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Inclinação MQO (p.p./ano) de cada coluna de ys (trimestres × réplicas) em xs (anos)."""
    xc = xs - xs.mean()
    return (xc[:, None] * (ys - ys.mean(axis=0))).sum(axis=0) / (xc ** 2).sum()


def analise() -> None:
    jan = json.loads((SAIDA / "r8_f211_janela.json").read_text(encoding="utf-8"))
    S = Somas()
    tri = S.tri
    i0, i1 = tri.index(tuple(jan["tri_ini"])), tri.index(tuple(jan["tri_fim"]))
    periodos = {"antes": tri[:i0], "dentro": tri[i0:i1 + 1], "depois": tri[i1 + 1:]}
    ano12 = [(2012, t) for t in (1, 2, 3, 4)]
    ano26 = [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]

    # E2: Δvis por trimestre e médias por período
    serie = []
    dv = {}
    for q in tri:
        h25, r25 = S.h("v25", [q])
        h1, r1 = S.h("v1", [q])
        ht, rt = S.h("todas", [q])
        dv[q] = (h25 - h1, r25 - r1)
        serie.append({"ano": q[0], "tri": q[1], "H_todas": ht, "ep_H_todas": float(np.std(rt, ddof=1)), "H_v1": h1,
                      "ep_H_v1": float(np.std(r1, ddof=1)), "H_v25": h25, "dvis": h25 - h1, "ep_dvis": float(np.std(r25 - r1, ddof=1)),
                      "pct_branca_v1": S.pct_branca("v1", [q])[0], "pct_branca_v25": S.pct_branca("v25", [q])[0],
                      "periodo": next(k for k, v in periodos.items() if q in v)})
    pd.DataFrame(serie).to_csv(SAIDA / "r8_f211_serie.csv", index=False)
    res = []
    med = {}
    for k, qs in periodos.items():
        p = float(np.mean([dv[q][0] for q in qs]))
        r = np.mean([dv[q][1] for q in qs], axis=0)
        med[k] = (p, r)
        res.append(_linha(f"E2 média Δvis {k}", p, r, n_tri=len(qs)))
    res.append(_linha("E2 (b) média Δvis dentro − antes", med["dentro"][0] - med["antes"][0], med["dentro"][1] - med["antes"][1]))
    res.append(_linha("E2 média Δvis depois − antes (descritivo)", med["depois"][0] - med["antes"][0], med["depois"][1] - med["antes"][1]))

    # E3: D_v1 e D_v1 − D, pontas trimestrais e anuais
    for rot, a, z in (("trimestral 2012T1 × 2026T2", [(2012, 1)], [(2026, 2)]), ("anual 2012 × 2025T3–2026T2", ano12, ano26)):
        (ha1, ra1), (hz1, rz1) = S.h("v1", a), S.h("v1", z)
        (ha, ra), (hz, rz) = S.h("todas", a), S.h("todas", z)
        res.append(_linha(f"E3 D {rot}", ha - hz, ra - rz))
        res.append(_linha(f"E3 D_v1 {rot}", ha1 - hz1, ra1 - rz1))
        res.append(_linha(f"E3 D_v1 − D {rot}", (ha1 - hz1) - (ha - hz), (ra1 - rz1) - (ra - rz)))

    # E5: 2020T3 → 2021T4
    a, z = [(2020, 3)], [(2021, 4)]
    (ha1, ra1), (hz1, rz1) = S.h("v1", a), S.h("v1", z)
    (ha, ra), (hz, rz) = S.h("todas", a), S.h("todas", z)
    res.append(_linha("E5 D 2020T3 × 2021T4", ha - hz, ra - rz))
    res.append(_linha("E5 D_v1 2020T3 × 2021T4", ha1 - hz1, ra1 - rz1))
    res.append(_linha("E5 D_v1 − D 2020T3 × 2021T4", (ha1 - hz1) - (ha - hz), (ra1 - rz1) - (ra - rz)))

    # E4: % Branca por visita; inclinações 2012–2019 e 2020+
    pre = [q for q in tri if q[0] <= 2019]
    pos = [q for q in tri if q[0] >= 2020]
    incl = {}
    for vis in ("v1", "v25"):
        for nome, qs in (("2012–2019", pre), ("2020–2026T2", pos)):
            xs = np.array([q[0] + (q[1] - 1) / 4 for q in qs])
            pts = np.array([S.pct_branca(vis, [q])[0] for q in qs])
            rps = np.stack([S.pct_branca(vis, [q])[1] for q in qs])
            ip, ir = float(_inclinacao(xs, pts[:, None])[0]), _inclinacao(xs, rps)
            incl[(vis, nome)] = _linha(f"E4 inclinação % Branca {vis} {nome} (p.p./ano)", ip, ir)
            res.append(incl[(vis, nome)])
    for nome, qs in (("2012T1", [(2012, 1)]), ("2019T4", [(2019, 4)]), ("2026T2", [(2026, 2)])):
        for vis in ("v1", "v25"):
            res.append(_linha(f"E4 % Branca {vis} {nome}", *S.pct_branca(vis, qs)))
    out = pd.DataFrame(res)
    out.to_csv(SAIDA / "r8_f211_resultados.csv", index=False)

    # Regras de decisão
    g = out.set_index("estatistica")
    da = g.loc["E3 D_v1 − D anual 2012 × 2025T3–2026T2"]
    db = g.loc["E2 (b) média Δvis dentro − antes"]
    v1pre, v1pos = incl[("v1", "2012–2019")], incl[("v1", "2020–2026T2")]
    v25pos = incl[("v25", "2020–2026T2")]
    regra = {
        "a_quebra_mexe_na_queda": bool(abs(da.valor) >= 2 and not (da.ic_inf <= 0 <= da.ic_sup)),
        "b_efeito_visita_mudou": bool(not (db.ic_inf <= 0 <= db.ic_sup)),
        "c_v1_no_ritmo_de_antes": bool(v1pre["ic_inf"] <= v1pos["valor"] <= v1pre["ic_sup"]),
        "c_v25_parou": bool(v25pos["ic_inf"] <= 0 <= v25pos["ic_sup"]),
    }
    regra["c_parada_vem_da_coleta"] = regra["c_v1_no_ritmo_de_antes"] and regra["c_v25_parou"]
    nv = pd.read_csv(SAIDA / "r8_f211_n_visita.csv")
    nv["q"] = list(zip(nv["ano"], nv["tri"]))
    v1 = nv[nv["visita"] == "v1"]
    h3 = {}
    for g_ in ("Branca", "Negra"):
        x = v1[v1["grupo"] == g_]
        ant = x[x["q"].isin(pre)]
        den = x[x["q"].isin(periodos["dentro"])]
        h3[g_] = {"n_2012_2019": [int(ant["n"].min()), int(ant["n"].max())], "n_dentro": [int(den["n"].min()), int(den["n"].max())]}
    sv = pd.DataFrame(serie)
    sv["q"] = list(zip(sv["ano"], sv["tri"]))
    ant, den = sv[sv["q"].isin(pre)], sv[sv["q"].isin(periodos["dentro"])]
    h3["pct_branca_v1"] = {"2012_2019": [float(ant["pct_branca_v1"].min()), float(ant["pct_branca_v1"].max())],
                           "dentro": [float(den["pct_branca_v1"].min()), float(den["pct_branca_v1"].max())]}
    h3["dentro_da_faixa"] = bool(all(h3[g_]["n_2012_2019"][0] <= h3[g_]["n_dentro"][0] for g_ in ("Branca", "Negra"))
                                 and h3["pct_branca_v1"]["2012_2019"][0] <= h3["pct_branca_v1"]["dentro"][0]
                                 and h3["pct_branca_v1"]["dentro"][1] <= h3["pct_branca_v1"]["2012_2019"][1])
    supr = nv[nv["n_kish"] < MIN_KISH]
    resumo = {"janela": jan, "periodos": {k: [b.nome_q(*q) for q in (v[0], v[-1])] if v else [] for k, v in periodos.items()},
              "regras": regra, "h3": h3, "celulas_suprimidas": supr[["ano", "tri", "visita", "grupo", "n_kish"]].to_dict("records")}
    (SAIDA / "r8_f211_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.set_option("display.width", 200, "display.max_rows", 100)
    print(out.round(3).to_string())
    print(json.dumps(resumo, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if modo in ("pares", "tudo"):
        gerar_pares()
    if modo in ("e1", "tudo"):
        e = e1()
        e.to_csv(SAIDA / "r8_f211_e1_regime.csv", index=False)
        j = janela(e)
        (SAIDA / "r8_f211_janela.json").write_text(json.dumps(j, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(j, ensure_ascii=False, indent=1))
    if modo in ("somas", "tudo"):
        somas()
    if modo in ("analise", "tudo"):
        analise()
