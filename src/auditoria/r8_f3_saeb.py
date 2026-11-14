"""Rumo ao 8, Fase 3, R8.3.3: E3 (SAEB 2023) com o INSE médio da escola; razões como limites (docs/studies/R8.3.3).

Especificações (Branca − Negra, DP da série; amostra com INSE, Branca/Preta/Parda/Indígena; dummies Negra e Indígena):
(a) bruta; (b) + INSE (linear + quadrático); (c) + INSE, rede, localização, UF; (d) + INSE + INSE médio da escola
(linear + quadrático), sem efeito fixo; (e) (d) + rede, localização, UF; (f) + INSE dentro da escola (efeito fixo).
INSE médio da escola: média ponderada (peso da disciplina) de todos os alunos da escola e série com INSE, inclusive
sem cor/raça declarada. Sensibilidade: leave-one-out. EP por linearização (escola = UPA, ESTRATO); razões pelo método
delta; EP de r_d também por bootstrap de escolas dentro do estrato (200 réplicas).

Uso:
    python -m src.auditoria.r8_f3_saeb
"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.inference import multiplicidade
from src.ingestion.externos_educacao import DESTINO as PQ
from src.processing.bloco_d import Sistema, _dummies, ep_de
from src.processing.bloco_eh_externos import SAEB_RACA, SERIES, _desviar

LIMIAR_R = 0.5
LIMIAR_H3 = 0.02
N_BOOT = 200
SEMENTE = 20261113


def ler(serie: str, disc: str) -> pd.DataFrame:
    con = duckdb.connect()
    m = con.execute(f"""
        SELECT ID_ESCOLA AS escola, ESTRATO AS estrato, ID_UF AS uf, IN_PUBLICA AS publica,
               ID_LOCALIZACAO AS localizacao, TX_RESP_Q04 AS q04,
               CAST(PESO_ALUNO_{disc} AS DOUBLE) AS peso, CAST(PROFICIENCIA_{disc}_SAEB AS DOUBLE) AS prof,
               TRY_CAST(INSE_ALUNO AS DOUBLE) AS inse
        FROM '{(PQ / f"saeb_2023_{serie}.parquet").as_posix()}' WHERE IN_PROFICIENCIA_{disc} = '1'""").df()
    con.close()
    m = m[m["prof"].notna() & m["peso"].notna() & (m["peso"] > 0)].reset_index(drop=True)
    m["raca"] = m["q04"].map(SAEB_RACA).fillna("Não declarada")
    tem = np.isfinite(m["inse"].to_numpy(float))
    wi = np.where(tem, m["peso"].to_numpy(float), 0.0)
    xi = np.where(tem, m["inse"].to_numpy(float), 0.0)
    g = pd.factorize(m["escola"])[0]
    sw, sx, n = np.bincount(g, weights=wi), np.bincount(g, weights=wi * xi), np.bincount(g, weights=tem.astype(float))
    m["inse_escola"] = np.where(sw[g] > 0, sx[g] / np.where(sw[g] > 0, sw[g], 1), np.nan)
    # leave-one-out: tira o próprio aluno (só se ele tem INSE); escola com 1 aluno com INSE fica sem valor
    den = sw[g] - wi
    m["inse_escola_loo"] = np.where(den > 0, (sx[g] - wi * xi) / np.where(den > 0, den, 1), np.nan)
    m["n_inse_escola"] = n[g]
    return m


def especificacoes(sub: pd.DataFrame, col_escola: str) -> dict[str, np.ndarray]:
    rr = sub["raca"].to_numpy(object)
    R = np.column_stack([np.isin(rr, ["Preta", "Parda"]).astype(float), (rr == "Indígena").astype(float)])
    um = np.ones(len(sub))
    inse = sub["inse"].to_numpy(float)
    ie = sub[col_escola].to_numpy(float)
    lugar = np.column_stack([sub["publica"].astype(str).eq("1").to_numpy(float),
                             sub["localizacao"].astype(str).eq("1").to_numpy(float), _dummies(sub["uf"].astype(str))[0]])
    return {"a": np.column_stack([um, R]), "b": np.column_stack([um, R, inse, inse ** 2]),
            "c": np.column_stack([um, R, inse, inse ** 2, lugar]),
            "d": np.column_stack([um, R, inse, inse ** 2, ie, ie ** 2]),
            "e": np.column_stack([um, R, inse, inse ** 2, ie, ie ** 2, lugar])}


def coef_negra(X: np.ndarray, y: np.ndarray, w: np.ndarray) -> tuple[float, np.ndarray]:
    s = Sistema(X, y, w)
    cols = np.arange(X.shape[1])
    b = s.beta(cols)
    c = np.zeros(len(cols))
    c[1] = 1.0
    return float(b[1]), s.influencia(cols, c, b)


def bootstrap_rd(X_a: np.ndarray, X_d: np.ndarray, y: np.ndarray, w: np.ndarray, escola, estrato) -> float:
    """EP de r_d = (d)/(a) por bootstrap de escolas dentro do estrato (n_h sorteios com reposição), a partir das
    somas X'WX e X'Wy de cada escola."""
    g, esc = pd.factorize(escola)
    est_da_escola = pd.Series(estrato).groupby(g).first().to_numpy()
    def somas(X):
        k = X.shape[1]
        G = np.zeros((len(esc), k, k))
        Xw = X * w[:, None]
        for j in range(k):
            for l in range(j, k):
                G[:, j, l] = G[:, l, j] = np.bincount(g, weights=Xw[:, j] * X[:, l], minlength=len(esc))
        v = np.column_stack([np.bincount(g, weights=Xw[:, j] * y, minlength=len(esc)) for j in range(k)])
        return G, v
    Ga, va = somas(X_a)
    Gd, vd = somas(X_d)
    rng = np.random.default_rng(SEMENTE)
    estratos = pd.factorize(est_da_escola)[0]
    membros = [np.flatnonzero(estratos == h) for h in range(estratos.max() + 1)]
    r = []
    for _ in range(N_BOOT):
        cont = np.zeros(len(esc))
        for mem in membros:
            np.add.at(cont, rng.choice(mem, size=len(mem), replace=True), 1.0)
        ba = np.linalg.solve(np.einsum("s,sjk->jk", cont, Ga), cont @ va)
        bd = np.linalg.solve(np.einsum("s,sjk->jk", cont, Gd), cont @ vd)
        r.append(bd[1] / ba[1])
    return float(np.std(r, ddof=1))


def rodar(serie: str, disc: str) -> tuple[list[dict], dict]:
    m = ler(serie, disc)
    w_all, y_all = m["peso"].to_numpy(float), m["prof"].to_numpy(float)
    dp = float(np.sqrt(np.average((y_all - np.average(y_all, weights=w_all)) ** 2, weights=w_all)))
    ok = m["raca"].isin(["Branca", "Preta", "Parda", "Indígena"]).to_numpy() & np.isfinite(m["inse"].to_numpy(float))
    sub = m[ok].reset_index(drop=True)
    ws, ys = sub["peso"].to_numpy(float), sub["prof"].to_numpy(float)
    us, es = sub["escola"].to_numpy(), sub["estrato"].to_numpy()
    X = especificacoes(sub, "inse_escola")
    res = {k: coef_negra(Xk, ys, ws) for k, Xk in X.items()}
    g = pd.factorize(sub["escola"])[0]
    sw = np.bincount(g, weights=ws)
    Xf = np.column_stack([_desviar(c, g, ws, sw) for c in X["b"][:, 1:].T])
    s = Sistema(Xf, _desviar(ys, g, ws, sw), ws)
    cols = np.arange(Xf.shape[1])
    bf = s.beta(cols)
    c = np.zeros(len(cols))
    c[0] = 1.0
    res["f"] = (float(bf[0]), s.influencia(cols, c, bf))
    base = {"serie": SERIES[serie], "disciplina": disc, "dp_serie": dp, "n": len(sub),
            "n_negra": int(sub["raca"].isin(["Preta", "Parda"]).sum()), "n_escolas": len(sw)}
    linhas = []
    rot = {"a": "(a) bruta", "b": "(b) + INSE", "c": "(c) + INSE, rede, localização, UF",
           "d": "(d) + INSE + INSE médio da escola", "e": "(e) (d) + rede, localização, UF",
           "f": "(f) + INSE, dentro da escola"}
    for k, (cf, psi) in res.items():
        e = ep_de(psi, us, es)
        linhas.append({**base, "tipo": "diferença (DP)", "medida": rot[k], "estimativa": -cf / dp, "ep": e / dp,
                       "p_valor": float(2 * stats.norm.sf(abs(cf / e)))})
    dec = {"serie": SERIES[serie], "disciplina": disc}
    for num, den, nome in (("b", "a", "r_b"), ("d", "a", "r_d"), ("e", "a", "r_e"), ("f", "a", "r_f"), ("f", "d", "(f)/(d)")):
        a_, pa = res[num]
        b_, pb = res[den]
        e = ep_de(pa / b_ - a_ * pb / b_ ** 2, us, es)
        linhas.append({**base, "tipo": "razão", "medida": nome, "estimativa": a_ / b_, "ep": e,
                       "p_valor": float(2 * stats.norm.sf(abs((a_ / b_ - LIMIAR_R) / e))) if nome == "r_d" else np.nan})
        dec[nome], dec[f"ep_{nome}"] = a_ / b_, e
    # (f) − (d) em DP (diferença Branca − Negra; negativo = dentro da escola menor)
    dfd = (-res["f"][0] + res["d"][0]) / dp
    e_fd = ep_de(-res["f"][1] + res["d"][1], us, es) / dp
    linhas.append({**base, "tipo": "diferença (DP)", "medida": "(f) − (d)", "estimativa": dfd, "ep": e_fd,
                   "p_valor": float(2 * stats.norm.sf(abs(dfd / e_fd)))})
    lo, hi = dec["r_d"] - Z95 * dec["ep_r_d"], dec["r_d"] + Z95 * dec["ep_r_d"]
    dec["H2"] = "H2' (r_d < 0,5)" if hi < LIMIAR_R else ("H2'' (r_d > 0,5)" if lo > LIMIAR_R else "não distinguível de metade")
    inclui0 = (dfd - Z95 * e_fd) <= 0 <= (dfd + Z95 * e_fd)
    dec["f_menos_d_dp"], dec["ep_f_menos_d"] = dfd, e_fd
    dec["H3"] = ("H3' (contexto)" if inclui0 or abs(dfd) < LIMIAR_H3 else
                 "H3'' (escola além do contexto)" if dfd < 0 else "contexto e efeito fixo divergem")
    dec["ep_r_d_bootstrap"] = bootstrap_rd(X["a"], X["d"], ys, ws, us, es)
    # sensibilidade: leave-one-out (amostra sem escolas de 1 aluno com INSE)
    loo = np.isfinite(sub["inse_escola_loo"].to_numpy(float))
    sl = sub[loo].reset_index(drop=True)
    Xl = especificacoes(sl, "inse_escola_loo")
    ca, pa = coef_negra(Xl["a"], sl["prof"].to_numpy(float), sl["peso"].to_numpy(float))
    cd, pd_ = coef_negra(Xl["d"], sl["prof"].to_numpy(float), sl["peso"].to_numpy(float))
    e = ep_de(pd_ / ca - cd * pa / ca ** 2, sl["escola"].to_numpy(), sl["estrato"].to_numpy())
    linhas.append({**base, "n": len(sl), "tipo": "razão", "medida": "r_d leave-one-out (sensibilidade)",
                   "estimativa": cd / ca, "ep": e, "p_valor": np.nan})
    dec["r_d_loo"] = cd / ca
    print(f"  {serie} {disc}: n = {len(sub):,}; r_d = {dec['r_d']:.4f} ({dec['ep_r_d']:.4f}); {dec['H2']}; "
          f"(f)−(d) = {dfd:.4f} ({e_fd:.4f}); {dec['H3']}".replace(",", "."), flush=True)
    return linhas, dec


def main() -> None:
    linhas, decs = [], []
    for serie in SERIES:
        for disc in ("LP", "MT"):
            ln, d = rodar(serie, disc)
            linhas += ln
            decs.append(d)
    df = pd.DataFrame(linhas)
    df["ic_inferior"], df["ic_superior"] = df["estimativa"] - Z95 * df["ep"], df["estimativa"] + Z95 * df["ep"]
    # BH: diferenças (d), (e), (f) − (d) contra 0 e r_d contra 0,5 (família nova da R8.3.3)
    fam = df["medida"].isin(["(d) + INSE + INSE médio da escola", "(e) (d) + rede, localização, UF", "(f) − (d)", "r_d"])
    df = pd.concat([multiplicidade.adicionar_fdr(df[fam], None), df[~fam]]).sort_index()
    df.to_csv(SAIDA / "r8_f3_saeb.csv", index=False)
    (SAIDA / "r8_f3_saeb_decisao.json").write_text(json.dumps(decs, indent=1, ensure_ascii=False, default=float),
                                                    encoding="utf-8")


if __name__ == "__main__":
    main()
