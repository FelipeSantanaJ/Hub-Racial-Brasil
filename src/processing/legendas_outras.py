"""Números das legendas de "Outras análises" do deck (`apresentacao_final.OUTRAS`), lidos das mesmas tabelas e com a
mesma lógica das figuras de `graficos_fase1` (revisão independente de 17/12/2026, T7, achado 19: número de deck sai
de script).

Uso: python -m src.processing.legendas_outras   (imprime cada número no formato da legenda)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.processing import graficos_fase1 as gf

PROC = gf.REPO_ROOT / "data" / "processed"


def _pct(x: float, casas: int = 0) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def _rs(x: float) -> str:
    return f"R${x:,.0f}".replace(",", ".")


def _ultimo(serie: pd.Series) -> float:
    return float(serie.dropna().iloc[-1])


def numeros() -> dict[str, str]:
    L: dict[str, str] = {}
    pq = lambda n: pd.read_parquet(PROC / f"{n}.parquet")

    # decomposição por padronização direta (grafico_decomposicao_hiato)
    d = pq("decomposicao_hiato_ocupacional").set_index("controles").hiato_percentual
    L["dec_bruto"] = _pct(d["nenhum (hiato bruto)"])
    L["dec_escol"] = _pct(d["faixa_etaria + nivel_instrucao"])
    L["dec_ocup"] = _pct(d["faixa_etaria + nivel_instrucao + grupamento_ocupacional"])
    L["dec_so_ocup"] = _pct(d["grupamento_ocupacional"])

    # Oaxaca-Blinder antigo: resíduo final da cadeia (grafico_oaxaca_blinder_decomposicao)
    ob = pq("decomposicao_oaxaca_blinder")
    fim = ob[(ob.ponto == "média") & (ob.controles == "faixa_etaria + nivel_instrucao + grupamento_ocupacional")]
    L["ob_residuo"] = _pct((np.exp(fim.residuo_restrito_coef.iloc[0]) - 1) * 100)

    # hiato por região, 2012–2026 (grafico_hiato_regional): mínimo e máximo de cada região
    hr = pq("hiato_regional")
    for reg, k in (("Sudeste", "se"), ("Sul", "sul")):
        s = hr[hr.regiao == reg].hiato_percentual
        L[f"reg_{k}_min"], L[f"reg_{k}_max"] = _pct(s.min()), _pct(s.max())

    # Duncan ocupacional e setorial, último trimestre (rótulo da figura)
    for n, k in (("segregacao_ocupacional", "duncan_ocup"), ("segregacao_setorial", "duncan_setor")):
        s = pq(n).sort_values(["ano", "trimestre"])
        L[k] = _pct(100 * s.indice_duncan_branca_negra.iloc[-1])

    # séries por raça (mesma _serie_por_raca da figura), último trimestre
    racas = ["Branca", "Negra", "Indígena"]
    inf = gf._serie_por_raca(gf._ler("informalidade"), racas, "pct_com_carteira", suavizar={"Indígena"})
    for r in racas:
        L[f"cart_{r}"] = _pct(_ultimo(inf[r]))
    # Indígena: a figura mostra a série suavizada (média móvel de 4 trimestres); o valor bruto fica ao lado
    L["cart_Indígena_bruto"] = _pct(_ultimo(gf._serie_por_raca(gf._ler("informalidade"), ["Indígena"],
                                                                 "pct_com_carteira")["Indígena"]))
    alf = gf._serie_por_raca(gf._ler("alfabetizacao"), racas, "pct_alfabetizado",
                             filtro_extra={"faixa_etaria": "60+"}, suavizar={"Indígena"})
    for r in racas:
        L[f"alf_{r}"] = _pct(_ultimo(alf[r]))
    L["alf_Indígena_bruto"] = _pct(_ultimo(gf._serie_por_raca(gf._ler("alfabetizacao"), ["Indígena"], "pct_alfabetizado",
                                                                filtro_extra={"faixa_etaria": "60+"})["Indígena"]))
    des = gf._serie_por_raca(gf._ler("desalento_subutilizacao"), racas, "pct_desalento", suavizar={"Indígena"})
    razoes = [_ultimo(des[r]) / _ultimo(des["Branca"]) for r in ("Negra", "Indígena")]
    L["des_vezes_min"], L["des_vezes_max"] = _pct(min(razoes)), _pct(max(razoes))
    sq = gf._serie_por_raca(gf._ler("sobrequalificacao"), racas, "pct_sobrequalificado", suavizar={"Indígena"})
    L["sobreq_negra"], L["sobreq_branca"] = _pct(_ultimo(sq["Negra"]), 1), _pct(_ultimo(sq["Branca"]), 1)
    # D2.4, definição principal (grupos 04–09), janela recente (revisão 3 de 22/12/2026, achado 9: era digitado)
    d2 = pq("d2_sobrequalificacao")
    d2 = d2[(d2.definicao == "principal: grupos 04–09") & (d2.medida == "% sobrequalificado") & (d2.periodo != "2012")]
    assert d2.periodo.nunique() == 1, d2.periodo.unique()
    d2 = d2.set_index("raca").estimativa
    L["d2_sobreq_negra"], L["d2_sobreq_branca"] = _pct(d2["Negra"], 1), _pct(d2["Branca"], 1)

    # topo 10% dentro de cada raça: composição por instrução (snapshot dos últimos 8 trimestres)
    t = gf._snapshot_topo10(pq("perfil_topo10_racial"), "nivel_instrucao")
    med = t[t.categoria == "Médio completo ou equivalente"].set_index("raca_cor").pct_do_topo10
    L["topo10_medio_negra"], L["topo10_medio_branca"] = _pct(med["Negra"]), _pct(med["Branca"])
    q = pq("perfil_topo10_racial")
    q = q[(q.dimensao == "nivel_instrucao") & (q.categoria == "Superior completo")].sort_values(["ano", "trimestre"])
    L["topo10_sup_branca_2026"] = _pct(q[q.raca_cor == "Branca"].pct_do_topo10.iloc[-1])

    # quartis dentro de cada raça: % com Superior completo no Q4, último trimestre
    pqr = pq("perfil_quartis_racial")
    pqr = pqr[(pqr.dimensao == "nivel_instrucao") & (pqr.categoria == "Superior completo")]
    pqr = pqr[pqr.quartil.astype(str).str.startswith("Q4")].sort_values(["ano", "trimestre"])
    for r in ("Branca", "Negra"):
        L[f"q4_sup_{r}"] = _pct(pqr[pqr.raca_cor == r].pct_do_quartil.iloc[-1])

    # hiato no setor público e no privado: mediana da série (grafico_hiato_setor_publico_privado)
    hs = pq("hiato_setor_publico_privado")
    for s, k in (("Público", "pub"), ("Privado", "priv")):
        L[f"setor_{k}_mediana"] = _pct(hs[hs.setor_trabalho == s].hiato_percentual.median())

    # função quantil e hiato por percentil, trimestre mais recente
    fq = pq("funcao_quantil_racial")
    a, tr = gf._trimestre_mais_recente(fq)
    pv = fq[(fq.ano == a) & (fq.trimestre == tr)].pivot_table(index="percentil", columns="raca_cor",
                                                                 values="renda_no_percentil")
    for p in (10, 50, 90):
        L[f"fq_p{p}_branca"], L[f"fq_p{p}_negra"] = _rs(pv.loc[p, "Branca"]), _rs(pv.loc[p, "Negra"])
        L[f"hiato_p{p}"] = _pct(100 * (pv.loc[p, "Branca"] / pv.loc[p, "Negra"] - 1))

    # percentil de um valor (R$ 3.000), trimestre mais recente
    vr = pq("percentil_de_valor_racial")
    a, tr = gf._trimestre_mais_recente(vr)
    v = vr[(vr.ano == a) & (vr.trimestre == tr) & (vr.valor_referencia == 3000)].set_index("raca_cor")
    L["pv_3000"] = _rs(3000)
    # a legenda do slide diz que R$ 3.000 é a mediana de Branca (revisão 3 de 22/12/2026, achado 4)
    assert float(pv.loc[50, "Branca"]) == 3000, "R$ 3.000 deixou de ser a mediana de Branca: rever a legenda"
    L["pv_branca"], L["pv_negra"] = _pct(v.loc["Branca", "percentil_correspondente"]), \
        _pct(v.loc["Negra", "percentil_correspondente"])
    # D1 (E8, janela 2025T3–2026T2): parte não associada em % da renda média, nas duas escalas (revisão de 22/12/2026,
    # achado 13: o "≈16%" e o "10%" do slide eram digitados).
    esc = pd.read_csv(gf.REPO_ROOT / "docs" / "auditoria" / "r8_f3_d1_escalas.csv")
    e8 = esc[(esc.amostra == "2025T3-2026T2") & (esc.raca == "Negra") & (esc.especificacao == "E8 + atividade")]
    L["d1_resid_ppml"] = _pct(float(e8.loc[e8.escala == "PPML", "hiato_pct_renda"].iloc[0]))
    L["d1_resid_log"] = _pct(float(e8.loc[e8.escala == "log-OLS", "hiato_pct_renda"].iloc[0]))
    return L


if __name__ == "__main__":
    for k, val in numeros().items():
        print(f"{k}: {val}")
