"""Rumo ao 8, Fase 4: verificação independente (regra 3) de R8.4.1, R8.4.4, R8.4.6 e R8.4.7.

- R8.4.1: δ_k e EP CR1 por `statsmodels` (WLS com dummies montadas pelo pandas, `cov_type="cluster"`); contrastes
  recalculados desses δ; identidade θ_Y1b − θ_Y1c = θ_Y3; pesos lineares do pior caso (a'y = θ̂); curva de poder e
  retrodesign contra simulação; tabela `g1_cotas_federais` regenerada contra o CSV da auditoria (consistência).
- R8.4.4: cada ATT(g, t) co-principal como DiD 2×2 empilhado com EF de unidade (`statsmodels`); EP do agregado pós
  pela função de influência das médias ponderadas contra o bootstrap (tolerância 10%).
- R8.4.6: ΔY e S em DuckDB direto do parquet; WLS HC1 do `statsmodels` contra a álgebra em numpy.
- R8.4.7: pontos de cada rodada pelo `statsmodels`.
- R8.4.9: hiato UF × ano de 2002 e 2015 em DuckDB direto do texto bruto (posições do dicionário em Excel); DP do
  estimador pela fórmula AR(1) contra simulação (±25%, a checagem da G6); SM de setembro pela moda de V4718.

Uso:
    python -m src.auditoria.r8_f4_verif [--so 41 44 46 47 49]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria.r8_f3_ppml import REPO_ROOT, SAIDA
from src.ingestion.censo_superior_painel import SAIDA as PAINEL_SUPERIOR
from src.processing import bloco_g as G

LINHAS: list[dict] = []
TOL_P, TOL_EP = 1e-9, 1e-6


def registrar(item: str, pub: float, ind: float, tol: float, tipo: str = "absoluta") -> None:
    dif = abs(pub - ind) if tipo == "absoluta" else abs(pub - ind) / max(abs(ind), 1e-300)
    LINHAS.append({"item": item, "publicado": pub, "independente": ind, "diferenca": dif, "tolerancia": tol,
                   "tipo": tipo, "passa": bool(dif <= tol)})


# --------------------------------------------------------------------------------------------------------- #
# R8.4.1 / R8.4.7 — event study por statsmodels
# --------------------------------------------------------------------------------------------------------- #
def es_statsmodels(x: pd.DataFrame, y: str, pesos: bool = True) -> tuple[pd.Series, pd.DataFrame]:
    d = x.dropna(subset=[y]).reset_index(drop=True)
    unid = pd.get_dummies(d["CO_IES"].astype(str), prefix="u", dtype=float)
    ano = pd.get_dummies(d["ano"], prefix="a", dtype=float).drop(columns=f"a_{G.BASE}")
    inter = ano.mul(d["tratada"].astype(float), axis=0).add_prefix("t_")
    X = pd.concat([unid, ano, inter], axis=1)
    w = d["peso"].to_numpy(float) if pesos else np.ones(len(d))
    grupos = pd.factorize(d["CO_IES"])[0]
    r = sm.WLS(d[y].to_numpy(float), X, weights=w).fit(cov_type="cluster", cov_kwds={"groups": grupos})
    cols = list(inter.columns)
    delta = r.params[cols].rename(lambda c: int(c.split("_")[-1]))
    v = r.cov_params().loc[cols, cols]
    v.index = v.columns = delta.index
    return delta, v


def _theta(delta: pd.Series, v: pd.DataFrame, anos: list[int], base: list[int]) -> tuple[float, float]:
    c = pd.Series(0.0, index=delta.index)
    c[anos] += 1 / len(anos)
    base = [a for a in base if a in delta.index]  # anos-base sem estimativa (Y2 em 2009) saem da média
    if base:
        c[base] -= 1 / len(base)
    return float(c @ delta), float(np.sqrt(c @ v @ c))


def verif_41() -> None:
    x = G.amostra_principal(G.painel_g1())
    pub = pd.read_csv(SAIDA / "r8_f4_g1_contrastes.csv")
    th = {}
    for y in ["Y1", "Y1b", "Y1c", "Y2", "Y3"]:
        delta, v = es_statsmodels(x, y)
        res = G.event_study(x, y)
        registrar(f"R8.4.1 δ_k {y} (statsmodels; máx. |dif| em 14 anos)", float(np.max(np.abs(res["delta"] - delta[res["anos"]].to_numpy()))), 0.0, TOL_P)
        registrar(f"R8.4.1 EP CR1 δ_k {y} (statsmodels; máx. dif. relativa)",
                  float(np.max(np.abs(np.sqrt(np.diag(res["V"])) / np.sqrt(np.diag(v.loc[res["anos"], res["anos"]].to_numpy())) - 1))),
                  0.0, TOL_EP)
        for base, anos_b in G.BASES_G1.items():
            for jan, anos in G.JANELAS_G1.items():
                est, ep = _theta(delta, v, anos, anos_b)
                th[(y, base, jan)] = est
                p = pub[(pub["desfecho"] == y) & (pub["base"] == base) & (pub["janela"] == jan)].iloc[0]
                if jan == G.JANELA_PRINCIPAL or (y in ("Y1b", "Y1c") and base == G.BASE_PRINCIPAL):
                    registrar(f"R8.4.1 θ {y} base {base} {jan}", float(p["estimativa"]), est, TOL_P)
                    registrar(f"R8.4.1 EP CR1 θ {y} base {base} {jan}", float(p["ep_cr1"]), ep, TOL_EP, "relativa")
    for base in G.BASES_G1:
        for jan in G.JANELAS_G1:
            registrar(f"R8.4.1 identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base {base} {jan}",
                      th[("Y1b", base, jan)] - th[("Y1c", base, jan)] - th[("Y3", base, jan)], 0.0, TOL_P)
    m = pd.read_csv(SAIDA / "r8_f4_g1_manski.csv")
    for _, r in m[m["janela"] == G.JANELA_PRINCIPAL].iterrows():
        registrar(f"R8.4.1 pesos lineares: a'Y1b = θ_Y1b base {r['base']}", float(r["conferencia_a_y1b"]),
                  th[("Y1b", r["base"], r["janela"])], TOL_P)
        registrar(f"R8.4.1 pesos lineares: a'Y1c = θ_Y1c base {r['base']}", float(r["conferencia_a_y1c"]),
                  th[("Y1c", r["base"], r["janela"])], TOL_P)
    pw = pd.read_csv(SAIDA / "r8_f4_g1_poder.csv")
    for s in "ABC":
        registrar(f"R8.4.1 curva de poder P_{s}: CDF bivariada × simulação 10⁶ (máx. |dif| em 36 pontos)",
                  float((pw[f"P_{s}"] - pw[f"P_{s}_sim"]).abs().max()), 0.0, 0.005)
    rt = pd.read_csv(SAIDA / "r8_f4_g1_retrodesign.csv").dropna(subset=["exagero_M"])
    registrar("R8.4.1 retrodesign M: integral × simulação 10⁶ (máx. dif. relativa)",
              float((rt["exagero_M"] / rt["exagero_M_sim"] - 1).abs().max()), 0.0, 0.01)
    registrar("R8.4.1 retrodesign poder: fórmula × simulação 10⁶ (máx. |dif|)",
              float((rt["poder"] - rt["poder_sim"]).abs().max()), 0.0, 0.005)
    tab = pd.read_parquet(REPO_ROOT / "data" / "processed" / "g1_cotas_federais.parquet")
    tab = tab[(tab["especificacao"] == "principal") & tab["periodo"].isin(G.JANELAS_G1)]
    j = tab.merge(pub, left_on=["desfecho", "base", "periodo"], right_on=["desfecho", "base", "janela"], suffixes=("_t", "_a"))
    registrar(f"R8.4.1 g1_cotas_federais × auditoria: estimativa ({len(j)} linhas; consistência, não independente)",
              float((j["estimativa_t"] - j["estimativa_a"]).abs().max()), 0.0, TOL_P)
    registrar("R8.4.1 g1_cotas_federais × auditoria: ep (consistência, não independente)",
              float((j["ep_t"] - j["ep_a"]).abs().max()), 0.0, TOL_P)


def verif_47() -> None:
    sens = pd.read_csv(SAIDA / "r8_f4_g1_sensibilidade.csv")
    x = G.amostra_principal(G.painel_g1())
    x10 = G.amostra_principal(G.painel_g1(limiar=0.10))
    jan, base = G.JANELAS_G1[G.JANELA_PRINCIPAL], G.BASES_G1[G.BASE_PRINCIPAL]
    for _, r in sens.iterrows():
        nome = r["rodada"]
        dados = x10 if "10%" in nome else x
        if nome.startswith("sem "):
            dados = dados[dados["CO_IES"].astype(str) != nome.split()[-1]]
        dif = 0.0
        for y in ("Y1", "Y1b", "Y1c"):
            delta, v = es_statsmodels(dados, y, bool(r["pesos"]))
            dif = max(dif, abs(_theta(delta, v, jan, base)[0] - r[f"estimativa_{y}"]))
        registrar(f"R8.4.7 θ (Y1, Y1b, Y1c) rodada '{nome}' (statsmodels; máx. |dif|)", dif, 0.0, TOL_P)


# --------------------------------------------------------------------------------------------------------- #
# R8.4.4 — ATT(g, t) por 2×2 empilhado e EP pela função de influência
# --------------------------------------------------------------------------------------------------------- #
def _celulas(g: pd.DataFrame, y: str, n_base: int = 3) -> list[dict]:
    """Reescrita independente: para cada (g, t), Δ_i = Y_it − média(Y_i, g−n_base … g−1), tratadas e controles."""
    u = g.groupby("CO_IES").agg(coorte=("coorte", "first"), peso=("peso", "first"))
    wide = g.pivot(index="CO_IES", columns="ano", values=y)
    out = []
    for gc in sorted(c for c in u["coorte"].unique() if c > G.ANOS[0]):
        bas = [a for a in range(gc - n_base, gc) if a in wide.columns]
        yb = wide[bas].mean(axis=1, skipna=True)
        for t in G.ANOS:
            dy = (wide[t] - yb).dropna()
            tr = u.index[(u["coorte"] == gc)].intersection(dy.index)
            ctl = u.index[((u["coorte"] == 0) | (u["coorte"] > max(t, gc - 1))) & (u["coorte"] != gc)].intersection(dy.index)
            if len(tr) and len(ctl):
                out.append({"coorte": gc, "ano": t, "tr": tr, "ctl": ctl, "dy": dy, "yb": yb, "wide": wide, "w": u["peso"]})
    return out


def _att_empilhado(c: dict) -> float:
    ids = c["tr"].append(c["ctl"])
    d = pd.DataFrame({"CO_IES": np.tile(ids, 2), "post": np.repeat([0.0, 1.0], len(ids)),
                      "valor": np.concatenate([c["yb"][ids].to_numpy(), c["wide"].loc[ids, c["ano"]].to_numpy()])})
    d["trat_post"] = d["CO_IES"].isin(c["tr"]).astype(float) * d["post"]
    X = pd.concat([pd.get_dummies(d["CO_IES"].astype(str), dtype=float), d[["post", "trat_post"]]], axis=1)
    return float(sm.WLS(d["valor"], X, weights=c["w"][d["CO_IES"]].to_numpy()).fit().params["trat_post"])


def verif_44() -> None:
    g = G.painel_g1()
    pub = pd.read_csv(SAIDA / "r8_f4_cs_att.csv")
    agg = pd.read_csv(SAIDA / "r8_f4_cs_agregados.csv")
    for y in ["Y1", "Y1b", "Y1c", "Y3"]:
        cel = _celulas(g, y)
        p = pub[pub["desfecho"] == y].set_index(["coorte", "ano"])["att"]
        dif = max(abs(_att_empilhado(c) - p.loc[(c["coorte"], c["ano"])]) for c in cel)
        registrar(f"R8.4.4 ATT(g, t) {y} co-principal: 2×2 empilhado com EF (statsmodels; {len(cel)} células; máx. |dif|)",
                  float(dif), 0.0, TOL_P)
        if y == "Y3":
            continue
        # EP do agregado pós (t ≥ g, t ≤ 2019) pela função de influência, com os pesos de coorte aleatórios
        pos = [c for c in cel if c["ano"] >= c["coorte"] and c["ano"] <= 2019]
        w = pos[0]["w"]
        W = {id(c): w[c["tr"]].sum() for c in pos}
        a = {}
        for c in pos:
            mt = np.average(c["dy"][c["tr"]], weights=w[c["tr"]])
            mc = np.average(c["dy"][c["ctl"]], weights=w[c["ctl"]])
            a[id(c)] = (mt, mc, mt - mc)
        tot = sum(W.values())
        theta = sum(W[id(c)] * a[id(c)][2] for c in pos) / tot
        psi = pd.Series(0.0, index=w.index)
        for c in pos:
            mt, mc, ac = a[id(c)]
            wt, wc = w[c["tr"]], w[c["ctl"]]
            psi[c["tr"]] += (wt * (c["dy"][c["tr"]] - mt) + (ac - theta) * wt) / tot
            psi[c["ctl"]] -= W[id(c)] * wc * (c["dy"][c["ctl"]] - mc) / wc.sum() / tot
        n = len(psi)
        ep_if = float(np.sqrt(n / (n - 1) * ((psi - psi.mean()) ** 2).sum()))
        r = agg[(agg["controle"] == "ainda_nao") & (agg["base"] == "média pré-adoção") & (agg["desfecho"] == y)
                & (agg["agregado"] == "pós (t ≥ g, até 2019)")].iloc[0]
        registrar(f"R8.4.4 agregado pós {y}: ponto (reescrita)", float(r["estimativa"]), float(theta), TOL_P)
        registrar(f"R8.4.4 EP agregado pós {y}: bootstrap × função de influência", float(r["ep"]), ep_if, 0.10, "relativa")


# --------------------------------------------------------------------------------------------------------- #
# R8.4.6 — DuckDB e statsmodels
# --------------------------------------------------------------------------------------------------------- #
SQL_DOSE = """
WITH b AS (
  SELECT CO_IES, CAST(NU_ANO_CENSO AS INT) AS ano, TP_CATEGORIA_ADMINISTRATIVA AS cat, *
  FROM read_parquet('{p}')
  WHERE TP_NIVEL_ACADEMICO = 1 AND TP_MODALIDADE_ENSINO = 1 AND TP_CATEGORIA_ADMINISTRATIVA IN (1, 2, 3)),
cm AS (SELECT CO_IES, cat FROM (SELECT CO_IES, cat, row_number() OVER (PARTITION BY CO_IES ORDER BY count(*) DESC, cat) r
       FROM b GROUP BY CO_IES, cat) WHERE r = 1),
a AS (SELECT CO_IES, ano, sum(QT_ING) ing, sum(QT_ING_RVETNICO) rv, sum(QT_ING_PRETA) + sum(QT_ING_PARDA) neg,
             sum(QT_ING_BRANCA) + sum(QT_ING_PRETA) + sum(QT_ING_PARDA) + sum(QT_ING_AMARELA) + sum(QT_ING_INDIGENA) decl,
             sum(QT_ING_CORND) nd
      FROM b GROUP BY CO_IES, ano),
co AS (SELECT CO_IES, min(ano) FILTER (WHERE ing > 0 AND rv / ing >= 0.05) c FROM a GROUP BY CO_IES),
bal AS (SELECT CO_IES FROM a WHERE ing >= 30 GROUP BY CO_IES HAVING count(DISTINCT ano) = 15),
t AS (SELECT a.* FROM a JOIN cm USING (CO_IES) JOIN co USING (CO_IES) JOIN bal USING (CO_IES)
      WHERE cm.cat = 1 AND (co.c IS NULL OR co.c > 2012)),
y AS (SELECT CO_IES, ano, ing, rv,
             CASE WHEN decl >= 30 THEN 100.0 * neg / decl END Y1,
             CASE WHEN decl + nd >= 30 THEN 100.0 * (neg + nd) / (decl + nd) END Y1b,
             CASE WHEN decl + nd >= 30 THEN 100.0 * nd / (decl + nd) END Y3,
             CASE WHEN ano BETWEEN 2009 AND 2011 THEN 'a' WHEN ano BETWEEN 2016 AND 2019 THEN 'd' END jan
      FROM t),
m AS (SELECT CO_IES, jan, avg(Y1) Y1, count(Y1) n1, avg(Y1b) Y1b, count(Y1b) n1b, avg(Y3) Y3, count(Y3) n3,
             sum(ing) ing, sum(rv) rv FROM y WHERE jan IS NOT NULL GROUP BY CO_IES, jan)
SELECT d.CO_IES,
       CASE WHEN d.n1 >= 2 AND a.n1 >= 2 THEN d.Y1 - a.Y1 END dY1,
       CASE WHEN d.n1b >= 2 AND a.n1b >= 2 THEN d.Y1b - a.Y1b END dY1b,
       CASE WHEN d.n3 >= 2 AND a.n3 >= 2 THEN d.Y3 - a.Y3 END dY3,
       100.0 * d.rv / d.ing S
FROM m d JOIN m a ON d.CO_IES = a.CO_IES AND d.jan = 'd' AND a.jan = 'a'
"""


def verif_46() -> None:
    from src.auditoria.r8_f4_dose import MODELOS
    base = pd.read_csv(SAIDA / "r8_f4_dose_base.csv", dtype={"CO_IES": str})
    sql = duckdb.sql(SQL_DOSE.format(p=str(PAINEL_SUPERIOR).replace("\\", "/"))).df().astype({"CO_IES": str})
    registrar("R8.4.6 nº de tratadas (DuckDB)", float(len(base)), float(len(sql)), 0.0)
    j = base.merge(sql, on="CO_IES", suffixes=("", "_sql"))
    for c in ("dY1", "dY1b", "dY3", "S"):
        registrar(f"R8.4.6 {c} por instituição (DuckDB; máx. |dif|)", float((j[c] - j[f"{c}_sql"]).abs().max()), 0.0, TOL_P)
        registrar(f"R8.4.6 {c}: faltantes iguais (DuckDB)", float((j[c].isna() != j[f"{c}_sql"].isna()).sum()), 0.0, 0.0)
    mod = pd.read_csv(SAIDA / "r8_f4_dose_modelos.csv")
    for y in ("dY1", "dY1b"):
        for pesos in (True, False):
            for m, xs in MODELOS.items():
                x = base.dropna(subset=[y, *xs])
                r = sm.WLS(x[y], sm.add_constant(x[xs]), weights=x["peso"] if pesos else np.ones(len(x))).fit(cov_type="HC1")
                for c in xs:
                    p = mod[(mod["desfecho"] == y) & (mod["modelo"] == m) & (mod["pesos"] == pesos) & (mod["regressor"] == c)].iloc[0]
                    registrar(f"R8.4.6 β {m} {y} {c} {'com' if pesos else 'sem'} pesos", float(p["beta_por_10pp"]), 10 * float(r.params[c]), TOL_P)
                    registrar(f"R8.4.6 EP HC1 {m} {y} {c} {'com' if pesos else 'sem'} pesos", float(p["ep"]), 10 * float(r.bse[c]), TOL_EP, "relativa")


# --------------------------------------------------------------------------------------------------------- #
# R8.4.9 — hiato UF × ano direto do texto bruto (DuckDB); DP fórmula × simulação; SM pela massa de V4718
# --------------------------------------------------------------------------------------------------------- #
# posições (1-based, largura) dos dicionários em Excel de 2002 e 2015, não do input SAS que a ingestão lê
POS_DIC = {2002: {"UF": (5, 2), "V8005": (27, 3), "V0404": (33, 1), "OCUP": (669, 1), "V4718": (688, 12),
                  "V4728": (767, 1), "V4729": (768, 5)},
           2015: {"UF": (5, 2), "V8005": (27, 3), "V0404": (33, 1), "OCUP": (706, 1), "V4718": (725, 12),
                  "V4728": (790, 1), "V4729": (791, 5)}}


def _hiato_bruto(ano: int, tmp: str) -> pd.DataFrame:
    import zipfile
    from src.ingestion import pnad_anual as PA
    z_dados, _ = PA.zips_do_ano(ano)
    with zipfile.ZipFile(z_dados) as z:
        nome = next(n for n in z.namelist() if n.upper().endswith(f"PES{ano}.TXT"))
        txt = z.extract(nome, tmp)
    s = {k: f"TRY_CAST(TRIM(SUBSTR(l, {i}, {w})) AS DOUBLE)" for k, (i, w) in POS_DIC[ano].items()}
    return duckdb.sql(f"""
        WITH b AS (SELECT {s['UF']} AS uf, {s['V8005']} AS idade, {s['V0404']} AS raca, {s['OCUP']} AS ocup,
                          {s['V4718']} AS renda, {s['V4728']} AS sit, {s['V4729']} AS peso
                   FROM read_csv('{Path(txt).as_posix()}', columns = {{'l': 'VARCHAR'}}, header = false,
                                 delim = '\x01', quote = '', escape = '', encoding = 'latin-1'))
        SELECT uf, SUM(CASE WHEN raca = 2 THEN peso * LN(renda) END) / SUM(CASE WHEN raca = 2 THEN peso END)
             - SUM(CASE WHEN raca <> 2 THEN peso * LN(renda) END) / SUM(CASE WHEN raca <> 2 THEN peso END) AS hiato
        FROM b
        WHERE ocup = 1 AND idade BETWEEN 18 AND 120 AND raca IN (2, 4, 8) AND renda > 0 AND renda < 999999999999
          AND peso > 0 AND NOT (uf BETWEEN 11 AND 16 AND sit >= 4)
        GROUP BY uf""").df()


def verif_49() -> None:
    import tempfile
    from src.auditoria import r8_f4_g4 as G4
    p = pd.read_csv(SAIDA / "r8_f4_g4_painel.csv")
    p = p[p["especificacao"] == "principal (área comparável; E 2002)"]
    with tempfile.TemporaryDirectory() as tmp:
        for ano in (2002, 2015):
            b = _hiato_bruto(ano, tmp).merge(p[p["ano"] == ano][["uf", "hiato"]], on="uf", suffixes=("_ind", "_pub"))
            dif = (b["hiato_pub"] - b["hiato_ind"]).abs()
            registrar(f"R8.4.9 hiato UF × {ano}: texto bruto em DuckDB, posições do dicionário (máx. |dif|, "
                      f"{len(b)} UFs)", float(dif.max()), 0.0, TOL_P)
    emd = pd.read_csv(SAIDA / "r8_f4_g4_emd.csv")
    for _, r in emd[emd["fonte"].str.startswith("PNAD anual")].iterrows():
        registrar(f"R8.4.9 DP fórmula × simulação: {r['especificacao']}, ρ = {r['rho']:g}", float(r["dp"]),
                  float(r["dp_simulado"]), 0.25, "relativa")
    d = duckdb.sql(f"""SELECT ano, renda, SUM(peso) AS w FROM read_parquet('{G4.PARQUET.as_posix()}')
                       WHERE ocupacao = 1 AND idade BETWEEN 18 AND 120 AND renda > 0 GROUP BY ALL""").df()
    for ano, sm in G4.SM_SETEMBRO.items():
        x = d[(d["ano"] == ano) & d["renda"].between(0.5 * sm, 2 * sm)]
        registrar(f"R8.4.9 SM de setembro de {ano} = moda ponderada de V4718 entre 0,5 e 2 SM", float(sm),
                  float(x.loc[x["w"].idxmax(), "renda"]), 0.0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", nargs="*", default=["41", "44", "46", "47"])
    so = set(ap.parse_args().so)
    for k, f in (("41", verif_41), ("44", verif_44), ("46", verif_46), ("47", verif_47), ("49", verif_49)):
        if k in so:
            f()
            print(f"verificação {k}: ok", flush=True)
    df = pd.DataFrame(LINHAS)
    arq = SAIDA / "r8_f4_verif.csv"
    if arq.exists() and so != {"41", "44", "46", "47"}:
        velho = pd.read_csv(arq)
        df = pd.concat([velho[~velho["item"].isin(df["item"])], df], ignore_index=True)
    df.to_csv(arq, index=False)
    print(f"{int(df['passa'].sum())} de {len(df)} passam", flush=True)
    print(df.loc[~df["passa"], ["item", "publicado", "independente", "diferenca"]].to_string())


if __name__ == "__main__":
    main()
