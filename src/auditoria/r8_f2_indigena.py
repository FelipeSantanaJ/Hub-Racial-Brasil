"""Rumo ao 8, ficha R8.2.9: decomposição do hiato Branca × Indígena, 117% no Censo 2022 × 40% na PNADC 2022T3.

Lê dos zips locais as variáveis que `censo2022_pessoas` não tem (P0220, P0250; D0120, D0140 do domicílio) e grava em
data/raw/externos/parquet/censo2022_r829 (não versionado). Passos e regra na ficha.

Uso: python -m src.auditoria.r8_f2_indigena [ingerir|medir|tudo]
Saídas: docs/auditoria/r8_f2_indigena_passos.csv e r8_f2_indigena_decisao.json
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.ingestion.censo_2022 import ORIGEM, UFS, _csv
from src.ingestion.externos_educacao import DESTINO, EXT
from src.processing.agregacoes_pnadc import PARQUET_GLOB

SAIDA_C = DESTINO / "censo2022_r829"
COLS_P = ["P0020", "P0100", "P0110", "P0130", "P0150", "P0180", "P0210", "P0220", "P0250", "P0950", "P1080", "MP1080"]
COLS_D = ["D0100", "D0120", "D0140"]
# P0180: categoria 05 = 20–24 anos (mesma seleção da I1)
BORDA_CENSO = {"05": 20, "06": 25, "07": 30, "08": 35, "09": 40, "10": 45, "11": 50, "12": 55, "13": 60, "14": 65, "15": 70, "16": 75, "17": 80}


def ingerir() -> None:
    SAIDA_C.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    tmp = Path(tempfile.mkdtemp(dir=EXT))
    try:
        for uf in UFS:
            alvo = SAIDA_C / f"uf={uf[:2]}.parquet"
            if alvo.exists():
                continue
            cp = _csv(ORIGEM / "microdados" / f"{uf}.zip", tmp, contem="Pessoas_")
            cd = _csv(ORIGEM / "microdados" / f"{uf}.zip", tmp, contem="Domic")
            sp, sd = ", ".join(f'p."{c}"' for c in COLS_P), ", ".join(f'd."{c}"' for c in COLS_D[1:])
            con.execute(f"""COPY (SELECT {sp}, {sd}
                FROM read_csv('{cp.as_posix()}', delim=';', header=true, all_varchar=true, encoding='latin-1') p
                LEFT JOIN read_csv('{cd.as_posix()}', delim=';', header=true, all_varchar=true, encoding='latin-1') d ON p."P0100" = d."D0100"
                WHERE p."P0130" IN ('01','05') AND p."P0180" BETWEEN '05' AND '17' AND p."P0210" IN ('1','5')
                  AND p."P0950" = '1' AND TRY_CAST(p."P1080" AS DOUBLE) > 0)
                TO '{alvo.as_posix()}' (FORMAT parquet)""")
            cp.unlink()
            cd.unlink()
            print(uf, flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def censo() -> pd.DataFrame:
    con = duckdb.connect()
    return con.execute(f"""SELECT CAST(P0020 AS INTEGER) uf, CAST(P0100 AS BIGINT) dom, CAST(P0110 AS DOUBLE) w, CAST(P0210 AS TINYINT) raca,
        P0220 = '1' AS indigena_p0220, P0250 AS lingua, P0150 AS sexo, P0180 AS fx, CAST(P1080 AS DOUBLE) y, MP1080 = '0' AS nao_imputado,
        D0120 AS setor, D0140 AS situacao FROM read_parquet('{(SAIDA_C / '*.parquet').as_posix()}')""").df()


def pnad(tris: list[tuple[int, int]], idade=20, var="VD4019") -> pd.DataFrame:
    con = duckdb.connect()
    f = " OR ".join(f"(m.ano={a} AND m.trimestre={t})" for a, t in tris)
    defl = "1.0" if len(tris) == 1 else "d.deflator_habitual"
    d = con.execute(f"""SELECT CAST(m.UF AS INTEGER) uf, CAST(m.UPA AS BIGINT) dom, CAST(m.Estrato AS BIGINT) est, CAST(m.V1028 AS DOUBLE) / {len(tris)} w,
        CASE m.V2010 WHEN '1' THEN 1 ELSE 5 END raca, m.V2007 sexo, m.V2009 idade, m.V1022 situacao, m.{var} * {defl} y
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        LEFT JOIN read_parquet('{b.DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE ({f}) AND m.V2009 >= {idade} AND m.V2010 IN ('1','5') AND m.VD4002 = '1' AND m.{var} > 0""").df()
    d["y"] = d["y"].astype(float)
    return d


def _h(d: pd.DataFrame, w: np.ndarray | None = None) -> tuple[float, float, int, float]:
    """(H, EP, n Indígena, n de Kish Indígena) na razão de médias Branca/Indígena; cluster = domicílio/UPA, estrato = UF/Estrato."""
    w_ = d["w"].to_numpy(float) if w is None else w
    y = d["y"].to_numpy(float)
    est = (d["est"] if "est" in d else d["uf"]).to_numpy()
    clu = (d["uf"].to_numpy(np.int64) * 10_000_000_000 + d["dom"].to_numpy(np.int64)) if "est" not in d else d["dom"].to_numpy(np.int64)
    br, ind = d["raca"].to_numpy() == 1, d["raca"].to_numpy() == 5
    h, ep, _, _ = b.hiato_ep(y, w_, clu, est, br, ind)
    return h, ep, int(ind.sum()), float(w_[ind].sum() ** 2 / (w_[ind] ** 2).sum())


def _p999(d: pd.DataFrame) -> pd.Series:
    y, w = d["y"].to_numpy(float), d["w"].to_numpy(float)
    c = float(np.quantile(y, 0.999, method="inverted_cdf", weights=w))
    return d["y"] <= c


def _repondera(c: pd.DataFrame, alvo: pd.DataFrame, chaves_c: list[str], chaves_a: list[str]) -> np.ndarray:
    """Pesos do Censo com, dentro de cada raça, a distribuição das células na PNADC. Célula só no Censo fica com peso 0."""
    a = alvo.groupby(["raca", *chaves_a], observed=True)["w"].sum().rename("wa").reset_index()
    a.columns = ["raca", *chaves_c, "wa"]
    a["sa"] = a["wa"] / a.groupby("raca")["wa"].transform("sum")
    x = c.groupby(["raca", *chaves_c], observed=True)["w"].sum().rename("wc").reset_index()
    x["sc"] = x["wc"] / x.groupby("raca")["wc"].transform("sum")
    m = x.merge(a, on=["raca", *chaves_c], how="left").fillna({"sa": 0.0})
    m["fator"] = m["sa"] / m["sc"]
    f = c[["raca", *chaves_c]].merge(m[["raca", *chaves_c, "fator"]], on=["raca", *chaves_c], how="left")["fator"].to_numpy(float)
    return c["w"].to_numpy(float) * f


def _sequencia(ordem: list[str], base_c: pd.DataFrame, base_p: pd.DataFrame, p12: pd.DataFrame) -> list[dict]:
    c, p = base_c, base_p
    wc = None
    h_c, ep_c, nc, kc = _h(c)
    h_p, ep_p, np_, kp = _h(p)
    d0 = h_c - h_p
    linhas = [{"passo": "0 base (I1)", "H_censo": h_c, "ep_censo": ep_c, "H_pnadc": h_p, "ep_pnadc": ep_p, "n_ind_pnadc": np_, "kish_pnadc": kp, "discrepancia": d0}]
    for passo in ordem:
        if passo == "amostra: 12 trimestres (2021–2023)":
            p = p12
        elif passo == "renda só não imputada no Censo":
            c, wc = c[c["nao_imputado"]], None
        elif passo == "topo até P99,9 nas duas fontes":
            c, p, wc = c[_p999(c)], p[_p999(p)], None
        elif passo == "UF × situação da PNADC no Censo (proxy de cobertura)":
            c = c.assign(sit=c["situacao"].astype(str), uf_=c["uf"].astype(int))
            q = p.assign(sit=p["situacao"].astype(str), uf_=p["uf"].astype(int))
            wc = _repondera(c, q, ["uf_", "sit"], ["uf_", "sit"])
            c = c.assign(w=wc)
            wc = None
        elif passo == "sexo × UF × idade da PNADC no Censo":
            c = c.assign(sx=c["sexo"].astype(str), uf_=c["uf"].astype(int),
                         ida=np.digitize(c["fx"].map(BORDA_CENSO).astype(float), [30, 40, 50, 60]))
            q = p.assign(sx=p["sexo"].astype(str), uf_=p["uf"].astype(int), ida=np.digitize(p["idade"].astype(float), [30, 40, 50, 60]))
            c = c.assign(w=_repondera(c, q, ["sx", "uf_", "ida"], ["sx", "uf_", "ida"]))
        m = c["w"] > 0
        h_c, ep_c, _, _ = _h(c[m])
        h_p, ep_p, np_, kp = _h(p)
        linhas.append({"passo": passo, "H_censo": h_c, "ep_censo": ep_c, "H_pnadc": h_p, "ep_pnadc": ep_p, "n_ind_pnadc": np_, "kish_pnadc": kp, "discrepancia": h_c - h_p})
    for i in range(1, len(linhas)):
        linhas[i]["reducao"] = linhas[i - 1]["discrepancia"] - linhas[i]["discrepancia"]
        linhas[i]["pct_de_D0"] = 100 * linhas[i]["reducao"] / d0
    return linhas


PROXY = "UF × situação da PNADC no Censo (proxy de cobertura)"
ORDEM = ["amostra: 12 trimestres (2021–2023)", "renda só não imputada no Censo", "topo até P99,9 nas duas fontes", PROXY, "sexo × UF × idade da PNADC no Censo"]


def medir() -> None:
    c = censo()
    p = pnad([(2022, 3)])
    p12 = pnad([(a, t) for a in (2021, 2022, 2023) for t in (1, 2, 3, 4)])
    print("censo", len(c), "pnad", len(p), len(p12), flush=True)
    seq = _sequencia(ORDEM, c, p, p12)
    inv = _sequencia(ORDEM[::-1], c, p, p12)
    t = pd.concat([pd.DataFrame(seq).assign(ordem="direta"), pd.DataFrame(inv).assign(ordem="inversa")], ignore_index=True)
    # sensibilidades laterais (não acumulam)
    lat = []
    def add(nome, cc, pp):
        hc, ec, _, _ = _h(cc)
        hp, ep, n, k = _h(pp)
        lat.append({"passo": f"lateral: {nome}", "H_censo": hc, "ep_censo": ec, "H_pnadc": hp, "ep_pnadc": ep, "n_ind_pnadc": n, "kish_pnadc": k, "discrepancia": hc - hp, "ordem": "lateral"})
    add("quesito P0220 = 1 no Censo, em vez de P0210 = 5", c[(c["raca"] == 1) | c["indigena_p0220"].fillna(False)].assign(raca=lambda x: np.where(x["indigena_p0220"].fillna(False), 5, 1)), p)
    add("Censo só urbano (D0140 = 1)", c[c["situacao"].astype(str).str.strip() == "1"], p[p["situacao"].astype(str).str.strip() == "1"])
    add("Censo só rural (D0140 = 2)", c[c["situacao"].astype(str).str.strip() == "2"], p[p["situacao"].astype(str).str.strip() == "2"])
    add("Censo indígena sem língua indígena declarada (P0250 ≠ 1)", c[(c["raca"] == 1) | (c["lingua"].astype(str).str.strip() != "1")], p)
    add("PNADC 18+ e VD4016 (universo P1); 12 trimestres", c, pnad([(a, t) for a in (2021, 2022, 2023) for t in (1, 2, 3, 4)], 18, "VD4016"))
    o = p[p["raca"] == 5].sort_values("y", ascending=False).index[:5]
    add("PNADC 2022T3 sem as 5 maiores rendas indígenas", c, p.drop(index=o))
    t = pd.concat([t, pd.DataFrame(lat)], ignore_index=True)
    t.to_csv(b.SAIDA / "r8_f2_indigena_passos.csv", index=False)
    d0, fim = seq[0]["discrepancia"], seq[-1]
    res = fim["discrepancia"]
    ep_r = float(np.hypot(fim["ep_censo"], fim["ep_pnadc"]))
    nao_proxy = sum(x.get("reducao", 0.0) for x in seq[1:] if x["passo"] != PROXY)
    regra = {"D0": d0, "residuo": res, "ep_residuo": ep_r, "ic": [res - b.Z95 * ep_r, res + b.Z95 * ep_r], "a_residuo_ate_25pct": abs(res) <= 0.25 * abs(d0),
             "b_ic_contem_0": abs(res) <= b.Z95 * ep_r, "reducao_nao_proxy_pct": 100 * nao_proxy / d0, "c_nao_proxy_ge_50pct": nao_proxy >= 0.5 * d0}
    regra["explicada"] = bool(regra["a_residuo_ate_25pct"] and regra["b_ic_contem_0"] and regra["c_nao_proxy_ge_50pct"])
    (b.SAIDA / "r8_f2_indigena_decisao.json").write_text(json.dumps(regra, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    pd.set_option("display.width", 240, "display.max_columns", 20, "display.max_colwidth", 62, "display.max_rows", 50)
    print(t.round(2).to_string())
    print(regra)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if modo in ("ingerir", "tudo"):
        ingerir()
    if modo in ("medir", "tudo"):
        medir()
