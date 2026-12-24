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
BLOCOS = {"datasus": "1 e 1b (DATASUS e população)"}
TOL = {"ponto": 1e-6, "analitico": 1e-3}


def _calc(bloco: str) -> dict[str, str]:
    p = AUD / f"fase6_f3_{bloco}_calculo.csv"
    return {r["chave"]: r["valor"] for r in csv.DictReader(open(p, encoding="utf-8"))} if p.exists() else {}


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
    vi2 = json.loads((AUD / "r8_f6_vi2_decisao.json").read_text(encoding="utf-8"))["controle"]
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
    }


# (alvo, estudo, descrição, chave no cálculo, chave do Hub, escala do Hub → unidade do cálculo, tipo, linha, texto, casas,
#  transformação para o texto do README)
PCT = lambda x: 100 * x
RAZ_PCT = lambda x: 100 * (x - 1)
ID = lambda x: x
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
    # diagnóstico: 2ª leituras acrescentadas DEPOIS da comparação (24/12/2026), fora da contagem principal
    ("diag", "VI1", "peso da indeterminada, universo das taxas (2ª leitura posterior)", "VI1 peso indeterminada 2022 BR (2a leitura posterior: universo das taxas)", "h_peso", ID, "ponto", None, None, None, None),
    ("diag", "SA2", "7+ consultas 2024, bruta, mães com idade conhecida (2ª leitura posterior)", "SA2 prenatal 7+ 2024 bruta (B-N) (2a leitura posterior: idade da mae conhecida)", "br7", PCT, "ponto", None, None, None, None),
    ("diag", "SA2", "7+ consultas 2015, bruta, mães com idade conhecida (2ª leitura posterior)", "SA2 prenatal 7+ 2015 bruta (B-N) (2a leitura posterior: idade da mae conhecida)", "br7_2015", PCT, "ponto", None, None, None, None),
]
# números das linhas do bloco 1 que são constantes do texto (leitura 11): não calculados
# "7" de "7 ou mais consultas" (L175) entrou depois da 1ª rodada: a leitura 11 não o listava
CONSTANTES = {"L167": ["1"], "L175": ["7"], "L168": ["15", "29"], "L174": ["1"], "L177": ["1"], "L194": ["95"], "L197": ["15", "29"],
              "L199": ["100"], "L201": ["15", "29"]}
# números de linhas do bloco 1 que dependem de outro bloco (VI2 por escolaridade usa a população do Censo: bloco 2)
OUTRO_BLOCO = {"L202": ["2,6", "2,1"], "L203": ["2,2", "3,2"], "L204": ["225", "4,8", "100", "86", "2,2"]}
ESTUDOS_BLOCO1 = {"SA0", "VI0", "SA1", "SA2", "VI1", "VI2"}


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
    calc = _calc("datasus")
    hub = _hub()
    reg = {r["id"]: r for r in csv.DictReader(open(REGISTRO, encoding="utf-8"))}
    out = []
    for alvo, est, desc, ck, hk, esc, tipo, linha, txt, casas, tr in ALVOS:
        h = float(esc(hub[hk]))
        i = float(calc[ck]) if ck in calc else float("nan")
        if tipo == "decisao":
            dif, tol, ok = abs(i - h), "igual", i == h
        else:
            dif = abs(i - h) / abs(h) if h else abs(i - h)
            tol = f"rel ≤ {TOL[tipo]:g}"
            ok = dif <= TOL[tipo]
        if txt is not None:
            t_ind = texto(tr(i), casas)
            no_reg = txt in reg[linha]["numeros"].split(" | ")
            txt_ok = (t_ind == txt) and no_reg
        else:
            t_ind, txt_ok = "", None
        out.append({"alvo": alvo, "estudo": est, "item": desc, "linha": linha or "", "hub": repr(h), "independente": repr(i),
                    "diferenca": f"{dif:.3g}", "tolerancia": tol, "veredito": "reproduz" if ok else "investigar",
                    "readme": txt or "", "texto_independente": t_ind,
                    "texto": "" if txt_ok is None else ("igual" if txt_ok else "DIFERENTE")})
    return out


def cobertura(linhas: list[dict]) -> dict:
    reg = [r for r in csv.DictReader(open(REGISTRO, encoding="utf-8"))
           if r["ficha"] and r["ficha"].split("/")[-2] in ESTUDOS_BLOCO1 and 166 <= int(r["id"][1:]) <= 204]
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
    calc = _calc("datasus")
    cob = cobertura(linhas)
    prin = [x for x in linhas if x["alvo"] != "diag"]
    diag = [x for x in linhas if x["alvo"] == "diag"]
    rep = sum(x["veredito"] == "reproduz" for x in prin)
    txt_ok = sum(x["texto"] == "igual" for x in linhas)
    txt_n = sum(x["texto"] != "" for x in linhas)
    div = [x for x in prin if x["veredito"] != "reproduz" or x["texto"] == "DIFERENTE"]
    fora = {k: v for k, v in calc.items() if k.startswith("UFs fora") and v != "nenhuma"}
    reg_ok = all(calc.get(f"{f} {a} registros = _downloads") == "1"
                 for f, anos in (("sim", (2022, 2023, 2024)), ("sinasc", (2015, 2022, 2023, 2024))) for a in anos)
    L = ["# Fase 6, F3: validação independente dos números de saúde, moradia e violência", "",
         "<!-- Gerado por `python -m src.auditoria.fase6_f3_comparar`; não editar à mão. -->", "",
         "Desenho, regras de independência, tolerâncias e leituras fixadas antes de rodar: "
         "[fase6_f3_desenho.md](fase6_f3_desenho.md) (§2, §5 e §10). Blocos feitos até aqui: "
         + "; ".join(BLOCOS.values()) + ". Os blocos 2 (Censo), 3 (PNADC Visita 1), 4 (PNS) e 5 (POF) ainda não "
         "foram feitos.", "",
         "## Resumo", "",
         f"- Bloco 1: **{rep} de {len(prin)}** itens dentro da tolerância; o texto do README sai igual em "
         f"**{txt_ok} de {txt_n}** números. Os {len(prin) - rep} de fora têm causa achada: as fichas não fixam o "
         f"universo (seção Divergências); nas segundas leituras, acrescentadas depois da comparação, "
         f"{sum(x['veredito'] == 'reproduz' for x in diag)} de {len(diag)} reproduzem.",
         f"- Cobertura das {cob['linhas']} linhas do README dos estudos SA0, VI0, SA1, SA2, VI1 e VI2: {cob['numeros']} números; "
         f"{cob['conferidos']} conferidos aqui, {cob['constantes']} constantes do texto (15, 29, 1, 7, 95, 100; leitura 11; o 7 entrou depois da 1ª rodada) e "
         f"{cob['outro_bloco']} da VI2 por escolaridade, que dependem da população do Censo (bloco 2)."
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
         + ". Conferem com as fichas (ES fora em todas as causas em 2022; MA e PI no Y35).", "",
         "## Itens", "",
         "| Alvo | Estudo | Item | Linha | Hub | Independente | Dif. | Tolerância | Veredito | README | Texto |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in linhas:
        f = lambda v: texto(float(v), 6) if v not in ("", "nan") else v
        L.append(f"| {x['alvo']} | {x['estudo']} | {x['item']} | {x['linha']} | {f(x['hub'])} | {f(x['independente'])} | "
                 f"{x['diferenca']} | {x['tolerancia']} | {x['veredito']} | {x['readme']} | {x['texto']} |")
    L += ["", "Valores na unidade do cálculo independente (proporções em %, razões como razão). A coluna Texto compara "
          "o número independente, arredondado com as casas do README, com o número do README no registro de proveniência.", "",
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
          "- Os blocos 2 a 5. A frase do README sobre reprodução independente só muda com aprovação, depois de todos."]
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
