"""Verificação independente do EF7 (regra 3; ficha §13 L11). Lê as saídas de `r8_f5_ef7` e recalcula por outro caminho.

(i)   hiato PPML por nível: razão de médias em DuckDB SQL direto do parquet (1e-9) e GLM Poisson do statsmodels (1e-9)
(ii)  hiato log por nível em SQL (1e-9)
(iii) h(C4) nas duas escalas por reponderação linha a linha w·p_B/p_N em numpy (1e-9)
(iv)  soma das contribuições sequenciais e do Shapley = h(C0) − h(C4) (1e-12)
(v)   âncora: 18+, 2026T2, PPML = hiato_pct de r8_f3_d1_fechamento.csv (1e-9)
(vi)  EP linearizado de h(C0) log por influência linha a linha (1e-6 relativa)
(vii) % sobrequalificado (principal) por raça em SQL (1e-9)

Uso:
    python -X utf8 -m src.auditoria.r8_f5_ef7_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria import r8_f5_ef7 as E
from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import variancia
from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.utils import populacao as pop

REG: list[dict] = []


def registrar(item: str, pub: float, ind: float, tol: float, relativa: bool = False) -> None:
    dif = abs(pub - ind) / (abs(ind) if relativa and ind != 0 else 1.0)
    REG.append({"item": item, "publicado": pub, "independente": ind, "tolerancia": tol,
                "tipo": "relativa" if relativa else "absoluta", "diferenca": dif, "passa": bool(dif <= tol)})


def sql_niveis(tris) -> pd.DataFrame:
    return duckdb.sql(f"""
        WITH b AS (
          SELECT CASE WHEN m.V2010 = '1' THEN 'Branca' ELSE 'Negra' END AS g, TRY_CAST(m.VD3004 AS INTEGER) AS l,
                 m.V1028 AS w, m.VD4016 * d.deflator_habitual AS r, m.VD4011 AS ocup
          FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
          JOIN read_parquet('{DEFLATOR_PATH}') d USING (ano, trimestre, UF)
          WHERE ({E.filtro(tris)}) AND m.V2009 BETWEEN 25 AND 64 AND m.V2010 IN ('1','2','4')
                AND m.V2007 IN ('1','2') AND {pop.REFERENCIA.sql('m')} AND m.VD4016 * d.deflator_habitual > 0
                AND m.VD3004 IS NOT NULL)
        SELECT g, l, SUM(w * r) / SUM(w) AS M, SUM(w * LN(r)) / SUM(w) AS Lb,
               100 * SUM(CASE WHEN CAST(ocup AS VARCHAR) IN ('04','05','06','07','08','09') THEN w ELSE 0 END) / SUM(w) AS sob
        FROM b GROUP BY 1, 2""").df()


def main() -> None:
    niv = pd.read_csv(SAIDA / "r8_f5_ef7_niveis.csv")
    cam = pd.read_csv(SAIDA / "r8_f5_ef7_caminhos.csv")
    sob = pd.read_csv(SAIDA / "r8_f5_ef7_sobrequalificacao.csv")
    for jan, tris in E.JANELAS.items():
        s = sql_niveis(tris).set_index(["g", "l"])
        n = niv[(niv["janela"] == jan) & (niv["grupo"] == "Negra")]
        m = E.micro(tris)
        m = m[m["instr"].notna()].reset_index(drop=True)
        m["instr"] = m["instr"].astype(int)
        neg = m["cor"].isin(["2", "4"]).to_numpy()
        for l, rot in E.NIVEIS.items():
            sq = 100 * (s.loc[("Branca", l), "M"] / s.loc[("Negra", l), "M"] - 1)
            pub = float(n[(n["codigo"] == l) & (n["escala"] == "PPML")]["estimativa"].iloc[0])
            registrar(f"(i) {jan} {rot} PPML (%) publicado × SQL", pub, sq, 1e-9)
            d = m[m["instr"] == l]
            y = d["renda"].to_numpy(float)
            X = sm.add_constant((d["cor"] == "1").to_numpy(float))
            glm = sm.GLM(y / y.mean(), X, family=sm.families.Poisson(), var_weights=d["peso"].to_numpy(float))
            b = glm.fit(tol=1e-14, maxiter=200).params[1]
            registrar(f"(i) {jan} {rot} PPML (%) GLM Poisson × SQL", 100 * (np.exp(b) - 1), sq, 1e-9)
            sl = s.loc[("Branca", l), "Lb"] - s.loc[("Negra", l), "Lb"]
            pub = float(n[(n["codigo"] == l) & (n["escala"] == "log")]["estimativa"].iloc[0])
            registrar(f"(ii) {jan} {rot} log (lp) publicado × SQL", pub, sl, 1e-9)
        # (iii) C4 linha a linha
        w, y = m["peso"].to_numpy(float), m["renda"].to_numpy(float)
        cel = m["faixa"].to_numpy() * 7 + m["instr"].to_numpy() - 1
        WB = np.bincount(cel[~neg], weights=w[~neg], minlength=56).reshape(8, 7)
        WN = np.bincount(cel[neg], weights=w[neg], minlength=56).reshape(8, 7)
        pB, pN = (WB / WB.sum(1, keepdims=True)).ravel(), (WN / WN.sum(1, keepdims=True)).ravel()
        wc = w[neg] * pB[cel[neg]] / pN[cel[neg]]
        MB, LB = np.sum(w[~neg] * y[~neg]) / w[~neg].sum(), np.sum(w[~neg] * np.log(y[~neg])) / w[~neg].sum()
        MN4, LN4 = np.sum(wc * y[neg]) / wc.sum(), np.sum(wc * np.log(y[neg])) / wc.sum()
        c = cam[(cam["janela"] == jan) & (cam["grupo"] == "Negra")].set_index(["escala", "tipo", "elo"])["estimativa"]
        registrar(f"(iii) {jan} h(C4) PPML (%)", float(c[("PPML", "h", "15")]), 100 * (MB / MN4 - 1), 1e-9)
        registrar(f"(iii) {jan} h(C4) log (lp)", float(c[("log", "h", "15")]), LB - LN4, 1e-9)
        # (iv) somas
        for esc in E.ESCALAS:
            tot = float(c[(esc, "h", "0")] - c[(esc, "h", "15")])
            registrar(f"(iv) {jan} {esc} Σ sequencial = h0 − h4", float(sum(c[(esc, "seq", k)] for k in E.ELOS)), tot, 1e-12)
            registrar(f"(iv) {jan} {esc} Σ Shapley = h0 − h4", float(sum(c[(esc, "shap", k)] for k in E.ELOS)), tot, 1e-12)
        # (vi) EP de h(C0) log por influência linha a linha
        zB = np.where(~neg, w * (np.log(y) - LB) / w[~neg].sum(), 0.0)
        LN = np.sum(w[neg] * np.log(y[neg])) / w[neg].sum()
        zN = np.where(neg, w * (np.log(y) - LN) / w[neg].sum(), 0.0)
        v, _ = variancia.variancia_linearizada(zB - zN, m["upa"].to_numpy(), m["estrato"].to_numpy())
        pub = float(niv[(niv["janela"] == jan) & (niv["grupo"] == "Negra") & (niv["codigo"] == 0)
                        & (niv["escala"] == "log")]["ep_linearizado"].iloc[0])
        registrar(f"(vi) {jan} EP h(C0) log, gradiente × influência", pub, float(np.sqrt(v)), 1e-6, relativa=True)
        # (vii) sobrequalificação
        so = sob[(sob["janela"] == jan) & (sob["definicao"] == "principal: grupos 04–09")].set_index("medida")["estimativa"]
        registrar(f"(vii) {jan} % sobrequalificado Branca", float(so["% Branca"]), float(s.loc[("Branca", 7), "sob"]), 1e-9)
        registrar(f"(vii) {jan} % sobrequalificado Negra", float(so["% Negra"]), float(s.loc[("Negra", 7), "sob"]), 1e-9)
    # (v) âncora R8.3.1
    a = E.micro([(2026, 2)], 18, 200)
    neg = a["cor"].isin(["2", "4"]).to_numpy()
    w, y = a["peso"].to_numpy(float), a["renda"].to_numpy(float)
    h = 100 * ((w[~neg] @ y[~neg]) / w[~neg].sum() / ((w[neg] @ y[neg]) / w[neg].sum()) - 1)
    ref = float(pd.read_csv(SAIDA / "r8_f3_d1_fechamento.csv").set_index("amostra").loc["2026T2", "hiato_pct"])
    registrar("(v) âncora 2026T2 18+ PPML (%) × R8.3.1", h, ref, 1e-9)
    r = pd.DataFrame(REG)
    r.to_csv(SAIDA / "r8_f5_ef7_verif.csv", index=False)
    print(f"verificação EF7: {int(r['passa'].sum())} de {len(r)}")
    print(r[~r["passa"]].to_string())


if __name__ == "__main__":
    main()
