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


ALVOS = {"V1": v1, "V1b": v1b}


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
