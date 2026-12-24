"""Revisão 5, Fase C: segundo cálculo da EF7 a partir dos zips da PNAD Contínua, sem o código do Hub.

Desenho: docs/auditoria/revisao5_faseC_desenho.md (seções 2, 4, 5 e 10.2). Não importa nada de `src/` nem usa DuckDB.
Entrada (opção A): os zips trimestrais, o dicionário/input e os deflatores baixados do FTP do IBGE para
data/raw/faseC_pnadc/ (fora do git). Só calcula; a comparação fica em revisao5_faseC_comparar.py.

    python -I -X utf8 src/auditoria/revisao5_faseC_ef7.py [raiz] [--pasta <zips>] [--reps 200]
Grava docs/auditoria/revisao5_faseC_ef7_calculo.csv.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import pathlib
import re
import zipfile

import numpy as np
import pandas as pd

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao5_faseC_ef7_calculo.csv"
SEMENTE = 20261224
JANELAS = {"2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)],
           "2016": [(2016, 1), (2016, 2), (2016, 3), (2016, 4)]}
VARS = ["Ano", "Trimestre", "UF", "UPA", "Estrato", "V1028", "V2009", "V2010", "VD3004", "VD4002", "VD4011", "VD4016"]
FAIXAS = [(25 + 5 * i, 29 + 5 * i) for i in range(8)]
ELOS = ["τ1", "τ2", "τ3", "τ4"]
NIVEIS = list(range(1, 8))


# ---------------------------------------------------------------- leitura
def layout(pasta: pathlib.Path) -> dict[str, tuple[int, int]]:
    with zipfile.ZipFile(pasta / "Dicionario_e_input_20221031.zip") as z:
        txt = z.read("input_PNADC_trimestral.txt").decode("latin-1")
    pos = {}
    for m in re.finditer(r"@(\d+)\s+(\w+)\s+\$?(\d+)\.", txt):
        pos[m[2]] = (int(m[1]) - 1, int(m[3]))
    return {v: pos[v] for v in VARS}


def sha_esperado(ano: int, tri: int) -> tuple[str, str]:
    with open(RAIZ / "data" / "raw" / "pnadc_zips.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["ano"]) == ano and int(r["trimestre"]) == tri:
                return r["arquivo_zip"], r["sha256"]
    raise SystemExit(f"{ano}T{tri} fora do pnadc_zips.csv")


def ler_trimestre(pasta: pathlib.Path, ano: int, tri: int, lay: dict, info: dict) -> pd.DataFrame:
    nome, sha = sha_esperado(ano, tri)
    z = pasta / nome
    if sha:
        ok = hashlib.sha256(z.read_bytes()).hexdigest() == sha
        info[f"sha_{ano}T{tri}"] = "confere" if ok else "DIFERENTE"
        if not ok:
            raise SystemExit(f"{nome}: SHA-256 diferente do pnadc_zips.csv")
    else:
        info[f"sha_{ano}T{tri}"] = "sem SHA no registro"
    with zipfile.ZipFile(z) as zf:
        membro = [n for n in zf.namelist() if n.lower().endswith(".txt")]
        assert len(membro) == 1, membro
        bruto = zf.read(membro[0])
    linhas = bruto.split(b"\n")
    if linhas[-1].strip() == b"":
        linhas = linhas[:-1]
    larg = {len(x.rstrip(b"\r")) for x in linhas[:1000]}
    info[f"largura_{ano}T{tri}"] = ",".join(map(str, sorted(larg)))
    fim = max(a + w for a, w in lay.values())
    assert min(larg) >= fim, (larg, fim)
    col = {}
    for v, (a, w) in lay.items():
        s = pd.Series([x[a:a + w] for x in linhas]).str.decode("latin-1").str.strip()
        col[v] = pd.to_numeric(s.replace("", np.nan), errors="coerce")
    d = pd.DataFrame(col)
    assert (d.Ano == ano).all() and (d.Trimestre == tri).all(), (ano, tri)
    info[f"linhas_{ano}T{tri}"] = len(d)
    return d


def deflator(pasta: pathlib.Path) -> pd.DataFrame:
    with zipfile.ZipFile(pasta / "Deflatores.zip") as z:
        membro = [n for n in z.namelist() if n.lower().endswith(".xls")]
        assert len(membro) == 1
        with z.open(membro[0]) as f:
            df = pd.read_excel(f)
    tri = {"01-02-03": 1, "04-05-06": 2, "07-08-09": 3, "10-11-12": 4}
    df = df[df.trim.isin(tri)].assign(Trimestre=lambda x: x.trim.map(tri))
    ref = df[(df.Ano == 2026) & (df.Trimestre == 2)].set_index("UF").Habitual
    df["fator"] = df.Habitual / df.UF.map(ref)
    return df[["Ano", "Trimestre", "UF", "fator"]]


def montar(pasta: pathlib.Path, janela: str, info: dict) -> pd.DataFrame:
    lay = layout(pasta)
    d = pd.concat([ler_trimestre(pasta, a, t, lay, info) for a, t in JANELAS[janela]], ignore_index=True)
    p1 = d[(d.VD4002 == 1) & (d.VD4016 > 0) & d.V2009.between(25, 64) & d.V2010.isin([1, 2, 4])].copy()
    info[f"{janela}|sem_vd3004"] = int(p1.VD3004.isna().sum())
    p1 = p1[p1.VD3004.notna()]
    p1 = p1.merge(deflator(pasta), on=["Ano", "Trimestre", "UF"], how="left", validate="many_to_one")
    assert p1.fator.notna().all()
    p1["y"] = p1.VD4016 * p1.fator
    p1["lny"] = np.log(p1.y)
    p1["negra"] = p1.V2010.isin([2, 4]).astype(int)
    p1["faixa"] = ((p1.V2009 - 25) // 5).astype(int)
    p1["nivel"] = p1.VD3004.astype(int)
    info[f"{janela}|n_linhas"] = len(p1)
    info[f"{janela}|n_upa"] = int(p1.UPA.nunique())
    return p1.reset_index(drop=True)


# ---------------------------------------------------------------- contas por célula
def celulas(p: pd.DataFrame, w: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    idx = (p.negra.to_numpy() * 8 + p.faixa.to_numpy()) * 7 + (p.nivel.to_numpy() - 1)
    sw = np.bincount(idx, weights=w, minlength=112).reshape(2, 8, 7)
    swy = np.bincount(idx, weights=w * p.y.to_numpy(), minlength=112).reshape(2, 8, 7)
    swl = np.bincount(idx, weights=w * p.lny.to_numpy(), minlength=112).reshape(2, 8, 7)
    return sw, swy, swl


def nos(pr: np.ndarray) -> dict[str, np.ndarray]:
    """Parâmetros do funil por faixa (pr: faixa × 7 níveis, linhas somam 1)."""
    def razao(a, b):
        return np.divide(a, b, out=np.zeros_like(a), where=b > 0)
    s = pr.sum(axis=1)
    ge3, ge5, ge6 = pr[:, 2:].sum(1), pr[:, 4:].sum(1), pr[:, 5:].sum(1)
    return {"t1": razao(ge3, s), "a": razao(pr[:, 0], pr[:, :2].sum(1)), "t2": razao(ge5, ge3),
            "b": razao(pr[:, 2], pr[:, 2:4].sum(1)), "t3": razao(ge6, ge5), "t4": razao(pr[:, 6], ge6)}


def montar_dist(q: dict) -> np.ndarray:
    t1, a, t2, b, t3, t4 = q["t1"], q["a"], q["t2"], q["b"], q["t3"], q["t4"]
    return np.column_stack([(1 - t1) * a, (1 - t1) * (1 - a), t1 * (1 - t2) * b, t1 * (1 - t2) * (1 - b),
                            t1 * t2 * (1 - t3), t1 * t2 * t3 * (1 - t4), t1 * t2 * t3 * t4])


def hiatos(sw, swy, swl) -> dict:
    """h(S) nas duas escalas para todo subconjunto S dos 4 elos trocados para a distribuição dos brancos."""
    mb, mlb = swy[0].sum() / sw[0].sum(), swl[0].sum() / sw[0].sum()
    pf = sw[1] / sw[1].sum(axis=1, keepdims=True)            # negros: P(nível | faixa)
    pb = sw[0] / sw[0].sum(axis=1, keepdims=True)
    qn, qb = nos(pf), nos(pb)
    massa_faixa = sw[1].sum(axis=1)                          # peso dos negros por faixa (fixo)
    out, fora = {}, {}
    for r in range(5):
        for S in itertools.combinations(range(4), r):
            q = dict(qn)
            for k in S:
                for c in {0: ("t1", "a"), 1: ("t2", "b"), 2: ("t3",), 3: ("t4",)}[k]:
                    q[c] = qb[c]
            ps = montar_dist(q)
            sup = sw[1] > 0
            fora[S] = float((ps * ~sup * massa_faixa[:, None]).sum() / massa_faixa.sum())
            ps = np.where(sup, ps, 0)
            ps = ps / ps.sum(axis=1, keepdims=True)
            f = np.divide(ps, pf, out=np.zeros_like(ps), where=pf > 0)
            peso = f * sw[1]
            mn = (f * swy[1]).sum() / peso.sum()
            mln = (f * swl[1]).sum() / peso.sum()
            out[S] = (100 * (mb / mn - 1), mlb - mln)
    return {"h": out, "fora": fora}


def resumo(sw, swy, swl) -> dict:
    hz = hiatos(sw, swy, swl)
    h = hz["h"]
    r = {}
    for e, esc in enumerate(("PPML", "log")):
        v = {S: h[S][e] for S in h}
        h0, h4 = v[()], v[(0, 1, 2, 3)]
        r[f"{esc}|h0"], r[f"{esc}|h4"] = h0, h4
        r[f"{esc}|R"] = (h0 - h4) / h0
        for k in range(1, 4):
            r[f"{esc}|h_C{k}"] = v[tuple(range(k))]
        for k in range(4):
            r[f"{esc}|seq|{ELOS[k]}"] = v[tuple(range(k))] - v[tuple(range(k + 1))]
            phi = 0.0
            for rr in range(4):
                for S in itertools.combinations([j for j in range(4) if j != k], rr):
                    wgt = math.factorial(len(S)) * math.factorial(3 - len(S)) / 24
                    phi += wgt * (v[S] - v[tuple(sorted(S + (k,)))])
            r[f"{esc}|shapley|{ELOS[k]}"] = phi
    r["fora_do_suporte_C4"] = hz["fora"][(0, 1, 2, 3)]
    return r


# ---------------------------------------------------------------- descritivos
def qpond(y: np.ndarray, w: np.ndarray, p: float) -> float:
    o = np.argsort(y, kind="stable")
    c = np.cumsum(w[o]) / w.sum()
    return float(y[o][np.searchsorted(c, p - 1e-12)])


def descritivos(p: pd.DataFrame) -> dict:
    r = {}
    w = p.V1028.to_numpy()
    for nv in NIVEIS:
        b, n = p[(p.nivel == nv) & (p.negra == 0)], p[(p.nivel == nv) & (p.negra == 1)]
        if len(b) and len(n):
            r[f"nivel|{nv}|PPML"] = 100 * (np.average(b.y, weights=b.V1028) / np.average(n.y, weights=n.V1028) - 1)
            r[f"nivel|{nv}|log"] = np.average(b.lny, weights=b.V1028) - np.average(n.lny, weights=n.V1028)
    for nv in (5, 7):
        for q in (0.1, 0.5, 0.9):
            b, n = p[(p.nivel == nv) & (p.negra == 0)], p[(p.nivel == nv) & (p.negra == 1)]
            qb, qn = qpond(b.y.to_numpy(), b.V1028.to_numpy(), q), qpond(n.y.to_numpy(), n.V1028.to_numpy(), q)
            r[f"quantil|{nv}|P{int(q * 100)}|Q_branca"] = qb
            r[f"quantil|{nv}|P{int(q * 100)}|Q_negra"] = qn
            r[f"quantil|{nv}|P{int(q * 100)}|razao_pct"] = 100 * (qb / qn - 1)
    sup = p[p.nivel == 7]
    sq = sup.VD4011.between(4, 9)
    for g, nm in ((0, "branca"), (1, "negra")):
        m = sup.negra == g
        r[f"sobrequalificacao|{nm}"] = 100 * float((sup.V1028 * sq)[m].sum() / sup.V1028[m].sum())
    del w
    return r


# ---------------------------------------------------------------- Rao–Wu
def replicas(p: pd.DataFrame, reps: int, rng: np.random.Generator):
    u = p[["Estrato", "UPA"]].drop_duplicates().sort_values(["Estrato", "UPA"]).reset_index(drop=True)
    u["i"] = np.arange(len(u))
    lin = p.merge(u, on=["Estrato", "UPA"], how="left").i.to_numpy()
    nh = u.groupby("Estrato").i.agg(["min", "size"])
    inicio, n = nh["min"].to_numpy(), nh["size"].to_numpy()
    sorteia = n > 1
    ini_s, n_s = inicio[sorteia], n[sorteia]
    slots_ini = np.repeat(ini_s, n_s - 1)
    slots_n = np.repeat(n_s, n_s - 1)
    fator_h = np.ones(len(u))
    for a, k in zip(ini_s, n_s):
        fator_h[a:a + k] = k / (k - 1)
    fixos = np.ones(len(u), bool)
    for a, k in zip(ini_s, n_s):
        fixos[a:a + k] = False
    for _ in range(reps):
        escolha = slots_ini + np.floor(rng.random(len(slots_ini)) * slots_n).astype(int)
        cont = np.bincount(escolha, minlength=len(u)).astype(float)
        mult = np.where(fixos, 1.0, fator_h * cont)
        yield mult[lin], int((~sorteia).sum())


def calcular(pasta: pathlib.Path, reps: int) -> pd.DataFrame:
    linhas, info = [], {}
    rng = np.random.default_rng(SEMENTE)
    for jan in JANELAS:
        p = montar(pasta, jan, info)
        w = p.V1028.to_numpy()
        ponto = resumo(*celulas(p, w))
        for k, v in {**ponto, **descritivos(p)}.items():
            linhas.append({"janela": jan, "bloco": "ponto", "chave": k, "valor": v})
        boot = []
        for mult, n_fixos in replicas(p, reps, rng):
            boot.append(resumo(*celulas(p, w * mult)))
        info[f"{jan}|estratos_com_uma_upa"] = n_fixos
        bd = pd.DataFrame(boot)
        for esc in ("PPML", "log"):
            sh = {e: ponto[f"{esc}|shapley|{e}"] for e in ELOS}
            ordem = sorted(sh, key=sh.get, reverse=True)
            dif_b = bd[f"{esc}|shapley|{ordem[0]}"] - bd[f"{esc}|shapley|{ordem[1]}"]
            extra = {f"{esc}|maior": ordem[0], f"{esc}|segundo": ordem[1],
                     f"{esc}|dif_maior_segundo": sh[ordem[0]] - sh[ordem[1]],
                     f"{esc}|ep_dif": float(dif_b.std(ddof=1))}
            ep_r = float(bd[f"{esc}|R"].std(ddof=1))
            R = ponto[f"{esc}|R"]
            li, ls = R - 1.96 * ep_r, R + 1.96 * ep_r
            classe = ("A maior parte acompanha a trilha" if (R >= 0.5 and li > 0.5) else
                      "A maior parte fica dentro do nível" if (R <= 0.5 and ls < 0.5) else "comparáveis")
            d_li = extra[f"{esc}|dif_maior_segundo"] - 1.96 * extra[f"{esc}|ep_dif"]
            extra.update({f"{esc}|ep_R": ep_r, f"{esc}|ic_R_inf": li, f"{esc}|ic_R_sup": ls,
                          f"{esc}|ic_R_p025": float(bd[f"{esc}|R"].quantile(0.025)),
                          f"{esc}|ic_R_p975": float(bd[f"{esc}|R"].quantile(0.975)),
                          f"{esc}|classe": classe,
                          f"{esc}|elo_identificado": ordem[0] if d_li > 0 else "nenhum"})
            for k in ("h0", "h4"):
                extra[f"{esc}|ep_{k}_rao_wu"] = float(bd[f"{esc}|{k}"].std(ddof=1))
            for k, v in extra.items():
                linhas.append({"janela": jan, "bloco": "decisao", "chave": k, "valor": v})
        del p
    for k, v in info.items():
        jan, _, chave = k.rpartition("|")
        linhas.append({"janela": jan or "geral", "bloco": "info", "chave": chave, "valor": v})
    linhas.append({"janela": "geral", "bloco": "info", "chave": "reps", "valor": reps})
    linhas.append({"janela": "geral", "bloco": "info", "chave": "semente", "valor": SEMENTE})
    return pd.DataFrame(linhas)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("raiz", nargs="?", type=pathlib.Path, default=RAIZ)
    ap.add_argument("--pasta", type=pathlib.Path, default=None, help="padrão: <raiz>/data/raw/faseC_pnadc")
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    pasta = a.pasta or a.raiz / "data" / "raw" / "faseC_pnadc"
    out = calcular(pasta, a.reps)
    out.to_csv(SAIDA, index=False, encoding="utf-8", lineterminator="\n")
    print(out[out.bloco == "decisao"].to_string(index=False))


if __name__ == "__main__":
    main()
