"""Números do `docs/ANALISE_CAUSAL_COTAS.md` gerados das tabelas de DiD (revisão independente 4, melhoria 6).

Como no README (`faseR_numeros_readme`): `trechos()` monta, a partir de `data/processed/did_cotas_*.parquet`, os trechos
que o documento tem de conter literalmente (com espaços normalizados). Se uma tabela for regenerada e um número mudar,
`tests/test_numeros_cotas.py` falha e aponta o trecho. Foi assim que o "+5,6%, p=0,030" de 12/10 ficou no LIMITACOES
sem que nada acusasse (achado 1 da revisão 4).
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
P = RAIZ / "data" / "processed"
DOC = RAIZ / "docs" / "ANALISE_CAUSAL_COTAS.md"


def _num(x: float, nd: int, sinal: bool = False) -> str:
    s = f"{x:+.{nd}f}" if sinal else f"{x:.{nd}f}"
    return s.replace(".", ",")


def _tabelas():
    return {n: pd.read_parquet(P / f"did_cotas_{n}.parquet") for n in
            ["universitarias", "universitarias_heterogeneidade", "servico_publico", "servico_publico_heterogeneidade"]}


def trechos() -> dict[str, str]:
    t = _tabelas()
    out: dict[str, str] = {}
    # --- Estado (topo): número de testes e menores p ajustados do Desenho B
    nac, het = t["servico_publico"], t["servico_publico_heterogeneidade"]
    n_nac, n_het = int(nac.did_p_valor.notna().sum()), int(het.did_p_valor.notna().sum())
    out["estado_testes"] = (f"Desenho B tem **{n_nac + n_het} testes de DiD**: {n_nac} nacionais e {n_het} de "
                            f"heterogeneidade. **Nenhum sobrevive ao FDR de Benjamini-Hochberg**; os menores p ajustados são "
                            f"{_num(nac.did_p_valor_bh.min(), 3)} (nacional) e {_num(het.did_p_valor_bh.min(), 3)}")
    assert (nac.did_p_valor_bh >= 0.05).all() and (het.did_p_valor_bh.dropna() >= 0.05).all()
    # --- Desenho A, tabela nacional
    u = t["universitarias"]
    for raca in ["Negra", "Indígena"]:
        pre = u[(u.raca_tratado == raca) & (u.tipo == "tendencia_pre_2012")].iloc[0]
        did = u[(u.raca_tratado == raca) & (u.tipo == "did_real_2012")].iloc[0]
        out[f"A_{raca}"] = (f"| {raca} | {_num(pre.tendencia_pre_coef, 2).replace('+', '')} pp/ano, "
                            f"p={_num(pre.tendencia_pre_p_valor, 2)} | {_num(did.did_nivel_coef, 2, did.did_nivel_coef > 0)} pp, "
                            f"p={_num(did.did_nivel_p_valor, 2)} |")
    # --- Desenho A, heterogeneidade: falhas de pré-tendência
    uh = t["universitarias_heterogeneidade"]
    pre_n = uh[(uh.raca_tratado == "Negra") & (uh.estrato == "Norte") & (uh.tipo == "tendencia_pre_2012")].iloc[0]
    out["A_norte"] = (f"**Negra, Região Norte**: tendência pré-2012 coef={_num(pre_n.tendencia_pre_coef, 2)} pp/ano, "
                      f"**p={_num(pre_n.tendencia_pre_p_valor, 3)}**")
    pre_r = uh[(uh.raca_tratado == "Negra") & (uh.estrato == "Rural") & (uh.tipo == "tendencia_pre_2012")].iloc[0]
    out["A_rural"] = (f"**Negra, área Rural**: tendência pré-2012 coef={_num(pre_r.tendencia_pre_coef, 2)} pp/ano, "
                      f"**p={_num(pre_r.tendencia_pre_p_valor, 6)}**")
    # --- Desenho B, participação nacional (tabela)
    for raca in ["Negra", "Indígena", "Preta", "Parda"]:
        r = nac[(nac.raca_cor == raca) & (nac.outcome == "participacao")].iloc[0]
        out[f"B_part_{raca}"] = (f"| {raca} | {_num(r.tendencia_pre_coef, 3, True)}, "
                                 f"p={_num(r.tendencia_pre_p_valor, 3 if r.tendencia_pre_p_valor < 0.05 else 2)} |")
        out[f"B_part_did_{raca}"] = (f"{_num(r.did_coef, 3, r.did_coef > 0).replace('+', '+' if r.did_coef > 0 else '')}, "
                                     f"p={_num(r.did_p_valor, 2)}; p_BH={_num(r.did_p_valor_bh, 2)} |")
    # --- Desenho B, hiato de renda nacional
    h = nac[(nac.raca_cor == "Negra") & (nac.outcome == "hiato_renda_pct")].iloc[0]
    out["B_hiato_pre"] = f"(coef={_num(h.tendencia_pre_coef, 3)} log-pontos por trimestre, p={_num(h.tendencia_pre_p_valor, 2)})"
    out["B_hiato_did"] = (f"**{_num(h.did_coef, 3, True)} log-pontos (~{_num(100 * h.did_coef, 1)}%), com p nominal de "
                          f"{_num(h.did_p_valor, 3)} e p ajustado (BH) de {_num(h.did_p_valor_bh, 3)}**")

    # --- Desenho B, heterogeneidade
    def hr(raca, outcome, estrato):
        return het[(het.raca_cor == raca) & (het.outcome == outcome) & (het.estrato == estrato)].iloc[0]

    ne, pne, psul = hr("Negra", "participacao", "Nordeste"), hr("Parda", "participacao", "Nordeste"), hr("Parda", "participacao", "Sul")
    out["B_falhas"] = (f"Negra no Nordeste (p={_num(ne.tendencia_pre_p_valor, 3)}), Parda no Nordeste "
                       f"(p={_num(pne.tendencia_pre_p_valor, 3)}) e Parda no Sul (p={_num(psul.tendencia_pre_p_valor, 3)})")
    out["B_norte_hiato_pre"] = f"na população de referência, p={_num(hr('Negra', 'hiato_renda_pct', 'Norte').tendencia_pre_p_valor, 3)}.)"
    co = hr("Negra", "hiato_renda_pct", "Centro-Oeste")
    out["B_co_hiato"] = (f"**{_num(100 * co.did_coef, 1, True)}% (log-pontos), com p nominal {_num(co.did_p_valor, 3)} e p "
                         f"ajustado (BH) {_num(co.did_p_valor_bh, 3)}**; as tendências pré-lei não são rejeitadas "
                         f"(p={_num(co.tendencia_pre_p_valor, 2)})")
    con, cop = hr("Negra", "participacao", "Centro-Oeste"), hr("Parda", "participacao", "Centro-Oeste")
    out["B_co_part"] = (f"**Negra, {_num(con.did_coef, 2, True)} pp, p nominal {_num(con.did_p_valor, 3)}, p ajustado "
                        f"{_num(con.did_p_valor_bh, 3)}**; e **Parda, {_num(cop.did_coef, 2, True)} pp, p nominal "
                        f"{_num(cop.did_p_valor, 3)}, p ajustado {_num(cop.did_p_valor_bh, 3)}** (tendências pré-lei com "
                        f"p={_num(con.tendencia_pre_p_valor, 2)} e p={_num(cop.tendencia_pre_p_valor, 2)})")
    n_sig = int((het.did_p_valor < 0.05).sum())
    out["B_n_sig"] = f"{n_sig} dos {n_het} testes de heterogeneidade têm p nominal < 0,05"
    sul, urb, sdf = (hr("Negra", "hiato_renda_pct", e) for e in ["Sul", "Urbana", "Resto do Brasil"])
    out["B_outros"] = (f"Sul ({_num(100 * sul.did_coef, 1, True).replace('-', '−')}%, p={_num(sul.did_p_valor, 3)}, "
                       f"p_BH={_num(sul.did_p_valor_bh, 3)}; sinal contrário), área urbana ({_num(100 * urb.did_coef, 1, True)}%, "
                       f"p={_num(urb.did_p_valor, 3)}, p_BH={_num(urb.did_p_valor_bh, 3)}) e Brasil sem o DF "
                       f"({_num(100 * sdf.did_coef, 1, True)}%, p={_num(sdf.did_p_valor, 3)}, p_BH={_num(sdf.did_p_valor_bh, 3)})")
    dfh, dfp = hr("Negra", "hiato_renda_pct", "Distrito Federal"), hr("Negra", "participacao", "Distrito Federal")
    out["B_df"] = (f"(hiato de renda: coef={_num(dfh.did_coef, 3)}, p={_num(dfh.did_p_valor, 2)}; participação: "
                   f"p={_num(dfp.did_p_valor, 2)})")
    return out


def texto_normalizado(p: Path = DOC) -> str:
    t = re.sub(r"^>[ \t]?", "", p.read_text(encoding="utf-8"), flags=re.M)  # tira a marca de citação
    return re.sub(r"\s+", " ", t)


def faltando() -> dict[str, str]:
    doc = texto_normalizado()
    return {k: v for k, v in trechos().items() if v not in doc}


if __name__ == "__main__":
    f = faltando()
    for k, v in f.items():
        print(f"{k}: {v}")
    print(f"{len(trechos()) - len(f)} de {len(trechos())} trechos presentes")
