"""IR1, T6 da revisão de 17/12/2026 (achado 9): onde está a diferença com a Fazenda (2023, M1). Ficha IR1, §15.

Desenho escrito e commitado antes de rodar (2f21e91). Só estimativa pontual: localizar a diferença, não número novo.
  H-T6a  média por raça pelo grão de centésimos da distribuição corrigida (m_r = Σ_c N_rc·μ_c ÷ Σ_c N_rc);
         conferências: o mesmo na PNADC sem correção e com o centésimo 100 dividido em 10 (milésimos).
  (b)    × 13⅓ só no trabalho principal formal (VD4016) e × 12 nos secundários (VD4019 − VD4016).
  (c)    Negra = média de pretos e pardos ponderada pela população da Tabela 4 da SPE (44,0 e 11,0).
Base: S0 com conjuntas divididas (unidade da SPE). Regra (§15): explica se o hiato fica em 108 ± 5 com a média geral
a ±5% de R$ 39,1 mil; explica em parte se fechar ao menos metade da diferença (≤ base − (base − 108)/2) sem passar
de 103; senão, não explica.

Uso: python -m src.auditoria.ir1_t6_spe
"""
from __future__ import annotations

import sys

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.ir1_f2_pnadc import AUD, _glob, carregar
from src.auditoria.ir1_f3_bfm import (LIMITE, RACAS, SPE_CORR_2023, TOL_MEDIA, DistIR, colchetes, combinado,
                                      corrigir, hiato)

ANO = 2023
SPE_HIATO = 108.0          # implícito nas médias publicadas (brancos 54,8; pretos 26,6 e pardos 26,2, pesos da Tabela 4)
TOL_HIATO = 5.0
TAB4_POP = {"Parda": 44.0, "Preta": 11.0}


def medias_por_grao(Y, W, R, grade) -> np.ndarray:
    """Média de cada raça (0, 1, 2) dando a cada pessoa a média do seu grupo da grade (frações acumuladas de população,
    terminando em 1). O peso de quem está numa fronteira é repartido entre os dois grupos."""
    o = np.argsort(Y, kind="stable")
    Y, W, R = Y[o], W[o], R[o]
    Fo = np.cumsum(W) / W.sum()
    Fo[-1] = 1.0
    P = np.unique(np.concatenate([[0.0], Fo, grade]))
    meio = (P[:-1] + P[1:]) / 2
    seg = np.diff(P) * W.sum()
    obs = np.minimum(np.searchsorted(Fo, meio), len(Y) - 1)
    g = np.searchsorted(grade, meio)
    mu = np.bincount(g, seg * Y[obs], len(grade)) / np.bincount(g, seg, len(grade))
    r = R[obs]
    num, den = np.bincount(r, seg * mu[g], 3), np.bincount(r, seg, 3)
    with np.errstate(invalid="ignore"):
        return num / den                                   # raça sem peso: NaN


def grade(milesimos_no_topo: bool) -> np.ndarray:
    g = np.arange(1, 101) / 100
    if milesimos_no_topo:
        g = np.concatenate([g[:-1], np.arange(991, 1001) / 1000])
    return g


def _hiato_m(m) -> float:
    return (m[0] / m[1] - 1) * 100


def _extras() -> pd.DataFrame:
    """VD4016 e V2010 na mesma ordem de linhas do `carregar` (mesma leitura; alinhamento conferido por VD4019)."""
    arqs = _glob(ANO)
    return duckdb.sql(f"""SELECT COALESCE(TRY_CAST(VD4016 AS DOUBLE), 0) AS vd4016,
            COALESCE(TRY_CAST(VD4019 AS DOUBLE), 0) AS vd4019_x, CAST(V2010 AS VARCHAR) AS v2010
        FROM read_parquet({arqs})""").df()


def _corrigido(d, col="y_m1"):
    u = d[d.adulto]
    o = np.argsort(u[col].to_numpy(), kind="stable")
    y, w = u[col].to_numpy()[o], u.w.to_numpy()[o]
    rc = u.raca.map({r: i for i, r in enumerate(RACAS)}).to_numpy()[o]
    v = u.v2010.to_numpy()[o]
    ir = DistIR(colchetes(ANO, "M1"), "gpi", "conjuntas")
    c = corrigir(y, w, rc, ir, LIMITE[ANO])
    Y, W, R = combinado(y, rc, c, "S0")
    ns = len(c["ys"])
    V = np.concatenate([v] + [np.full(ns, {0: "1", 1: "neg_sint", 2: "out"}[r]) for r in range(3)])
    return (y, w, rc), (Y, W, R, V)


def _hiato_tab4(Y, W, R, V) -> float:
    """(c): média dos negros = pardos e pretos ponderados pela população da Tabela 4. As observações sintéticas
    negras (sem cor detalhada) entram em pardos e pretos na proporção da Tabela 4."""
    mb = np.sum((W * Y)[R == 0]) / W[R == 0].sum()
    sint = V == "neg_sint"
    fr = {"Parda": TAB4_POP["Parda"] / sum(TAB4_POP.values()), "Preta": TAB4_POP["Preta"] / sum(TAB4_POP.values())}
    med = {}
    for nome, cod in (("Parda", "4"), ("Preta", "2")):
        k = (V == cod)
        ww = np.concatenate([W[k], W[sint] * fr[nome]])
        yy = np.concatenate([Y[k], Y[sint]])
        med[nome] = np.sum(ww * yy) / ww.sum()
    mn = sum(med[n] * TAB4_POP[n] for n in TAB4_POP) / sum(TAB4_POP.values())
    return (mb / mn - 1) * 100


def decisao(h: float, media: float, base: float) -> str:
    media_ok = abs(media / SPE_CORR_2023["media"] - 1) <= TOL_MEDIA
    if abs(h - SPE_HIATO) <= TOL_HIATO and media_ok:
        return "explica"
    if h <= base - (base - SPE_HIATO) / 2 and h >= SPE_HIATO - TOL_HIATO and media_ok:
        return "explica em parte"
    return "não explica"


def main() -> int:
    d = carregar(ANO)
    x = _extras()
    if len(x) != len(d) or not np.allclose(x.vd4019_x.to_numpy(), d.vd4019.to_numpy()):
        raise RuntimeError("VD4016/V2010 desalinhados do carregar")
    d["v2010"] = x.v2010.to_numpy()
    (y, w, rc), (Y, W, R, V) = _corrigido(d)
    media = np.sum(W * Y) / W.sum()
    base = hiato(Y, W, R)
    linhas = []

    def add(cand, desc, h, m, compara=True):
        linhas.append({"candidato": cand, "descricao": desc, "hiato_pct": h, "media_geral": m,
                       "decisao": decisao(h, m, base) if compara else "conferência"})

    add("base", "S0, conjuntas divididas, média das pessoas (como no IR1)", base, media, compara=False)
    for topo, nome in ((False, "centésimos"), (True, "centésimos, c100 em milésimos")):
        m = medias_por_grao(Y, W, R, grade(topo))
        add("H-T6a", f"média por raça pelo grão: {nome}", _hiato_m(m), media)
    for topo, nome in ((False, "centésimos"), (True, "centésimos, c100 em milésimos")):
        m = medias_por_grao(y, w, rc, grade(topo))
        add("conf. grão", f"PNADC sem correção, {nome} (sem correção pelas pessoas: {hiato(y, w, rc):.1f})".replace(".", ","),
            _hiato_m(m), np.sum(w * y) / w.sum(), compara=False)
    # (b): 13⅓ só no principal formal
    formal = d.pos.isin([1, 3, 5, 7])
    sec = (d.vd4019 - x.vd4016.to_numpy()).clip(lower=0)
    y_trab_b = (x.vd4016.to_numpy() * np.where(formal, 13 + 1 / 3, 12) + 12 * sec) * d.f_habitual
    db = d.copy()
    db["y_m1"] = y_trab_b + d.y_outras
    _, (Yb, Wb, Rb, _) = _corrigido(db)
    add("(b)", "× 13⅓ só no trabalho principal formal; secundários × 12", hiato(Yb, Wb, Rb), np.sum(Wb * Yb) / Wb.sum())
    add("(c)", "Negra = pardos e pretos ponderados pela população da Tabela 4 da SPE", _hiato_tab4(Y, W, R, V), media)

    t = pd.DataFrame(linhas)
    t.to_csv(AUD / "ir1_t6_spe.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 200)
    print(t.to_string(index=False))
    _relatorio(t, base)
    return 0


def _relatorio(t: pd.DataFrame, base: float) -> None:
    f = lambda x, c=1: f"{x:.{c}f}".replace(".", ",")
    cent = t[(t.candidato == "H-T6a") & (t.descricao.str.endswith("centésimos"))].iloc[0]
    mil = t[(t.candidato == "H-T6a") & (t.descricao.str.contains("milésimos"))].iloc[0]
    gap = base - SPE_HIATO
    linhas = [
        "# IR1 — T6: onde está a diferença com a Fazenda (2023, M1)", "",
        "Gerado por `src/auditoria/ir1_t6_spe.py`. Desenho na §15 da ficha IR1, commitado antes de rodar (2f21e91).",
        "Só estimativa pontual.", "",
        "| Candidato | Descrição | Hiato (%) | Média geral (R$) | Decisão (§15) |", "|---|---|---|---|---|"]
    for _, r in t.iterrows():
        linhas.append(f"| {r.candidato} | {r.descricao} | {f(r.hiato_pct)} | {f(r.media_geral, 0)} | {r.decisao} |")
    linhas += [
        "", f"Referência: a Fazenda implica cerca de {f(SPE_HIATO, 0)}%; a diferença a explicar é de {f(gap)} p.p. "
        f"(base {f(base)}%). Regra: explica em 108 ± 5 com a média geral a ±5% de R$ 39,1 mil; explica em parte se "
        f"fechar ao menos metade (≤ {f(base - gap / 2)}%) sem passar de 103.", "",
        "## Leitura", "",
        f"- **H-T6a (grão da média): explica em parte.** Com a média por raça calculada por centésimos, o hiato cai "
        f"para {f(cent.hiato_pct)}% e fecha {f(base - cent.hiato_pct)} dos {f(gap)} p.p. "
        f"({f(100 * (base - cent.hiato_pct) / gap, 0)}%). O resultado depende do grão: com o centésimo 100 em "
        f"milésimos, o hiato volta para {f(mil.hiato_pct)}%. O efeito vem do topo corrigido (na PNADC sem correção, o "
        "grão quase não muda o hiato): no centésimo 100, a média é puxada pelas rendas do IRPF e, por centésimo, os "
        "negros desse centésimo recebem essa média.",
        "- **(b) e (c): não explicam** (mudam o hiato em menos de 1 p.p.).",
        "- O relatório da Fazenda diz que os dados \"foram estimados por centésimos\", mas não diz como as médias por raça "
        "foram calculadas; a H-T6a é compatível com o texto e não é confirmada por ele. O restante da diferença fica "
        "sem explicação (a reponderação do `bfmcorr` abaixo da junção não é testável com o que foi publicado).",
        "- O número principal do IR1 (média das pessoas) não muda."]
    (AUD / "ir1_t6_spe.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
