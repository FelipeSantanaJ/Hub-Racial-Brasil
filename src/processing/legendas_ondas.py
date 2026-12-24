"""Números das legendas da leitura principal do deck (`apresentacao_final.ONDAS`), lidos das mesmas tabelas das
figuras de `graficos_onda1`…`graficos_onda6` (ou da tabela que a ficha cita para a frase aprovada). Revisão
independente de 17/12/2026: número de deck sai de script (achado 19; T7 fez o mesmo para "Outras análises").

B1 e T4 continuam lendo `faseR_numeros_readme` (números do README).

Uso: python -m src.processing.legendas_ondas   (imprime cada número no formato da legenda)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.processing import c5_graficos as c5
from src.processing import graficos_fase1 as gf

RAIZ = gf.REPO_ROOT
PROC = RAIZ / "data" / "processed"
AUD = RAIZ / "docs" / "auditoria"
RECENTE = "2025T3-2026T2"
CRITERIO_I1 = 0.6  # correlação mínima entre UFs fixada antes de rodar (anexo C, C4; ficha I1)


def _n(x: float, casas: int = 0) -> str:
    return f"{x:.{casas}f}".replace(".", ",").replace("-", "−")


def _sinal(x: float) -> str:
    return ("+" if round(x) > 0 else "") + _n(x)


def _terco(x: float) -> str:
    return f"{round(3 * x)}/3"


def numeros() -> dict[str, str]:
    L: dict[str, str] = {}
    pq = lambda n: pd.read_parquet(PROC / f"{n}.parquet")  # noqa: E731

    # ---- Onda 2, Bloco B
    b3 = pq("b3_quantis_janelas").set_index("quantil")
    L["b3_p10"] = f"+{_n(b3.loc['P10', 'diferenca'], 2)}"
    b4 = pq("b4_mesma_idade_coortes")
    b4 = b4[b4["idade"] == "25–34"].set_index("janela")["log_hiato"]
    L["b4_2012"], L["b4_recente"] = _n(b4["2012"], 2), _n(b4[RECENTE], 2)

    # ---- Onda 1, Blocos S e T
    s14 = c5.ler("s14_margens_intensiva_extensiva").sort_values(["ano", "trimestre"])
    tot = s14[s14["comparacao"] == "Branca × Negra"].iloc[-1]
    mul = s14[s14["comparacao"] == "Branca × Negra, mulheres"].iloc[-1]
    L["s14_hora_em_10"] = _n(10 * tot["ln_renda_hora"] / tot["ln_renda_por_adulto"])
    L["s14_mulheres_pr"] = _n(100 * mul["ln_pr_p1"] / mul["ln_renda_por_adulto"])
    t1 = c5.ler("t1_renda_domiciliar_per_capita")
    t1 = t1[(t1["recorte"] == "raca_pessoa") & (t1["grupo"] == "Negra")].sort_values("ano")
    L["t1_ini"], L["t1_fim"] = _n(t1["hiato_percentual"].iloc[0]), _n(t1["hiato_percentual"].iloc[-1])
    t2 = c5.ler("t2_pobreza")
    t2 = t2[(t2["recorte"] == "raca_pessoa") & (t2["linha"] == "1/2 salário mínimo (CadÚnico)")]
    t2 = t2[t2["ano"] == t2["ano"].max()].set_index("grupo")["fgt0_pct"]
    L["t2_negra"], L["t2_branca"] = _n(t2["Negra"]), _n(t2["Branca"])

    # ---- Onda 3, Bloco D (escalas da D1, E8, janela recente)
    esc = pd.read_csv(AUD / "r8_f3_d1_escalas.csv")
    esc = esc[(esc["amostra"] == RECENTE) & (esc["raca"] == "Negra") & esc["especificacao"].str.startswith("E8")]
    esc = esc.set_index("escala")
    L["d1_assoc_ppml"] = _n(esc.loc["PPML", "pct_associada"])
    L["d1_assoc_log"] = _n(esc.loc["log-OLS", "pct_associada"])
    L["d1_nao_assoc_renda"] = _n(esc.loc["PPML", "hiato_pct_renda"])
    L["d1_nao_assoc_lp"] = _n(esc.loc["log-OLS", "hiato_lp"], 2)

    # ---- Onda 4, Blocos E e H
    e1 = pq("e1_escolarizacao_idade").set_index("chave")["estimativa"]
    L["e1_medio19"] = _n(-e1["medio_completo · 19 · Negra"], 1)
    L["e1_superior"] = _n(e1["superior_completo · 25–29 · Negra"], 1)
    e3 = pq("e3_saeb_proficiencia")
    e3 = e3[(e3["raca"] == "Branca − Negra") & (e3["agrupamento"] == "Negra") & (e3["serie"] == "9º ano EF")]
    L["e3_bruto"] = _n(e3[(e3["disciplina"] == "LP") & (e3["especificacao"] == "bruto (amostra com INSE)")]
                       ["estimativa_dp"].iloc[0], 2)
    esc_ = e3[e3["especificacao"] == "+ INSE, dentro da escola"]["estimativa_dp"]
    L["e3_escola_min"], L["e3_escola_max"] = _n(esc_.min(), 2), _n(esc_.max(), 2)
    e7 = pq("e7_escolas_segregacao")
    L["e7_duncan"] = _n(e7[(e7["amostra"] == "todas as escolas") & (e7["indicador"] == "segregação entre escolas")]
                        ["duncan_D_nacional"].iloc[0], 2)
    h1 = pq("h1_transmissao_educacional")
    h1 = h1[(h1["periodo"] == RECENTE) & (h1["desfecho"] == "superior completo (25–29)")
            & (h1["medida"] == "% com o desfecho") & (h1["origem"] == "G4 superior completo")].set_index("raca")
    L["h1_branca"], L["h1_negra"] = _n(h1.loc["Branca", "estimativa"]), _n(h1.loc["Negra", "estimativa"])
    h2 = pq("h2_origem_renda")
    m = h2[(h2["periodo"] == RECENTE) & (h2["especificacao"] == "mudança ao incluir a origem")
           & (h2["medida"] == "% do E8 dos corresidentes")].iloc[0]
    L["h2_reducao"], L["h2_ic_ini"], L["h2_ic_fim"] = _n(-m["estimativa"]), _n(-m["ic_superior"]), _n(-m["ic_inferior"])
    h32 = pq("h32_pof_bens")
    bens = [i for i in h32["indicador"].unique() if not i.startswith("Número")]
    L["h3_n_bens"] = str(len(bens))
    L["h3_auto"] = _n(h32[(h32["raca"] == "Negra − Branca") & (h32["indicador"] == "Automóvel")
                          & (h32["medida"] != "diferença bruta")]["estimativa"].iloc[0], 1)
    h3 = pq("h3_patrimonio_proxy")
    h3 = h3[(h3["ano"] == h3["ano"].max()) & (h3["visita"] == 1) & (h3["raca"] == "Negra − Branca")
            & (h3["indicador"] == "casa própria quitada") & ~h3["medida"].str.startswith("diferença bruta")]
    L["h3_quitada"] = _n(h3["estimativa"].iloc[0], 1)

    # ---- Onda 6
    dec = json.loads((AUD / "r8_f3_i1_decisao.json").read_text(encoding="utf-8"))
    L["i1_dif"], L["i1_pearson"], L["i1_criterio"] = _n(dec["dif_brasil"], 1), _n(dec["pearson"], 3), _n(CRITERIO_I1, 1)
    d44 = pq("d44_segregacao_residencial")
    d44 = d44[(d44["amostra"] == "todos os setores") & (d44["comparacao"] == "Branca × Negra")].set_index(["recorte", "medida"])["valor"]
    med_d = "Duncan D dentro do município (média ponderada)"
    med_r = "renda do setor: branca ÷ grupo 2 − 1, dentro do município (%)"
    L["d44_renda_br"], L["d44_renda_cap"] = _n(d44[("Brasil", med_r)]), _n(d44[("capitais", med_r)])
    L["d44_d_br"], L["d44_d_cap"] = _n(d44[("Brasil", med_d)], 2), _n(d44[("capitais", med_d)], 2)
    h34 = pq("h34_riqueza_imobiliaria")
    h34 = h34[h34["especificacao"].str.startswith("principal") & (h34["raca"] == "Branca ÷ Negra")]
    riq = h34[h34["medida"] == "razão das riquezas imobiliárias médias"]
    L["h34_uniforme"] = _n(riq[riq["cap_rate"] == "5% a.a."]["estimativa"].iloc[0], 1)
    L["h34_variavel"] = _n(riq[riq["cap_rate"] == "variável (6% → 4%)"]["estimativa"].iloc[0], 1)
    L["h34_renda"] = _n(h34[h34["medida"] == "razão das rendas disponíveis per capita"]["estimativa"].iloc[0], 1)
    h42 = pq("h42_transicoes")
    h42 = h42[(h42["periodo"] == "2012–2026") & (h42["pesos"] == "V1028 de t") & (h42["medida"] == "% que transita")
              & (h42["transicao"] == "T2 sem carteira → com carteira")].set_index("raca")["estimativa"]
    L["h42_negra"], L["h42_branca"] = _n(h42["Negra"]), _n(h42["Branca"])

    # ---- Onda 2, Bloco C
    c = pq("c123_racaxsexo_celulas")
    for conc, k in (("P1", "c1_p1"), ("P4 (todos os adultos, fora de P1 = 0)", "c1_p4")):
        x = c[(c["conceito"] == conc) & (c["metrica"] == "C1 log HB/MN")].sort_values(["ano", "trimestre"])
        L[k] = _n(100 * np.exp(-x["estimativa"].iloc[-1]))
    u = c[c["ano"] == c["ano"].max()]
    u = u[(u["trimestre"] == u["trimestre"].max()) & (u["escala"] == "log-pontos") & (u["conceito"] == "P1")]
    v = u.set_index("metrica")["estimativa"]
    r_, g_ = v["C3 Shapley raça·Negra"], v["C3 Shapley gênero·Negra"]
    L["c3_raca"], L["c3_genero"] = _terco(r_ / (r_ + g_)), _terco(g_ / (r_ + g_))
    c4 = pq("c4_penalidade_maternidade")
    c4 = c4[(c4["faixa_etaria"] == "25–44") & c4["definicao"].str.startswith("principal") & (c4["desfecho"] == "pr_p1_pp")
            & (c4["sexo"] == "Mulher") & (c4["janela"] == RECENTE)].set_index("raca")["estimativa"]
    L["c4_negra"], L["c4_branca"] = _n(-c4["Negra"]), _n(-c4["Branca"])
    c5d = pq("c5_trabalho_domestico")
    c5d = c5d[c5d["indicador"] == "pct_domesticas_entre_ocupadas_p1"].sort_values(["ano", "trimestre"])
    for r, k in (("Negra", "c5_negra"), ("Branca", "c5_branca")):
        L[k] = _n(c5d[c5d["raca"] == r]["estimativa"].iloc[-1])
    # Revisão 5 (A11, regra estavel_por_nao_deteccao): a legenda dizia "razão estável desde 2012", sem teste de
    # tendência; agora dá a razão das pontas e a faixa das médias anuais.
    rz = pq("c5_trabalho_domestico")
    rz = rz[rz["indicador"] == "razao_pct_domesticas_negra_sobre_branca"].sort_values(["ano", "trimestre"])
    anual = rz.groupby("ano")["estimativa"].mean()
    L["c5_razao_ini"], L["c5_razao_fim"] = _n(rz["estimativa"].iloc[0], 2), _n(rz["estimativa"].iloc[-1], 2)
    L["c5_razao_min"], L["c5_razao_max"] = _n(anual.min(), 2), _n(anual.max(), 2)
    # Onda 5, divisor do deck: decisão principal da regra C3 do G1 (mesmo JSON que escreve a ficha, r8_f4_relatorio).
    g1 = json.loads((AUD / "r8_f4_g1_decisao.json").read_text(encoding="utf-8"))["principal"]
    if g1["saida"] != "C":  # o texto do divisor ("não é possível afirmar…") só vale para a saída C (não identificado)
        raise ValueError(f"G1: saída {g1['saida']!r}, o divisor da Onda 5 foi escrito para a saída C")
    L["g1_ponto_ini"], L["g1_ponto_fim"] = _sinal(g1["theta_Y1b"]), _sinal(g1["theta_Y1c"])
    L["g1_ic_ini"], L["g1_ic_fim"] = _sinal(g1["li_Y1b"]), _sinal(g1["ls_Y1c"])
    return L


if __name__ == "__main__":
    for k, v in numeros().items():
        print(f"{k:22s} {v}")
