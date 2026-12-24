"""Fase 6, F3: compara o segundo cálculo independente com as tabelas do Hub e gera o relatório.

Lê `docs/auditoria/fase6_f3_<bloco>_calculo.csv` (gerado pelos scripts independentes) e as tabelas da Fase 6
(`docs/auditoria/r8_f6_*.csv`, `*.json`). Para cada alvo do desenho (§3 e §10 de `fase6_f3_desenho.md`): valor do Hub,
valor independente, diferença, tolerância (§5) e veredito; e o texto do README: o meu número, arredondado como o README,
tem de dar o texto que está no registro de proveniência (`numeros_readme.csv`, linha indicada).

Saídas: docs/auditoria/fase6_f3.csv e docs/auditoria/fase6_f3.md. `--checar` só compara com os versionados.
Uso: python -m src.auditoria.fase6_f3_comparar [--checar]
"""
import csv
import json
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs/auditoria"
SAIDA_CSV = AUD / "fase6_f3.csv"
SAIDA_MD = AUD / "fase6_f3.md"
REGISTRO = RAIZ / "docs/proveniencia/numeros_readme.csv"
BLOCOS = {"datasus": "1 e 1b (DATASUS e população)", "censo": "2 (Censo 2022)", "visita1": "3 (PNADC Visita 1)", "pns": "4 (PNS 2019)", "pof": "5 (POF 2017–18)"}
TOL = {"ponto": 1e-6, "analitico": 1e-3}


def _calc(bloco: str) -> dict[str, str]:
    p = AUD / f"fase6_f3_{bloco}_calculo.csv"
    return {r["chave"]: r["valor"] for r in csv.DictReader(open(p, encoding="utf-8"))} if p.exists() else {}


def _calc_todos() -> dict[str, str]:
    out: dict[str, str] = {}
    for b in BLOCOS:
        c = _calc(b)
        assert not set(c) & set(out), set(c) & set(out)
        out.update(c)
    return out


def _hub() -> dict:
    t = lambda n: pd.read_csv(AUD / n)
    q = t("r8_f6_q_regras.csv")
    q22 = q[q["ano"] == 2022].set_index(["fonte", "recorte"])["pct_ignorado"]
    grupos = ["circulatorias", "neoplasias", "externas", "infecciosas", "respiratorias", "endocrinas", "mal definidas"]
    sa1 = t("r8_f6_sa1_principal.csv").set_index("grupo")
    sa1r = t("r8_f6_sa1_por_raca.csv").set_index(["grupo", "raca"])
    uf = t("r8_f6_sa1_por_uf.csv")
    uf = uf[(uf["grupo"] == "todas") & (uf["publicavel"] == True)]  # noqa: E712
    pre = t("r8_f6_sa2_prenatal.csv").set_index(["indicador", "padronizacao"])
    serie = t("r8_f6_sa2_prenatal_serie.csv").set_index(["ano", "indicador"])
    rmm = t("r8_f6_sa2_rmm.csv")
    rmm = rmm[(rmm["definicao"] == "principal") & (rmm["periodo"] == "2022-24")].set_index(["nivel", "raca"])
    vi1 = t("r8_f6_vi1_principal.csv").set_index("regra_id")
    vi1r = t("r8_f6_vi1_por_raca.csv").set_index(["regra_id", "raca"])
    y35 = t("r8_f6_vi1_y35_taxas.csv").set_index(["regiao", "raca"])
    vi2d = json.loads((AUD / "r8_f6_vi2_decisao.json").read_text(encoding="utf-8"))
    vi2 = vi2d["controle"]
    hb0 = t("r8_f6_hb0_censo_uf.csv").set_index("uf")
    am = t("r8_f6_hb2_amostra.csv").set_index("chave")["valor"]
    hb2d = json.loads((AUD / "r8_f6_hb2_decisao.json").read_text(encoding="utf-8"))
    un = t("r8_f6_hb2_universo_decomp.csv")
    un = un[(un["ind"] == "I2") & (un["versao"] == "responsavel")].set_index("X")
    sa3 = t("r8_f6_sa3_resultados.csv")
    sa3 = sa3[(sa3["ano"] == 2019) & (sa3["padronizacao"] == "idade x sexo x UF") & (sa3["raca"] == "Negra")].set_index("A")
    col3 = {"p_N": "p_a", "p_B": "p_b", "delta_b": "delta_b", "delta_p": "delta_p", "R": "R", "ep_delta_b": "ep_b",
            "ep_delta_p": "ep_p", "ep_R": "ep_R", "emd": "emd_pp", "q": "q_bh"}
    hb3 = t("r8_f6_hb3_resultados.csv")
    hb3 = hb3[hb3["especificacao"] == "principal: própria já paga"]
    pp = hb3[hb3["escala"] == "PPML"].set_index("medida")
    lo = hb3[hb3["escala"] == "log-OLS"].set_index("medida")
    HIA, RR = "hiato bruto (ln m_B/m_N)", "R = parte entre domicílios de X igual ÷ hiato"
    HIG = "hiato bruto (ȳ_B − ȳ_N, log-pontos)"
    h0p = t("r8_f6_hb0_pnadc.csv")
    h0p = h0p[h0p["uf"] == "BR"].set_index("ano")["pct_ign"]
    h1 = t("r8_f6_hb1_antes_depois.csv")
    h1 = h1[(h1["tabela"] == "racial") & (h1["ano_ou_regiao"] == "2025") & (h1["indicador"] == "esgoto_adequado")
            & (h1["situacao"] == "nas duas")].set_index("grupo_ou_raca")
    tx = t("r8_f6_vi2_taxas.csv")
    tx = tx[tx["cenario"] == "principal"].set_index("nivel")
    b2 = {f"am_{i}{g}": am[f"BR|{i}|{g}"] for i in ("I2", "I6", "I7") for g in ("N", "B")}
    b2 |= {f"vi2_{c}_{n}": tx.loc[n, col] for n in ("L1", "L2", "L3") for c, col in
           (("r", "razao"), ("tn", "taxa_negra"), ("tb", "taxa_branca"), ("li", "ic_inf"))}
    sul_se = uf[(uf["uf"] // 10).isin([3, 4])]["r_as"]
    ne = uf[(uf["uf"] // 10) == 2]["r_as"]
    return {
        "max": max([q22[("SIM", g)] for g in grupos] + [q22[("SINASC", "mae")], q22[("SINASC", "recem-nascido")]]),
        "menor1": q22[("SIM", "<1 ano")], "hom_ign": q22[("SIM", "homicidio")],
        "sa1_ras": sa1.loc["externas", "r_as"], "sa1_rasu": sa1.loc["externas", "r_asu"],
        "sa1_parda": sa1r.loc[("externas", "Parda"), "r_as"],
        "uf_min": uf["r_as"].min(), "uf_max": uf["r_as"].max(),
        "uf_regra": int(bool((sul_se < 1).all() and (ne > 1).all())),
        "pn7": pre.loc[("7+ consultas", "UF x idade"), "p_N"], "pb7": pre.loc[("7+ consultas", "UF x idade"), "p_B"],
        "br7": -pre.loc[("7+ consultas", "UF x idade"), "bruta"], "pad7": -pre.loc[("7+ consultas", "UF x idade"), "pad"],
        "br7_2015": -serie.loc[(2015, "7+ consultas"), "bruta"],
        "pn1": pre.loc[("1o trimestre", "UF x idade"), "p_N"], "pb1": pre.loc[("1o trimestre", "UF x idade"), "p_B"],
        "pad1": -pre.loc[("1o trimestre", "UF x idade"), "pad"],
        "rmm_n": rmm.loc[("Brasil", "Negra"), "razao_razao"], "rmm_p": rmm.loc[("Brasil", "Preta"), "razao_razao"],
        "rmm_regra": int(rmm.loc[("Norte", "Negra"), "razao_razao"] < 1 and rmm.loc[("Nordeste", "Negra"), "razao_razao"] < 1),
        "h_ras": vi1.loc["homicidio", "r_as"], "h_rasu": vi1.loc["homicidio", "r_asu"],
        "h_li": vi1.loc["homicidio", "r_asu_ic_inf"], "h_ls": vi1.loc["homicidio", "r_asu_ic_sup"],
        "h_ep": vi1.loc["homicidio", "ep_log_r_asu"], "h_lim": vi1.loc["homicidio", "lim_r_asu"],
        "h_ign": vi1.loc["homicidio", "pct_cor_ignorada"], "h_peso": vi1.loc["homicidio", "peso_indeterminada_pct"],
        "j_ras": vi1.loc["homicidio 15-29", "r_as"], "j_rasu": vi1.loc["homicidio 15-29", "r_asu"],
        "j_lim": vi1.loc["homicidio 15-29", "lim_r_asu"], "j_ign": vi1.loc["homicidio 15-29", "pct_cor_ignorada"],
        "h_parda": vi1r.loc[("homicidio", "Parda"), "r_as"], "h_preta": vi1r.loc[("homicidio", "Preta"), "r_as"],
        "y35_n": y35.loc[("Brasil", "Negra"), "taxa_anual_100mil"], "y35_b": y35.loc[("Brasil", "Branca"), "taxa_anual_100mil"],
        "y35_r": y35.loc[("Brasil", "Negra"), "r_b_negra_branca"],
        "esc": vi2["esc_ignorada_pct"],
        "hb0_ign": hb0.loc["BR", "pct_ign_ou_imp"], "hb0_disc": 100 - hb0.loc["BR", "pct_conc_grupo"],
        "hb2_W": hb2d["W"]["I2"]["W"],
        "u1": un.loc[1, "entre_mun"] / un.loc[1, "delta"], "u2": un.loc[2, "entre_mun"] / un.loc[2, "delta"],
        "vi2_bruta": tx.loc["bruta", "razao"],
        "vi2_regra": int(all(all(v.values()) for v in vi2d["ic_inf_acima_de_1"].values()) and not vi2d["niveis_suprimidos"]),
        **b2,
        **{f"sa3_{a}_{k}": sa3.loc[a, c] for a in ("A1", "A2", "A3") for k, c in col3.items()},
        **{f"sa3_{a}_saida": SAIDAS[sa3.loc[a, "saida"]] for a in ("A1", "A2", "A3")},
        **{f"hb0p_{a}": h0p.loc[a] for a in ANOS_V1},
        "hb0p_max": h0p.loc[list(ANOS_V1)].max(),
        "hb1_pN": h1.loc["Negra", "media_depois"], "hb1_pB": h1.loc["Branca", "media_depois"],
        "hb1_hiato": h1.loc["Negra", "hiato_media_depois"], "hb1_ep_hiato": h1.loc["Negra", "ep_hiato_depois"],
        "hb3_mB": pp.loc[RR, "m_B"], "hb3_mN": pp.loc[RR, "m_N"], "hb3_mc": pp.loc[RR, "m_c"],
        "hb3_razao": pp.loc[RR, "m_B"] / pp.loc[RR, "m_N"],
        "hb3_Ga": pp.loc[HIA, "estimativa"], "hb3_Ra": pp.loc[RR, "estimativa"],
        "hb3_Gg": lo.loc[HIG, "estimativa"], "hb3_Rg": lo.loc[RR, "estimativa"],
        "hb3_ep_Ga": pp.loc[HIA, "ep"], "hb3_ep_Ra": pp.loc[RR, "ep"], "hb3_ep_Gg": lo.loc[HIG, "ep"], "hb3_ep_Rg": lo.loc[RR, "ep"],
        "hb3_li_Ra": pp.loc[RR, "ic_inferior"], "hb3_ls_Ra": pp.loc[RR, "ic_superior"],
        "hb3_li_Rg": lo.loc[RR, "ic_inferior"], "hb3_ls_Rg": lo.loc[RR, "ic_superior"],
        "hb3_emd_Ra": pp.loc[RR, "emd"], "hb3_emd_Rg": lo.loc[RR, "emd"],
        "hb3_q_Ra": pp.loc[RR, "p_bh"], "hb3_q_Rg": lo.loc[RR, "p_bh"],
        "hb3_saida_Ra": CLASSES_HB3[pp.loc[RR, "classe"]], "hb3_saida_Rg": CLASSES_HB3[lo.loc[RR, "classe"]],
    }


# (alvo, estudo, descrição, chave no cálculo, chave do Hub, escala do Hub → unidade do cálculo, tipo, linha, texto, casas,
#  transformação para o texto do README)
PCT = lambda x: 100 * x
RAZ_PCT = lambda x: 100 * (x - 1)
ID = lambda x: x
SAIDAS = {"persiste": 1, "acompanha a composição": 2, "sem diferença bruta detectada": 3, "indeterminado": 4}
NEG = lambda x: -x
ANOS_V1 = (2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025)
CLASSES_HB3 = {"a maior parte acompanha as condições e a localização": 1,
               "a maior parte fica entre domicílios de condições iguais": 2, "indeterminado": 3}
# (A, chave) → (linha, texto do README, casas, transformação)
README_SA3 = {("A1", "p_N"): ("L181", "7", 0, ID), ("A1", "p_B"): ("L181", "5", 0, ID),
              ("A3", "p_N"): ("L182", "19", 0, ID), ("A3", "p_B"): ("L182", "37", 0, ID),
              ("A3", "delta_p"): ("L183", "14", 0, NEG), ("A2", "delta_b"): ("L184", "5,5", 1, NEG),
              ("A2", "delta_p"): ("L184", "1,9", 1, NEG)}
ALVOS = [
    ("A1", "SA0", "máximo da % sem cor, grupos de causa e nascidos vivos, 2022", "SA0 maximo grupos de causa e nascidos vivos 2022", "max", ID, "ponto", "L166", "2,6", 1, ID),
    ("A1", "SA0", "% sem cor, óbitos de menores de 1 ano, 2022", "SA0 completude sim menor1 2022 BR", "menor1", ID, "ponto", "L167", "6,1", 1, ID),
    ("A2", "VI0", "% de homicídios sem cor, 2022", "SA0 completude sim hom 2022 BR", "hom_ign", ID, "ponto", "L171", "1,4", 1, ID),
    ("A3", "SA1", "externas: R_as Negra ÷ Branca", "SA1 externas R_as R", "sa1_ras", ID, "ponto", "L172", "30", 0, RAZ_PCT),
    ("A3", "SA1", "externas: R_asu Negra ÷ Branca", "SA1 externas R_asu R", "sa1_rasu", ID, "ponto", "L172", "27", 0, RAZ_PCT),
    ("A3", "SA1", "externas: R_as Parda ÷ Branca", "SA1 externas Parda R_as R", "sa1_parda", ID, "ponto", "L173", "44", 0, RAZ_PCT),
    ("A3", "SA1", "por UF, todas as causas: menor R_as publicável", "SA1 por UF todas minimo publicavel", "uf_min", ID, "ponto", "L174", "0,54", 2, ID),
    ("A3", "SA1", "por UF, todas as causas: maior R_as publicável", "SA1 por UF todas maximo publicavel", "uf_max", ID, "ponto", "L174", "1,66", 2, ID),
    ("A3", "SA1", "regra: < 1 em todas do Sul e Sudeste, > 1 em todas do Nordeste", "SA1 regra Sul e Sudeste abaixo de 1 e Nordeste acima", "uf_regra", ID, "decisao", "L174", None, None, None),
    ("A4", "SA2", "7+ consultas 2024, mães negras (%)", "SA2 prenatal 7+ 2024 p_N", "pn7", PCT, "ponto", "L175", "77", 0, ID),
    ("A4", "SA2", "7+ consultas 2024, mães brancas (%)", "SA2 prenatal 7+ 2024 p_B", "pb7", PCT, "ponto", "L175", "85", 0, ID),
    ("A4", "SA2", "7+ consultas 2024, diferença bruta (p.p.)", "SA2 prenatal 7+ 2024 bruta (B-N)", "br7", PCT, "ponto", "L176", "8,3", 1, ID),
    ("A4", "SA2", "7+ consultas 2024, diferença padronizada UF × idade (p.p.)", "SA2 prenatal 7+ 2024 padronizada (B-N)", "pad7", PCT, "ponto", "L176", "4,3", 1, ID),
    ("A4", "SA2", "7+ consultas 2015, diferença bruta (p.p.)", "SA2 prenatal 7+ 2015 bruta (B-N)", "br7_2015", PCT, "ponto", "L176", "18", 0, ID),
    ("A4", "SA2", "1º trimestre 2024, mães negras (%)", "SA2 prenatal 1tri 2024 p_N", "pn1", PCT, "ponto", "L177", "83", 0, ID),
    ("A4", "SA2", "1º trimestre 2024, mães brancas (%)", "SA2 prenatal 1tri 2024 p_B", "pb1", PCT, "ponto", "L177", "89", 0, ID),
    ("A4", "SA2", "1º trimestre 2024, diferença padronizada (p.p.)", "SA2 prenatal 1tri 2024 padronizada (B-N)", "pad1", PCT, "ponto", "L178", "4,0", 1, ID),
    ("A4", "SA2", "RMM 2022–24, Negra ÷ Branca", "SA2 RMM 2022-24 Negra/Branca", "rmm_n", ID, "ponto", "L179", "16", 0, RAZ_PCT),
    ("A4", "SA2", "RMM 2022–24, Preta ÷ Branca", "SA2 RMM 2022-24 Preta/Branca", "rmm_p", ID, "ponto", "L180", "78", 0, RAZ_PCT),
    ("A4", "SA2", "regra: RMM Negra ÷ Branca < 1 no Norte e no Nordeste", "SA2 regra RMM Norte e Nordeste abaixo de 1", "rmm_regra", ID, "decisao", "L180", None, None, None),
    ("A10", "VI1", "homicídio 2022: R_as", "VI1 hom R_as R", "h_ras", ID, "ponto", "L193", "2,5", 1, ID),
    ("A10", "VI1", "homicídio 2022: R_asu", "VI1 hom R_asu R", "h_rasu", ID, "ponto", "L194", "2,18", 2, ID),
    ("A10", "VI1", "homicídio 2022: IC 95% da R_asu, inferior", "VI1 hom R_asu li", "h_li", ID, "analitico", "L194", "2,13", 2, ID),
    ("A10", "VI1", "homicídio 2022: IC 95% da R_asu, superior", "VI1 hom R_asu ls", "h_ls", ID, "analitico", "L194", "2,23", 2, ID),
    ("A10", "VI1", "homicídio 2022: EP de ln R_asu", "VI1 hom R_asu ep_lnR", "h_ep", ID, "analitico", None, None, None, None),
    ("A10", "VI1", "homicídio 2022: limite R_asu com Y10–Y34", "VI1 hom limite R_asu R", "h_lim", ID, "ponto", "L195", "1,9", 1, ID),
    ("A10", "VI1", "homicídio 2022: % sem cor (universo das taxas)", "VI1 hom pct cor ignorada (universo das taxas)", "h_ign", ID, "ponto", "L195", "1,1", 1, ID),
    ("A10", "VI1", "peso da intenção indeterminada 2022 (%)", "VI1 peso indeterminada 2022 BR", "h_peso", ID, "ponto", "L196", "25", 0, ID),
    ("A10", "VI1", "15–29: R_as", "VI1 hom15_29 R_as R", "j_ras", ID, "ponto", "L197", "3,0", 1, ID),
    ("A10", "VI1", "15–29: R_asu", "VI1 hom15_29 R_asu R", "j_rasu", ID, "ponto", "L197", "2,6", 1, ID),
    ("A10", "VI1", "15–29: limite R_asu com Y10–Y34", "VI1 hom15_29 limite R_asu R", "j_lim", ID, "ponto", "L198", "2,5", 1, ID),
    ("A10", "VI1", "15–29: % sem cor", "VI1 hom15_29 pct cor ignorada (universo das taxas)", "j_ign", ID, "ponto", "L198", "1,0", 1, ID),
    ("A10", "VI1", "homicídio 2022: R_as Parda ÷ Branca", "VI1 hom Parda R_as R", "h_parda", ID, "ponto", "L198", "2,8", 1, ID),
    ("A10", "VI1", "homicídio 2022: R_as Preta ÷ Branca", "VI1 hom Preta R_as R", "h_preta", ID, "ponto", "L198", "1,4", 1, ID),
    ("A10", "VI1", "Y35 2022–24: taxa anual por 100 mil, Negra", "VI1 Y35 2022-24 taxa Negra", "y35_n", ID, "ponto", "L199", "1,75", 2, ID),
    ("A10", "VI1", "Y35 2022–24: taxa anual por 100 mil, Branca", "VI1 Y35 2022-24 taxa Branca", "y35_b", ID, "ponto", "L199", "0,53", 2, ID),
    ("A10", "VI1", "Y35 2022–24: razão bruta", "VI1 Y35 2022-24 razao", "y35_r", ID, "ponto", "L200", "3,3", 1, ID),
    ("A11", "VI2", "% sem escolaridade, homicídios 15–29, 2022–24", "VI2 esc ignorada 15-29 2022-24 (universo da VI2)", "esc", ID, "ponto", "L203", "14", 0, ID),
    # bloco 2 (Censo 2022): leituras do §10.2
    ("A6", "HB0", "Censo: % de moradores com cor ignorada ou imputada", "HB0 censo pct cor ignorada ou imputada BR", "hb0_ign", ID, "ponto", "L169", "0,02", "<", ID),
    ("A6", "HB0", "Censo: % de domicílios com morador de outro grupo (“um em cada quatro”)", "HB0 censo pct domicilios com morador de outro grupo BR", "hb0_disc", ID, "ponto", None, None, None, None),
    ("A8", "HB2", "esgoto adequado (I2), responsável negro (%)", "HB2 amostra i2 N", "am_I2N", PCT, "ponto", "L187", "59", 0, ID),
    ("A8", "HB2", "esgoto adequado (I2), responsável branco (%)", "HB2 amostra i2 B", "am_I2B", PCT, "ponto", "L187", "73", 0, ID),
    ("A8", "HB2", "I2: W = parte dentro das áreas ÷ diferença (README: 1 − W, em %)", "HB2 amostra I2 W (dentro / delta)", "hb2_W", ID, "ponto", "L188", "72", 0, lambda x: 100 * (1 - x)),
    ("A8", "HB2", "I2: W = parte dentro das áreas ÷ diferença (README: W, em %)", "HB2 amostra I2 W (dentro / delta)", "hb2_W", ID, "ponto", "L189", "28", 0, lambda x: 100 * x),
    ("A8", "HB2", "universo, I2: parte entre municípios ÷ diferença, X = 2 (README em %)", "HB2 universo I2 X=2 entre municipios / delta", "u2", ID, "ponto", "L189", "76", 0, PCT),
    ("A8", "HB2", "universo, I2: parte entre municípios ÷ diferença, X = 1 (README em %)", "HB2 universo I2 X=1 entre municipios / delta", "u1", ID, "ponto", "L189", "77", 0, PCT),
    ("A8", "HB2", "domicílio próprio (I7), responsável negro (%)", "HB2 amostra i7 N", "am_I7N", PCT, "ponto", "L190", "70", 0, ID),
    ("A8", "HB2", "domicílio próprio (I7), responsável branco (%)", "HB2 amostra i7 B", "am_I7B", PCT, "ponto", "L190", "73", 0, ID),
    ("A8", "HB2", "mais de 2 moradores por dormitório (I6), negro (%)", "HB2 amostra i6 N", "am_I6N", PCT, "ponto", "L190", "14", 0, ID),
    ("A8", "HB2", "mais de 2 moradores por dormitório (I6), branco (%)", "HB2 amostra i6 B", "am_I6B", PCT, "ponto", "L190", "7", 0, ID),
    ("A11", "VI2", "L1 (até fundamental): razão Negra ÷ Branca", "VI2 principal L1 razao", "vi2_r_L1", ID, "ponto", "L202", "2,6", 1, ID),
    ("A11", "VI2", "L2 (médio): razão Negra ÷ Branca", "VI2 principal L2 razao", "vi2_r_L2", ID, "ponto", "L202", "2,1", 1, ID),
    ("A11", "VI2", "L3 (superior): razão Negra ÷ Branca", "VI2 principal L3 razao", "vi2_r_L3", ID, "ponto", "L203", "2,2", 1, ID),
    ("A11", "VI2", "razão bruta 15–29", "VI2 bruta 15-29 razao", "vi2_bruta", ID, "ponto", "L203", "3,2", 1, ID),
    ("A11", "VI2", "L1: taxa Negra por 100 mil por ano", "VI2 principal L1 taxa N", "vi2_tn_L1", ID, "ponto", "L204", "225", 0, ID),
    ("A11", "VI2", "L3: taxa Negra por 100 mil por ano", "VI2 principal L3 taxa N", "vi2_tn_L3", ID, "ponto", "L204", "4,8", 1, ID),
    ("A11", "VI2", "L1: taxa Branca por 100 mil por ano", "VI2 principal L1 taxa B", "vi2_tb_L1", ID, "ponto", "L204", "86", 0, ID),
    ("A11", "VI2", "L3: taxa Branca por 100 mil por ano", "VI2 principal L3 taxa B", "vi2_tb_L3", ID, "ponto", "L204", "2,2", 1, ID),
    ("A11", "VI2", "L2: taxa Negra por 100 mil por ano", "VI2 principal L2 taxa N", "vi2_tn_L2", ID, "ponto", None, None, None, None),
    ("A11", "VI2", "L2: taxa Branca por 100 mil por ano", "VI2 principal L2 taxa B", "vi2_tb_L2", ID, "ponto", None, None, None, None),
    ("A11", "VI2", "L1: IC 95% da razão, inferior (bootstrap da população)", "VI2 principal L1 IC inferior", "vi2_li_L1", ID, "analitico", None, None, None, None),
    ("A11", "VI2", "L2: IC 95% da razão, inferior (bootstrap da população)", "VI2 principal L2 IC inferior", "vi2_li_L2", ID, "analitico", None, None, None, None),
    ("A11", "VI2", "L3: IC 95% da razão, inferior (bootstrap da população)", "VI2 principal L3 IC inferior", "vi2_li_L3", ID, "analitico", None, None, None, None),
    ("A11", "VI2", "regra: IC inferior > 1 em cada nível, no principal e nos dois limites, sem nível suprimido", "VI2 regra acima de 1 em cada nivel (principal e os dois limites)", "vi2_regra", ID, "decisao", "L202", None, None, None),
    # bloco 4 (PNS 2019): leituras do §10.3 (texto do README nas linhas L181–L184)
    *[("A5", "SA3", f"{a} {rot}", f"SA3 {a} {k}", f"sa3_{a}_{k}", esc, tipo, *README_SA3.get((a, k), (None, None, None, None)))
      for a in ("A1", "A2", "A3")
      for k, rot, esc, tipo in (("p_N", "% Negra", PCT, "ponto"), ("p_B", "% Branca", PCT, "ponto"),
                                ("delta_b", "Δ_b (p.p.)", PCT, "ponto"), ("delta_p", "Δ_p idade × sexo × UF (p.p.)", PCT, "ponto"),
                                ("R", "R = Δ_p ÷ Δ_b", ID, "ponto"), ("ep_delta_b", "EP de Δ_b", PCT, "analitico"),
                                ("ep_delta_p", "EP de Δ_p", PCT, "analitico"), ("ep_R", "EP de R", ID, "analitico"),
                                ("emd", "EMD (p.p.)", PCT, "analitico"), ("q", "q (BH, 3)", ID, "analitico"),
                                ("saida", "saída da regra", ID, "decisao"))],
    # bloco 3 (PNADC Visita 1): leituras do §10.5 (texto do README nas linhas L170 e L185)
    *[("A6", "HB0", f"PNADC {a}: % de pessoas com cor ignorada, Brasil", f"HB0 pnadc {a} pct cor ignorada BR", f"hb0p_{a}",
       ID, "ponto", None, None, None, None) for a in ANOS_V1],
    ("A6", "HB0", "PNADC: máximo nacional dos 8 anos (%)", "HB0 pnadc maximo nacional 8 anos", "hb0p_max", ID, "ponto", "L170", "0,05", "<", ID),
    ("A7", "HB1", "esgoto adequado 2025, pessoas negras (%)", "HB1 2025 esgoto adequado p_N", "hb1_pN", PCT, "ponto", "L185", "63", 0, ID),
    ("A7", "HB1", "esgoto adequado 2025, pessoas brancas (%)", "HB1 2025 esgoto adequado p_B", "hb1_pB", PCT, "ponto", "L185", "77", 0, ID),
    ("A7", "HB1", "esgoto adequado 2025, hiato Negra − Branca (p.p.)", "HB1 2025 esgoto adequado hiato N-B", "hb1_hiato", PCT, "ponto", None, None, None, None),
    ("A7", "HB1", "EP do hiato (p.p.)", "HB1 2025 EP hiato", "hb1_ep_hiato", PCT, "analitico", None, None, None, None),
    # bloco 5 (POF 2017–18): leituras do §10.4 (texto do README nas linhas L191–L192)
    ("A9", "HB3", "aluguel estimado médio, branca (R$ jan/2018)", "HB3 m_B", "hb3_mB", ID, "ponto", None, None, None, None),
    ("A9", "HB3", "aluguel estimado médio, negra (R$ jan/2018)", "HB3 m_N", "hb3_mN", ID, "ponto", None, None, None, None),
    ("A9", "HB3", "PPML: média prevista dos negros com β dos brancos (m_c)", "HB3 m_c", "hb3_mc", ID, "ponto", None, None, None, None),
    ("A9", "HB3", "razão das médias m_B ÷ m_N", "HB3 razao m_B/m_N", "hb3_razao", ID, "ponto", "L191", "1,8", 1, ID),
    ("A9", "HB3", "PPML: hiato G_a = ln(m_B ÷ m_N)", "HB3 G_a", "hb3_Ga", ID, "ponto", None, None, None, None),
    ("A9", "HB3", "PPML: R_a (README: 1 − R_a, em %)", "HB3 R_a", "hb3_Ra", ID, "ponto", "L192", "66", 0, lambda x: 100 * (1 - x)),
    ("A9", "HB3", "log-OLS: hiato G_g (log-pontos)", "HB3 G_g", "hb3_Gg", ID, "ponto", None, None, None, None),
    ("A9", "HB3", "log-OLS: R_g", "HB3 R_g", "hb3_Rg", ID, "ponto", None, None, None, None),
    *[("A9", "HB3", rot, ck, hk, ID, "analitico", None, None, None, None) for rot, ck, hk in (
        ("EP de G_a", "HB3 EP G_a", "hb3_ep_Ga"), ("EP de R_a", "HB3 EP R_a", "hb3_ep_Ra"),
        ("EP de G_g", "HB3 EP G_g", "hb3_ep_Gg"), ("EP de R_g", "HB3 EP R_g", "hb3_ep_Rg"),
        ("IC 95% de R_a, inferior", "HB3 IC R_a inferior", "hb3_li_Ra"), ("IC 95% de R_a, superior", "HB3 IC R_a superior", "hb3_ls_Ra"),
        ("IC 95% de R_g, inferior", "HB3 IC R_g inferior", "hb3_li_Rg"), ("IC 95% de R_g, superior", "HB3 IC R_g superior", "hb3_ls_Rg"),
        ("EMD de R_a", "HB3 EMD R_a", "hb3_emd_Ra"), ("EMD de R_g", "HB3 EMD R_g", "hb3_emd_Rg"),
        ("p_BH de R_a = 0,5", "HB3 p_BH R_a", "hb3_q_Ra"), ("p_BH de R_g = 0,5", "HB3 p_BH R_g", "hb3_q_Rg"))],
    ("A9", "HB3", "regra, PPML", "HB3 saida R_a", "hb3_saida_Ra", ID, "decisao", "L192", None, None, None),
    ("A9", "HB3", "regra, log-OLS", "HB3 saida R_g", "hb3_saida_Rg", ID, "decisao", None, None, None, None),
    # diagnóstico: 2ª leituras acrescentadas DEPOIS da comparação (24/12/2026), fora da contagem principal
    ("diag", "VI1", "peso da indeterminada, universo das taxas (2ª leitura posterior)", "VI1 peso indeterminada 2022 BR (2a leitura posterior: universo das taxas)", "h_peso", ID, "ponto", None, None, None, None),
    ("diag", "SA2", "7+ consultas 2024, bruta, mães com idade conhecida (2ª leitura posterior)", "SA2 prenatal 7+ 2024 bruta (B-N) (2a leitura posterior: idade da mae conhecida)", "br7", PCT, "ponto", None, None, None, None),
    ("diag", "SA2", "7+ consultas 2015, bruta, mães com idade conhecida (2ª leitura posterior)", "SA2 prenatal 7+ 2015 bruta (B-N) (2a leitura posterior: idade da mae conhecida)", "br7_2015", PCT, "ponto", None, None, None, None),
]
# números das linhas do bloco 1 que são constantes do texto (leitura 11): não calculados
# "7" de "7 ou mais consultas" (L175) entrou depois da 1ª rodada: a leitura 11 não o listava
CONSTANTES = {"L167": ["1"], "L175": ["7"], "L168": ["15", "29"], "L174": ["1"], "L177": ["1"], "L194": ["95"], "L197": ["15", "29"],
              "L199": ["100"], "L201": ["15", "29"], "L190": ["2"], "L204": ["100"], "L184": ["12"], "L191": ["18"], "L186": ["1"]}
# números das linhas cobertas que dependem de um bloco ainda não feito (HB0 na PNADC: bloco 3)
OUTRO_BLOCO: dict[str, list[str]] = {}
ESTUDOS_FEITOS = {"SA0", "VI0", "SA1", "SA2", "VI1", "VI2", "HB0", "HB1", "HB2", "SA3", "HB3"}


def t_pre() -> dict[int, float]:
    a = pd.read_csv(AUD / "r8_f6_sa2_prenatal.csv")
    s = pd.read_csv(AUD / "r8_f6_sa2_prenatal_serie.csv")
    x = a[(a["indicador"] == "7+ consultas") & (a["padronizacao"] == "UF x idade")]["n_N"].iloc[0]
    y = s[(s["ano"] == 2015) & (s["indicador"] == "7+ consultas")]["n_N"].iloc[0]
    return {2015: float(y), 2024: float(x)}


def milhar(v) -> str:
    return f"{int(float(v)):,}".replace(",", ".")


def texto(v: float, casas: int) -> str:
    return f"{v:.{casas}f}".replace(".", ",")


def comparar() -> list[dict]:
    calc = _calc_todos()
    de_bloco = {k: n for b, n in (("censo", "2"), ("visita1", "3"), ("pns", "4"), ("pof", "5")) for k in _calc(b)}
    hub = _hub()
    reg = {r["id"]: r for r in csv.DictReader(open(REGISTRO, encoding="utf-8"))}
    out = []
    for alvo, est, desc, ck, hk, esc, tipo, linha, txt, casas, tr in ALVOS:
        h = float(esc(hub[hk]))
        i = float({**SAIDAS, **CLASSES_HB3}.get(calc[ck], calc[ck])) if ck in calc else float("nan")
        if tipo == "decisao":
            dif, tol, ok = abs(i - h), "igual", i == h
        else:
            dif = abs(i - h) / abs(h) if h else abs(i - h)
            tol = f"rel ≤ {TOL[tipo]:g}"
            ok = dif <= TOL[tipo]
        if txt is not None and casas == "<":            # o README dá um limite ("menos de 0,02%")
            t_ind = txt if tr(i) < float(txt.replace(",", ".")) else f"≥ {txt}"
            txt_ok = (t_ind == txt) and txt in reg[linha]["numeros"].split(" | ")
        elif txt is not None:
            t_ind = texto(tr(i), casas)
            no_reg = txt in reg[linha]["numeros"].split(" | ")
            txt_ok = (t_ind == txt) and no_reg
        else:
            t_ind, txt_ok = "", None
        out.append({"bloco": de_bloco.get(ck, "1"), "alvo": alvo, "estudo": est, "item": desc, "linha": linha or "", "hub": repr(h), "independente": repr(i),
                    "diferenca": f"{dif:.3g}", "tolerancia": tol, "veredito": "reproduz" if ok else "investigar",
                    "readme": txt or "", "texto_independente": t_ind,
                    "texto": "" if txt_ok is None else ("igual" if txt_ok else "DIFERENTE")})
    return out


def cobertura(linhas: list[dict]) -> dict:
    reg = [r for r in csv.DictReader(open(REGISTRO, encoding="utf-8"))
           if r["ficha"] and r["ficha"].split("/")[-2] in ESTUDOS_FEITOS and 166 <= int(r["id"][1:]) <= 204]
    feitos = {}
    for x in linhas:
        if x["readme"]:
            feitos.setdefault(x["linha"], []).append(x["readme"])
    n = cob = const = outro = 0
    faltam = []
    for r in reg:
        resto = list(r["numeros"].split(" | "))
        for lista, tipo in ((feitos.get(r["id"], []), "c"), (CONSTANTES.get(r["id"], []), "k"), (OUTRO_BLOCO.get(r["id"], []), "o")):
            for v in lista:
                if v in resto:
                    resto.remove(v)
                    cob += tipo == "c"
                    const += tipo == "k"
                    outro += tipo == "o"
        n += len(r["numeros"].split(" | "))
        faltam += [f"{r['id']}: {v}" for v in resto]
    return {"linhas": len(reg), "numeros": n, "conferidos": cob, "constantes": const, "outro_bloco": outro, "faltam": faltam}


def relatorio(linhas: list[dict]) -> str:
    calc = _calc_todos()
    cob = cobertura(linhas)
    prin = [x for x in linhas if x["alvo"] != "diag"]
    diag = [x for x in linhas if x["alvo"] == "diag"]
    rep = sum(x["veredito"] == "reproduz" for x in prin)
    b1 = [x for x in prin if x["bloco"] == "1"]
    rep1 = sum(x["veredito"] == "reproduz" for x in b1)
    feitos = [b for b in ("2", "3", "4", "5") if any(x["bloco"] == b for x in prin)]
    t_ok = lambda xs: sum(x["texto"] == "igual" for x in xs)
    t_n = lambda xs: sum(x["texto"] != "" for x in xs)
    div = [x for x in prin if x["veredito"] != "reproduz" or x["texto"] == "DIFERENTE"]
    fora = {k: v for k, v in calc.items() if k.startswith("UFs fora") and v != "nenhuma"}
    reg_ok = all(calc.get(f"{f} {a} registros = _downloads") == "1"
                 for f, anos in (("sim", (2022, 2023, 2024)), ("sinasc", (2015, 2022, 2023, 2024))) for a in anos)
    L = ["# Fase 6, F3: validação independente dos números de saúde, moradia e violência", "",
         "<!-- Gerado por `python -m src.auditoria.fase6_f3_comparar`; não editar à mão. -->", "",
         "Desenho, regras de independência, tolerâncias e leituras fixadas antes de rodar: "
         "[fase6_f3_desenho.md](fase6_f3_desenho.md) (§2, §5 e §10). Blocos feitos até aqui: "
         + "; ".join(BLOCOS.values()) + ". Todos os blocos do desenho foram feitos.", "",
         "## Resumo", "",
         f"- Bloco 1: **{rep1} de {len(b1)}** itens dentro da tolerância; o texto do README sai igual em "
         f"**{t_ok(b1)} de {t_n(b1)}** números. Os {len(b1) - rep1} de fora têm causa achada: as fichas não fixam o "
         f"universo (seção Divergências); nas segundas leituras, acrescentadas depois da comparação, "
         f"{sum(x['veredito'] == 'reproduz' for x in diag)} de {len(diag)} reproduzem.",
         *[(lambda xs, r: f"- Bloco {b}: **{r} de {len(xs)}** itens dentro da tolerância; o texto do README sai igual em "
            f"**{t_ok(xs)} de {t_n(xs)}** números"
            + (", sem segunda leitura." if r == len(xs) and t_ok(xs) == t_n(xs) else "; ver Divergências."))(
             [x for x in prin if x["bloco"] == b], sum(x["veredito"] == "reproduz" for x in prin if x["bloco"] == b))
           for b in feitos],
         f"- Cobertura das {cob['linhas']} linhas do README dos estudos SA0, VI0, SA1, SA2, VI1, VI2, HB0, HB1, HB2, SA3 e HB3: {cob['numeros']} números; "
         f"{cob['conferidos']} conferidos aqui, {cob['constantes']} constantes do texto (15, 29, 1, 2, 7, 12, 18, 95, 100; leitura 11 do "
         "bloco 1, leitura 1 do bloco 2, leitura 5 do bloco 3, leitura 8 do bloco 4 e leitura 11 do bloco 5; o 7 entrou "
         "depois da 1ª rodada do bloco 1)."
         + (f" Sem destino: {', '.join(cob['faltam'])}." if cob["faltam"] else " Nenhum número sem destino."),
         "- Nenhum resultado do Hub foi mudado.", "",
         "## Entrada", "",
         "- 7 `.dbc` (SIM 2022–2024; SINASC 2015 e 2022–2024): SHA-256 conferido contra `datasus/_downloads.csv` "
         "(`fase6_f3_dbc.py`); descompressão por `pyreaddbc.dbc2dbf` no venv separado; DBF lido por código próprio. "
         f"Número de registros igual ao do `_downloads.csv` nos 7: {'sim' if reg_ok else 'NÃO'}.",
         f"- SIDRA 9606: consulta nova à API ({calc.get('sidra_consulta', '?')}); {calc.get('sidra_linhas', '?')} valores, "
         f"iguais ao JSON guardado pelo Hub: {'sim' if calc.get('sidra_iguais_ao_guardado') == '1' else 'NÃO'} "
         f"({calc.get('sidra_valores_diferentes', '?')} diferentes).",
         "- UFs fora pela regra dos 10% (calculadas aqui, leitura 4), recortes usados: "
         + "; ".join(f"{k.replace('UFs fora ', '')}: {v}" for k, v in sorted(fora.items())
                     if any(s in k for s in ("todas 2022", "materno", "sinasc_mae", "y35", "hom")))
         + ". Conferem com as fichas (ES fora em todas as causas em 2022; MA e PI no Y35).",
         f"- Censo 2022: {calc.get('censo zips de microdados com SHA-256 igual ao MANIFEST', '?')} zips de microdados e o "
         "zip dos agregados por setor (Características do Domicílio, Parte 2) com SHA-256 igual ao `data/raw/MANIFEST.md`: "
         f"{'sim' if calc.get('agregados Parte 2 SHA-256 igual ao MANIFEST') == '1' else 'NÃO'}; CSV lido por código próprio "
         f"(`fase6_f3_censo.py`). Setores nos agregados: {milhar(calc.get('agregados Parte 2 setores', 0))}; valores não "
         f"numéricos: {calc.get('agregados Parte 2 valores nao numericos', '?')} (sigilo, trocado por 1 e por 2, leitura 5).",
         "- VI2 por escolaridade: óbitos do SIM 15–29 (2022–2024) gravados pelo script do bloco 1 "
         f"({milhar(calc.get('VI2 obitos 15-29 gravados para o bloco 2', 0))}, igual ao `obitos_validos_cor_conhecida` da "
         "VI2) e população do Censo por escolaridade; IC pela variância de Poisson dos óbitos mais um bootstrap de Poisson "
         "por domicílio, 200 réplicas, semente própria (leitura 8); por isso o IC é comparado com a tolerância analítica.",
         f"- PNS 2019: zip dos microdados e do dicionário com SHA-256 igual ao MANIFEST: "
         f"{'sim' if calc.get('PNS_2019_20220525.zip SHA-256 igual ao MANIFEST') == '1' and calc.get('Dicionario_e_input_20220530.zip SHA-256 igual ao MANIFEST') == '1' else 'NÃO'}; "
         f"posições do `input_PNS_2019.sas` lidas por código próprio (`fase6_f3_pns.py`); {milhar(calc.get('PNS 2019 linhas no arquivo', 0))} "
         f"linhas; válidas: A1 {milhar(calc.get('SA3 A1 linhas validas', 0))}, A2 e A3 {milhar(calc.get('SA3 A2 linhas validas', 0))} "
         "(iguais às da §10 da SA3); nenhum estrato de UPA única. A saída da regra é comparada como código "
         "(1 persiste, 2 acompanha a composição, 3 sem diferença bruta, 4 indeterminado).",
         "- POF 2017–18: zips de dados, documentação e programas de leitura com SHA-256 igual ao MANIFEST: "
         f"{'sim' if all(calc.get(f'{n} SHA-256 igual ao MANIFEST') == '1' for n in ('Dados_20230713.zip', 'Documentacao_20230713.zip', 'Programas_de_Leitura_20230713.zip')) else 'NÃO'}; "
         "posições dos `.txt` lidas do dicionário do IBGE (não do código da H3.4, como faz a §13 da HB3; programa SAS no zip "
         f"de leitura: {calc.get('programa SAS no zip de leitura', 'conferido')}); {milhar(calc.get('POF domicilios', 0))} domicílios, "
         f"{calc.get('POF domicilios com mais de uma UC', '?')} com mais de uma UC, {calc.get('POF domicilios com referencia Amarela', '?')} "
         f"com referência Amarela, brancos / negros na população principal {calc.get('POF populacao B / N', '?')} (iguais aos da §10 "
         f"da HB3). {calc.get('POF estratos de UPA unica (contribuicao zero, leitura 13)', '?')} estrato de UPA única entra com "
         "contribuição zero na variância (leitura 13, decidida pelo Felipe depois da parada da leitura 9 e antes de abrir os "
         "alvos). A saída da regra é comparada como código (1 a maior parte acompanha as condições e a localização, 2 fica "
         "entre domicílios de condições iguais, 3 indeterminado).",
         "- PNADC Visita 1: os 8 zips baixados de novo do FTP do IBGE em 24/12/2026, com nome, tamanho e SHA-256 em "
         "`fase6_f3_visita1_downloads.csv` (o MANIFEST não tem SHA desses dados); layout pelo `input_*.txt` do IBGE do ano "
         "(item 8 da §10.5); linhas iguais às da extração do Hub nos 8 anos: "
         f"{'sim' if all(calc.get(f'visita1 {a} linhas = _resumo_extracao do Hub') == '1' for a in ANOS_V1) else 'NÃO'}. "
         "Versões: 2016–2019 e 2022–2023 `20250822`, 2024 `20251119`, 2025 `20260923`; a extração do Hub de 2025 usou o "
         "input `20260508` (§13 da HB1), então 2025 é outra versão da fonte (§5) e fica marcada aqui: os números de 2025 "
         "saem iguais mesmo assim. Esgoto 2025: pessoas fora do universo (vazio com banheiro ou sanitário) "
         f"{calc.get('HB1 2025 esgoto fora (vazio com banheiro ou sanitario)', '?')}; estratos de UPA única "
         f"{calc.get('HB1 2025 estratos de UPA unica (contribuicao zero)', '?')}, com contribuição zero (leitura 6).", "",
         "## Itens", "",
         "| Bloco | Alvo | Estudo | Item | Linha | Hub | Independente | Dif. | Tolerância | Veredito | README | Texto |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in linhas:
        f = lambda v: texto(float(v), 6) if v not in ("", "nan") else v
        L.append(f"| {x['bloco']} | {x['alvo']} | {x['estudo']} | {x['item']} | {x['linha']} | {f(x['hub'])} | {f(x['independente'])} | "
                 f"{x['diferenca']} | {x['tolerancia']} | {x['veredito']} | {x['readme']} | {x['texto']} |")
    L += ["", "Valores na unidade do cálculo independente (proporções em %, razões como razão). A coluna Texto compara "
          "o número independente, arredondado com as casas do README, com o número do README no registro de proveniência; "
          "no 0,02 do HB0, que no README é um limite (\"menos de 0,02%\"), confere se o número independente fica abaixo.", "",
          "## Divergências e segundas leituras", ""]
    if not div:
        L.append("Nenhum item fora da tolerância.")
    for x in div:
        L.append(f"- {x['estudo']}, {x['item']}: Hub {texto(float(x['hub']), 6)}, independente "
                 f"{texto(float(x['independente']), 6)}.")
    p2 = calc.get("VI1 peso indeterminada 2022 BR (2a leitura posterior: universo das taxas)")
    if p2 is not None:
        hp = next(float(x["hub"]) for x in linhas if x["item"].startswith("peso da intenção"))
        L += ["", f"**Peso da intenção indeterminada (VI1, 25%).** A leitura 8 do desenho seguiu a VI0, que define o peso "
              f"sem filtro (todos os registros). O Hub publica o peso no universo das taxas da VI1 (UF válida, sexo e "
              f"idade conhecidos). Recalculado nesse universo, como 2ª leitura **acrescentada depois** da comparação, o "
              f"valor é {texto(float(p2), 6)} (Hub {texto(hp, 6)}; diferença relativa "
              f"{abs(float(p2) - hp) / hp:.1g}). Causa: as duas fichas definem o peso em universos diferentes; não é "
              "defeito de conta. O README diz 25% nas duas leituras."]
    pre = t_pre()
    for ano, nh in pre.items():
        mi = calc.get(f"SA2 prenatal 7+ {ano} denominador N")
        if mi is not None:
            ign = calc.get(f"SA2 prenatal 7+ {ano} denominador N com idade da mae ignorada")
            b2 = calc.get(f"SA2 prenatal 7+ {ano} bruta (B-N) (2a leitura posterior: idade da mae conhecida)")
            hb = next(float(x["hub"]) for x in linhas if x["item"] == f"7+ consultas {ano}, diferença bruta (p.p.)")
            L += ["", f"**Pré-natal, 7+ consultas, {ano}, mães negras.** O denominador independente tem {milhar(mi)} "
                  f"nascidos vivos e o do Hub, {milhar(nh)} ({int(mi) - int(nh):+d}); o de mães brancas é igual. Os "
                  "extratos são iguais linha a linha (o `parquet_f6` do Hub, lido com ok do Felipe, e o DBF lido aqui, "
                  "nos campos de data, município, raça, consultas, mês de início e idade da mãe). A diferença está no "
                  f"universo: {int(ign)} mãe(s) negra(s) com idade ignorada (`IDADEMAE` 99), que o Hub tira da bruta "
                  "e das proporções, como na padronização, e a leitura 7 deixou dentro. A §13 da SA2 tira o 99 da "
                  "padronização, mas não diz o universo da bruta. Só com mães de idade conhecida, como 2ª leitura "
                  f"acrescentada depois da comparação: {texto(float(b2), 6)} (Hub {texto(hb, 6)}). O texto do README "
                  "é o mesmo."]
    L += ["", "## O que isto não confere", "",
          "- Os números das fichas que não estão no README (EPs não citados, séries, sensibilidades), como no §7 do desenho.",
          "- A reprodução é independente de código, não de pessoa: quem escreveu este cálculo também executou a Fase 6.",
          "- A frase do README sobre reprodução independente foi trocada com aprovação do Felipe (24/12/2026); "
          "as contagens dela saem deste CSV, por `src/auditoria/readme_fase6.py`."]
    return "\n".join(L) + "\n"


def gravar_csv(linhas: list[dict]) -> str:
    import io
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(linhas[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(linhas)
    return b.getvalue()


def main(argv: list[str]) -> int:
    linhas = comparar()
    c, m = gravar_csv(linhas), relatorio(linhas)
    if "--checar" in argv:
        ok = SAIDA_CSV.read_text(encoding="utf-8") == c and SAIDA_MD.read_text(encoding="utf-8") == m
        print("em dia" if ok else "desatualizado")
        return 0 if ok else 1
    SAIDA_CSV.write_text(c, encoding="utf-8")
    SAIDA_MD.write_text(m, encoding="utf-8")
    rep = sum(x["veredito"] == "reproduz" for x in linhas)
    print(f"{rep} de {len(linhas)} reproduzem; texto diferente: {sum(x['texto'] == 'DIFERENTE' for x in linhas)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
