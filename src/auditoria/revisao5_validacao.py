"""Revisão 5, item 8: validação independente (desenho: docs/auditoria/revisao5_item8_desenho.md).

Escrito a partir das fichas e do microdado bruto, SEM importar nada de `src/` e sem DuckDB (numpy, pyarrow, scipy;
pandas só para ler o .xls do deflator e os CSV/Excel externos). Rodar como arquivo:

    python -I -X utf8 src/auditoria/revisao5_validacao.py <raiz> [V1 V2 V3 V4]

Grava `docs/auditoria/revisao5_item8_indep.json` (só valores independentes). A comparação com o Hub fica em
`revisao5_comparar.py`, que roda depois.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq

RAIZ = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PNADC = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
DEFLATOR = RAIZ / "data" / "raw" / "pnadc_extraido" / "_tmp" / "deflatores" / "deflator_PNADC_2026_trimestral_040506.xls"
SAIDA = RAIZ / "docs" / "auditoria" / "revisao5_item8_indep.json"
TRIM = {1: "01-02-03", 2: "04-05-06", 3: "07-08-09", 4: "10-11-12"}
BRANCA, NEGRA = (1,), (2, 4)  # V2010: 1 Branca, 2 Preta, 4 Parda (Negra = Preta + Parda)


# ---------------------------------------------------------------- leitura
def ler_trimestre(ano: int, tri: int, colunas: list[str]) -> dict[str, np.ndarray]:
    t = pq.read_table(PNADC / f"ano={ano}" / f"trimestre={tri}", columns=colunas)
    return {c: pc.cast(t[c], "float64").to_numpy(zero_copy_only=False) if c not in ("UPA", "Estrato")
            else np.asarray(t[c].to_pylist(), dtype=object) for c in colunas}


_DEF = None


def deflator_habitual(ano: int, tri: int, uf: np.ndarray) -> np.ndarray:
    """Deflator habitual do IBGE por UF no trimestre (multiplica o nominal; base do arquivo = 2026T2)."""
    global _DEF
    if _DEF is None:
        import pandas as pd
        _DEF = pd.read_excel(DEFLATOR, sheet_name="deflator")
    d = _DEF[(_DEF["Ano"] == ano) & (_DEF["trim"] == TRIM[tri])].set_index("UF")["Habitual"]
    assert len(d) == 27, (ano, tri, len(d))
    return d.reindex(uf.astype(int)).to_numpy(dtype=float)


def p1(ano: int, tri: int, extra: tuple[str, ...] = ()) -> dict[str, np.ndarray]:
    """P1 (R8.1.6 §4, F2/F3): VD4002 = 1, V2009 >= 18, VD4016 > 0; renda real = VD4016 × deflator habitual."""
    cols = ["UF", "UPA", "Estrato", "V1028", "V2009", "V2010", "VD4002", "VD4016", *extra]
    d = ler_trimestre(ano, tri, list(dict.fromkeys(cols)))
    m = (d["VD4002"] == 1) & (d["V2009"] >= 18) & (d["VD4016"] > 0)
    d = {k: v[m] for k, v in d.items()}
    d["y"] = d["VD4016"] * deflator_habitual(ano, tri, d["UF"])
    return d


# ---------------------------------------------------------------- variância (linearização Estrato/UPA)
def var_taylor(z: np.ndarray, estrato: np.ndarray, upa: np.ndarray) -> float:
    """Var de um total linearizado: Σ_h n_h/(n_h−1) Σ_i (z_hi − z̄_h)², z_hi = total de z na UPA i do estrato h.
    Estrato com uma única UPA: desvio em relação à média geral dos totais de UPA, sem fator (R8.1.1; LIMITACOES:
    'centrados na média geral dos totais de UPA')."""
    chave = np.char.add(np.char.add(estrato.astype(str), "|"), upa.astype(str))
    ups, inv = np.unique(chave, return_inverse=True)
    tot = np.bincount(inv, weights=z, minlength=len(ups))
    est_de_upa = np.array([u.split("|", 1)[0] for u in ups])
    hs, hinv = np.unique(est_de_upa, return_inverse=True)
    n_h = np.bincount(hinv, minlength=len(hs))
    media_h = np.bincount(hinv, weights=tot, minlength=len(hs)) / n_h
    geral = tot.mean()
    v = 0.0
    for h in range(len(hs)):
        t = tot[hinv == h]
        if n_h[h] == 1:
            v += float(((t - geral) ** 2).sum())
        else:
            v += n_h[h] / (n_h[h] - 1) * float(((t - media_h[h]) ** 2).sum())
    return v


def hiato_pct_e_ep(d: dict[str, np.ndarray]) -> dict:
    """H = 100 (Ȳ_B/Ȳ_N − 1); EP pelo método delta (influência da razão de duas médias de domínio)."""
    w, y = d["V1028"], d["y"]
    b = np.isin(d["V2010"], BRANCA)
    n = np.isin(d["V2010"], NEGRA)
    wb, wn = (w * b).sum(), (w * n).sum()
    mb, mn = (w * y * b).sum() / wb, (w * y * n).sum() / wn
    r = mb / mn
    # influência de R: (1/mn)·dmb − (mb/mn²)·dmn, com dmg = w·1g·(y − mg)/Wg
    z = w * (b * (y - mb) / wb / mn - n * (y - mn) / wn * mb / mn ** 2)
    ep_r = np.sqrt(var_taylor(z, d["Estrato"], d["UPA"]))
    return {"media_branca": mb, "media_negra": mn, "hiato_pct": 100 * (r - 1), "ep_hiato_pct": 100 * ep_r,
            "n_branca": int(b.sum()), "n_negra": int(n.sum()), "n_p1": int(len(y)),
            "n_upa": int(len(np.unique(np.char.add(d["Estrato"].astype(str), d["UPA"].astype(str)))))}


# ---------------------------------------------------------------- V1: C1 sem limites
def v1() -> dict:
    a = hiato_pct_e_ep(p1(2012, 1))
    b = hiato_pct_e_ep(p1(2026, 2))
    d = a["hiato_pct"] - b["hiato_pct"]
    ep = float(np.hypot(a["ep_hiato_pct"], b["ep_hiato_pct"]))  # trimestres isolados, amostras tratadas como independentes
    return {"2012T1": a, "2026T2": b, "queda_D": d, "ep_D": ep, "ic_inf": d - 1.959963984540054 * ep,
            "ic_sup": d + 1.959963984540054 * ep}


# ---------------------------------------------------------------- V1b: emenda (23/12/2026, depois de ver a comparação)
# O IC "sem limites" publicado usa EP por bootstrap de Rao–Wu (R8.2.0 §5), não o Taylor que o desenho supôs.
# Bootstrap escrito do zero: em cada estrato com n_h UPAs, sorteiam-se n_h − 1 com reposição; multiplicador da UPA =
# n_h/(n_h − 1) × vezes sorteada. Estrato com uma UPA: multiplicador 1 (não contribui). Semente própria.
def _totais_upa(d):
    chave = np.char.add(np.char.add(d["Estrato"].astype(str), "|"), d["UPA"].astype(str))
    ups, inv = np.unique(chave, return_inverse=True)
    w, y = d["V1028"], d["y"]
    b = np.isin(d["V2010"], BRANCA)
    n = np.isin(d["V2010"], NEGRA)
    t = np.vstack([np.bincount(inv, weights=x, minlength=len(ups)) for x in (w * y * b, w * b, w * y * n, w * n)])
    return t, np.array([u.split("|", 1)[0] for u in ups])


def multiplicadores(estrato_de_upa: np.ndarray, B: int, rng) -> np.ndarray:
    hs, hinv = np.unique(estrato_de_upa, return_inverse=True)
    M = np.ones((B, len(estrato_de_upa)))
    for h in range(len(hs)):
        idx = np.flatnonzero(hinv == h)
        nh = len(idx)
        if nh < 2:
            continue
        sorteio = rng.integers(0, nh, size=(B, nh - 1))
        cont = np.zeros((B, nh))
        np.add.at(cont, (np.repeat(np.arange(B), nh - 1), sorteio.ravel()), 1)
        M[:, idx] = cont * nh / (nh - 1)
    return M


def v1b(B: int = 2000, semente: int = 20261223) -> dict:
    rng = np.random.default_rng(semente)
    out = {}
    for rot, (ano, tri) in {"2012T1": (2012, 1), "2026T2": (2026, 2)}.items():
        t, eu = _totais_upa(p1(ano, tri))
        M = multiplicadores(eu, B, rng)
        r = M @ t.T  # B × 4
        h = 100 * ((r[:, 0] / r[:, 1]) / (r[:, 2] / r[:, 3]) - 1)
        h0 = 100 * ((t[0].sum() / t[1].sum()) / (t[2].sum() / t[3].sum()) - 1)
        out[rot] = {"hiato_pct": h0, "ep_boot": float(np.sqrt(((h - h0) ** 2).sum() / (B - 1))), "B": B}
    d = out["2012T1"]["hiato_pct"] - out["2026T2"]["hiato_pct"]
    ep = float(np.hypot(out["2012T1"]["ep_boot"], out["2026T2"]["ep_boot"]))
    out.update({"queda_D": d, "ep_D": ep, "ic_inf": d - 1.959963984540054 * ep, "ic_sup": d + 1.959963984540054 * ep,
                "semente": semente})
    return out


# ---------------------------------------------------------------- V3: I1, Censo 2022 × PNADC 2022T3
# I1 §3–4: ocupados com rendimento habitual de TODOS os trabalhos > 0 (Censo P1080; PNADC VD4019), domicílios
# particulares (Censo P0130 01/05), pesos P0110 e V1028, nominal (mesmo mês de referência; a ficha não deflaciona).
# Escolha registrada: a ficha diz 18+, mas o Censo público só traz a idade em faixas de 5 anos (P0180; 04 = 15 a 19),
# então uso 20+ (P0180 >= 05) nas DUAS fontes. Ignorado fora.
CENSO = RAIZ / "data" / "raw" / "externos" / "parquet" / "censo2022_pessoas"


def _razao(w, y, b, n):
    return ((w * y * b).sum() / (w * b).sum()) / ((w * y * n).sum() / (w * n).sum())


def v3() -> dict:
    cen = {}
    for f in sorted(CENSO.glob("uf=*.parquet")):
        t = pq.read_table(f, columns=["P0020", "P0110", "P0130", "P0180", "P0210", "P0950", "P1080"])
        g = {c: np.asarray(t[c].to_pylist(), dtype=object) for c in t.column_names}
        y = np.array([float(x) if x is not None else np.nan for x in g["P1080"]])
        idade = np.array([int(x) for x in g["P0180"]])
        # Correção de 23/12/2026, depois da comparação: P0180 = 99 não é faixa de idade (as faixas vão de 01 a 17);
        # a primeira versão deixava esses registros entrarem em "20+" (erro meu; diferença de 0,013 p.p. no Brasil).
        m = (np.isin(g["P0130"], ["01", "05"]) & (idade >= 5) & (idade <= 17)
             & (g["P0950"] == "1") & (y > 0) & np.isin(g["P0210"], ["1", "2", "4"]))
        cen[int(f.stem.split("=")[1])] = (g["P0110"][m].astype(float), y[m], g["P0210"][m] == "1",
                                         np.isin(g["P0210"][m], ["2", "4"]))
    d = ler_trimestre(2022, 3, ["UF", "V1028", "V2009", "V2010", "VD4002", "VD4019"])
    m = (d["VD4002"] == 1) & (d["V2009"] >= 20) & (d["VD4019"] > 0) & np.isin(d["V2010"], BRANCA + NEGRA)
    pn = {k: v[m] for k, v in d.items()}
    pb, pn_ = np.isin(pn["V2010"], BRANCA), np.isin(pn["V2010"], NEGRA)
    out = {"uf": {}}
    for uf, (w, y, b, n) in cen.items():
        k = pn["UF"] == uf
        out["uf"][str(uf)] = {"censo": 100 * (_razao(w, y, b, n) - 1),
                              "pnadc": 100 * (_razao(pn["V1028"][k], pn["VD4019"][k], pb[k], pn_[k]) - 1),
                              "n_censo": int(len(y)), "n_pnadc": int(k.sum())}
    W, Y, B, N = (np.concatenate([c[i] for c in cen.values()]) for i in range(4))
    out["brasil_censo"] = 100 * (_razao(W, Y, B, N) - 1)
    out["brasil_pnadc"] = 100 * (_razao(pn["V1028"], pn["VD4019"], pb, pn_) - 1)
    out["diferenca_censo_menos_pnadc"] = out["brasil_censo"] - out["brasil_pnadc"]
    xs = np.array([v["censo"] for v in out["uf"].values()])
    ys = np.array([v["pnadc"] for v in out["uf"].values()])
    out["pearson_ufs"] = float(np.corrcoef(xs, ys)[0, 1])
    out["n_ufs"] = int(len(xs))
    out["idade"] = "20+ nas duas fontes (Censo público só tem faixas de 5 anos)"
    return out


# ---------------------------------------------------------------- V4: E3, SAEB 2023, 9º ano, sem controles
# E3 §3–4: proficiência na escala SAEB por cor declarada (TX_RESP_Q04: A Branca, B Preta, C Parda; Negra = B + C),
# alunos com IN_PROFICIENCIA_* = 1, pesos PESO_ALUNO_*; diferença Branca − Negra em pontos e em DP ponderado do total
# (todos os alunos com proficiência válida, qualquer cor ou sem cor declarada).
SAEB9 = RAIZ / "data" / "raw" / "externos" / "parquet" / "saeb_2023_9EF.parquet"


def _num(col) -> np.ndarray:
    return np.array([float(str(x).replace(",", ".")) if x not in (None, "", " ") else np.nan for x in col.to_pylist()])


def v4() -> dict:
    out = {}
    for disc in ("LP", "MT"):
        t = pq.read_table(SAEB9, columns=[f"IN_PROFICIENCIA_{disc}", f"PESO_ALUNO_{disc}", f"PROFICIENCIA_{disc}_SAEB",
                                          "TX_RESP_Q04", "INSE_ALUNO"])
        ok = np.asarray(t[f"IN_PROFICIENCIA_{disc}"].to_pylist(), dtype=object) == "1"
        w, y = _num(t[f"PESO_ALUNO_{disc}"])[ok], _num(t[f"PROFICIENCIA_{disc}_SAEB"])[ok]
        cor = np.asarray(t["TX_RESP_Q04"].to_pylist(), dtype=object)[ok]
        inse = _num(t["INSE_ALUNO"])[ok]
        v = np.isfinite(w) & np.isfinite(y)
        w, y, cor, inse = w[v], y[v], cor[v], inse[v]
        mu = (w * y).sum() / w.sum()
        dp = float(np.sqrt((w * (y - mu) ** 2).sum() / w.sum()))
        b, n = cor == "A", np.isin(cor, ["B", "C"])
        mb, mn = (w * y * b).sum() / (w * b).sum(), (w * y * n).sum() / (w * n).sum()
        med = lambda m: float((w * y * m).sum() / (w * m).sum())
        # Emenda (depois de ver a tabela do Hub): o número publicado é o bruto na amostra com INSE válido (a mesma das
        # especificações condicionais do E3 §3); calculo também essa versão.
        ci = np.isfinite(inse)
        mbi, mni = med(b & ci), med(n & ci)
        out[disc] = {"media_branca": mb, "media_negra": mn, "media_preta": med(cor == "B"), "media_parda": med(cor == "C"),
                     "dif_pontos": mb - mn, "dp_total": dp, "dif_dp": (mb - mn) / dp, "n_validos": int(len(y)),
                     "n_branca": int(b.sum()), "n_negra": int(n.sum()), "dif_pontos_com_inse": mbi - mni,
                     "dif_dp_com_inse": (mbi - mni) / dp, "n_bn_com_inse": int(((b | n) & ci).sum())}
    return out


# ---------------------------------------------------------------- V2: D1 / R8.3.1, parte associada (janela 2025T3–2026T2)
# D1 §3–4 e R8.3.1 §3–5: P1, Branca (referência), Negra e Indígena; renda VD4016 real; amostra sem horas faltantes.
# E1 idade (faixas de 5 anos) → E2 sexo → E3 instrução VD3004 → E4 UF, V1022, V1023 → E5 ln V4039 → E6 VD4009 e
# VD4012 → E7 VD4011 → E8 VD4010. Escolhas registradas antes de ver o código do Hub (a ficha não fixa): faixas
# 18–19, 20–24, …, 60–64, 65+; sem efeito de trimestre na janela agrupada; categoria faltante de VD4009–VD4012 vira
# categoria própria. PPML por IRLS (|Δβ|∞ < 1e-12); log-OLS por mínimos quadrados ponderados.
JANELA = ((2025, 3), (2025, 4), (2026, 1), (2026, 2))
COV = ["V2007", "VD3004", "V1022", "V1023", "V4039", "VD4009", "VD4012", "VD4011", "VD4010"]


def _dummies(x: np.ndarray) -> np.ndarray:
    x = np.where(np.isnan(x), -1, x)
    cats = np.unique(x)
    return (x[:, None] == cats[None, 1:]).astype(float)  # primeira categoria = referência


FAIXAS_MINHAS = [20, 25, 30, 35, 40, 45, 50, 55, 60, 65]   # 18–19, 20–24, …, 60–64, 65+ (escolha antes de ver o Hub)
FAIXAS_HUB = [25, 30, 35, 40, 45, 50, 55, 60, 65]           # 18–24, 25–29, …, 60–64, 65+ (lidas no Hub depois; V2h)


def _blocos(d: dict, faixas=FAIXAS_MINHAS) -> list[np.ndarray]:
    idade = np.digitize(d["V2009"], faixas).astype(float)
    return [_dummies(idade), _dummies(d["V2007"]), _dummies(d["VD3004"]),
            np.hstack([_dummies(d["UF"]), _dummies(d["V1022"]), _dummies(d["V1023"])]),
            np.log(d["V4039"])[:, None], np.hstack([_dummies(d["VD4009"]), _dummies(d["VD4012"])]),
            _dummies(d["VD4011"]), _dummies(d["VD4010"])]


_PASSO_FINAL: list[float] = []


def _ppml(X, y, w, tol=1e-12, aceite=1e-9, it=100):
    """IRLS de Poisson ponderado. Para em |Δβ|∞ < tol; se o passo parar de cair (limite de ponto flutuante), aceita
    abaixo de `aceite` (registro de 23/12/2026: E8 estaciona perto de 1e-11). O último passo fica em _PASSO_FINAL."""
    beta = np.zeros(X.shape[1])
    beta[0] = np.log((w * y).sum() / w.sum())
    melhor = np.inf
    dev = lambda b: float((w * (np.exp(X @ b) - y * (X @ b))).sum())  # −log-verossimilhança de Poisson (sem constante)
    for _ in range(it):
        mu = np.exp(X @ beta)
        A = (X * (w * mu)[:, None]).T @ X
        g = X.T @ (w * (y - mu))
        passo = np.linalg.solve(A, g)
        d0, t = dev(beta), 1.0
        while dev(beta + t * passo) > d0 and t > 1e-6:  # meio-passo se a verossimilhança piorar
            t /= 2
        passo = t * passo
        beta = beta + passo
        p = float(np.abs(passo).max())
        if p < tol or (p < aceite and p >= melhor):
            _PASSO_FINAL.append(p)
            return beta
        melhor = min(melhor, p)
    raise RuntimeError(f"PPML não convergiu (último passo {p:.1e})")


def _independentes(X: np.ndarray) -> np.ndarray:
    """Índices das colunas linearmente independentes (QR com pivoteamento de X'X; as 3 primeiras, constante e raça,
    ficam sempre). Categorias colineares entre blocos (ex.: atividade e posição) são descartadas e registradas."""
    from scipy.linalg import qr
    G = X.T @ X
    _, Rq, piv = qr(G, pivoting=True)
    d = np.abs(np.diag(Rq))
    rank = int((d > d[0] * 1e-10).sum())
    keep = np.sort(piv[:rank])
    assert {0, 1, 2} <= set(keep.tolist())
    return keep


def _wls(X, y, w):
    Xw = X * w[:, None]
    return np.linalg.solve(Xw.T @ X, Xw.T @ y)


def v2(faixas=FAIXAS_MINHAS) -> dict:
    partes = [p1(a, t, extra=tuple(COV)) for a, t in JANELA]
    d = {k: np.concatenate([p[k] for p in partes]) for k in partes[0]}
    raca = np.isin(d["V2010"], BRANCA + NEGRA + (5,))
    sem_horas = np.isfinite(d["V4039"]) & (d["V4039"] > 0)
    m = raca & sem_horas
    n_fora_horas = int((raca & ~sem_horas).sum())
    d = {k: v[m] for k, v in d.items()}
    y, w = d["y"], d["V1028"]
    R = np.column_stack([np.ones(len(y)), np.isin(d["V2010"], NEGRA), d["V2010"] == 5]).astype(float)
    B = _blocos(d, faixas)
    out = {"faixas_idade": faixas, "n": int(len(y)), "n_fora_por_horas": n_fora_horas, "ppml": {}, "logols": {}}
    for k in range(0, 9):
        X = np.hstack([R] + B[:k]) if k else R
        keep = _independentes(X)
        descartadas = X.shape[1] - len(keep)
        X = X[:, keep]
        bp = _ppml(X, y, w)
        bo = _wls(X, np.log(y), w)
        out["ppml"][f"E{k}"] = {"beta_negra": float(bp[1]), "beta_indigena": float(bp[2]),
                                "ultimo_passo": _PASSO_FINAL[-1], "colunas_descartadas": descartadas}
        out["logols"][f"E{k}"] = {"beta_negra": float(bo[1]), "beta_indigena": float(bo[2])}
        print(f"  E{k}: PPML {bp[1]:.6f}  log-OLS {bo[1]:.6f}  ({X.shape[1]} colunas)", flush=True)
    for esc in ("ppml", "logols"):
        b0, b8 = out[esc]["E0"]["beta_negra"], out[esc]["E8"]["beta_negra"]
        out[esc]["pct_associada"] = 100 * (1 - b8 / b0)
        out[esc]["nao_associada_pct_renda"] = 100 * (np.exp(-b8) - 1)
    return out


ALVOS = {"V1": v1, "V1b": v1b, "V2": v2, "V2h": lambda: v2(FAIXAS_HUB), "V3": v3, "V4": v4}


def main() -> int:
    pedidos = sys.argv[2:] or list(ALVOS)
    atual = json.loads(SAIDA.read_text(encoding="utf-8")) if SAIDA.exists() else {}
    for k in pedidos:
        atual[k] = ALVOS[k]()
        print(k, json.dumps(atual[k], ensure_ascii=False, default=float)[:600], flush=True)
    SAIDA.write_text(json.dumps(atual, ensure_ascii=False, indent=1, sort_keys=True, default=float) + "\n",
                     encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
