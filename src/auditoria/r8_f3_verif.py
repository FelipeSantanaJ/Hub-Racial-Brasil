"""Rumo ao 8, Fase 3: verificação independente (regra 3) de R8.3.1 e R8.3.2.

- E0 PPML × ln(M_B/M_N) em SQL direto no microdado (2026T2, 2012T1); 1e-9.
- β de Negra em PPML (E0, E4, E8; 2026T2) por `statsmodels` GLM Poisson (Newton, outro motor); 1e-9.
- EP de E8 PPML (2026T2): ψ por `score_obs` e `hessian` do statsmodels; variância por Estrato/UPA em SQL; 1e-6 relativo.
- PT1 log-OLS por `statsmodels` WLS; δ de Oster à mão a partir dos R² e β do WLS; RV por t²/(t² + gl); 1e-9.
- R8.3.3: (d) por `statsmodels` WLS nas 6 combinações (1e-9); EP de r_d delta × bootstrap de escolas (10% relativo).
- R8.3.4: Pearson/Spearman por `scipy`; disatenuada em SQL; hiatos com corte em SQL direto do microdado (1e-9).
- R8.3.5: D1 contra o `h42_transicoes` publicado; taxas/diferenças de D2 e D3 e limites de Manski em SQL direto dos
  pares; condicional de T2 (D2, D3) por `statsmodels` WLS (1e-9).
- R8.3.6: preços (mediana ponderada) e médias/razões em DuckDB direto dos `.txt` da POF, com o leiaute do programa
  de leitura do IBGE (1e-9); EP da razão por bootstrap Rao–Wu de UPAs (200; 10% relativo).
- R8.3.8: n_kish e CV da razão em DuckDB direto do microdado bruto (1e-9; 1e-6 relativo).

Uso:
    python -m src.auditoria.r8_f3_verif [--so 31 32 33 34 35 36 37 38]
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


POF_LEIAUTE = {  # programa de leitura do IBGE (Programas_de_Leitura_20230713.zip, R), só as colunas usadas
    "MORADOR.txt": ([2, 4, 1, 9, 2, 1, 2, 2, 1, 2, 2, 4, 3, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                     1, 1, 2, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 2, 14, 14],
                    {3: "upa", 4: "dom", 5: "uc", 14: "cor", 49: "w"}, {1: "est"}),
    "INVENTARIO.txt": ([2, 4, 1, 9, 2, 1, 2, 2, 7, 2, 2, 4, 1], {3: "upa", 4: "dom", 5: "uc", 8: "cod", 9: "q", 11: "ano"}, {}),
    "DESPESA_COLETIVA.txt": ([2, 4, 1, 9, 2, 1, 2, 2, 7, 2, 4, 10, 2, 2, 1, 10, 1, 12, 10, 10, 1, 1, 2, 14, 14],
                             {6: "quadro", 8: "cod", 11: "v", 14: "estado", 18: "vd", 24: "w"}, {}),
    "DESPESA_INDIVIDUAL.txt": ([2, 4, 1, 9, 2, 1, 2, 2, 2, 7, 2, 10, 2, 2, 1, 1, 1, 12, 10, 1, 2, 14, 14],
                               {7: "quadro", 9: "cod", 11: "v", 14: "estado", 18: "vd", 22: "w"}, {}),
}


def _pof_sql(con, pasta, membro: str) -> str:
    larg, cols, extra = POF_LEIAUTE[membro]
    ini = np.concatenate([[1], 1 + np.cumsum(larg)])
    sel = ", ".join(f"TRIM(SUBSTR(l, {ini[i]}, {larg[i]})) AS {n}" for i, n in {**cols, **extra}.items())
    return f"(SELECT {sel} FROM read_csv('{(pasta / membro).as_posix()}', columns = {{'l': 'VARCHAR'}}, header = false, " \
           f"delim = '{chr(1)}', quote = '', escape = '', encoding = 'latin-1'))"


def verif_36(con) -> None:
    """R8.3.6: preços e razões em DuckDB direto dos .txt (leiaute do IBGE); EP da razão por bootstrap Rao–Wu."""
    import tempfile
    import zipfile
    from pathlib import Path
    from src.ingestion.externos_educacao import EXT
    corr = pd.read_csv(SAIDA / "r8_f3_pof_correspondencia.csv", dtype={"cod_inventario": str, "codigos_aquisicao": str})
    raz = pd.read_csv(SAIDA / "r8_f3_pof_razoes.csv").set_index(["especificacao", "grupo"])
    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp)
        with zipfile.ZipFile(EXT / "pof_2017_18" / "Dados_20230713.zip") as z:
            for membro in POF_LEIAUTE:
                z.extract(membro, pasta)
        con.execute(f"CREATE OR REPLACE TEMP TABLE aq AS SELECT cod, CAST(vd AS DOUBLE) AS vd, CAST(w AS DOUBLE) AS w FROM ("
                    f"SELECT * FROM {_pof_sql(con, pasta, 'DESPESA_COLETIVA.txt')} WHERE quadro IN ('15','16','17','18') "
                    f"UNION ALL SELECT * FROM {_pof_sql(con, pasta, 'DESPESA_INDIVIDUAL.txt')} WHERE quadro = '51') "
                    f"WHERE estado = '1' AND CAST(v AS DOUBLE) < 9999999")
        con.execute(f"CREATE OR REPLACE TEMP TABLE inv AS SELECT * FROM {_pof_sql(con, pasta, 'INVENTARIO.txt')}")
        con.execute(f"CREATE OR REPLACE TEMP TABLE mor AS SELECT * FROM {_pof_sql(con, pasta, 'MORADOR.txt')}")
        mapa = pd.DataFrame([(r.cod_inventario, c) for r in corr.itertuples() for c in r.codigos_aquisicao.split()],
                            columns=["inv", "cod"])
        con.register("mapa", mapa)
        # mediana ponderada (inverted_cdf): menor valor com peso acumulado ≥ metade do total
        precos = con.execute("""
            WITH a AS (SELECT m.inv, aq.vd, aq.w FROM aq JOIN mapa m USING (cod)),
                 c AS (SELECT inv, vd, SUM(w) OVER (PARTITION BY inv ORDER BY vd ROWS UNBOUNDED PRECEDING) AS cw,
                              SUM(w) OVER (PARTITION BY inv) AS tw FROM a)
            SELECT inv, MIN(vd) AS p FROM c WHERE cw >= 0.5 * tw GROUP BY inv""").df().set_index("inv")["p"]
        for r in corr.itertuples():
            registra(f"R8.3.6 preço {r.bem[:24]} (SQL)", r.preco, float(precos[r.cod_inventario]), 1e-9)
        con.register("precos", precos.rename("p").reset_index())
        pp = con.execute(f"""
            WITH v AS (SELECT upa, dom, uc,
                              SUM(CAST(q AS DOUBLE) * p) AS novo,
                              SUM(CAST(q AS DOUBLE) * p * GREATEST(POWER(0.85, GREATEST({2018} - CAST(ano AS INT), 0)), 0.1)) AS dep,
                              SUM(CASE WHEN inv.cod IN ('1403001','1403101','1403201') THEN 0 ELSE CAST(q AS DOUBLE) * p END) AS semv
                       FROM inv JOIN precos ON inv.cod = precos.inv GROUP BY ALL),
                 m AS (SELECT *, COUNT(*) OVER (PARTITION BY upa, dom, uc) AS nm,
                              CASE WHEN cor = '1' THEN 'Branca' WHEN cor IN ('2','4') THEN 'Negra'
                                   WHEN cor = '5' THEN 'Indígena' END AS g FROM mor)
            SELECT m.est, m.upa, m.g, CAST(m.w AS DOUBLE) AS w, COALESCE(v.novo, 0) / nm AS novo,
                   COALESCE(v.dep, 0) / nm AS dep, COALESCE(v.semv, 0) / nm AS semv
            FROM m LEFT JOIN v USING (upa, dom, uc) WHERE m.g IS NOT NULL""").df()
    esp = {"novo": "principal: preço de novo", "dep": "sensibilidade: depreciação 15% a.a., piso 10%",
           "semv": "sensibilidade (Desvio 30): sem veículos"}
    for col, nome in esp.items():
        med = {g: np.average(pp.loc[pp["g"] == g, col], weights=pp.loc[pp["g"] == g, "w"]) for g in ("Branca", "Negra", "Indígena")}
        for g in med:
            registra(f"R8.3.6 {col} média {g} (SQL)", raz.loc[(nome, g), "estimativa"], med[g], 1e-9, relativa=True)
        for g in ("Negra", "Indígena"):
            registra(f"R8.3.6 {col} Branca ÷ {g} (SQL)", raz.loc[(nome, f"Branca ÷ {g}"), "estimativa"], med["Branca"] / med[g], 1e-9)
    # Rao–Wu: em cada estrato, n_h − 1 UPAs sorteadas com reposição, multiplicador m·n_h/(n_h − 1)
    rng = np.random.default_rng(20261114)
    t = pp.assign(**{f"{c}_{g}": pp[c] * pp["w"] * (pp["g"] == g) for c in esp for g in ("Branca", "Negra", "Indígena")},
                  **{f"w_{g}": pp["w"] * (pp["g"] == g) for g in ("Branca", "Negra", "Indígena")})
    tot = t.drop(columns=["g", "w", *esp]).groupby(["est", "upa"]).sum()
    est = tot.index.get_level_values("est").to_numpy()
    reps = []
    for _ in range(200):
        mult = np.zeros(len(tot))
        for h in np.unique(est):
            idx = np.flatnonzero(est == h)
            n = len(idx)
            if n == 1:
                mult[idx] = 1.0
                continue
            mult[idx] = np.bincount(rng.integers(0, n, n - 1), minlength=n) * n / (n - 1)
        reps.append(tot.mul(mult, axis=0).sum())
    reps = pd.DataFrame(reps)
    for col, nome in esp.items():
        for g in ("Negra", "Indígena"):
            r = (reps[f"{col}_Branca"] / reps["w_Branca"]) / (reps[f"{col}_{g}"] / reps[f"w_{g}"])
            registra(f"R8.3.6 {col} EP Branca ÷ {g} (Rao–Wu)", raz.loc[(nome, f"Branca ÷ {g}"), "ep"], float(r.std(ddof=1)),
                     0.10, relativa=True)


def verif_37(con) -> None:
    """R8.3.7: D dentro do município e razão de renda por escala em DuckDB direto dos CSV do Censo; setor em todos
    os municípios contra o `d44_segregacao_residencial` publicado."""
    import tempfile
    import zipfile
    from pathlib import Path
    from src.ingestion.externos_educacao import EXT
    esc = pd.read_csv(SAIDA / "r8_f3_d44_escalas.csv").set_index(["amostra", "escala"])
    orig = EXT / "censo_2022"
    num = "TRY_CAST(REPLACE({c}, ',', '.') AS DOUBLE)"
    with tempfile.TemporaryDirectory() as tmp:
        arq = {}
        for k, z in (("bas", "Agregados_por_setores_basico_BR_20260520.zip"), ("cor", "Agregados_por_setores_cor_ou_raca_BR.zip"),
                     ("ren", "Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip")):
            # o leitor latin-1 do DuckDB recusa bytes 0x80–0x9F; recodifica para UTF-8 antes
            with zipfile.ZipFile(orig / z) as zf, zf.open(next(n for n in zf.namelist() if n.lower().endswith(".csv"))) as fh, \
                    open(Path(tmp) / f"{k}.csv", "w", encoding="utf-8", newline="") as out:
                for bloco in iter(lambda: fh.read(1 << 24), b""):
                    out.write(bloco.decode("latin-1"))
            arq[k] = (Path(tmp) / f"{k}.csv").as_posix()
        rd = "read_csv('{}', delim = ';', quote = '\"', header = true, all_varchar = true)"
        con.execute(f"""CREATE OR REPLACE TEMP TABLE st AS
            SELECT b.CD_SETOR AS setor, b.CD_MUN AS mun, b.CD_DIST AS distrito, b.CD_SUBDIST AS subdistrito,
                   {num.format(c='c.V01317')} AS br, {num.format(c='c.V01318')} + {num.format(c='c.V01320')} AS ng,
                   {num.format(c='r.V06001')} AS resp, {num.format(c='r.V06004')} AS renda
            FROM {rd.format(arq['bas'])} b JOIN {rd.format(arq['cor'])} c USING (CD_SETOR)
            LEFT JOIN {rd.format(arq['ren'])} r USING (CD_SETOR)
            WHERE {num.format(c='c.V01317')} IS NOT NULL AND {num.format(c='c.V01318')} IS NOT NULL
              AND {num.format(c='c.V01320')} IS NOT NULL""")
    con.execute("""CREATE OR REPLACE TEMP TABLE nu AS SELECT mun, COUNT(DISTINCT setor) AS ns,
                   COUNT(DISTINCT distrito) AS nd, COUNT(DISTINCT subdistrito) AS nsd, SUM(br + ng) AS bn FROM st GROUP BY mun""")
    filtros = {"(i) comum": "ns >= 2 AND nd >= 2 AND nsd >= 2", "(iii) ≥ 1 milhão de brancos + negros": "bn >= 1e6",
               "todos os municípios": "TRUE"}
    for amostra, f in filtros.items():
        for e in (["setor"] if amostra == "todos os municípios" else ["setor", "subdistrito", "distrito"]):
            if e == "setor":
                un = f"SELECT mun, setor AS u, br, ng, CASE WHEN renda > 0 THEN renda END AS r FROM st WHERE mun IN (SELECT mun FROM nu WHERE {f})"
            else:
                un = f"""SELECT mun, {e} AS u, SUM(br) AS br, SUM(ng) AS ng,
                            SUM(resp * renda) FILTER (WHERE renda > 0 AND resp > 0)
                              / NULLIF(SUM(resp) FILTER (WHERE renda > 0 AND resp > 0), 0) AS r
                         FROM st WHERE mun IN (SELECT mun FROM nu WHERE {f}) GROUP BY mun, {e}"""
            d, rz = con.execute(f"""
                WITH un AS ({un}),
                     m AS (SELECT mun, SUM(br) AS bm, SUM(ng) AS nm FROM un GROUP BY mun),
                     dm AS (SELECT mun, 0.5 * SUM(ABS(br / bm - ng / nm)) AS d, ANY_VALUE(bm + nm) AS p
                            FROM un JOIN m USING (mun) WHERE bm > 0 AND nm > 0 GROUP BY mun),
                     rm AS (SELECT mun, (SUM(br * r) / SUM(br)) / (SUM(ng * r) / SUM(ng)) AS q, SUM(br) + SUM(ng) AS p
                            FROM un WHERE r > 0 GROUP BY mun HAVING SUM(br) > 0 AND SUM(ng) > 0 AND SUM(ng * r) > 0)
                SELECT (SELECT SUM(d * p) / SUM(p) FROM dm), (SELECT 100 * (SUM(q * p) / SUM(p) - 1) FROM rm)""").fetchone()
            registra(f"R8.3.7 {amostra[:12]} {e} D dentro (SQL)", esc.loc[(amostra, e), "D_dentro"], d, 1e-9)
            registra(f"R8.3.7 {amostra[:12]} {e} renda dentro (SQL)", esc.loc[(amostra, e), "renda_razao_dentro_pct"], rz, 1e-9)
    pub = pd.read_parquet(REPO_ROOT / "data" / "processed" / "d44_segregacao_residencial.parquet")
    pub = pub[(pub["amostra"] == "todos os setores") & (pub["comparacao"] == "Branca × Negra") & (pub["recorte"] == "Brasil")]
    pub = pub.set_index("medida")
    t = esc.loc[("todos os municípios", "setor")]
    dm = pub.loc["Duncan D dentro do município (média ponderada)"]
    registra("R8.3.7 setor D dentro (d44 publicado)", t["D_dentro"], float(dm["valor"]), 1e-9)
    registra("R8.3.7 setor D aleatório (d44 publicado, mesma semente)", t["D_aleatorio"], float(dm["valor_aleatorio"]), 1e-9)
    registra("R8.3.7 setor renda dentro (d44 publicado)", t["renda_razao_dentro_pct"],
             float(pub.loc["renda do setor: branca ÷ grupo 2 − 1, dentro do município (%)", "valor"]), 1e-9)


def verif_38(con) -> None:
    """R8.3.8: n_kish das células de nível e CV da razão das células de hiato, em DuckDB direto do microdado
    bruto (sem a `base` do gerador), 2026T2. n_kish: `renda.parquet`, UF × {Indígena, Amarela} × sexo × faixa
    (1e-9). CV da razão: `hiato_regional_pretaparda` (27 UFs) e `hiato_regional_indigena` (5 regiões), variância
    de z_R por Estrato/UPA em SQL (1e-6 relativo) e por `variancia_linearizada` aplicada a z_R (1e-6 relativo)."""
    from src.inference import variancia
    proc = REPO_ROOT / "data" / "processed"
    src = f"""read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
              JOIN read_parquet('{DEFLATOR_PATH}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF"""
    faixa = """CASE WHEN m.V2009 BETWEEN 14 AND 17 THEN '14-17' WHEN m.V2009 BETWEEN 18 AND 24 THEN '18-24'
                    WHEN m.V2009 BETWEEN 25 AND 39 THEN '25-39' WHEN m.V2009 BETWEEN 40 AND 59 THEN '40-59'
                    ELSE '60+' END"""
    nk = con.execute(f"""
        SELECT m.UF AS geografia, CASE m.V2010 WHEN '3' THEN 'Amarela' ELSE 'Indígena' END AS raca_cor,
               CASE m.V2007 WHEN '1' THEN 'Homem' ELSE 'Mulher' END AS sexo, {faixa} AS faixa_etaria,
               SUM(m.V1028) ^ 2 / SUM(m.V1028 ^ 2) AS nk
        FROM {src}
        WHERE m.ano = 2026 AND m.trimestre = 2 AND m.V2010 IN ('3', '5') AND {pop.REFERENCIA_14MAIS.sql('m')}
        GROUP BY ALL""").df()
    r = pd.read_parquet(proc / "renda.parquet")
    r = r[(r["ano"] == 2026) & (r["trimestre"] == 2) & (r["nivel_geografico"] == "uf")
          & r["raca_cor"].isin(["Indígena", "Amarela"]) & (r["n_renda"] > 0)]
    j = r.merge(nk, on=["geografia", "raca_cor", "sexo", "faixa_etaria"], how="outer", indicator=True)
    assert (j["_merge"] == "both").all(), "células de n_kish não casam"
    dif = float((j["n_kish_renda"] - j["nk"]).abs().max())
    registra(f"R8.3.8 n_kish UF × Indígena/Amarela × sexo × faixa 2026T2 ({len(j)} células; máx. dif.)",
             float(j["n_kish_renda"].sum()), float(j["n_kish_renda"].sum()) + dif, 1e-9)
    for tabela, geo_col, geo_sql, a, b, cods in (
            ("hiato_regional_pretaparda", "UF", "m.UF", "Preta", "Parda", ("2", "4")),
            ("hiato_regional_indigena", "regiao", None, "Branca", "Indígena", ("1", "5"))):
        pub = pd.read_parquet(proc / f"{tabela}.parquet")
        pub = pub[(pub["ano"] == 2026) & (pub["trimestre"] == 2)]
        micro = con.execute(f"""
            SELECT m.UF, m.V2010 AS cor, m.V1028 AS w, m.VD4016 * d.deflator_habitual AS y,
                   CAST(m.UPA AS VARCHAR) AS upa, CAST(m.Estrato AS VARCHAR) AS est
            FROM {src}
            WHERE m.ano = 2026 AND m.trimestre = 2 AND m.V2010 IN ('{cods[0]}', '{cods[1]}')
              AND {pop.REFERENCIA.sql('m')}""").df()
        micro["regiao"] = micro["UF"].str[0].map({"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul",
                                                  "5": "Centro-Oeste"})
        micro["geo"] = micro["UF"] if geo_sql else micro["regiao"]
        piores = {"sql": 0.0, "numpy": 0.0}
        for _, lin in pub.iterrows():
            c = micro[micro["geo"] == lin[geo_col]]
            ia, ib = (c["cor"] == cods[0]).to_numpy(), (c["cor"] == cods[1]).to_numpy()
            y, w = c["y"].to_numpy(float), c["w"].to_numpy(float)
            ma, mb = np.average(y[ia], weights=w[ia]), np.average(y[ib], weights=w[ib])
            z = (np.where(ia, w * (y - ma), 0.0) / w[ia].sum()) / ma - (np.where(ib, w * (y - mb), 0.0) / w[ib].sum()) / mb
            cv_sql = np.sqrt(var_sql(con, z, c["upa"], c["est"]))
            v_np, _ = variancia.variancia_linearizada(z, c["upa"].to_numpy(object), c["est"].to_numpy(object))
            for k, v in (("sql", cv_sql), ("numpy", np.sqrt(v_np))):
                piores[k] = max(piores[k], abs(v - lin["cv_razao"]) / lin["cv_razao"])
            nka = w[ia].sum() ** 2 / (w[ia] ** 2).sum()
            assert abs(nka - lin[f"n_kish_{a.lower().replace('í', 'i')}"]) < 1e-9 * max(nka, 1)
        for k in ("sql", "numpy"):
            registra(f"R8.3.8 CV da razão {tabela} 2026T2 ({len(pub)} células; {k}; máx. dif. relativa)",
                     1.0, 1.0 + piores[k], 1e-6)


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
    if "36" in so:
        verif_36(con)
    if "37" in so:
        verif_37(con)
    if "38" in so:
        verif_38(con)
    df = pd.DataFrame(LINHAS)
    arq = SAIDA / "r8_f3_verif.csv"
    if arq.exists() and so != {"31", "32", "33", "34"}:  # acrescenta, trocando os itens refeitos
        velho = pd.read_csv(arq)
        df = pd.concat([velho[~velho["item"].isin(df["item"])], df], ignore_index=True)
    df.to_csv(arq, index=False)
    print(f"{int(df['passa'].sum())} de {len(df)} passam", flush=True)


if __name__ == "__main__":
    main()
