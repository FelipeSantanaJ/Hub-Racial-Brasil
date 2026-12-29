"""Fase R (roteiro, passos 1 e 2): números e contagens que o README cita, gerados das tabelas versionadas.

Uso: python -m src.auditoria.faseR_numeros_readme   (imprime cada número no formato do README)
O teste tests/test_readme_faseR.py confere que o README traz exatamente estes valores.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"


def br(x: float, casas: int = 1) -> str:
    """Número com vírgula decimal e sinal de menos tipográfico (como no README)."""
    s = f"{abs(x):.{casas}f}".replace(".", ",")
    return ("−" + s) if round(x, casas) < 0 else s


def _linhas(nome: str) -> list[dict]:
    with open(AUD / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _linhas_raw(nome: str) -> list[dict]:
    """CSV versionado em data/raw (registro, não microdado)."""
    with open(RAIZ / "data" / "raw" / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _campo_pp(estatistica: str, campo: str) -> float:
    for r in _linhas("r8_f2_preta_parda.csv"):
        if r["estatistica"] == estatistica:
            return float(r[campo])
    raise KeyError(estatistica)


def _d44(escala: str) -> float:
    """R8.3.7: razão de renda do entorno Branca ÷ Negra − 1 dentro do município, amostra (i) comum."""
    for r in _linhas("r8_f3_d44_escalas.csv"):
        if r["amostra"] == "(i) comum" and r["escala"] == escala:
            return float(r["renda_razao_dentro_pct"])
    raise KeyError(escala)


def _mudancas_r6() -> dict[str, str]:
    import pandas as pd
    e = pd.read_parquet(RAIZ / "data" / "processed" / "e1_escolarizacao_idade.parquet")
    e = e[e.periodo == "mudança (recente − 2012)"].set_index("chave")
    out = {}
    for k, ch in (("freq1824", "frequenta · 18–24 · Negra"), ("em19", "medio_completo · 19 · Negra"),
                  ("sup", "superior_completo · 25–29 · Negra")):
        r = e.loc[ch]
        out |= {f"r6_e1_{k}_d": br(float(r.estimativa)), f"r6_e1_{k}_lo": br(float(r.ic_inferior)),
                f"r6_e1_{k}_hi": br(float(r.ic_superior))}
    # m10: EP da D1 por réplicas × linearizado (2026T2); m11: aumento máximo do IC com gl do desenho; m12: UPAs fora
    rep = {r["estatistica"].split(" ")[4]: float(r["razao_rep_lin"]) for r in _linhas("revisao6_f2_m10_replicados.csv")}
    out |= {"r6_m10_e0_pct": br(100 * (rep["E0"] - 1)), "r6_m10_e8_pct": br(100 * abs(rep["E8"] - 1))}
    m11 = [r for r in _linhas("revisao6_f2_m11_m12.csv") if r["item"] == "m11"]
    out |= {"r6_m11_celulas": str(len(m11)),
            "r6_m11_max_pct": br(max(float(r["aumento_meia_largura_pct"]) for r in m11), 2)}
    m12 = {(r["trimestre"], r["celula"].startswith("só")): r for r in _linhas("revisao6_f2_m11_m12.csv") if r["item"] == "m12"}
    for tri in ("2012T1", "2026T2"):
        out[f"r6_m12_upas_{tri}"] = str(int(m12[(tri, False)]["n_upas"]) - int(m12[(tri, True)]["n_upas"]))
    out["r6_m12_dif_max"] = f"{max(abs(float(m12[(x, True)]['ep_diferenca']) / float(m12[(x, False)]['ep_diferenca']) - 1) for x in ('2012T1', '2026T2')):.0e}"
    t = {r["estatistica"]: r for r in _linhas("revisao6_f2_mudancas.csv")}["T1 mudança Negra 2012→2025"]
    out |= {"r6_t1_d": br(-float(t["valor"])), "r6_t1_lo": br(-float(t["ic_sup"])), "r6_t1_hi": br(-float(t["ic_inf"]))}
    return out


def _m4_r6(h) -> dict[str, str]:
    """Revisão 6, M4: "pessoas negras ganham 60%" (1 ÷ (1 + hiato) em 2026T2), C1 (média MN ÷ média HB, P1, 2026T2) e
    C5 (% de domésticas entre as mulheres ocupadas com renda, P1, 2026T2)."""
    import pandas as pd
    c = pd.read_parquet(RAIZ / "data" / "processed" / "c123_racaxsexo_celulas.parquet")
    c = c[(c.ano == 2026) & (c.trimestre == 2) & (c.conceito == "P1") & (c.bloco == "C1")].set_index("metrica").estimativa
    d = pd.read_parquet(RAIZ / "data" / "processed" / "c5_trabalho_domestico.parquet")
    d = d[(d.ano == 2026) & (d.trimestre == 2) & (d.indicador == "pct_domesticas_entre_ocupadas_p1")].set_index("raca")
    return {"neg_ganha_pct": br(100 / (1 + h[(2026, 2)] / 100), 0),
            "c1_mn_sobre_hb": br(100 * c["média MN"] / c["média HB"], 0),
            "c5_dom_N": br(float(d.loc["Negra", "estimativa"]), 0), "c5_dom_B": br(float(d.loc["Branca", "estimativa"]), 0)}


def _pp(estatistica: str) -> float:
    for r in _linhas("r8_f2_preta_parda.csv"):
        if r["estatistica"] == estatistica:
            return float(r["valor"])
    raise KeyError(estatistica)


ESTADOS_ARQUIVO = ("ok", "inexistente", "dependencia_ausente", "ilegivel")


def estado_pptx(caminho: Path) -> tuple[str, int | None, str]:
    """Abre um PPTX publicado e diz o que aconteceu, sem esconder a causa (revisão 5, achado A4; antes um
    `except Exception: pass` juntava as três falhas em None). Devolve (estado, nº de slides ou None, motivo):
    "ok"; "inexistente" (o arquivo não está no repo); "dependencia_ausente" (python-pptx não importa: está no
    requirements.lock, então é ambiente quebrado, não motivo para pular); "ilegivel" (o arquivo existe e não abre).
    Quem chama decide; os testes reprovam em qualquer estado diferente de "ok", dizendo qual."""
    if not caminho.exists():
        return "inexistente", None, f"{caminho.name} não existe em {caminho.parent}"
    try:
        from pptx import Presentation
    except ImportError as e:
        return "dependencia_ausente", None, f"python-pptx não importa ({e}); instale o requirements.lock"
    try:
        return "ok", len(Presentation(str(caminho)).slides), ""
    except Exception as e:  # noqa: BLE001 — qualquer falha de leitura vira "ilegivel", com o tipo e a mensagem
        return "ilegivel", None, f"{caminho.name} não abre: {type(e).__name__}: {e}"


def numeros() -> dict[str, str]:
    c1 = {r["cenario"]: r for r in _linhas("r8_f2_c1.csv")}
    regra = next(r for k, r in c1.items() if k.startswith("REGRA"))
    manski = next(r for k, r in c1.items() if k.startswith("(c) Manski"))
    origem_t3 = next(r for k, r in c1.items() if k.startswith("(e)") and "t = 3" in k)
    # Manski é pontual (sem IC): o rótulo está em degrau_sem_IC
    assert origem_t3["degrau_com_IC"] == "não afirmável" and manski["degrau_sem_IC"] == "não afirmável"

    img = RAIZ / "docs" / "img"
    pngs = [p.name for p in img.glob("*.png")]
    galeria = set(re.findall(r"img/([\w.-]+\.png)", (RAIZ / "docs" / "ANALISE_FASE1.md").read_text(encoding="utf-8")))
    estado_deck, n_slides, motivo_deck = estado_pptx(RAIZ / "docs" / "Datahub_Racial_Brasil_Fase1.pptx")

    # passo 3 (faseR_replicados): réplicas do IBGE
    rep = list(csv.DictReader(open(AUD / "faseR_replicados.csv", encoding="utf-8", newline="")))
    cmp_ = list(csv.DictReader(open(AUD / "faseR_replicados_comparacao.csv", encoding="utf-8", newline="")))
    r = lambda e, g, t: next(x for x in rep if x["estatistica"] == e and x["grupo"] == g and x["trimestre"] == t)
    tc = r("topo10 % superior com rateio", "Negra", "2026T2"); ts = r("topo10 % superior sem rateio", "Negra", "2026T2")
    th = [float(x["ep_replicados"]) for x in rep if x["estatistica"] == "Theil T % entre" and x["grupo"] == "B+N+I+A"]
    am = float(r("Theil T % entre", "B+N+I+A", "2026T2")["valor"]) - float(r("Theil T % entre", "B+N+I", "2026T2")["valor"])
    dq = [float(x["razao"]) for x in cmp_ if x["item"].startswith("D ")]
    qv = [x for x in cmp_ if x["metodo_hub"].startswith("bootstrap") and float(x["ep_hub"]) > 0]
    massa = [x for x in rep if x["trimestre"] == "2026T2" and x["estatistica"] in ("P10", "P50", "P90")
             and x["n_replicas_iguais"] and float(x["n_replicas_iguais"]) == 200]
    n_q = sum(1 for x in rep if x["trimestre"] == "2026T2" and x["estatistica"] in ("P10", "P50", "P90"))

    # Desvio 81: t medido com quem troca na média da origem (R8.2.4), renda imputada (g) 5% (R8.2.0), queda de 2021
    # e parcela de composição (R8.2.3)
    lim = _linhas("r8_f2_limites_troca_selecao.csv")
    tm = next(x for x in lim if x["cenario_t"] == "t medido" and x["selecao"].startswith("aleatória"))
    g5 = next(r for k, r in c1.items() if k.startswith("(g) 5%"))
    comp = next(x for x in _linhas("r8_f2_composicao.csv") if x["especificacao"].startswith("principal"))
    import pandas as pd
    h = pd.read_parquet(RAIZ / "data" / "processed" / "hiato_racial.parquet").set_index(["ano", "trimestre"]).hiato_percentual

    # Desvio 82: frases do README alinhadas às fichas (Theil A4, RAIS FR3, E1, topo 10%, EF6, B5)
    a4 = pd.read_parquet(RAIZ / "data" / "processed" / "a4_desigualdade_decomposicao.parquet").set_index(["ano", "trimestre"])
    rais = [-float(x["delta_RAIS"]) for x in _linhas("faseR_f3_rais.csv")]   # delta_RAIS = queda; subida = −delta
    e1 = pd.read_parquet(RAIZ / "data" / "processed" / "e1_escolarizacao_idade.parquet")
    e1 = e1[e1.raca == "Branca − Negra"].set_index(["periodo", "indicador", "idade"]).estimativa
    ef6 = {(x["ano"], x["grupo"]): float(x["razao_N_sobre_B"]) for x in _linhas("r8_f5_ef6_alto_retorno.csv")}
    # T3 (B5 §14): IC conservador (EWC × desenho com covariância entre trimestres) e canal do emprego
    b5 = next(x for x in _linhas("b5_t3_desenho.csv") if x["populacao"] == "P4" and x["comparacao"] == "Branca × Negra")
    b5c = next(x for x in _linhas("b5_t3_canais.csv") if x["canal"] == "LE" and x["comparacao"] == "Branca × Negra")
    t12 = r("topo10 % superior sem rateio", "Negra", "2012T1")
    # T4 (revisão 17/12, achado 13): razão de probabilidades e de chances no topo 10%; mudança 2025/2012 com
    # EP do log da RC tirado do IC 95% de cada ano, supondo amostras independentes (sem domicílios em comum)
    import math
    t4 = pd.read_parquet(RAIZ / "data" / "processed" / "t4_decimos_renda_domiciliar.parquet")
    t4 = t4[(t4.decimo == "topo10") & (t4.raca == "Negra")].set_index("ano")
    t4a, t4b = t4.loc[2012], t4.loc[2025]
    _ep = lambda x: (math.log(x.rc_ic_superior) - math.log(x.rc_ic_inferior)) / (2 * 1.96)
    _lr = math.log(t4b.razao_de_chances / t4a.razao_de_chances)
    _ser = math.hypot(_ep(t4a), _ep(t4b))
    rec = "2025T3-2026T2"
    extra = {
        "theil_t": br(a4.theil_t_pct_entre[(2026, 2)]), "theil_l": br(a4.theil_l_pct_entre[(2026, 2)]),
        "rais_sobe_min": br(min(rais)), "rais_sobe_max": br(max(rais)), "rais_n_espec": str(len(rais)),
        "e1_etapa15": br(e1[(rec, "etapa_adequada", "15")], 0), "e1_etapa15_2012": br(e1[("2012", "etapa_adequada", "15")], 0),
        "e1_freq1824_2012": br(e1[("2012", "frequenta", "18–24")]), "e1_freq1824": br(e1[(rec, "frequenta", "18–24")]),
        "topo10_2012_sem": br(float(t12["valor"]), 0),
        "topo10_var_comparavel": br(float(ts["valor"]) - float(t12["valor"]), 0),
        "topo10_com_rateio": br(float(tc["valor"]), 0),
        "t4_rr": br(100 * t4b.prob_grupo_pct / t4b.prob_branca_pct, 0),
        "t4_p_negra": br(t4b.prob_grupo_pct), "t4_p_branca": br(t4b.prob_branca_pct),
        "t4_rc": br(t4b.razao_de_chances, 2), "t4_rc_2012": br(t4a.razao_de_chances, 2),
        "t4_mud_lo": br(math.exp(_lr - 1.96 * _ser), 2), "t4_mud_hi": br(math.exp(_lr + 1.96 * _ser), 2),
        "med_cine": br(ef6[("2023", "Medicina (CINE 0912, sensibilidade)")], 2),
        "med_nome": br(ef6[("2023", "Medicina (E6: nome)")], 2),
        "b5_coef": br(float(b5["coef"])), "b5_lo": br(float(b5["ic_cons_inf"])), "b5_hi": br(float(b5["ic_cons_sup"])),
        "b5_frac_emprego": str(int(round(100 * float(b5c["fracao_emprego"]), -1))),   # "cerca de X%", dezena
    }

    # Desvio 84 (R2.3, achado C10): números do README que ainda não tinham teste
    hr = pd.read_parquet(RAIZ / "data" / "processed" / "hiato_racial.parquet")
    z = hr.hiato_absoluto / ((hr.ic_superior - hr.ic_inferior) / (2 * 1.959963984540054))
    sp = pd.read_parquet(RAIZ / "data" / "processed" / "sensibilidade_hiato_populacao.parquet")
    t1 = pd.read_parquet(RAIZ / "data" / "processed" / "t1_renda_domiciliar_per_capita.parquet")
    t1 = t1[(t1.recorte == "raca_pessoa") & (t1.grupo == "Negra")].set_index("ano").hiato_percentual
    t2 = pd.read_parquet(RAIZ / "data" / "processed" / "t2_pobreza.parquet")
    t2 = t2[(t2.recorte == "raca_pessoa") & (t2.ano == 2025)].set_index(["linha", "grupo"]).fgt0_pct
    extra |= {
        "h_2012t1": br(h[(2012, 1)]), "h_2026t2": br(h[(2026, 2)]),
        "z_min": br(float(z.min())), "z_max": br(float(z.max())),
        "p4_mulheres": br(float(sp[(sp.comparacao == "Branca × Negra, mulheres") & (sp.populacao == "P4")].dif_vs_ref_pp.mean())),
        "t1_2012": br(t1[2012], 0), "t1_2025": br(t1[2025], 0),
        "pob_meio_sm_N": br(t2[("1/2 salário mínimo (CadÚnico)", "Negra")], 0),
        "pob_meio_sm_B": br(t2[("1/2 salário mínimo (CadÚnico)", "Branca")], 0),
        "pob_ppc830_N": br(t2[("US$ 8,30/dia (PPC 2021)", "Negra")], 0),
        "pob_ppc830_B": br(t2[("US$ 8,30/dia (PPC 2021)", "Branca")], 0),
    }

    # R2.4: quadro de cenários da leitura principal e arredondamento único (E1, setor privado)
    base = json.loads((AUD / "r8_f2_c1_base.json").read_text(encoding="utf-8"))
    tr = next(x for x in lim if x["cenario_t"] == "t medido" and x["selecao"] == "ρ medido")
    sp_ = pd.read_parquet(RAIZ / "data" / "processed" / "hiato_setor_publico_privado.parquet")
    sp_ = sp_.groupby("setor_trabalho").hiato_percentual.agg(["min", "max", "median"])
    extra |= {
        "d_simples": br(base["D"]), "d_simples_LI": br(base['LI_sem_limites']), "d_simples_LS": br(base["LS_sem_limites"]),
        "troca_rho": br(float(tr["queda_com_class_2012"])), "regra_LI": br(float(regra["LI"])), "regra_LS": br(float(regra["LS"])),
        "e1_em19_2012": br(e1[("2012", "medio_completo", "19")]), "e1_em19": br(e1[(rec, "medio_completo", "19")]),
        "e1_sup_2012": br(e1[("2012", "superior_completo", "25–29")]), "e1_sup": br(e1[(rec, "superior_completo", "25–29")]),
    } | {f"{k}_{c}": br(sp_.loc[s, c], 0) for k, s in (("pub", "Público"), ("priv", "Privado")) for c in sp_.columns}

    # R$ 3.000 na distribuição de cada raça, 2026T2 (revisão 3 de 22/12/2026, achado 4: o "P77" era digitado; o
    # percentil conta quem ganha exatamente R$ 3.000, valor redondo, e R$ 3.000 é a própria mediana de Branca)
    pv = pd.read_parquet(RAIZ / "data" / "processed" / "percentil_de_valor_racial.parquet")
    pv = pv[(pv.ano == 2026) & (pv.trimestre == 2) & (pv.valor_referencia == 3000)].set_index("raca_cor")
    fq = pd.read_parquet(RAIZ / "data" / "processed" / "funcao_quantil_racial.parquet")
    fq = fq[(fq.ano == 2026) & (fq.trimestre == 2) & (fq.percentil == 50)].set_index("raca_cor")
    assert float(fq.loc["Branca", "renda_no_percentil"]) == 3000, "R$ 3.000 deixou de ser a mediana de Branca"
    extra |= {"pv3000_branca": br(float(pv.loc["Branca", "percentil_correspondente"]), 0),
              "pv3000_negra": br(float(pv.loc["Negra", "percentil_correspondente"]), 0)}

    # revisão 5, textos (24/12/2026): ressalvas das fichas levadas ao README
    d4 = pd.read_parquet(RAIZ / "data" / "processed" / "d4_territorio.parquet")
    d4 = d4[(d4.periodo == "2025T3-2026T2") & (d4.grupo == "Capital − Resto da UF")].set_index("especificacao")
    for k, esp in (("d4_prereg", "condicional (idade, sexo, instrução)"),
                   ("d4_explor", "condicional (idade, sexo, instrução, território)")):
        extra |= {k: br(float(d4.loc[esp, "estimativa"]), 3), f"{k}_LI": br(float(d4.loc[esp, "ic_inferior"]), 3),
                  f"{k}_LS": br(float(d4.loc[esp, "ic_superior"]), 3)}
    pof = {(r["especificacao"], r["grupo"]): r for r in _linhas("r8_f3_pof_razoes.csv")}
    bn, sv = pof[("principal: preço de novo", "Branca ÷ Negra")], pof[("sensibilidade (Desvio 30): sem veículos",
                                                                        "Branca ÷ Negra")]
    extra |= {"pof_razao": br(float(bn["estimativa"]), 2), "pof_LI": br(float(bn["ic_inferior"]), 2),
              "pof_LS": br(float(bn["ic_superior"]), 2), "pof_sem_veiculos": br(float(sv["estimativa"]), 2)}
    # não reencontrados na visita seguinte, Branca + Negra, D1, sem carteira → carteira (T2), 2012–2026
    mk = [r for r in _linhas("r8_f3_h42_manski.csv") if r["definicao"] == "D1" and r["transicao"] == "T2"
          and r["periodo"] == "2012–2026" and r["raca"] in ("Branca", "Negra")]
    n_el = sum(float(r["n_elegiveis"]) for r in mk)
    extra["h42_nao_reencontrados"] = br(100 * sum((1 - float(r["f_encontrados"])) * float(r["n_elegiveis"])
                                                  for r in mk) / n_el, 0)

    # revisão 5, Fase B, item 13 (24/12/2026): manchetes D1, I1, cotas e EF6 ligadas à tabela
    import math
    d1 = {(r["escala"], r["bloco"]): float(r["valor_lp"]) for r in _linhas("faseR_d1_shapley.csv")
          if r["raca"] == "Negra" and r["amostra"] == "2025T3-2026T2" and r["bloco"].startswith(("E0", "E8"))}
    assoc = {e: 100 * (1 - d1[(e, "E8 (completo)")] / d1[(e, "E0 (bruto)")]) for e in ("PPML", "log-OLS")}
    extra |= {"d1_assoc": br(assoc["PPML"], 0), "d1_sobra": br(100 - assoc["PPML"], 0),
              "d1_sobra_renda": br(100 * (math.exp(-d1[("PPML", "E8 (completo)")]) - 1), 0),
              "d1_assoc_log": br(assoc["log-OLS"], 0), "d1_escala": br(assoc["log-OLS"] - assoc["PPML"], 0),
              "d1_sobra_renda_log": br(100 * (math.exp(-d1[("log-OLS", "E8 (completo)")]) - 1), 0)}
    i1 = json.loads((AUD / "r8_f3_i1_decisao.json").read_text(encoding="utf-8"))
    cortes = [r for r in _linhas("r8_f3_i1_cortes.csv") if r["corte"].startswith("R$")]
    from src.auditoria.r8_f3_i1 import LIMIAR_R
    extra |= {"i1_dif": br(i1["dif_brasil"]), "i1_emd": br(i1["emd_dif_brasil"]),
              "i1_corte_max": max(cortes, key=lambda r: int(re.sub(r"\D", "", r["corte"])))["corte"],
              "i1_dif_cortes_max": br(max(abs(float(r["dif"])) for r in cortes)),
              "i1_pearson": br(i1["pearson"], 3), "i1_limiar": br(LIMIAR_R), "i1_disatenuada": br(i1["disatenuada"], 2)}
    from scipy import stats
    from src.auditoria.faseR_g1_boot import Z_EMD
    extra["g1_poder"] = br(100 * stats.norm.cdf(Z_EMD - stats.norm.ppf(0.975)), 0)
    med = {r["ano"]: r for r in _linhas("r8_f5_ef6_alto_retorno.csv") if r["grupo"].startswith("Medicina (CINE 0912")}
    extra |= {"med_pct_negros": br(float(med["2023"]["pct_dos_ing_negros"])),
              "med_pct_brancos": br(float(med["2023"]["pct_dos_ing_brancos"]))}

    return extra | {
        "t_medido": br(float(tm["t_pp"])),
        "adverso_t_medido": br(float(tm["queda_com_class_2012"])),
        "g5_L": br(float(g5["D_L"])), "g5_U": br(float(g5["D_U"])),
        "h_fim_2020": br(h[(2020, 4)], 0), "queda_2021_q4q4": br(h[(2020, 4)] - h[(2021, 4)], 0),
        "comp_pct": br(float(comp["parcela_composicao"]), 0),
        "comp_ic_lo": br(float(comp["p2.5_parcela_composicao"]), 0),
        "comp_ic_hi": br(float(comp["p97.5_parcela_composicao"]), 0),
        "topo10_sem_rateio": br(float(ts["valor"])),
        "topo10_dif_convencao": br(float(tc["valor"]) - float(ts["valor"])),
        "topo10_ep": br(float(tc["ep_replicados"]), 2),
        "theil_ep_min": br(min(th), 2), "theil_ep_max": br(max(th), 2),
        "theil_amarela": br(am),
        "d_rep_pct_min": str(round(100 * (min(dq) - 1))), "d_rep_pct_max": str(round(100 * (max(dq) - 1))),
        "quantis_fora": str(sum(not (0.9 <= float(x["razao"]) <= 1.1) for x in qv)), "quantis_com_ep": str(len(qv)),
        "quantis_massa": str(len(massa)), "quantis_total": str(n_q),
        # revisão 3 de 22/12/2026: valores redondos (múltiplos de R$ 500) ≠ EP zero (a mediana Branca, R$ 3.000, tem EP > 0)
        "quantis_redondos": str(sum(1 for x in rep if x["trimestre"] == "2026T2"
                                    and x["estatistica"] in ("P10", "P50", "P90") and float(x["valor"]) % 500 == 0)),
        # manchete (C1): faixa da regra e cenários adversos
        "faixa_L": br(float(regra["D_L"])),
        "faixa_U": br(float(regra["D_U"])),
        "adverso_min": br(float(manski["D_L"])),
        "adverso_max": br(float(origem_t3["D_L"])),
        "adverso_origem_LI": br(float(origem_t3["LI"])),   # (e) t = 3, limite inferior com IC (revisão 17/12, achado 10)
        # data da queda (faseR2_r21 e faseR2_d80): data mais provável e envelope de 10 sementes
        "data_queda": next(r["rotulo"] for r in _linhas("faseR2_r21.csv") if r["item"] == "τ̂ observado"),
        "data_ic_ini": next(r["rotulo"] for r in _linhas("faseR2_d80.csv") if r["item"] == "envelope IC início (menor)"),
        "data_ic_fim": next(r["rotulo"] for r in _linhas("faseR2_d80.csv") if r["item"] == "envelope IC fim (maior)"),
        # zips da PNADC com SHA-256 registrado (data/raw/pnadc_zips.csv, versionado; revisão 17/12, achado 8)
        "zips_com_sha": str(sum(bool(r["sha256"]) for r in _linhas_raw("pnadc_zips.csv"))),
        "zips_total": str(sum(1 for _ in _linhas_raw("pnadc_zips.csv"))),
        # Preta x Parda (R8.2.10): ponta a ponta e janela da queda de 2021
        "d_preta_pontas": br(_pp("D_Preta 2012T1→2026T2")),
        "d_parda_pontas": br(_pp("D_Parda 2012T1→2026T2")),
        "d_preta_2021": br(_pp("D_Preta 2020T3→2021T4")),
        "d_parda_2021": br(_pp("D_Parda 2020T3→2021T4")),
        "h_fim_2021": br(_pp("H_Negra 2021T4"), 0),
        # revisão 6 (m5): a queda de 2021 na janela 2020T3→2021T4, com IC, para ligar as duas janelas do README
        "d_negra_2021": br(_pp("D_Negra 2020T3→2021T4")),
        "d_negra_2021_lo": br(_campo_pp("D_Negra 2020T3→2021T4", "ic_inf")),
        "d_negra_2021_hi": br(_campo_pp("D_Negra 2020T3→2021T4", "ic_sup")),
        # revisão 6, Fase 2 (M1): IC da mudança nas tendências (E1 da tabela; T1 de revisao6_f2_mudancas.csv)
        **_mudancas_r6(),
        # revisão 6, Fase 3 (M4): números do README sem teste até aqui (Onda 1, C1 e C5)
        **_m4_r6(h),
        # revisão 6 (m9): renda do entorno por escala (R8.3.7), amostra comum de municípios
        "d44_setor": br(_d44("setor"), 0), "d44_distrito": br(_d44("distrito"), 0),
        # contagens do README
        "n_img": str(len(pngs)),
        "n_img_arvore": str(sum(n.startswith("arv_") for n in pngs)),
        "n_img_galeria": str(len(galeria)),
        "n_slides_fase1": "" if n_slides is None else str(n_slides),
        "deck_estado": estado_deck, "deck_motivo": motivo_deck,
    }


if __name__ == "__main__":
    for k, v in numeros().items():
        print(f"{k}: {v}")
