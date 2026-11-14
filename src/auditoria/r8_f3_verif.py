"""Rumo ao 8, Fase 3: verificação independente (regra 3) de R8.3.1 e R8.3.2.

- E0 PPML × ln(M_B/M_N) em SQL direto no microdado (2026T2, 2012T1); 1e-9.
- β de Negra em PPML (E0, E4, E8; 2026T2) por `statsmodels` GLM Poisson (Newton, outro motor); 1e-9.
- EP de E8 PPML (2026T2): ψ por `score_obs` e `hessian` do statsmodels; variância por Estrato/UPA em SQL; 1e-6 relativo.
- PT1 log-OLS por `statsmodels` WLS; δ de Oster à mão a partir dos R² e β do WLS; RV por t²/(t² + gl); 1e-9.
- R8.3.3: (d) por `statsmodels` WLS nas 6 combinações (1e-9); EP de r_d delta × bootstrap de escolas (10% relativo).
- R8.3.4: Pearson/Spearman por `scipy`; disatenuada em SQL; hiatos com corte em SQL direto do microdado (1e-9).
- R8.3.5: D1 contra o `h42_transicoes` publicado; taxas/diferenças de D2 e D3 e limites de Manski em SQL direto dos
  pares; condicional de T2 (D2, D3) por `statsmodels` WLS (1e-9).

Uso:
    python -m src.auditoria.r8_f3_verif [--so 31 32 33 34 35]
"""
from __future__ import annotations

import argparse
import json

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria.r8_f3_ppml import REPO_ROOT, SAIDA, micro_f3
from src.auditoria.r8_f3_pretrat import coorte, montar
from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.processing.bloco_d import BLOCOS, JANELAS, _amostra_p1, montar_x
from src.auditoria.r8_f3_ppml import p1_manchete
from src.utils import populacao as pop

LINHAS: list[dict] = []


def registra(item: str, publicado: float, independente: float, tol: float, relativa: bool = False) -> None:
    dif = abs(publicado - independente) / (abs(publicado) if relativa else 1.0)
    LINHAS.append({"item": item, "publicado": publicado, "independente": independente, "diferenca": dif,
                   "tolerancia": tol, "tipo": "relativa" if relativa else "absoluta", "passa": dif <= tol})
    print(f"  {item}: {publicado:.12g} × {independente:.12g} (dif {dif:.2e}) {'ok' if dif <= tol else 'FALHA'}",
          flush=True)


def ln_razao_sql(con, ano: int, tri: int) -> float:
    return float(con.execute(f"""
        WITH p AS (
          SELECT CASE WHEN m.V2010 = '1' THEN 'B' ELSE 'N' END AS g, m.V1028 AS w, m.VD4016 * d.deflator_habitual AS y
          FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
          JOIN read_parquet('{DEFLATOR_PATH}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
          WHERE m.ano = {ano} AND m.trimestre = {tri} AND m.V2009 >= {pop.IDADE_MINIMA_REFERENCIA}
            AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2') AND {pop.REFERENCIA.sql('m')} AND m.VD4016 > 0)
        SELECT LN((SUM(w * y) FILTER (WHERE g = 'B') / SUM(w) FILTER (WHERE g = 'B'))
                / (SUM(w * y) FILTER (WHERE g = 'N') / SUM(w) FILTER (WHERE g = 'N'))) FROM p""").fetchone()[0])


def var_sql(con, psi: np.ndarray, upa, est) -> float:
    """Variância do total de ψ por Estrato/UPA (n_h/(n_h − 1) Σ (z_hu − z̄_h)²; estrato de UPA única centrado na
    média geral das UPAs), escrita em SQL."""
    con.register("psi", pd.DataFrame({"z": psi, "upa": pd.Series(upa).astype(str), "est": pd.Series(est).astype(str)}))
    return float(con.execute("""
        WITH u AS (SELECT est, upa, SUM(z) AS t FROM psi GROUP BY est, upa),
             h AS (SELECT est, COUNT(*) AS nh, AVG(t) AS mh FROM u GROUP BY est),
             g AS (SELECT AVG(t) AS mg FROM u)
        SELECT SUM(CASE WHEN h.nh > 1 THEN h.nh / (h.nh - 1.0) * (u.t - h.mh) ^ 2 ELSE (u.t - g.mg) ^ 2 END)
        FROM u JOIN h USING (est), g""").fetchone()[0])


def verif_31(con) -> None:
    fech = pd.read_csv(SAIDA / "r8_f3_d1_fechamento.csv").set_index("amostra")
    esc = pd.read_csv(SAIDA / "r8_f3_d1_escalas.csv")
    for nome, (a, t) in (("2026T2", (2026, 2)), ("2012T1", (2012, 1))):
        registra(f"R8.3.1 E0 PPML = ln(M_B/M_N) {nome} (SQL)", fech.loc[nome, "e0_ppml"], ln_razao_sql(con, a, t), 1e-9)
    m = micro_f3(con, [(2026, 2)])
    u = _amostra_p1(m)
    X, idx = montar_x(u, BLOCOS)
    y = u["renda"].to_numpy(float)
    y = y / np.average(y, weights=u["peso"].to_numpy(float))
    w = u["peso"].to_numpy(float)
    sel = esc[(esc["amostra"] == "2026T2") & (esc["raca"] == "Negra") & (esc["escala"] == "PPML")].set_index("especificacao")
    for k in (0, 4, 8):
        cols = np.concatenate([idx["base"], *[idx[b] for b in BLOCOS[:k]]])
        mod = sm.GLM(y, X[:, cols], family=sm.families.Poisson(), freq_weights=w)
        r = mod.fit(method="newton", maxiter=200, tol=1e-13, disp=False)
        esp = sel.index[k]
        registra(f"R8.3.1 β Negra PPML {esp} 2026T2 (statsmodels)", sel.loc[esp, "hiato_lp"], -float(r.params[1]), 1e-9)
        if k == 8:
            H = mod.hessian(r.params)
            a = np.linalg.solve(-H, np.eye(len(cols))[1])
            psi = mod.score_obs(r.params) @ a
            ep = np.sqrt(var_sql(con, psi, u["upa"].to_numpy(), u["estrato"].to_numpy()))
            registra("R8.3.1 EP Negra PPML E8 2026T2 (score/hessian statsmodels + SQL)", sel.loc[esp, "ep"], ep, 1e-6,
                     relativa=True)
    d1 = pd.read_parquet(SAIDA.parents[1] / "data" / "processed" / "d1_aninhada.parquet")
    pub = d1[(d1["periodo"] == "2026T2") & (d1["raca"] == "Negra")].set_index("especificacao")
    ols = esc[(esc["amostra"] == "2026T2") & (esc["raca"] == "Negra") & (esc["escala"] == "log-OLS")].set_index("especificacao")
    for esp in ("E0", "E8 + atividade"):
        registra(f"R8.3.1 log-OLS {esp} 2026T2 = d1_aninhada publicado", ols.loc[esp, "hiato_lp"],
                 pub.loc[esp, "hiato_condicional_lp"], 1e-9)


def verif_32(con) -> None:
    coef = pd.read_csv(SAIDA / "r8_f3_pt_coeficientes.csv")
    sens = pd.read_csv(SAIDA / "r8_f3_pt_sensibilidade.csv")
    for janela, tris in JANELAS.items():
        u = p1_manchete(micro_f3(con, tris))
        u = u[u["raca"].isin(["Branca", "Negra"])].reset_index(drop=True)
        X, idx = montar(u, ["idade", "sexo"], {"coorte": coorte(u)})
        y, w = np.log(u["renda"].to_numpy(float)), u["peso"].to_numpy(float)
        c = coef[(coef["janela"] == janela) & (coef["amostra"] == "P1") & (coef["escala"] == "log-OLS")].set_index("modelo")
        r0 = sm.WLS(y, X[:, idx["base"]], weights=w).fit()
        r1 = sm.WLS(y, X, weights=w).fit()
        registra(f"R8.3.2 β Negra PT1 log-OLS {janela} (statsmodels WLS)", c.loc["PT1", "hiato_lp"], -float(r1.params[1]), 1e-9)
        s = sens[(sens["janela"] == janela) & (sens["amostra"] == "P1")]
        # δ de Oster à mão: δ = β̃ / [(β̊ − β̃)(Rmax − R̃)/(R̃ − R̊)]
        b0, b1, R0, R1 = r0.params[1], r1.params[1], r0.rsquared, r1.rsquared
        rmax = min(1.3 * R1, 1.0)
        delta = b1 / ((b0 - b1) * (rmax - R1) / (R1 - R0))
        pub = s[(s["metodo"] == "Oster") & s["parametro"].str.startswith("R²max = min")]["delta_para_zero"].iloc[0]
        registra(f"R8.3.2 δ Oster (1,3·R̃) {janela} (à mão, R² do WLS)", pub, delta, 1e-9, relativa=True)
        t = r1.tvalues[1]
        r2p = t * t / (t * t + r1.df_resid)
        f = np.sqrt(r2p / (1 - r2p))
        rv = 0.5 * (np.sqrt(f ** 4 + 4 * f ** 2) - f ** 2)
        pub_rv = s[s["parametro"] == "RV (q = 1)"]["rv_q1"].iloc[0]
        registra(f"R8.3.2 RV (q = 1) {janela} (t²/(t² + gl))", pub_rv, rv, 1e-9)


def rao_wu_rd(X_a: np.ndarray, X_d: np.ndarray, y: np.ndarray, w: np.ndarray, escola, estrato,
              n_boot: int = 200, semente: int = 20261114) -> float:
    """EP de r_d = (d)/(a) por bootstrap reescalado de Rao–Wu (Desvio 28, opção b, troca pós-resultado): em cada
    estrato, n_h − 1 escolas sorteadas com reposição, peso × n_h/(n_h − 1) × vezes sorteada; estratos de escola única
    juntados num só pseudoestrato."""
    g, esc = pd.factorize(escola)
    est = pd.factorize(pd.Series(estrato).groupby(g).first().to_numpy())[0]
    n_h = np.bincount(est)
    est = np.where(n_h[est] == 1, -1, est)  # pseudoestrato das escolas únicas
    membros = [np.flatnonzero(est == h) for h in np.unique(est)]

    def somas(X):
        k = X.shape[1]
        Xw = X * w[:, None]
        G = np.zeros((len(esc), k, k))
        for j in range(k):
            for l in range(j, k):
                G[:, j, l] = G[:, l, j] = np.bincount(g, weights=Xw[:, j] * X[:, l], minlength=len(esc))
        v = np.column_stack([np.bincount(g, weights=Xw[:, j] * y, minlength=len(esc)) for j in range(k)])
        return G, v
    (Ga, va), (Gd, vd) = somas(X_a), somas(X_d)
    rng = np.random.default_rng(semente)
    r = []
    for _ in range(n_boot):
        mult = np.zeros(len(esc))
        for mem in membros:
            n = len(mem)
            np.add.at(mult, rng.choice(mem, size=n - 1, replace=True), n / (n - 1))
        ba = np.linalg.solve(np.einsum("s,sjk->jk", mult, Ga), mult @ va)
        bd = np.linalg.solve(np.einsum("s,sjk->jk", mult, Gd), mult @ vd)
        r.append(bd[1] / ba[1])
    return float(np.std(r, ddof=1))


def verif_33() -> None:
    from src.auditoria.r8_f3_saeb import especificacoes, ler
    from src.processing.bloco_eh_externos import SERIES
    tab = pd.read_csv(SAIDA / "r8_f3_saeb.csv")
    dec = pd.DataFrame(json.loads((SAIDA / "r8_f3_saeb_decisao.json").read_text(encoding="utf-8")))
    for serie, rot in SERIES.items():
        for disc in ("LP", "MT"):
            m = ler(serie, disc)
            ok = m["raca"].isin(["Branca", "Preta", "Parda", "Indígena"]).to_numpy() & np.isfinite(m["inse"].to_numpy(float))
            sub = m[ok].reset_index(drop=True)
            X = especificacoes(sub, "inse_escola")["d"]
            r = sm.WLS(sub["prof"].to_numpy(float), X, weights=sub["peso"].to_numpy(float)).fit()
            t = tab[(tab["serie"] == rot) & (tab["disciplina"] == disc)]
            pub = t[t["medida"] == "(d) + INSE + INSE médio da escola"].iloc[0]
            registra(f"R8.3.3 (d) {rot} {disc} em DP (statsmodels WLS)", pub["estimativa"],
                     -float(r.params[1]) / pub["dp_serie"], 1e-9)
            d = dec[(dec["serie"] == rot) & (dec["disciplina"] == disc)].iloc[0]
            registra(f"R8.3.3 EP r_d {rot} {disc}: delta × bootstrap de escolas no estrato", d["ep_r_d"],
                     d["ep_r_d_bootstrap"], 0.10, relativa=True)
            Xs = especificacoes(sub, "inse_escola")
            rw = rao_wu_rd(Xs["a"], Xs["d"], sub["prof"].to_numpy(float), sub["peso"].to_numpy(float),
                           sub["escola"].to_numpy(), sub["estrato"].to_numpy())
            registra(f"R8.3.3 EP r_d {rot} {disc}: delta × bootstrap Rao–Wu (Desvio 28 b)", d["ep_r_d"], rw, 0.10,
                     relativa=True)
            if serie == "9EF" and disc == "LP":
                registra("R8.3.3 (d) 9º LP × Passada B (0,207, arredondado)", pub["estimativa"], 0.207, 5e-4)
            del m, sub


def verif_34(con) -> None:
    from scipy import stats as st
    from src.processing.bloco_integracao import PESSOAS
    u = pd.read_csv(SAIDA / "r8_f3_i1_ufs.csv")
    dec = json.loads((SAIDA / "r8_f3_i1_decisao.json").read_text(encoding="utf-8"))
    c, p = u["Censo 2022"].to_numpy(), u["PNADC 2022T3"].to_numpy()
    registra("R8.3.4 Pearson entre UFs (scipy)", dec["pearson"], float(st.pearsonr(c, p)[0]), 1e-9)
    registra("R8.3.4 Spearman entre UFs (scipy)", dec["spearman"], float(st.spearmanr(c, p)[0]), 1e-9)
    con.register("u", u.rename(columns={"Censo 2022": "c", "PNADC 2022T3": "p", "Censo 2022_ep": "ec",
                                        "PNADC 2022T3_ep": "ep"}))
    dis = con.execute("""SELECT CORR(c, p) / SQRT((1 - AVG(ec * ec) / VAR_SAMP(c)) * (1 - AVG(ep * ep) / VAR_SAMP(p)))
                         FROM u""").fetchone()[0]
    registra("R8.3.4 correlação disatenuada (SQL)", dec["disatenuada"], float(dis), 1e-9)
    ct = pd.read_csv(SAIDA / "r8_f3_i1_cortes.csv").set_index(["modo", "corte"])
    for modo, corte in [("—", None)] + [(m_, c_) for m_ in ("exclusão", "truncamento") for c_ in (10_000, 20_000, 30_000, 50_000)]:
        y = "renda" if corte is None or modo == "exclusão" else f"LEAST(renda, {corte})"
        f_c = f"AND TRY_CAST(P1080 AS DOUBLE) <= {corte}" if modo == "exclusão" else ""
        f_p = f"AND VD4019 <= {corte}" if modo == "exclusão" else ""
        cz = con.execute(f"""
            WITH t AS (SELECT CAST(P0110 AS DOUBLE) AS w, P0210 AS r, TRY_CAST(P1080 AS DOUBLE) AS renda
                       FROM read_parquet('{(PESSOAS / '*.parquet').as_posix()}')
                       WHERE P0130 IN ('01','05') AND P0180 BETWEEN '05' AND '17' AND P0950 = '1'
                         AND TRY_CAST(P1080 AS DOUBLE) > 0 AND P0210 IN ('1','2','4') {f_c})
            SELECT 100 * ((SUM(w * {y}) FILTER (WHERE r = '1') / SUM(w) FILTER (WHERE r = '1'))
                        / (SUM(w * {y}) FILTER (WHERE r <> '1') / SUM(w) FILTER (WHERE r <> '1')) - 1) FROM t""").fetchone()[0]
        pz = con.execute(f"""
            WITH t AS (SELECT V1028 AS w, V2010 AS r, VD4019 AS renda
                       FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
                       WHERE ano = 2022 AND trimestre = 3 AND V2009 >= 20 AND VD4002 = '1' AND VD4019 > 0
                         AND V2010 IN ('1','2','4') {f_p})
            SELECT 100 * ((SUM(w * {y}) FILTER (WHERE r = '1') / SUM(w) FILTER (WHERE r = '1'))
                        / (SUM(w * {y}) FILTER (WHERE r <> '1') / SUM(w) FILTER (WHERE r <> '1')) - 1) FROM t""").fetchone()[0]
        rot = "sem corte" if corte is None else f"R$ {corte // 1000} mil"
        registra(f"R8.3.4 hiato Censo {modo} {rot} (SQL)", ct.loc[(modo, rot), "censo"], float(cz), 1e-9)
        registra(f"R8.3.4 hiato PNADC {modo} {rot} (SQL)", ct.loc[(modo, rot), "pnadc"], float(pz), 1e-9)


def verif_35(con) -> None:
    """R8.3.5: D1 contra o H4.2 publicado; D2/D3 e Manski em SQL direto dos pares; condicional de T2 por WLS."""
    from src.auditoria.r8_f3_h42 import DEFS, PARES_R
    from src.processing.bloco_integracao import _x_h42
    tr = pd.read_csv(SAIDA / "r8_f3_h42_transicoes.csv")
    mk = pd.read_csv(SAIDA / "r8_f3_h42_manski.csv")
    tr = tr[tr["periodo"] == "2012–2026"].set_index(["definicao", "transicao", "raca", "medida"])["estimativa"]
    mk = mk[mk["periodo"] == "2012–2026"].set_index(["definicao", "transicao", "raca"])
    pub = pd.read_parquet(REPO_ROOT / "data" / "processed" / "h42_transicoes.parquet")
    pub = pub[(pub["periodo"] == "2012–2026") & (pub["pesos"] == "V1028 de t")]
    pub["tr"] = pub["transicao"].str[:2]
    for _, r in pub[pub["tr"].isin(["T2", "T3"])].iterrows():
        registra(f"R8.3.5 D1 {r['tr']} {r['raca']} {r['medida'][:20]} (H4.2 publicado)",
                 tr.loc[("D1", r["tr"], r["raca"], r["medida"])], float(r["estimativa"]), 1e-9)
    arq = (PARES_R / "[0-9]*.parquet").as_posix()
    for dfn in ("D2", "D3"):
        for t, (orig, dest) in DEFS[dfn].items():
            o, s = ", ".join(f"'{x}'" for x in orig), ", ".join(f"'{x}'" for x in dest)
            q = con.execute(f"""
                SELECT raca, 100 * SUM(w * (estado1 IN ({s}))::INT) FILTER (WHERE estado1 IS NOT NULL)
                                 / SUM(w) FILTER (WHERE estado1 IS NOT NULL) AS p,
                       SUM(w) FILTER (WHERE estado1 IS NOT NULL) / SUM(w) AS f
                FROM read_parquet('{arq}') WHERE estado0 IN ({o}) GROUP BY raca""").df().set_index("raca")
            for r in ("Branca", "Negra", "Indígena"):
                registra(f"R8.3.5 {dfn} {t} {r} taxa (SQL)", tr.loc[(dfn, t, r, "% que transita")], q.loc[r, "p"], 1e-9)
            lo = {r: q.loc[r, "p"] * q.loc[r, "f"] for r in q.index}
            hi = {r: lo[r] + 100 * (1 - q.loc[r, "f"]) for r in q.index}
            for r in ("Negra", "Indígena"):
                registra(f"R8.3.5 {dfn} {t} {r} − Branca bruta (SQL)", tr.loc[(dfn, t, f"{r} − Branca", "diferença bruta (p.p.)")],
                         q.loc[r, "p"] - q.loc["Branca", "p"], 1e-9)
                m = mk.loc[(dfn, t, f"{r} − Branca")]
                registra(f"R8.3.5 {dfn} {t} {r} − Branca Manski inf. (à mão)", m["inferior"], lo[r] - hi["Branca"], 1e-9)
                registra(f"R8.3.5 {dfn} {t} {r} − Branca Manski sup. (à mão)", m["superior"], hi[r] - lo["Branca"], 1e-9)
            if t == "T2":
                d = con.execute(f"SELECT * FROM read_parquet('{arq}') WHERE estado0 IN ({o}) AND estado1 IS NOT NULL").df()
                anos, ufs = sorted(d["ano"].unique()), sorted(d["uf"].astype(str).unique())
                X = _x_h42(d, anos, ufs)
                y = 100 * d["estado1"].isin(dest).to_numpy(float)
                b = sm.WLS(y, X, weights=d["w"].to_numpy(float)).fit().params
                for j, r in ((1, "Negra"), (2, "Indígena")):
                    registra(f"R8.3.5 {dfn} T2 {r} − Branca condicional (WLS)",
                             tr.loc[(dfn, "T2", f"{r} − Branca", "diferença com idade, sexo, instrução, UF e ano (p.p.)")],
                             float(b[j]), 1e-9)
                del d, X


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", nargs="*", default=["31", "32", "33", "34"])
    so = set(ap.parse_args().so)
    con = duckdb.connect()
    if "31" in so:
        verif_31(con)
    if "32" in so:
        verif_32(con)
    if "33" in so:
        verif_33()
    if "34" in so:
        verif_34(con)
    if "35" in so:
        verif_35(con)
    df = pd.DataFrame(LINHAS)
    arq = SAIDA / "r8_f3_verif.csv"
    if arq.exists() and so != {"31", "32", "33", "34"}:  # acrescenta, trocando os itens refeitos
        velho = pd.read_csv(arq)
        df = pd.concat([velho[~velho["item"].isin(df["item"])], df], ignore_index=True)
    df.to_csv(arq, index=False)
    print(f"{int(df['passa'].sum())} de {len(df)} passam", flush=True)


if __name__ == "__main__":
    main()
