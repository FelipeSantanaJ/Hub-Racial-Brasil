"""Revisão 5, Fase C: segundo cálculo do G1 a partir dos zips do INEP, sem o código do Hub.

Desenho: docs/auditoria/revisao5_faseC_desenho.md (seções 2, 3, 5 e 10). Regras: não importa nada de `src/`, não usa
DuckDB; lê o CSV de cursos de cada zip (SHA-256 conferido contra o MANIFEST antes de abrir). Só calcula: a comparação
com o publicado fica em revisao5_faseC_comparar.py.

Uso (rodar como arquivo, isolado):
    python -I -X utf8 src/auditoria/revisao5_faseC_g1.py [raiz] [--inep <pasta dos zips>] [--reps 999] [--diag-y2]
Grava docs/auditoria/revisao5_faseC_g1_calculo.csv e docs/auditoria/revisao5_faseC_g1_painel.csv.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import re
import zipfile

import numpy as np
import pandas as pd

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao5_faseC_g1_calculo.csv"
SAIDA_PAINEL = RAIZ / "docs" / "auditoria" / "revisao5_faseC_g1_painel.csv"
ANOS = list(range(2009, 2024))
BASE = 2012
SEMENTE = 20261224
Z975, Z80 = 1.959963984540054, 0.8416212335729143
COR = ["QT_ING_BRANCA", "QT_ING_PRETA", "QT_ING_PARDA", "QT_ING_AMARELA", "QT_ING_INDIGENA", "QT_ING_CORND"]
QT = ["QT_ING", *COR, "QT_ING_RVETNICO", "QT_ING_PROCESCPUBLICA", "QT_ING_PROCESCPRIVADA"]
DESFECHOS = ["Y1", "Y1b", "Y1c", "Y2", "Y3"]
JANELAS = {"2013-2015": [2013, 2014, 2015], "2016-2019": [2016, 2017, 2018, 2019], "2020-2023": [2020, 2021, 2022, 2023]}
BASES = {"media_2009_2011": [2009, 2010, 2011], "2012": []}


def sha_manifest(ano: int) -> str:
    man = (RAIZ / "data" / "raw" / "MANIFEST.md").read_text(encoding="utf-8")
    m = re.search(rf"censo_da_educacao_superior_{ano}\.zip \|[^\n]*`([0-9a-f]{{64}})`", man)
    if not m:
        raise SystemExit(f"{ano}: zip sem SHA-256 no MANIFEST")
    return m.group(1)


def ler_ano(inep: pathlib.Path, ano: int) -> pd.DataFrame:
    z = inep / f"microdados_censo_da_educacao_superior_{ano}.zip"
    if hashlib.sha256(z.read_bytes()).hexdigest() != sha_manifest(ano):
        raise SystemExit(f"{ano}: SHA-256 do zip não bate com o MANIFEST")
    with zipfile.ZipFile(z) as zf:
        nome = [n for n in zf.namelist() if re.search(r"CADASTRO_CURSOS_\d{4}\.CSV$", n)]
        assert len(nome) == 1, nome
        with zf.open(nome[0]) as f:
            d = pd.read_csv(f, sep=";", encoding="latin-1", low_memory=False,
                            usecols=["CO_IES", "TP_CATEGORIA_ADMINISTRATIVA", "TP_NIVEL_ACADEMICO",
                                     "TP_MODALIDADE_ENSINO", *QT])
    d = d[(d.TP_NIVEL_ACADEMICO == 1) & (d.TP_MODALIDADE_ENSINO == 1) & d.TP_CATEGORIA_ADMINISTRATIVA.isin([1, 2, 3])]
    for c in QT:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    g = d.groupby("CO_IES").agg(cat=("TP_CATEGORIA_ADMINISTRATIVA", lambda s: s.mode().iloc[0]),
                                ncat=("TP_CATEGORIA_ADMINISTRATIVA", "nunique"), **{c: (c, "sum") for c in QT})
    g["ano"] = ano
    return g.reset_index()


def montar(inep: pathlib.Path) -> tuple[pd.DataFrame, dict]:
    d = pd.concat([ler_ano(inep, a) for a in ANOS], ignore_index=True)
    info: dict = {}
    ok = d[d.QT_ING >= 30].groupby("CO_IES").ano.nunique()
    bal = ok[ok == len(ANOS)].index
    p = d[d.CO_IES.isin(bal)].copy()
    cat12 = p[p.ano == BASE].set_index("CO_IES").cat
    p["cat12"] = p.CO_IES.map(cat12)
    info["ies_categoria_muda"] = int((p.cat != p.cat12).groupby(p.CO_IES).any().sum())
    info["ies_varias_categorias_no_ano"] = int((p.ncat > 1).groupby(p.CO_IES).any().sum())
    pre = p[p.ano.between(2009, 2012)]
    sem = (pre.QT_ING_RVETNICO < 0.05 * pre.QT_ING).groupby(pre.CO_IES).all()
    p["sem_reserva"] = p.CO_IES.map(sem)
    p["tratada"] = (p.cat12 == 1) & p.sem_reserva
    p["controle"] = p.cat12.isin([2, 3]) & p.sem_reserva
    ies = p[p.ano == BASE]
    info.update({"painel_balanceado": len(ies), "federais": int((ies.cat12 == 1).sum()),
                 "estaduais": int((ies.cat12 == 2).sum()), "municipais": int((ies.cat12 == 3).sum()),
                 "tratadas": int(ies.tratada.sum()), "controles": int(ies.controle.sum()),
                 "controles_estaduais": int((ies.controle & (ies.cat12 == 2)).sum()),
                 "controles_municipais": int((ies.controle & (ies.cat12 == 3)).sum()),
                 "federais_com_reserva": int(((ies.cat12 == 1) & ~ies.sem_reserva).sum())})
    p = p[p.tratada | p.controle].copy()
    soma_cor = p[COR].sum(axis=1)
    info["celulas_soma_cor_difere_qt_ing"] = int((soma_cor != p.QT_ING).sum())
    info["max_dif_abs_soma_cor_qt_ing"] = float((soma_cor - p.QT_ING).abs().max())
    decl = p[COR[:-1]].sum(axis=1)
    neg = p.QT_ING_PRETA + p.QT_ING_PARDA
    p["Y1"] = np.where(decl >= 30, 100 * neg / decl.where(decl > 0), np.nan)
    p["Y1b"] = 100 * (neg + p.QT_ING_CORND) / p.QT_ING
    p["Y1c"] = 100 * neg / p.QT_ING
    p["Y3"] = 100 * p.QT_ING_CORND / p.QT_ING
    proc = p.QT_ING_PROCESCPUBLICA + p.QT_ING_PROCESCPRIVADA
    p["Y2"] = 100 * p.QT_ING_PROCESCPUBLICA / proc.where(proc > 0)
    p["peso"] = p.CO_IES.map(p[p.ano == BASE].set_index("CO_IES").QT_ING)
    info["celulas_y1_ausente"] = int(p.Y1.isna().sum())
    info["celulas_y2_ausente"] = int(p.Y2.isna().sum())
    return p.sort_values(["CO_IES", "ano"]).reset_index(drop=True), info


def event_study(y: np.ndarray, ies: np.ndarray, ano: np.ndarray, tr: np.ndarray, w: np.ndarray,
                so_coef: bool = False) -> tuple:
    """WLS com dummies de instituição e ano; δ_k para k ≠ 2012. Devolve δ (por ano) e a matriz CR1 dos δ."""
    m = ~np.isnan(y)
    y, ies, ano, tr, w = y[m], ies[m], ano[m], tr[m], w[m]
    _, gi = np.unique(ies, return_inverse=True)
    G = gi.max() + 1
    anos_k = [a for a in ANOS if a != BASE]
    D = np.zeros((len(y), G))
    D[np.arange(len(y)), gi] = 1
    T = np.column_stack([(ano == a).astype(float) for a in ANOS[1:]])
    E = np.column_stack([((ano == a) & tr).astype(float) for a in anos_k])
    X = np.hstack([E, D, T])
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    if so_coef:
        b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
        ne = len(anos_k)
        d = np.insert(np.where(E.sum(axis=0) > 0, b[:ne], np.nan), ANOS.index(BASE), 0.0)
        return d, None, None
    XtX_inv = np.linalg.pinv(Xw.T @ Xw)
    b = XtX_inv @ (Xw.T @ yw)
    e = yw - Xw @ b
    S = np.zeros((X.shape[1], X.shape[1]))
    for g in range(G):
        s = Xw[gi == g].T @ e[gi == g]
        S += np.outer(s, s)
    n, k = X.shape
    rank = np.linalg.matrix_rank(Xw)
    V = XtX_inv @ S @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - rank))
    ne = len(anos_k)
    # δ de um ano sem nenhuma célula tratada não é estimável: fica ausente, não zero (Y2 não tem 2009).
    # Defeito do segundo cálculo achado na comparação de 24/12/2026: antes entrava como 0 na base.
    delta = dict(zip(anos_k, np.where(E.sum(axis=0) > 0, b[:ne], np.nan)))
    delta[BASE] = 0.0
    Vd = np.zeros((len(ANOS), len(ANOS)))
    idx = [ANOS.index(a) for a in anos_k]
    Vd[np.ix_(idx, idx)] = V[:ne, :ne]
    return np.array([delta[a] for a in ANOS]), Vd, {"n": n, "k": k, "rank": rank, "G": G}


def contraste(base: list, janela: list) -> np.ndarray:
    c = np.zeros(len(ANOS))
    for a in janela:
        c[ANOS.index(a)] += 1 / len(janela)
    for a in base:
        c[ANOS.index(a)] -= 1 / len(base)
    return c


def calcular(inep: pathlib.Path, reps: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    p, info = montar(inep)
    linhas = [{"bloco": "painel", "chave": k, "valor": v} for k, v in info.items()]
    ies, ano, tr, w = p.CO_IES.to_numpy(), p.ano.to_numpy(), p.tratada.to_numpy(), p.peso.to_numpy(float)
    estimados = {}

    def cy(y: str, b: str, j: str) -> np.ndarray:
        """Contraste com a base restrita aos anos com δ estimado."""
        return contraste([a for a in BASES[b] if a in estimados[y]], JANELAS[j])

    # séries por grupo e ano (G1-2): peso fixo de 2012 e razão de somas
    for y in DESFECHOS:
        for grp, msk in (("tratada", p.tratada), ("controle", ~p.tratada)):
            for a in ANOS:
                q = p[msk & (p.ano == a)]
                q = q[q[y].notna()]
                linhas.append({"bloco": "serie_peso2012", "chave": f"{y}|{grp}|{a}",
                               "valor": float(np.average(q[y], weights=q.peso)) if len(q) else np.nan})
                linhas.append({"bloco": "serie_n", "chave": f"{y}|{grp}|{a}", "valor": len(q)})
        num = {"Y1": ["QT_ING_PRETA", "QT_ING_PARDA"], "Y1b": ["QT_ING_PRETA", "QT_ING_PARDA", "QT_ING_CORND"],
               "Y1c": ["QT_ING_PRETA", "QT_ING_PARDA"], "Y3": ["QT_ING_CORND"], "Y2": ["QT_ING_PROCESCPUBLICA"]}[y]
        den = {"Y1": COR[:-1], "Y2": ["QT_ING_PROCESCPUBLICA", "QT_ING_PROCESCPRIVADA"]}.get(y, ["QT_ING"])
        for grp, msk in (("tratada", p.tratada), ("controle", ~p.tratada)):
            for a in ANOS:
                q = p[msk & (p.ano == a)]
                q = q[q[y].notna()]
                linhas.append({"bloco": "serie_razao_somas", "chave": f"{y}|{grp}|{a}",
                               "valor": float(100 * q[num].to_numpy().sum() / q[den].to_numpy().sum())
                               if len(q) else np.nan})

    # event study, CR1 e contrastes
    deltas, Vs = {}, {}
    for y in DESFECHOS:
        d, V, meta = event_study(p[y].to_numpy(float), ies, ano, tr, w)
        estimados[y] = {a for a, v in zip(ANOS, d) if np.isfinite(v)}
        d, V = np.nan_to_num(d), np.nan_to_num(V)
        deltas[y], Vs[y] = d, V
        for k_, v in meta.items():
            linhas.append({"bloco": "regressao", "chave": f"{y}|{k_}", "valor": v})
        for a, v in zip(ANOS, d):
            linhas.append({"bloco": "delta", "chave": f"{y}|{a}", "valor": float(v)})
            linhas.append({"bloco": "delta_ep_cr1", "chave": f"{y}|{a}", "valor": float(np.sqrt(V[ANOS.index(a),
                                                                                                   ANOS.index(a)]))})

    # bootstrap por instituição, estratificado por grupo
    rng = np.random.default_rng(SEMENTE)
    unid = p.groupby("CO_IES").tratada.first()
    grupos = [unid[unid].index.to_numpy(), unid[~unid].index.to_numpy()]
    blocos = {i: g for i, g in p.groupby("CO_IES")}
    boot = {y: np.empty((reps, len(ANOS))) for y in DESFECHOS}
    for r in range(reps):
        sorteio = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in grupos])
        q = pd.concat([blocos[i].assign(_cl=j) for j, i in enumerate(sorteio)], ignore_index=True)
        for y in DESFECHOS:
            boot[y][r] = event_study(q[y].to_numpy(float), q._cl.to_numpy(), q.ano.to_numpy(),
                                     q.tratada.to_numpy(), q.peso.to_numpy(float), so_coef=True)[0]

    for y in DESFECHOS:
        boot[y] = np.nan_to_num(boot[y])
        for b, j in [(b, j) for b in BASES for j in JANELAS]:
            c = cy(y, b, j)
            th = float(c @ deltas[y])
            ep_cr1 = float(np.sqrt(c @ Vs[y] @ c))
            tb = boot[y] @ c
            ep_b = float(np.std(tb, ddof=1))
            ep = max(ep_cr1, ep_b)
            for k_, v in {"theta": th, "ep_cr1": ep_cr1, "ep_boot": ep_b, "ep": ep, "li": th - Z975 * ep,
                          "ls": th + Z975 * ep, "boot_p025": float(np.quantile(tb, 0.025)),
                          "boot_p975": float(np.quantile(tb, 0.975))}.items():
                linhas.append({"bloco": "contraste", "chave": f"{y}|{b}|{j}|{k_}", "valor": v})
            if j == "2016-2019" and b == "media_2009_2011":
                linhas.append({"bloco": "emd", "chave": y, "valor": (Z975 + Z80) * ep})

    # identidade e regra C3
    for b in BASES:
        for j in JANELAS:
            c = cy("Y3", b, j)
            linhas.append({"bloco": "identidade", "chave": f"{b}|{j}",
                           "valor": float(abs(c @ (deltas["Y1b"] - deltas["Y1c"]) - c @ deltas["Y3"]))})
    get = {(r["chave"]): r["valor"] for r in linhas if r["bloco"] == "contraste"}
    li = get["Y1b|media_2009_2011|2016-2019|li"]
    ls = get["Y1c|media_2009_2011|2016-2019|ls"]
    a_, b_ = li > 0, ls < 2
    saida = "C" if (a_ and b_) or not (a_ or b_) else ("A" if a_ else "B")
    linhas += [{"bloco": "c3", "chave": "li_Y1b", "valor": li}, {"bloco": "c3", "chave": "ls_Y1c", "valor": ls},
               {"bloco": "c3", "chave": "saida", "valor": saida}, {"bloco": "meta", "chave": "reps", "valor": reps},
               {"bloco": "meta", "chave": "semente", "valor": SEMENTE}]
    painel = p[p.ano == BASE][["CO_IES", "cat12", "tratada", "peso"]].rename(columns={"peso": "qt_ing_2012"})
    return pd.DataFrame(linhas), painel


def diag_y2(inep: pathlib.Path) -> pd.DataFrame:
    """Diagnóstico posterior à comparação (o Y2 não bateu em 2010–2012): outras regras de amostra para o Y2.

    Não muda a leitura fixada (item 7 da §10 do desenho); só mostra se alguma regra simples explica a diferença.
    """
    p, _ = montar(inep)
    proc = p.QT_ING_PROCESCPUBLICA + p.QT_ING_PROCESCPRIVADA
    rz = 100 * p.QT_ING_PROCESCPUBLICA / proc.where(proc > 0)
    regras = {"leitura fixada (informados > 0)": rz,
              "informados >= 10": rz.where(proc >= 10), "informados >= 30": rz.where(proc >= 30),
              "informados >= 50% do QT_ING": rz.where(proc >= 0.5 * p.QT_ING),
              "não informados < 30": rz.where(p.QT_ING - proc < 30),
              "QT_ING no denominador": (100 * p.QT_ING_PROCESCPUBLICA / p.QT_ING).where(proc > 0)}
    out = []
    for nome, y in regras.items():
        d, V, meta = event_study(y.to_numpy(float), p.CO_IES.to_numpy(), p.ano.to_numpy(), p.tratada.to_numpy(),
                                 p.peso.to_numpy(float))
        est = [a for a, v in zip(ANOS, d) if np.isfinite(v)]
        d, V = np.nan_to_num(d), np.nan_to_num(V)
        for b in BASES:
            for j in JANELAS:
                c = contraste([a for a in BASES[b] if a in est], JANELAS[j])
                out.append({"regra": nome, "base": b, "janela": j, "n": meta["n"], "theta": float(c @ d),
                            "ep_cr1": float(np.sqrt(c @ V @ c))})
    return pd.DataFrame(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("raiz", nargs="?", type=pathlib.Path, default=RAIZ, help="raiz do projeto (src/reproduzir.py)")
    ap.add_argument("--inep", type=pathlib.Path, default=None, help="pasta dos zips (padrão: <raiz>/data/raw/externos/inep)")
    ap.add_argument("--reps", type=int, default=999)
    ap.add_argument("--diag-y2", action="store_true", help="só o diagnóstico do Y2 (grava ..._diag_y2.csv)")
    a = ap.parse_args()
    a.inep = a.inep or a.raiz / "data" / "raw" / "externos" / "inep"
    if a.diag_y2:
        dg = diag_y2(a.inep)
        (RAIZ / "docs" / "auditoria" / "revisao5_faseC_g1_diag_y2.csv").write_text(
            dg.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
        print(dg.to_string(index=False))
        return
    out, painel = calcular(a.inep, a.reps)
    out.to_csv(SAIDA, index=False, encoding="utf-8", lineterminator="\n")
    painel.to_csv(SAIDA_PAINEL, index=False, encoding="utf-8", lineterminator="\n")
    print(out[out.bloco.isin(["painel", "c3", "emd"])].to_string(index=False))


if __name__ == "__main__":
    main()
