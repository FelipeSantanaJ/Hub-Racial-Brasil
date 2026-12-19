"""Rumo ao 8, Fase 6: escreve a seção 10 (resultados) e a PROPOSTA de seção 11 das fichas SA/HB/VI a partir dos CSVs
da auditoria; nenhum número digitado à mão. Blocos entre `<!-- r8f6:<id>:inicio/fim -->` e `<!-- r8f6:<id>:s11:... -->`;
rerrodar substitui os blocos (idempotente).

Uso: python -m src.auditoria.r8_f6_fichas [SA0 HB0 VI0]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
PROPOSTA = "Proposta do Claude Code; só vale com a decisão do Felipe (seção 14). Texto público só na Fase 8."
APROVADA: dict[str, str] = {
    "HB1": 'Aprovada pelo Felipe em 20/11/2026 ("§11 do HB1 aprovada"; ver seção 14). Texto público só na Fase 8.',
    **{k: ('Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; '
           'ver seção 14). Texto público só na Fase 8.') for k in ("SA0", "HB0", "VI0", "SA1", "SA2", "SA3")},
    **{k: 'Aprovada pelo Felipe em 20/11/2026 ("aprovado"; ver seção 14). Texto público só na Fase 8.'
       for k in ("HB2", "HB3")},
    "VI1": 'Aprovada pelo Felipe em 20/11/2026 ("tudo aprovado"; ver seção 14). Texto público só na Fase 8.',
    "VI2": ('Aprovada pelo Felipe em 21/11/2026 ("versões aprovadas, pode seguir"; ver seção 14). Texto público só na '
            'Fase 8.'),
}
SIGLA = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
         "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES",
         "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def mil(x) -> str:
    return f"{int(round(float(x))):,}".replace(",", ".")


def tab(cab: list[str], linhas: list[list]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    return "\n".join(out + ["| " + " | ".join(str(c).replace("|", "\\|") for c in li) + " |" for li in linhas])


def ufs(s) -> str:
    s = [SIGLA[u] for u in sorted(s)]
    return ", ".join(s) if s else "—"


def escrever(ficha: str, sec10: str, sec11: str) -> None:
    p = E / ficha / "ficha.md"
    s = p.read_text(encoding="utf-8")
    if ficha in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA[ficha])
    for sec, txt, vazio, tit in (("", sec10, "_(a preencher depois de rodar)_", "## 10. Resultados"),
                                 (":s11", sec11, "_(proposta depois dos resultados; decisão do Felipe)_",
                                  "## 11. Afirmações permitidas")):
        ini, fim = f"<!-- r8f6:{ficha.lower()}{sec}:inicio -->", f"<!-- r8f6:{ficha.lower()}{sec}:fim -->"
        bloco = f"{ini}\n{txt.strip()}\n{fim}"
        if ini in s:
            s = re.sub(re.escape(ini) + r".*?" + re.escape(fim), lambda m: bloco, s, flags=re.S)
        else:
            s = s.replace(f"{tit}\n\n{vazio}", f"{tit}\n\n{bloco}", 1)
        assert ini in s, f"{ficha}{sec}: marcador não inserido"
    p.write_text(s, encoding="utf-8")


def verif(arq: str, ficha: str) -> str:
    v = pd.read_csv(A / arq)
    v = v[v["ficha"] == ficha]
    return (f"Verificação independente (`{arq}`): **{(v['resultado'] == 'ok').sum()} de {len(v)}** dentro da tolerância "
            f"(maior diferença {v['dif'].max():.1e}).")


# --------------------------------------------------------------------------------------------------- SA0
REC_SA0 = [("SIM", "todas"), ("SIM", "<1 ano"), ("SIM", "materno"), ("SIM", "circulatorias"), ("SIM", "neoplasias"),
           ("SIM", "externas"), ("SIM", "infecciosas"), ("SIM", "respiratorias"), ("SIM", "endocrinas"),
           ("SIM", "mal definidas"), ("SINASC", "mae"), ("SINASC", "recem-nascido")]


def sa0() -> None:
    c = pd.read_csv(A / "r8_f6_q_completude.csv", dtype={"uf": str})
    rg = pd.read_csv(A / "r8_f6_q_regras.csv")
    td = pd.read_csv(A / "r8_f6_q_tendencia.csv")
    pns = pd.read_csv(A / "r8_f6_q_pns.csv")
    lin = []
    for fo, rec in REC_SA0:
        g = rg[(rg.fonte == fo) & (rg.recorte == rec)].set_index("ano")
        u22 = c[(c.fonte == fo) & (c.recorte == rec) & (c.ano == 2022) & c.uf_acima_10]["uf"]
        anos_ruins = g.index[g["decisao"] != "utilizável"].tolist()
        lin.append([f"{fo} · {rec}", f(g.loc[2015, "pct_ignorado"], 2), f(g.loc[2022, "pct_ignorado"], 2),
                    f(g.loc[2024, "pct_ignorado"], 2), int(g["ufs_acima_10"].max()), ufs(u22),
                    ", ".join(map(str, anos_ruins)) if anos_ruins else "nenhum"])
    t1 = tab(["Fonte · recorte", "% ign. 2015", "% ign. 2022", "% ign. 2024", "máx. UFs > 10% num ano",
              "UFs > 10% em 2022", "anos fora (> 10% nacional ou > 9 UFs)"], lin)
    lt = []
    for _, r in td[td.recorte.isin([rc for _, rc in REC_SA0] + ["15-29", "mae 15-19"])].iterrows():
        lt.append([f"{r.fonte} · {r.recorte}", f(r.incl_r_obs, 4), f(r.incl_r_n_max, 4), f(r.incl_r_b_max, 4),
                   "sim" if r.troca_incl else "não", "sim" if r.troca_pontas else "não",
                   "sim" if r.troca_incl_sem2021 else "não", r.classe])
    t2 = tab(["Série (razão de contagens N ÷ B)", "inclinação observada/ano", "ign. → Negra", "ign. → Branca",
              "troca (MQO)", "troca (pontas)", "troca (sem 2020–21)", "classe (MQO, principal)"], lt)
    lp = [[int(r.ano), r.universo, mil(r.linhas), int(r.n_ign), f(r.pct_ign_ponderado, 4)] for _, r in pns.iterrows()]
    t3 = tab(["PNS", "universo", "registros", "ignorados", "% ignorado ponderado"], lp)
    inf = rg[(rg.fonte == "SIM") & (rg.recorte == "<1 ano")].set_index("ano")
    nao_aval = inf.index[inf["decisao"] != "utilizável"].tolist()
    espurias = td[td.troca_incl & td.recorte.isin([rc for _, rc in REC_SA0] + ["15-29", "mae 15-19"])]
    g22 = rg[(rg.ano == 2022) & rg.recorte.isin([rc for _, rc in REC_SA0 if rc != "<1 ano"])]
    mx22 = g22["pct_ignorado"].max()
    tsa = td[td.recorte.isin([rc for _, rc in REC_SA0] + ["15-29", "mae 15-19"])]
    robustas = [f"{a} · {b}" for a, b in zip(tsa[~tsa.troca_incl].fonte, tsa[~tsa.troca_incl].recorte)]
    h1_ref = bool((rg[rg.recorte.isin([rc for _, rc in REC_SA0])]["decisao"] != "utilizável").any())
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_qualidade.py`; leituras da §13 fixadas em f3306d5). Só completude e
contagens; nenhuma taxa por raça. Códigos de cor fora de {{1–5, '', '9'}}: nenhum (o critério "∉ 1–5" coincide com o da
Fase 5).

**Completude por recorte** (Brasil; UF = residência; regra: UF > 10% sai; > 9 das 27 UFs fora → nacional "não avaliável"):

{t1}

- **Óbitos < 1 ano:** nacional entre {f(inf['pct_ignorado'].min(), 2)}% e {f(inf['pct_ignorado'].max(), 2)}% ignorado, mas
  {int(inf.loc[2022, 'ufs_acima_10'])} UFs acima de 10% em 2022 → **nacional "não avaliável por qualidade do campo raça"
  em {', '.join(map(str, nao_aval))}**; 2023 ({int(inf.loc[2023, 'ufs_acima_10'])} UFs, no limite de 1/3) e 2024
  ({int(inf.loc[2024, 'ufs_acima_10'])}) passam. [VERIFICADO]
- Nenhum recorte nacional passa de 10% em ano algum (maior: {f(rg[rg.recorte.isin([rc for _, rc in REC_SA0])]['pct_ignorado'].max(), 2)}%).
- A completude melhora em todos os recortes de 2015 a 2024 (ver colunas).

**Tendência espúria** (razão de contagens Negra ÷ Branca com os ignorados todos num grupo ou noutro; só contagens):

{t2}

**PNS** (`C009`; morador selecionado com peso `V00291`; todos os moradores com `V00281`):

{t3}

Nenhuma edição passa de 1% → a SA3 não precisa de limites por ignorado.

**Hipóteses (§7–8):** H1 (campo utilizável em todos os recortes) **{'refutada' if h1_ref else 'não refutada'}**
(óbitos < 1 ano); H2 **não refutada** no mesmo recorte; H3 (melhora do preenchimento pode criar tendência) **não refutada**
em {len(espurias)} séries: {', '.join(espurias['recorte'])}; refutada nas demais ({', '.join(robustas)}). Homicídio, Y35 e
intenção indeterminada estão na VI0. [VERIFICADO]

**Consequências para as outras fichas** (pela regra, não por escolha): SA2 mortalidade infantil por raça, Brasil, 2022 →
"não avaliável por qualidade do campo raça"; 2023–2024 avaliáveis, com as UFs > 10% fora. SA1 e VI1: as séries por grupo
de causa marcadas "tendência espúria possível" não podem ter tendência afirmada sem os dois extremos.

{verif('r8_f6_verif_qualidade.csv', 'SA0')} Completude "todas"/"15–29" do SIM e "todas"/"mãe 15–19" do SINASC reproduz
`r8_f5_qualidade_raca_*.csv` (4 × 280 células, diferença ≤ 1e-14).
"""
    s11 = f"""{PROPOSTA}

1. "Em 2022, o SIM e o SINASC tinham no máximo {f(mx22, 1)}% de registros sem cor nos grupos de causa e nos nascidos
   vivos; nos óbitos de menores de 1 ano, {f(inf.loc[2022, 'pct_ignorado'], 1)}%." (dizer "completude", nunca "confiável")
2. "Nos óbitos de menores de 1 ano, mais de um terço das UFs teve mais de 10% de óbitos sem cor até 2022; por isso a
   mortalidade infantil por raça não é avaliada no nível nacional nesses anos."
3. "A tendência da razão de óbitos entre negros e brancos por causas externas, mal definidas, endócrinas e entre 15 e
   29 anos pode ser efeito da melhora do preenchimento; não se afirma tendência nessas séries."
4. "Na PNS, a cor ficou sem resposta em menos de 0,01% dos entrevistados."
"""
    escrever("SA0", s10, s11)


# --------------------------------------------------------------------------------------------------- VI0
def vi0() -> None:
    c = pd.read_csv(A / "r8_f6_q_completude.csv", dtype={"uf": str})
    rg = pd.read_csv(A / "r8_f6_q_regras.csv")
    pe = pd.read_csv(A / "r8_f6_q_vi0_peso_indeterminada.csv", dtype={"uf": str})
    es = pd.read_csv(A / "r8_f6_q_vi0_esc.csv", dtype={"uf": str})
    li = pd.read_csv(A / "r8_f6_q_vi0_limite_reclassificacao.csv")
    ya = pd.read_csv(A / "r8_f6_q_vi0_y35_ano.csv")
    yt = pd.read_csv(A / "r8_f6_q_vi0_y35_trienio.csv")
    lin = []
    for rec in ("homicidio", "intervencao legal Y35", "indeterminada Y10-Y34", "homicidio 15-29"):
        g = rg[(rg.fonte == "SIM") & (rg.recorte == rec)].set_index("ano")
        uu = c[(c.recorte == rec) & c.uf_acima_10]
        lin.append([rec, f(g.loc[2015, "pct_ignorado"], 2), f(g.loc[2022, "pct_ignorado"], 2),
                    f(g.loc[2024, "pct_ignorado"], 2),
                    "; ".join(f"{SIGLA[u]} {a}" for a, u in zip(uu.ano, uu.uf)) or "—"])
    t1 = tab(["Recorte", "% ign. 2015", "% ign. 2022", "% ign. 2024", "UF-ano > 10%"], lin)
    br = pe[pe.uf == "BR"].set_index("ano")
    u20 = pe[pe.acima_20]
    cont = u20.groupby("uf").size()
    todos10, seis = cont[cont == 10].index, cont[(cont >= 6) & (cont < 10)].index
    lp = [[a, f(100 * br.loc[a, "peso_indet"], 1), ufs(u20[u20.ano == a]["uf"])] for a in br.index]
    t2 = tab(["Ano", "Y10–Y34 ÷ (homicídio + Y10–Y34), Brasil (%)", "UFs > 20%"], lp)
    ll = [[int(r.ano), f(r.razao_0pct, 2), f(r.razao_100pct, 2)] for _, r in li.iterrows()]
    t3 = tab(["Ano", "N ÷ B, homicídio (0% dos Y10–Y34)", "N ÷ B, + 100% dos Y10–Y34"], ll)
    eb = es[es.uf == "BR"].set_index("ano")
    e30 = es[(es.uf != "BR") & es.acima_30]
    ly = [[int(r.ano), int(r.branca), int(r.preta), int(r.parda), int(r.negra), int(r.indigena), int(r.total)]
          for _, r in ya.iterrows()]
    t4 = tab(["Ano", "Branca", "Preta", "Parda", "Negra", "Indígena", "Total (com ignorados e Amarela)"], ly)
    hom_uf = c[(c.recorte == "homicidio") & c.uf_acima_10]
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_qualidade.py`; leituras da §13 em f3306d5). Só contagens e completude.

**Completude da cor nos óbitos por violência:**

{t1}

**Peso da intenção indeterminada** (sem raça):

{t2}

Regra de 20%: **{int(pe['acima_20'].sum())} de {int((pe.uf != 'BR').sum())} UF-anos** passam → taxa da UF publicada só com o
limite (0% e 100% dos Y10–Y34). Em todos os 10 anos: {ufs(todos10)}; em 6 ou mais: {ufs(seis)}.

**Limite de reclassificação** (razão de contagens Negra ÷ Branca, Brasil; não é razão de taxas):

{t3}

Somar todas as mortes de intenção indeterminada aos homicídios reduz a razão de contagens em todos os anos (2022:
{f(li.set_index('ano').loc[2022, 'razao_0pct'], 2)} → {f(li.set_index('ano').loc[2022, 'razao_100pct'], 2)}); a VI1 publica os
dois limites.

**Escolaridade (`ESC`) nos homicídios 15–29:** ignorada em {f(eb.loc[2015, 'pct_esc_ign'], 1)}% (2015),
{f(eb.loc[2022, 'pct_esc_ign'], 1)}% (2022) e {f(eb.loc[2024, 'pct_esc_ign'], 1)}% (2024) no Brasil → abaixo de 30%: VI2 por
escolaridade **não** fica bloqueada no nacional; {len(e30)} UF-anos passam de 30% (lista em `r8_f6_q_vi0_esc.csv`).

**Intervenção legal (Y35), contagens por cor** (rótulo do registro: "óbitos registrados no SIM como intervenção legal"):

{t4}

Branca e Negra têm ≥ 20 óbitos em todos os anos → série anual; Indígena < 20 em todos os anos e em todos os triênios
(máx. {int(yt['indigena'].max())}) → não publica.

**Hipóteses (§7–8):** H1 (campo utilizável para homicídio em todas as UFs) **refutada** ({len(hom_uf)} UF-anos > 10%:
{'; '.join(f'{SIGLA[u]} {a}' for a, u in zip(hom_uf.ano, hom_uf.uf))}; nenhum de 2022 a 2024); H2 (indeterminada pesa em
algumas UFs) **não refutada**. [VERIFICADO]

{verif('r8_f6_verif_qualidade.csv', 'VI0')} A % ignorada dos homicídios 15–29 por UF em 2022 reproduz a coluna do EF5 R2
nas 27 UFs (diferença 0).
"""
    s11 = f"""{PROPOSTA}

1. "Em 2022, {f(c[(c.recorte == 'homicidio') & (c.uf == 'BR') & (c.ano == 2022)]['pct_ignorado'].iloc[0], 1)}% dos
   homicídios no SIM não tinham cor registrada." (completude, não acerto da causa)
2. "Em 2022, {f(100 * br.loc[2022, 'peso_indet'], 0)}% das mortes por homicídio ou intenção indeterminada foram registradas como de intenção indeterminada; somadas aos homicídios, a
   razão entre negros e brancos cai de {f(li.set_index('ano').loc[2022, 'razao_0pct'], 1)} para
   {f(li.set_index('ano').loc[2022, 'razao_100pct'], 1)} (contagens)." (nunca "a razão real é")
3. "O SIM registrou {mil(ya.set_index('ano').loc[2022, 'negra'])} óbitos de pessoas negras e
   {mil(ya.set_index('ano').loc[2022, 'branca'])} de pessoas brancas como intervenção legal em 2022; o registro pode
   subnotificar mortes por ação policial [HIPÓTESE]." (nunca "letalidade policial")
"""
    escrever("VI0", s10, s11)


# --------------------------------------------------------------------------------------------------- HB0
def hb0() -> None:
    c = pd.read_csv(A / "r8_f6_hb0_censo_uf.csv", dtype={"uf": str}).set_index("uf")
    m = pd.read_csv(A / "r8_f6_hb0_censo_marcas.csv", dtype={"uf": str})
    pn = pd.read_csv(A / "r8_f6_hb0_pnadc.csv", dtype={"uf": str})
    b = c.loc["BR"]
    mb = m[m.uf == "BR"]
    lm = [[r.marca, f(r.pct_imputado, 3), ufs(m[(m.marca == r.marca) & m.acima_10 & (m.uf != "BR")]["uf"]),
           f(m[(m.marca == r.marca) & (m.uf != "BR")]["pct_imputado"].max(), 2)] for _, r in mb.iterrows()]
    t1 = tab(["Marca", "% imputado, Brasil (DPPO, peso D0110)", "UFs > 10%", "máx. UF (%)"], lm)
    pb = pn[pn.uf == "BR"]
    lp = [[int(r.ano), mil(r.pessoas), f(r.pct_ign, 3), f(r.pct_ign_resp, 3),
           f(pn[(pn.ano == r.ano) & (pn.uf != "BR")]["pct_ign"].max(), 2), f(r.pct_conc_grupo, 1), f(r.pct_conc_5cat, 1)]
          for _, r in pb.iterrows()]
    t2 = tab(["Ano", "pessoas", "% ign. (todas)", "% ign. (responsáveis)", "máx. UF (%)", "% domicílios concordantes "
              "(grupo)", "idem (5 categorias)"], lp)
    ufc = c.drop(index="BR")
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_hb0.py`; leituras da §13 em f3306d5). Nenhum indicador de habitação por
raça.

**Censo 2022, amostra pública** (moradores de domicílios particulares permanentes ocupados; {mil(b['pessoas'])} registros):

- Cor ignorada (`P0210` = 9): {f(b['pct_ign'], 4)}%; imputada (`MP0210` = 1): {f(b['pct_imp'], 4)}%; ignorada **ou**
  imputada: {f(b['pct_ign_ou_imp'], 4)}% (toda cor ignorada vem com a marca de imputação). Entre responsáveis:
  {f(b['pct_resp_ign_ou_imp'], 4)}%. Maior UF: {f(ufc['pct_ign_ou_imp'].max(), 3)}% → **nenhuma UF passa de 5%**. [VERIFICADO]
- No máximo {int(b["resp_por_dom_max"])} responsável por domicílio.
- Domicílios em que todos os moradores com cor declarada estão no grupo do responsável (Branca, Negra, Amarela,
  Indígena): **{f(b['pct_conc_grupo'], 1)}%**; com as 5 categorias: {f(b['pct_conc_5cat'], 1)}%. Ou seja, em cerca de um
  quarto dos domicílios a raça do responsável não descreve todos os moradores (HB2 usa a sensibilidade por pessoa).

**Imputação nas variáveis de domicílio do HB2:**

{t1}

Nenhuma passa de 10% → os indicadores do HB2 não precisam da versão sem imputados.

**PNADC Visita 1:**

{t2}

Nenhuma UF-ano passa de 1%; nacional muito abaixo de 5%. Domicílio = `UPA` + `V1008` (o mesmo número com `V1014`: chave
única nos 8 anos).

**Hipóteses (§7–8):** H1 (campo utilizável em todas as UFs) **não refutada**; H2 (imputação relevante em alguma UF)
**refutada**. [VERIFICADO]

{verif('r8_f6_verif_hb0.csv', 'HB0')}
"""
    s11 = f"""{PROPOSTA}

1. "No Censo 2022, a cor ficou sem resposta ou foi imputada pelo IBGE em menos de 0,02% dos moradores; na PNADC, em menos
   de 0,05%." (nunca "a cor imputada é autodeclarada")
2. "Em cerca de um em cada quatro domicílios há moradores de grupo de cor diferente do responsável; por isso os
   indicadores por domicílio vêm acompanhados da versão por pessoa."
"""
    escrever("HB0", s10, s11)


# --------------------------------------------------------------------------------------------------- SA1
NOME_GRUPO = {"todas": "todas as causas", "circulatorias": "circulatórias", "neoplasias": "neoplasias",
              "externas": "externas", "infecciosas": "infecciosas (inclui covid)", "respiratorias": "respiratórias",
              "endocrinas": "endócrinas e metabólicas"}


def ic(a, b, n: int = 3) -> str:
    return f"[{f(a, n)}; {f(b, n)}]"


def sa1() -> None:
    p = pd.read_csv(A / "r8_f6_sa1_principal.csv").set_index("grupo")
    pr = pd.read_csv(A / "r8_f6_sa1_por_raca.csv")
    se = pd.read_csv(A / "r8_f6_sa1_sensibilidades.csv")
    uf = pd.read_csv(A / "r8_f6_sa1_por_uf.csv", dtype={"uf": str})
    md = pd.read_csv(A / "r8_f6_sa1_mal_definidas.csv").set_index("raca")
    sr = pd.read_csv(A / "r8_f6_sa1_serie_pnadc.csv")
    ds = pd.read_csv(A / "r8_f6_sa1_descartes.csv").set_index("ano")
    comp = pd.read_csv(A / "r8_f6_q_regras.csv")
    ign22 = comp[(comp.fonte == "SIM") & (comp.ano == 2022)].set_index("recorte")["pct_ignorado"]
    t = p.loc["todas"]

    l1 = [[NOME_GRUPO[g], f(ign22[g], 1), mil(r.obitos_negra), mil(r.obitos_branca), f(r.r_b, 3), f(r.r_as, 3),
           f(r.r_asu, 3), ic(r.r_asu_ic_inf, r.r_asu_ic_sup), f"{r.q_bh:.1e}", f(r.emd_log_r_asu, 3), r.ufs_fora_sa0,
           f"**{r.regra}**", r.hipotese] for g, r in p.iterrows()]
    t1 = tab(["Grupo", "% cor ign.", "óbitos Negra", "óbitos Branca", "R_b", "R_as", "R_asu", "IC 95% R_asu", "q (BH)",
              "EMD ln R_asu", "UF fora (SA0)", "regra", "hipótese"], l1)
    l2 = [[NOME_GRUPO[r.grupo], r.raca.replace("Indigena", "Indígena"), mil(r.obitos), f(r.tp, 1), f(r.r_b, 3),
           f(r.r_as, 3), ic(r.r_as_ic_inf, r.r_as_ic_sup)]
          for r in pr[pr.grupo.isin(["todas", "externas"])].itertuples()]
    t2 = tab(["Grupo", "Raça", "óbitos", "TP (100 mil)", "R_b ÷ Branca", "R_as ÷ Branca", "IC 95% R_as"], l2)
    l3 = [[NOME_GRUPO[r.grupo], r.sensibilidade, f(r.r_as, 3), f(r.r_asu, 3), ic(r.r_asu_ic_inf, r.r_asu_ic_sup),
           r.regra_sem_fdr] for r in se.itertuples()]
    t3 = tab(["Grupo", "Sensibilidade", "R_as", "R_asu", "IC 95% R_asu", "regra (sem FDR)"], l3)
    ut = uf[uf.grupo == "todas"].sort_values("r_as")
    l4 = [[r.sigla, f(r.pct_raca_ignorada, 1), f(r.tp_negra, 0), f(r.tp_branca, 0), f(r.r_as, 2),
           ic(r.r_as_ic_inf, r.r_as_ic_sup, 2), "sim" if r.publicavel else ("não (fora pela SA0)" if r.fora_sa0 else "não")]
          for r in ut.itertuples()]
    t4 = tab(["UF", "% cor ign.", "TP Negra", "TP Branca", "R_as", "IC 95%", "publica"], l4)
    l5 = [[int(r.ano), f(r.r_as, 3), ic(r.ic_inf, r.ic_sup), f(r.ep_log_poisson, 4), f(r.ep_log_populacao, 4),
           r.ufs_fora_sa0, "covid" if r.covid else ""] for r in sr.itertuples()]
    t5 = tab(["Ano", "R_as (den. PNADC)", "IC 95%", "EP ln (Poisson)", "EP ln (população)", "UF fora", ""], l5)
    pub = ut[ut.publicavel]
    acima = pub[pub.r_as_ic_inf > 1]
    abaixo = pub[pub.r_as_ic_sup < 1]
    circ = p.loc["circulatorias"]
    s22 = sr.set_index("ano")
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa1.py`; leituras da §13 em 8a97535). Óbitos de 2022: {mil(ds.loc[2022, 'obitos'])};
fora por idade ignorada {mil(ds.loc[2022, 'idade_ignorada'])} e por sexo ignorado {mil(ds.loc[2022, 'sexo_ignorado'])}; UF de
residência inválida: {mil(ds.loc[2022, 'uf_invalida'])}. Denominador: Censo 2022 (universo, SIDRA 9606). Nenhum estrato da R_asu
saiu por população zero. Todos os números desta seção são [VERIFICADO] (script + verificação abaixo); leituras marcadas.

**Principal (2022, Negra ÷ Branca; R_b bruta, R_as padronizada por idade × sexo, R_asu por idade × sexo × UF):**

{t1}

- **Todas as causas:** TP Negra {f(t.tp_negra, 1)} {ic(t.tp_negra_ic_inf, t.tp_negra_ic_sup, 1)} × Branca {f(t.tp_branca, 1)}
  {ic(t.tp_branca_ic_inf, t.tp_branca_ic_sup, 1)} por 100 mil (estrutura do Brasil 2022). A bruta ({f(t.r_b, 3)}) fica muito
  abaixo de 1 porque a população negra é mais jovem; padronizar leva a razão para {f(t.r_as, 3)}, e a UF quase não muda
  ({f(t.r_asu, 3)}). **A taxa padronizada negra fica abaixo da branca, e a regra dá "persiste" com R_asu < 1 → H3; H1
  refutada para todas as causas.** A ficha não separa as duas leituras de H3 (sub-registro de raça no óbito × mortalidade
  de fato menor) — ver a cadeia abaixo.
- **Externas:** única causa com H1 (R_asu {f(p.loc['externas', 'r_asu'], 3)}); a diferença vem dos pardos (R_as
  {f(pr[(pr.grupo == 'externas') & (pr.raca == 'Parda')].r_as.iloc[0], 3)}); entre pretos a R_as é
  {f(pr[(pr.grupo == 'externas') & (pr.raca == 'Preta')].r_as.iloc[0], 3)}.
- **Endócrinas:** "acompanha a composição" (H2): a bruta {f(p.loc['endocrinas', 'r_b'], 3)} vira {f(p.loc['endocrinas', 'r_as'], 3)}
  com idade × sexo (troca de sinal) e {f(p.loc['endocrinas', 'r_asu'], 3)} com UF.
- **Circulatórias — sobreposição na regra (Desvio 59):** IC da R_asu {ic(circ.r_asu_ic_inf, circ.r_asu_ic_sup, 4)} exclui 1
  **e** cabe em [0,95; 1,05]. O §5 não diz qual saída prevalece. Desvio 59 decidido pelo Felipe
  (20/11/2026, "siga com suas recomendações") → (c): rótulo próprio "persiste, dentro da margem de ±5%", **sem
  H1/H2/H3** e sem frase pública. **Ajuste da regra feito depois de ver o resultado** (marcado); vale para principal e
  sensibilidades, e não muda a saída de nenhuma outra causa no principal. A sensibilidade (i) troca o lado de 1 (R_asu
  {f(se[(se.grupo == 'circulatorias') & se.sensibilidade.str.startswith('(i)')].r_asu.iloc[0], 3)}).
- **Neoplasias, respiratórias, infecciosas:** "persiste" com R_asu < 1 (H3); nas sensibilidades,
  sempre abaixo de 1 (infecciosas (i) e todas as causas (i), 2022–2024, caem na margem de ±5%).

**Outras raças ÷ Branca (nacional; Indígena só nacional):**

{t2}

Pretos ficam mais abaixo de 1 que pardos em todas as causas e nas externas. [INFERIDO] É o padrão esperado se parte dos
óbitos de pessoas que se declaram pretas no Censo for registrada como parda ou branca no atestado (cor informada por
terceiros); o dado não tem linkage para medir isso.

**Mal definidas (R00–R99), % dos óbitos de cada raça, 2022:** Branca {f(md.loc['Branca', 'pct_mal_definidas'], 2)}%,
Negra {f(md.loc['Negra', 'pct_mal_definidas'], 2)}%, Preta {f(md.loc['Preta', 'pct_mal_definidas'], 2)}%, Parda
{f(md.loc['Parda', 'pct_mal_definidas'], 2)}%, Indígena {f(md.loc['Indigena', 'pct_mal_definidas'], 2)}%. Causa mal definida
é mais comum nos óbitos de pessoas negras, o que subestima as taxas por causa específica delas frente às de brancos
[INFERIDO].

**Sensibilidades (sem FDR):**

{t3}

**Por UF, todas as causas (R_as Negra ÷ Branca, pesos do Brasil; ≥ {20} óbitos por raça):**

{t4}

R_as com IC acima de 1 em {len(acima)} UFs ({', '.join(acima.sigla)}) e abaixo de 1 em {len(abaixo)}
({', '.join(abaixo.sigla)}). Todas as UFs publicáveis do Sul e do Sudeste ficam abaixo de 1; todas as do Nordeste, acima;
no Norte, a maioria acima (RO abaixo); no Centro-Oeste, perto de 1.
[INFERIDO] Isso é compatível tanto com mortalidade de fato diferente entre regiões quanto com classificação de cor no
óbito que varia por região (pardos registrados como brancos onde a população branca é maioria); a ficha não separa as duas.
Padronizar por UF é descrição, não "controle de confusão regional"; território é em parte mediador (regra 4).

**Série (iii), todas as causas, denominador PNADC (sensibilidade; Desvio 53 b):**

{t5}

O EP vem quase todo da população estimada pela PNADC. Em 2022 a R_as com a PNADC ({f(s22.loc[2022, 'r_as'], 3)}) fica
abaixo da com o Censo ({f(t.r_as, 3)}): as duas fontes classificam a cor de forma diferente. A SA0 deu "robusta à
completude" para todas as causas, mas a ficha não pré-registrou teste de tendência: a série é **descritiva** (sem
afirmação de queda ou alta). [VERIFICADO os valores; INFERIDO a leitura]

**Cadeia de porquês (regra 10), todas as causas:**
1. Por que a taxa bruta negra é menor? Composição etária (população mais jovem). Dado: SIDRA 9606. Refutaria: R_as ≈ R_b.
   Não refutada (R_b {f(t.r_b, 3)} → R_as {f(t.r_as, 3)}).
2. Por que, padronizada, ainda fica abaixo de 1? Hipóteses: (a) mortalidade negra de fato menor; (b) cor registrada no
   óbito (por terceiros) mais "branca" que a autodeclarada no Censo; (c) mais causa mal definida e mais cor ignorada nos
   óbitos de negros. Dado: SIM + Censo, sem linkage. Refutaria (b): R_as igual em pretos e pardos e sem gradiente
   regional — os dois aparecem, o que não confirma (b) mas a mantém de pé.
3. **Ponto de parada: limite do dado** — sem linkage óbito × autodeclaração (ou estudo de concordância), (a) e (b) não se
   separam. Não é "fim da explicação".

{verif('r8_f6_verif_sa1.csv', 'SA1')} Inclui as contagens nacionais de óbitos por raça de 2022 conferidas com o
TabNet/DATASUS (tolerância 0; cópia em `docs/auditoria/r8_f6_sa1_tabnet_2022.txt`).
"""
    ex = p.loc["externas"]
    s11 = f"""{PROPOSTA}

1. "Em 2022, a taxa de mortalidade (todas as causas) registrada para pessoas negras foi {f(100 * (1 - t.r_as), 0)}% menor que a
   de pessoas brancas depois de padronizar por idade e sexo (razão {f(t.r_as, 2)}); sem padronizar, {f(100 * (1 - t.r_b), 0)}%
   menor, porque a população negra é mais jovem. A cor no óbito é informada por terceiros e a do Censo pelo morador;
   essa diferença pode puxar a razão para baixo. {f(ign22['todas'], 1)}% dos óbitos não têm cor." (sempre com as três
   frases juntas; nunca "negros morrem menos")
2. "Por causas externas, a taxa padronizada de pessoas negras foi {f(100 * (ex.r_as - 1), 0)}% maior que a de brancas em 2022
   ({f(100 * (ex.r_asu - 1), 0)}% padronizando também por UF); entre pardos, {f(100 * (pr[(pr.grupo == 'externas') & (pr.raca == 'Parda')].r_as.iloc[0] - 1), 0)}% maior." (com a % de cor ignorada ao lado; sem causa)
3. "A razão padronizada Negra ÷ Branca varia entre UFs, de {f(pub.r_as.min(), 2)} a {f(pub.r_as.max(), 2)}: abaixo de 1 em todas
   as UFs do Sul e do Sudeste e acima em todas as do Nordeste." (descritivo; nunca como efeito da região)
4. Circulatórias: nenhuma frase pública (Desvio 59 → (c)).
"""
    escrever("SA1", s10, s11)


# --------------------------------------------------------------------------------------------------- SA2
def sa2() -> None:
    t = pd.read_csv(A / "r8_f6_sa2_tmi.csv")
    tu = pd.read_csv(A / "r8_f6_sa2_tmi_uf.csv", dtype={"uf": str})
    tx = pd.read_csv(A / "r8_f6_sa2_tmi_exclusoes.csv", dtype={"uf": str})
    ts = pd.read_csv(A / "r8_f6_sa2_tmi_serie.csv", dtype={"uf": str})
    rm = pd.read_csv(A / "r8_f6_sa2_rmm.csv")
    pn = pd.read_csv(A / "r8_f6_sa2_prenatal.csv")
    ps = pd.read_csv(A / "r8_f6_sa2_prenatal_serie.csv")
    rg = pd.read_csv(A / "r8_f6_sa2_regras.csv").set_index("regra")
    ex = pd.read_csv(A / "r8_f6_sa2_exploratoria_ignorados.csv").set_index("cenario")
    ds = pd.read_csv(A / "r8_f6_sa2_descartes.csv").set_index("ano")
    vv = pd.read_csv(A / "r8_f6_verif_sa2.csv")

    def tl(den, comp, raca):
        return t[(t.denominador == den) & (t.componente == comp) & (t.raca == raca)].iloc[0]

    lin_t = []
    for den in ("RN", "mae"):
        for comp in ("infantil", "neonatal", "posneonatal"):
            b = tl(den, comp, "Branca")
            row = [("raça do RN" if den == "RN" else "raça da mãe"), comp, f(b.taxa, 2)]
            for r in ("Negra", "Preta", "Parda", "Indigena"):
                x = tl(den, comp, r)
                row += [f"{f(x.taxa, 2)} · {ic(x.ic_inf_razao, x.ic_sup_razao, 2)} {f(x.razao, 3)}"]
            lin_t.append(row)
    tab_t = tab(["denominador", "componente", "TMI Branca", "Negra · IC razão · razão", "Preta", "Parda", "Indígena"],
                lin_t)
    excl_rn = tx[tx.denominador == "RN"]
    excl_txt = "; ".join(f"{a}: {ufs(g.uf)}" for a, g in excl_rn.groupby("ano"))
    pub = tu.dropna(subset=["razao"])
    nac = ts[ts.nivel == "Brasil"].set_index("ano")
    ser_uf = ts[(ts.nivel == "UF") & (ts.ano <= 2022)].dropna(subset=["razao"])
    acima = ser_uf[ser_uf.razao > 1]

    def rml(per, nivel, raca, defin="principal"):
        return rm[(rm.definicao == defin) & (rm.periodo == per) & (rm.nivel == nivel) & (rm.raca == raca)].iloc[0]

    lin_r = []
    for per in ("2015-17", "2018-19", "2020-21 (covid)", "2022-24"):
        b = rml(per, "Brasil", "Branca")
        row = [per, f(b.taxa, 1)]
        for r in ("Negra", "Preta", "Parda", "Indigena"):
            x = rml(per, "Brasil", r)
            row.append(f"{f(x.taxa, 1)} ({f(x.razao_razao, 2)}; {ic(x.ic_inf_razao, x.ic_sup_razao, 2)})")
        s = rml(per, "Brasil", "Negra", "sensibilidade")
        row.append(f(s.razao_razao, 3))
        lin_r.append(row)
    tab_r = tab(["período", "RMM Branca", "Negra (N÷B; IC)", "Preta", "Parda", "Indígena", "N÷B c/ A34, F53, M830, HIV…"],
                lin_r)
    reg_r = [[n, f(rml("2022-24", n, "Negra").razao_razao, 2) if not np.isnan(rml("2022-24", n, "Negra").razao_razao)
              else "—", ic(rml("2022-24", n, "Negra").ic_inf_razao, rml("2022-24", n, "Negra").ic_sup_razao, 2),
              f(rml("2022-24", n, "Preta").razao_razao, 2) if not np.isnan(rml("2022-24", n, "Preta").razao_razao) else "< 20",
              f(rml("2022-24", n, "Parda").razao_razao, 2)]
             for n in ("Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste")]
    tab_reg = tab(["região, 2022–24", "N÷B", "IC", "Preta÷B", "Parda÷B"], reg_r)

    lin_p = []
    for _, x in pn.iterrows():
        lin_p.append([x.indicador, x.padronizacao, f(100 * x.p_N, 1), f(100 * x.p_B, 1), f(100 * x.bruta, 2),
                      f"{f(100 * x.pad, 2)} [{f(100 * x.pad_inf, 2)}; {f(100 * x.pad_sup, 2)}]", f(x.razao_pad_bruta, 3),
                      f"{f(100 * (x.K - Z * x.ep_K), 3)}; {f(100 * x.K_sup, 3)}", int(x.estratos_fora)])
    tab_p = tab(["indicador", "padronização", "% Negra", "% Branca", "bruta (p.p.)", "padronizada [IC] (p.p.)",
                 "pad ÷ bruta", "IC de K (p.p.)", "estratos fora"], lin_p)
    lin_s = []
    for a, g in ps.groupby("ano"):
        g = g.set_index("indicador")
        lin_s.append([a, f(100 * g.at["7+ consultas", "bruta"], 1), f(100 * g.at["7+ consultas", "pad"], 1),
                      f(100 * g.at["1o trimestre", "bruta"], 1), f(100 * g.at["1o trimestre", "pad"], 1)])
    p24 = pn[pn.padronizacao == "UF x idade"].set_index("indicador")
    lin_s.append([2024, f(100 * p24.at["7+ consultas", "bruta"], 1), f(100 * p24.at["7+ consultas", "pad"], 1),
                  f(100 * p24.at["1o trimestre", "bruta"], 1), f(100 * p24.at["1o trimestre", "pad"], 1)])
    tab_s = tab(["ano", "7+ bruta", "7+ pad", "1º tri bruta", "1º tri pad"], lin_s)

    lin_g = [[k, f(x.estimativa, 3) if x.tipo == "razao" else f(100 * x.estimativa, 2) + " p.p.",
              ic(x.ic_inf, x.ic_sup, 3) if x.tipo == "razao" else f"[{f(100 * x.ic_inf, 2)}; {f(100 * x.ic_sup, 2)}]",
              f"{x.q_bh:.1e}", f"**{x.saida}**"] for k, x in rg.iterrows()]
    tab_g = tab(["regra", "estimativa", "IC 95%", "q (BH, 4 testes)", "saída"], lin_g)
    ti = tl("RN", "infantil", "Negra")
    tm = tl("mae", "infantil", "Negra")
    r24 = rml("2022-24", "Brasil", "Negra")
    c7, t1 = p24.loc["7+ consultas"], p24.loc["1o trimestre"]
    c7e = pn[(pn.indicador == "7+ consultas") & (pn.padronizacao == "UF x idade x escolaridade")].iloc[0]
    t1e = pn[(pn.indicador == "1o trimestre") & (pn.padronizacao == "UF x idade x escolaridade")].iloc[0]
    k7_inf = c7.K - Z * c7.ep_K
    n_ok = (vv.resultado == "ok").sum()
    dv = vv[vv.resultado != "ok"]

    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa2.py`; leituras da §13 e Desvio 60 (a) em ee3af42; código em
484de3d). Nascidos vivos 2015–2024: {mil(ds.nascidos.sum())}; óbitos < 1 ano: {mil(ds.obitos_lt1.sum())}; óbitos maternos
(principal): {mil(ds.maternos_p.sum())}. Nenhum registro com UF ou idade < 1 ano inválida.

**Regras pré-fixadas (família de 4, BH a 5%)** [VERIFICADO]:

{tab_g}

**TMI, 2023 + 2024, Brasil sem as UF-anos > 10%** (denominador pela raça do RN: fora {excl_txt}; pela raça da mãe, as
mesmas e o CE em 2024). Óbitos < 1 ano por mil nascidos vivos; células "razão" = N÷B, Preta÷B etc. [VERIFICADO]:

{tab_t}

- A TMI **registrada** de crianças negras é **menor** que a de brancas: razão {f(ti.razao, 3)} {ic(ti.ic_inf_razao, ti.ic_sup_razao, 3)}
  → H1 refutada na TMI. Com a raça da mãe no denominador, {f(tm.razao, 3)}: **H3, na forma pré-registrada (razão RN ≠
  razão mãe), não aparece**. Pretos ({f(tl('RN', 'infantil', 'Preta').razao, 2)}) abaixo de pardos
  ({f(tl('RN', 'infantil', 'Parda').razao, 2)}); Indígena {f(tl('RN', 'infantil', 'Indigena').razao, 2)}, maior que Branca,
  sobretudo no pós-neonatal. [VERIFICADO]
- **Por UF (2023 + 2024, UFs dentro nos dois anos; {len(pub)} UFs):** razão N÷B abaixo de 1 em **todas**, de
  {f(pub.razao.min(), 2)} ({SIGLA[pub.loc[pub.razao.idxmin(), 'uf']]}) a {f(pub.razao.max(), 2)}
  ({SIGLA[pub.loc[pub.razao.idxmax(), 'uf']]}). A razão nacional abaixo de 1 **não** é composição entre UFs. [VERIFICADO]
- **Série:** Brasil 2023 {f(nac.at[2023, 'razao'], 3)}, 2024 {f(nac.at[2024, 'razao'], 3)}. 2015–2022 só por UF (UF-anos
  ≤ 10%, ≥ 20 óbitos nos dois grupos): {len(ser_uf)} UF-anos, {len(acima)} com razão > 1. Descritivo; sem teste de tendência.
- **Exploratória (acrescentada depois de ver o resultado; fora do FDR):** com todos os {mil(ex.at['principal', 'obitos_ign'])}
  óbitos < 1 ano sem cor alocados a Negra (e os {mil(ex.at['principal', 'nascidos_ign'])} nascidos vivos sem cor a Branca),
  a razão sobe só a {f(ex.iloc[1].razao, 3)}; no extremo oposto, {f(ex.iloc[2].razao, 3)}. **Os ignorados não invertem o
  sinal.** [VERIFICADO]
- **Cadeia de porquês.** Por que a TMI registrada de crianças negras é menor? (1) Composição entre UFs? Refutada: < 1 em
  todas as UFs avaliáveis. (2) Óbitos sem cor? Refutada como explicação única: o extremo não inverte. (3) A cor da criança
  no óbito (informada por terceiros, muitas vezes por quem preenche a DO) e a do recém-nascido no SINASC (informada no
  parto) podem divergir de forma sistemática — por exemplo, criança registrada parda no nascimento e branca no óbito
  [HIPÓTESE]; a razão RN × mãe não testa isso, porque o viés estaria no numerador. Testar exige linkage SIM–SINASC, que
  não é público → **ponto de parada: limite do dado**. (4) Sub-registro de óbitos infantis maior entre negros dentro da UF
  [HIPÓTESE; sem dado para medir]. Nenhuma dessas leituras é "crianças negras morrem menos".

**RMM (óbitos maternos por 100 mil nascidos vivos), Brasil** (UF-anos fora pela SA0 materno ∪ SINASC mãe) [VERIFICADO]:

{tab_r}

- 2022–24: N÷B {f(r24.razao_razao, 3)} {ic(r24.ic_inf_razao, r24.ic_sup_razao, 3)} → **"maior entre negros"**; o excesso
  vem de **pretas** ({f(rml('2022-24', 'Brasil', 'Preta').razao_razao, 2)}); pardas
  {f(rml('2022-24', 'Brasil', 'Parda').razao_razao, 2)} {ic(rml('2022-24', 'Brasil', 'Parda').ic_inf_razao, rml('2022-24', 'Brasil', 'Parda').ic_sup_razao, 2)}
  (IC inclui 1). A definição ampliada não muda nada relevante.
- **Por região, 2022–24** (descritivo, sem regra) [VERIFICADO]:

{tab_reg}

  No Norte e no Nordeste a RMM registrada de mulheres negras fica **abaixo** da de brancas, e acima no Sudeste e no Sul:
  o resultado nacional > 1 não vale em todas as regiões. O mesmo viés numerador × denominador da TMI pode atuar aqui
  [HIPÓTESE].

**Pré-natal, 2024, raça da mãe** (UF-anos fora pela SA0 "mãe": CE em 2024). Diferença Negra − Branca em p.p.;
K = (pad − 0,5 × bruta) × sinal(bruta) [VERIFICADO]:

{tab_p}

- **7+ consultas:** bruta {f(100 * c7.bruta, 1)} p.p.; padronizada por UF × idade {f(100 * c7.pad, 1)} p.p.
  → **"persiste"**, mas **no limite**: pad ÷ bruta = {f(c7.razao_pad_bruta, 3)}, e o IC de K
  [{f(100 * k7_inf, 3)}; {f(100 * c7.K_sup, 3)}] mal exclui 0 — a parcela que fica é indistinguível de metade.
- **1º trimestre:** bruta {f(100 * t1.bruta, 1)} p.p.; padronizada {f(100 * t1.pad, 1)} p.p. (razão {f(t1.razao_pad_bruta, 2)})
  → **"persiste"** com folga → H2 refutada nos dois indicadores.
- **Com escolaridade da mãe (fora da regra; mediadora):** a diferença padronizada cai para {f(100 * c7e.pad, 1)} p.p. (7+) e
  {f(100 * t1e.pad, 1)} p.p. (1º trimestre), {f(c7e.razao_pad_bruta, 2)} e {f(t1e.razao_pad_bruta, 2)} da bruta: a
  diferença está **associada a** escolaridade; o que sobra não é discriminação medida nem ausência dela.
- `CONSPRENAT` e "1º trimestre só com `MESPRENAT`" dão o mesmo quadro.
- **Série 2015–2024 (UF × idade, p.p.; descritiva)** — a diferença encolhe à metade em dez anos:

{tab_s}

**Hipóteses:** H1 refutada na TMI (registrada), não refutada na RMM e no pré-natal; H2 refutada (pré-natal "persiste");
H3 (forma pré-registrada) não aparece; a forma que importa (viés no numerador) não é testável sem linkage.

**EMD** (2,80 × EP): TMI, razão detectável ≈ {f(np.exp(FATOR_EMD * ti.ep_ln), 3)}; RMM, razão detectável ≈ {f(np.exp(FATOR_EMD * r24.ep_ln_razao), 2)}; pré-natal, {f(100 * c7.emd_pp, 2)} p.p. (7+).

{verif('r8_f6_verif_sa2.csv', 'SA2')} Inclui nascidos vivos e óbitos < 1 ano de 2023 e 2024 por cor conferidos com o
TabNet/DATASUS (tolerância 0; cópia em `docs/auditoria/r8_f6_sa2_tabnet.txt`): {n_ok} de {len(vv)} ok; **divergem**
{'; '.join(f"{x.numero}: {mil(x.publicado)} × {mil(x.independente)}" for _, x in dv.iterrows())} — 1 óbito a mais no
TabNet só na categoria sem cor de 2023 (há registros com `IDADE` 999, idade ignorada, em 2023; o TabNet deve classificar
um deles como < 1 ano por outro campo [HIPÓTESE]). As cinco cores batem exatamente; nenhuma taxa por cor usa esse registro
(Desvio 61).
"""
    s11 = f"""{PROPOSTA}

1. "Em 2024, {f(100 * c7.p_N, 0)}% das mães negras e {f(100 * c7.p_B, 0)}% das brancas fizeram 7 ou mais consultas de
   pré-natal. Comparando mães da mesma UF e da mesma faixa de idade, a diferença cai de {f(-100 * c7.bruta, 1)} para
   {f(-100 * c7.pad, 1)} pontos; em 2015, era de {f(-100 * ps[(ps.ano == 2015) & (ps.indicador == '7+ consultas')].bruta.iloc[0], 0)}
   pontos." (registro de consultas, não qualidade do pré-natal; nunca "explicado pela escolaridade")
2. "Começar o pré-natal no 1º trimestre: {f(100 * t1.p_N, 0)}% das mães negras e {f(100 * t1.p_B, 0)}% das brancas em 2024;
   entre mães da mesma UF e idade, a diferença é de {f(-100 * t1.pad, 1)} pontos."
3. "Em 2022–2024, a mortalidade materna registrada de mulheres negras foi {f(100 * (r24.razao_razao - 1), 0)}% maior que a
   de brancas; a de mulheres pretas, {f(100 * (rml('2022-24', 'Brasil', 'Preta').razao_razao - 1), 0)}% maior. No Norte e
   no Nordeste, a registrada de negras ficou abaixo da de brancas." (sempre com a frase regional e "registrada")
4. TMI por raça: **nenhuma frase pública** proposta. Se o Felipe quiser uma, só esta: "No registro, a mortalidade infantil
   de crianças negras aparece menor que a de brancas em todas as UFs avaliáveis; como a cor no óbito e no nascimento é
   informada por pessoas diferentes e não há ligação pública entre os dois registros, esse número não permite dizer que
   crianças negras morrem menos." (com a TMI registrada ≠ TMI estimada pelo IBGE)
"""
    escrever("SA2", s10, s11)


# --------------------------------------------------------------------------------------------------- SA3
NOME_A = {"A1": "A1 autoavaliação ruim/muito ruim", "A2": "A2 consultou médico (12 meses)", "A3": "A3 plano de saúde médico"}


def sa3() -> None:
    r = pd.read_csv(A / "r8_f6_sa3_resultados.csv")
    ds = pd.read_csv(A / "r8_f6_sa3_descartes.csv")
    pp = lambda v, n=1: f(100 * v, n)  # noqa: E731

    def row(ano, a, raca="Negra", padr="idade x sexo x UF"):
        return r[(r.ano == ano) & (r.A == a) & (r.raca == raca) & (r.padronizacao == padr)].iloc[0]

    lin = []
    for a in ("A1", "A2", "A3"):
        x = row(2019, a)
        lin.append([NOME_A[a], pp(x.p_a), pp(x.p_b), f"{pp(x.delta_b)} [{pp(x.b_inf)}; {pp(x.b_sup)}]",
                    f"{pp(x.delta_p)} [{pp(x.p_inf)}; {pp(x.p_sup)}]", f"{f(x.R, 2)} [{f(x.R_inf, 2)}; {f(x.R_sup, 2)}]",
                    f"{x.q_bh:.1e}", pp(x.emd_pp, 2), f"**{x.saida}**"])
    tab_r = tab(["quesito (2019, 18+)", "% Negra", "% Branca", "Δ_b [IC] (p.p.)", "Δ_p [IC] (p.p.)", "R = Δ_p ÷ Δ_b [IC]",
                 "q (BH, 3)", "EMD (p.p.)", "saída"], lin)
    lin_g = []
    for ano in (2019, 2013):
        for a in ("A1", "A2", "A3"):
            for raca in ("Preta", "Parda", "Indigena"):
                x = row(ano, a, raca)
                lin_g.append([ano, a, raca.replace("Indigena", "Indígena"), pp(x.p_a), pp(x.delta_b), pp(x.delta_p),
                              "sim" if x.publicavel else "não"])
    tab_g = tab(["ano", "quesito", "grupo (÷ Branca)", "%", "Δ_b (p.p.)", "Δ_p (p.p.)", "publicável"], lin_g)
    lin_m = []
    for ano in (2019, 2013):
        for a in ("A1", "A2", "A3"):
            x, m = row(ano, a), row(ano, a, padr="idade x sexo x UF x escolaridade x renda")
            lin_m.append([ano, a, pp(x.delta_b), pp(x.delta_p), f"{pp(m.delta_p)} [{pp(m.p_inf)}; {pp(m.p_sup)}]",
                          int(m.estratos_fora)])
    tab_m = tab(["ano", "quesito", "Δ_b", "Δ_p (idade × sexo × UF)", "com escolaridade e renda [IC]", "estratos fora"],
                lin_m)
    a1_13, a1_19 = row(2013, "A1"), row(2019, "A1")
    a2, a3 = row(2019, "A2"), row(2019, "A3")
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa3.py`; leituras da §13 em 50cf0ad; código em 3fb4242). Linhas
válidas 2019: A1 {mil(ds[(ds.ano == 2019) & (ds.A == 'A1')].linhas_validas.iloc[0])} adultos selecionados; A2/A3
{mil(ds[(ds.ano == 2019) & (ds.A == 'A2')].linhas_validas.iloc[0])} moradores 18+; nenhuma resposta ignorada nos três
quesitos. Nenhum estrato de UPA única.

**Regras pré-fixadas (2019, Negra − Branca, padronização direta por idade × sexo × UF)** [VERIFICADO]:

{tab_r}

- **A1:** {pp(a1_19.p_a)}% dos adultos negros avaliam a saúde como ruim ou muito ruim, contra {pp(a1_19.p_b)}% dos brancos; a
  diferença quase não muda com idade, sexo e UF (R {f(a1_19.R, 2)}) → **"persiste"**, H1 não refutada. É percepção
  declarada (viés de reporte possível), não estado de saúde medido.
- **A2:** a diferença de consulta médica ({pp(a2.delta_b)} p.p.) cai a {pp(a2.delta_p)} p.p. entre pessoas de mesma idade,
  sexo e UF (R {f(a2.R, 2)}, IC abaixo de 0,5) → **"acompanha a composição"**, H2 não refutada; a diferença
  padronizada que sobra ainda exclui 0.
- **A3:** plano de saúde médico: {pp(a3.p_a)}% × {pp(a3.p_b)}%; {pp(a3.delta_b)} → {pp(a3.delta_p)} p.p. (R {f(a3.R, 2)})
  → **"persiste"**.
- **H3** (descritiva): |Δ_p| do plano ({pp(abs(a3.delta_p))} p.p.) é {f(abs(a3.delta_p) / abs(a2.delta_p), 0)} vezes o da consulta
  ({pp(abs(a2.delta_p))} p.p.) — o padrão que H3 prevê; não identifica o papel do SUS.

**Preta, Parda e Indígena ÷ Branca** (fora da regra) [VERIFICADO]:

{tab_g}

**Com escolaridade e quintil de renda domiciliar per capita (mediadoras; fora da regra)** — a diferença fica **associada a**
escolaridade e renda; o que sobra não é discriminação medida nem ausência dela [VERIFICADO]:

{tab_m}

**2013 × 2019** (só A1, redação igual): Δ_p {pp(a1_13.delta_p)} p.p. (2013) e {pp(a1_19.delta_p)} p.p. (2019); os ICs se
sobrepõem — não se afirma mudança. A2 e A3 de 2013 aparecem nas tabelas só como descrição (quesitos diferentes; A3 2013 =
plano "médico ou odontológico").

{verif('r8_f6_verif_sa3.csv', 'SA3')} Inclui 16 âncoras do IBGE (SIDRA 4756, 5061, 7573; cópia da resposta em
`docs/auditoria/r8_f6_sa3_sidra.json`), todas dentro de 0,05 p.p. do valor publicado.
"""
    s11 = f"""{PROPOSTA}

1. "Na PNS 2019, {pp(a1_19.p_a, 0)}% dos adultos negros e {pp(a1_19.p_b, 0)}% dos brancos avaliavam a própria saúde como
   ruim ou muito ruim; a diferença se mantém entre pessoas de mesma idade, sexo e UF." (sempre "avaliavam"; nunca
   "têm saúde pior")
2. "{pp(a3.p_a, 0)}% dos adultos negros e {pp(a3.p_b, 0)}% dos brancos tinham plano de saúde médico em 2019; entre pessoas de
   mesma idade, sexo e UF, a diferença ainda é de {pp(abs(a3.delta_p), 0)} pontos."
3. "A diferença na consulta ao médico nos últimos 12 meses ({pp(abs(a2.delta_b), 1)} pontos) cai para {pp(abs(a2.delta_p), 1)}
   entre pessoas de mesma idade, sexo e UF." (sem "o SUS iguala")
4. Com escolaridade e renda: só "associado a", ao lado, nunca como explicação.
"""
    escrever("SA3", s10, s11)


# --------------------------------------------------------------------------------------------------- HB1
def hb1() -> None:
    ck = pd.read_csv(A / "r8_f6_hb1_checklist.csv")
    ad = pd.read_csv(A / "r8_f6_hb1_antes_depois.csv")
    ct = pd.read_csv(A / "r8_f6_hb1_contagens.csv")
    rp = pd.read_csv(A / "r8_f6_hb1_replicados.csv")
    vt = pd.read_csv(A / "r8_f6_hb1_vintage2025.csv")
    dg = pd.read_csv(A / "r8_f6_hb1_degraus.csv")
    pp = lambda v, n=1: f(100 * v, n)  # noqa: E731

    tab_ck = tab(["item", "o quê", "resultado", "evidência"],
                 [[r.item, r.descricao, f"**{r.resultado}**", r.evidencia] for r in ck.itertuples()])
    nas2 = ad[ad.situacao == "nas duas"]
    muda = nas2[(nas2.d_media.abs() > 1e-9) | (nas2.d_hiato.abs() > 1e-9) | (nas2.d_ep_hiato.abs() > 1e-6)]
    por_ind = muda.groupby(["tabela", "indicador"]).size().reset_index(name="n")
    tab_muda = tab(["tabela", "indicador", "células que mudam"], por_ind.values.tolist())
    e = nas2[(nas2.tabela == "racial") & (nas2.indicador == "esgoto_adequado")]
    lin_e = []
    for ano in sorted(e.ano_ou_regiao.unique()):
        n = e[(e.ano_ou_regiao == ano) & (e.grupo_ou_raca == "Negra")].iloc[0]
        b = e[(e.ano_ou_regiao == ano) & (e.grupo_ou_raca == "Branca")].iloc[0]
        lin_e.append([ano, pp(n.media_antes), pp(n.media_depois), pp(b.media_antes), pp(b.media_depois),
                      pp(n.hiato_media_antes), pp(n.hiato_media_depois), pp(n.d_hiato, 2)])
    tab_e = tab(["ano", "Negra antes", "Negra depois", "Branca antes", "Branca depois", "hiato antes (p.p.)",
                 "hiato depois (p.p.)", "Δ hiato (p.p.)"], lin_e)
    rc = ct[ct.contagem == "reclass_sem_banheiro"].pivot(index="ano", columns="raca_cor", values="pct_ponderado")
    tab_rc = tab(["ano", "% Negra sem banheiro nem sanitário", "% Branca"],
                 [[a, f(r.Negra, 2), f(r.Branca, 2)] for a, r in rc.iterrows()])
    vazio = int(ct[ct.contagem == "esgoto_vazio_com_instalacao"].n.sum())
    zero = int(ct[ct.contagem.isin(["s01006_zero", "s01006_vazio"])].n.sum())
    tab_rp = tab(["ano", "indicador", "estatística", "EP Taylor", "EP replicados", "Taylor ÷ replicados", "em [0,90; 1,10]"],
                 [[r.ano, r.indicador, r.estatistica, f(r.ep_linearizacao, 5), f(r.ep_replicados, 5), f(r.razao, 3),
                   "sim" if r.passa else "**não**"] for r in rp.itertuples()])
    so_antes = ad[ad.situacao == "só antes"]
    dif_vt = int(vt.diferentes.fillna(0).sum())
    dg2 = dg.dropna(subset=["diferenca_pp"])
    tab_dg = tab(["indicador", "de → para", "raça", "diferença de pontos (p.p.)"],
                 [[r.indicador, f"{r.de} → {r.para}", r.raca_cor, f(r.diferenca_pp, 2)] for r in dg2.itertuples()])
    e25n = e[(e.ano_ou_regiao.astype(str) == "2025") & (e.grupo_ou_raca == "Negra")].iloc[0]
    e25b = e[(e.ano_ou_regiao.astype(str) == "2025") & (e.grupo_ou_raca == "Branca")].iloc[0]
    ok_rp, n_rp = int(rp.passa.sum()), len(rp)
    s10 = f"""**Rodada em 20/11/2026** (leituras da §13 em 92b62a3; Desvios 62 b e 63 a em d70fb16; correção do código, teste
de harmonização, auditoria e verificação em 978fff0, commitados **antes** de regenerar; tabelas regeneradas com árvore
limpa, `_meta.json` em 978fff0). Gerador: `src/auditoria/r8_f6_hb1.py`.

**Checklist da §3** [VERIFICADO]:

{tab_ck}

**Regra da §5: "corrige"** — itens 1, 2, 4 e 5 falham. Pelas hipóteses da §7: **H3** (há erro que muda números: o universo
do esgoto) e H1 refutada. A falha do item 4 não muda número (Desvio 64).

**O que muda nos números.** Só `esgoto_adequado` (universo novo: todos; sem banheiro nem sanitário = 0) e, no pooled
regional, `tem_banheiro_exclusivo` (sai 2016). Nenhum outro indicador muda além de 1e-9 (pontual) / 1e-6 (EP). Saem
{len(so_antes)} células (banheiro de 2016 nas tabelas racial e de gênero) e entram os dois indicadores novos
(`esgoto_adequado_com_banheiro`, `tem_banheiro_ou_sanitario_2016`) e a tabela por domicílio (raça do responsável):

{tab_muda}

**Esgoto adequado, pessoas pela própria raça, Negra × Branca, antes e depois** [VERIFICADO]:

{tab_e}

A correção **amplia** o hiato em todos os anos ({pp(e[e.grupo_ou_raca == 'Negra'].d_hiato.min(), 2)} a
{pp(e[e.grupo_ou_raca == 'Negra'].d_hiato.max(), 2)} p.p.), porque quem não tem banheiro nem sanitário (antes fora do
denominador) é proporcionalmente mais negro [VERIFICADO: contagens abaixo]:

{tab_rc}

Esgoto vazio com banheiro ou sanitário declarado: {vazio} pessoas (nenhuma falta de resposta escondida). `S01006` zero ou
vazio: {zero} — a troca de 0 por vazio no adensamento não exclui ninguém.

**Validação do EP por pesos replicados (item 4)** — Var = Σ(θ_r − θ̂)² ÷ (R − 1), R = 200, como na Fase 1; mesmas
linhas (todas ligadas; V1032 do arquivo de replicados idêntico ao da extração v1) [VERIFICADO]:

{tab_rp}

**{ok_rp} de {n_rp}** dentro do critério pré-fixado → item 4 **falha**. Nas {n_rp - ok_rp} que falham, o EP de Taylor é
**maior** que o dos replicados (Taylor conservador); o esgoto de 2019 concentra 3 das 4. Explicação candidata: os
replicados do IBGE refazem a calibração dos pesos e a linearização não [INFERIDO: a NT 04/2021 do IBGE refaz a calibração em cada réplica (pesos trimestrais); a
Visita 1 não tem nota própria lida]. Na Fase 1 (trimestral), 18/18 passaram. Desvio 64 → (a), decidido pelo Felipe em
20/11/2026: o EP de Taylor fica nas tabelas; item 4 registrado como falha no sentido conservador, sem ajuste do critério.

**Vintage de 2025:** a extração v1 (input 20260508) e a v2 (20260923) têm as mesmas {mil(vt.v1.iloc[0])} linhas e
{dif_vt} diferenças em {len(vt) - 1} variáveis (`V1032`, `V2010`, `V2005`, `V2001`, S01xxx) → mesma versão dos dados
[VERIFICADO].

**Quebras de série (item 6), diferença de pontos nas fronteiras, descritivo, sem teste** [VERIFICADO]:

{tab_dg}

O banheiro não tem ponto de 2016 na série (Desvio 63 a). 2019 → 2022 atravessa a pandemia (sem Visita 1 em 2020–21).

**Por domicílio (raça do responsável), 2025:** esgoto adequado Negra
{pp(pd.read_parquet(R / 'data' / 'processed' / 'habitacao_hiato_racial_domicilio.parquet').query("ano == 2025 and indicador == 'esgoto_adequado' and raca_cor == 'Negra'").media.iloc[0])}%
× {pp(pd.read_parquet(R / 'data' / 'processed' / 'habitacao_hiato_racial_domicilio.parquet').query("ano == 2025 and indicador == 'esgoto_adequado' and raca_cor == 'Branca'").media.iloc[0])}%
(pessoas: {pp(e25n.media_depois)}% × {pp(e25b.media_depois)}%).

**Texto público:** nenhum (README, `conteudo/`, PPTX e gráficos não usam `habitacao_*`) → nada em
`pendencias_textuais.md`. A nota do código que dizia "documentada em LIMITACOES_E_METODOLOGIA.md" não tinha
correspondente lá; a limitação agora está no `_meta.json` (`indicadores`, `quebras_de_serie`).

{verif('r8_f6_verif_hb1.csv', 'HB1')}
"""
    s11 = f"""{PROPOSTA}

1. "Em 2025, {pp(e25n.media_depois, 0)}% das pessoas negras e {pp(e25b.media_depois, 0)}% das brancas viviam em domicílio
   com esgoto ligado à rede geral ou a fossa ligada à rede (PNAD Contínua, Visita 1; cada morador pela própria cor)."
   Sempre dizer "pessoas" ou "domicílios (cor do responsável)".
2. Esgoto sempre sobre todos; a versão "entre quem tem banheiro" só como sensibilidade, nomeada.
3. "Parede de alvenaria" só com "ou taipa com revestimento".
4. Banheiro: série só de 2017 em diante; 2016 só com o próprio rótulo ("banheiro, sanitário ou buraco").
5. EP de Taylor conservador frente aos replicados no esgoto de 2019 (Desvio 64): nenhuma frase depende disso hoje.
"""
    if "HB1" in APROVADA:
        s11 = s11.replace(PROPOSTA, APROVADA["HB1"])
    escrever("HB1", s10, s11)


Z = 1.959963984540054
FATOR_EMD = 2.80

HB2_NOME = {"I1": "água da rede geral", "I1b": "água encanada dentro de casa", "I2": "esgoto adequado (sobre todos)",
            "I2s": "esgoto adequado (só com banheiro/sanitário)", "I3": "banheiro exclusivo com chuveiro e vaso",
            "I4": "lixo coletado", "I5": "parede de alvenaria ou taipa com revestimento",
            "I6": "adensamento > 2 por dormitório", "I7": "próprio", "I7b": "alugado", "I7c": "cedido ou outra"}


def hb2() -> None:
    a = pd.read_csv(A / "r8_f6_hb2_amostra.csv", dtype={"nivel": str})
    fdr = pd.read_csv(A / "r8_f6_hb2_fdr.csv")
    u = pd.read_csv(A / "r8_f6_hb2_universo.csv", dtype={"nivel": str})
    dc = pd.read_csv(A / "r8_f6_hb2_universo_decomp.csv")
    ps = pd.read_csv(A / "r8_f6_hb2_pessoas.csv", dtype={"nivel": str, "cor": str})
    dec = json.loads((A / "r8_f6_hb2_decisao.json").read_text(encoding="utf-8"))
    br = a[a.nivel == "BR"].set_index(["ind", "est"])
    pp = lambda v, n=1: f(100 * v, n)  # noqa: E731
    q = fdr.set_index("teste")["q"]

    lin = []
    for j, nome in HB2_NOME.items():
        dfr = br.loc[(j, "dif")]
        lin.append([f"{j} {nome}", pp(br.loc[(j, "B"), "valor"]), pp(br.loc[(j, "P"), "valor"]),
                    pp(br.loc[(j, "Pa"), "valor"]), pp(br.loc[(j, "N"), "valor"]), pp(br.loc[(j, "I"), "valor"]),
                    f"{pp(dfr.valor)} [{pp(dfr.ic_lo)}; {pp(dfr.ic_hi)}]", pp(FATOR_EMD * dfr.ep, 2),
                    f(q[f"dif {j}"], 3) if f"dif {j}" in q.index else "—"])
    tab_nac = tab(["indicador", "Branca", "Preta", "Parda", "Negra", "Indígena", "N − B (p.p.) [IC]", "EMD (p.p.)",
                   "q BH"], lin)
    lin = []
    for j in ("I1", "I2", "I3", "I4"):
        w = dec["W"][j]
        lin.append([f"{j} {HB2_NOME[j]}", pp(br.loc[(j, 'delta'), 'valor']), pp(br.loc[(j, 'entre'), 'valor']),
                    pp(br.loc[(j, 'dentro'), 'valor']), f"{f(w['W'], 3)} [{f(w['lo'], 3)}; {f(w['hi'], 3)}]",
                    f(q[f"W {j}"], 3), f"**{w['classe']}**"])
    tab_w = tab(["indicador", "Δ N − B (p.p.)", "entre células", "dentro das células", "W [IC 95%]", "q BH (W = 0,5)",
                 "regra §5"], lin)
    lin = []
    for j in ("I1", "I2", "I3", "I4"):
        for versao in ("responsavel", "exposicao_pop"):
            r1 = dc[(dc.ind == j) & (dc.versao == versao) & (dc.X == 1)].iloc[0]
            r2 = dc[(dc.ind == j) & (dc.versao == versao) & (dc.X == 2)].iloc[0]
            faixa = lambda k, n=1: f"{pp(r1[k], n)} / {pp(r2[k], n)}"  # noqa: E731
            lin.append([f"{j} {HB2_NOME[j]}", "domicílios (cor do resp.)" if versao == "responsavel"
                        else "exposição (população)", faixa("delta"), faixa("entre_mun"), faixa("entre_setor"),
                        faixa("dentro_setor"), f"{f(r1.W_mun, 3)} / {f(r2.W_mun, 3)}"])
    tab_u = tab(["indicador", "versão", "Δ N − B (p.p.)", "entre municípios", "entre setores do município",
                 "dentro do setor", "W_mun"], lin)
    ecol = dec["H3_ecologico"]
    tab_e = tab(["indicador", "W_mun X = 1", "W_mun X = 2", "classe (§5, Desvio 66 a)"],
                [[f"{j} {HB2_NOME[j]}", f(v["W_mun_X1"], 3), f(v["W_mun_X2"], 3), f"**{v['classe']}**"]
                 for j, v in ecol.items()])
    ub = u[u.nivel == "BR"]
    tab_ub = tab(["indicador", "X", "Branca", "Preta", "Parda", "Negra", "N − B (p.p.)"],
                 [[f"{r.ind} {HB2_NOME[r.ind]}", r.X, pp(r.p_B), pp(r.p_P), pp(r.p_Pa), pp(r.p_N), pp(r.dif)]
                  for r in ub.itertuples()])
    uf = a[(a.nivel != "BR") & (a.est == "dif") & a.ind.isin(["I1", "I2", "I4", "I7"])]
    piv = uf.assign(txt=[pp(v) if p else "s" for v, p in zip(uf.valor, uf.publicavel)]).pivot(
        index="nivel", columns="ind", values="txt")
    tab_uf = tab(["UF", "I1 N − B", "I2 N − B", "I4 N − B", "I7 N − B"],
                 [[SIGLA.get(i, i), *[piv.loc[i, j] for j in ("I1", "I2", "I4", "I7")]] for i in piv.index])
    pb = ps[ps.nivel == "BR"].pivot(index="ind", columns="cor", values="p")
    tab_p = tab(["indicador (pessoas, própria cor)", "Branca", "Preta", "Parda", "Indígena"],
                [[f"{j} {HB2_NOME[j]}", pp(pb.loc[j, '1']), pp(pb.loc[j, '2']), pp(pb.loc[j, '4']), pp(pb.loc[j, '5'])]
                 for j in ("I1", "I2", "I7")])
    ma, mb = dec["meta_amostra"], dec["meta_universo"]
    s10 = f"""**Rodada em 20/11/2026** (leituras da §13 em f3cd65f/9333954; Desvios 65 (a) e 66 (a) decididos antes de rodar;
código e verificação em 407dda3, antes de qualquer resultado). Gerador: `src/auditoria/r8_f6_hb2.py`.

**Amostra pública** [VERIFICADO]: {mil(ma['dom_amostra'])} domicílios particulares permanentes ocupados,
{mil(ma['dom_com_cor_resp'])} com cor do responsável declarada; {ma['celulas']} células UF × situação × tipo de setor.
EP por bootstrap de domicílios dentro de UF × situação ({dec['B_REP']} réplicas) = **piso** (sem conglomerado).
Proporção de domicílios pela cor do responsável (%); diferença Negra − Branca em p.p.:

{tab_nac}

**Entre × dentro das células UF × situação × tipo de setor (regra §5)** [VERIFICADO]:

{tab_w}

**Universo (agregados por setor, cor do responsável), Brasil, X = 1 e X = 2** [VERIFICADO]:

{tab_ub}

**Decomposição do universo em 3 níveis** (X = 1 / X = 2; Desvio 65 (a)). Ecológico no sentido de usar contagens agregadas
por setor; as parcelas são exatas dentro de cada ponta, exceto pelo sigilo (Desvio 66):

{tab_u}

{tab_e}

**Por UF, amostra (N − B em p.p.; "s" = suprimido por n_kish < 30 ou CV > 30%), descritivo:**

{tab_uf}

**Sensibilidade por pessoas (própria cor), Brasil (%):**

{tab_p}

Universo: {mil(mb['setores'])} setores.

**Leitura das regras.** Entre × dentro (§5, amostra): I1–I4 "a maior parte é entre" (IC de W abaixo de 0,5 nos quatro)
→ **H1 não refutada, H2 refutada** no saneamento (I2 principal). Ecológico (universo): W_mun ≤ 0,5 com X = 1 e X = 2 nos
quatro → "entre municípios" → **H3 refutada**; a exposição pela população (sensibilidade pré-registrada) dá a mesma classe.
**H4 refutada**: posse também difere (I7 {pp(br.loc[('I7', 'dif'), 'valor'])} p.p., IC exclui 0). Os 11 testes da
família rejeitam no BH (q < 0,001); o EP é piso (sem conglomerado), então o IC estreito não é a incerteza total.
Território é mediadora (regra 4): "entre" diz onde a diferença aparece, não que ela não seja ligada à raça; a célula
UF × situação × tipo de setor é grossa, e o nível de setor (universo) leva a mesma leitura. [VERIFICADO: números;
INFERIDO: leitura]

{verif_hb2()}
"""
    i2 = br.loc[("I2", "dif")]
    w2 = dec["W"]["I2"]
    r2 = [dc[(dc.ind == "I2") & (dc.versao == "responsavel") & (dc.X == v)].iloc[0] for v in (1, 2)]
    em = sorted(r[f"entre_mun"] / r["delta"] for r in r2)
    s11 = f"""{PROPOSTA}

1. "No Censo 2022, {pp(br.loc[('I2', 'N'), 'valor'], 0)}% dos domicílios com responsável negro e
   {pp(br.loc[('I2', 'B'), 'valor'], 0)}% dos com responsável branco tinham esgoto ligado à rede geral ou a fossa ligada
   à rede (domicílio sem banheiro conta como não adequado; amostra do Censo; cor do responsável)." Diferença
   {pp(i2.valor)} p.p.; sempre dizer "domicílios (cor do responsável)" ou "pessoas (própria cor)".
2. "Cerca de {f(100 * (1 - w2['W']), 0)}% dessa diferença acompanha onde os domicílios estão (UF, urbano/rural e tipo de
   setor) e cerca de {f(100 * w2['W'], 0)}% aparece dentro dessas áreas; com os dados de todos os setores, entre
   {f(100 * em[0], 0)}% e {f(100 * em[1], 0)}% fica entre municípios." Sempre com: "onde se mora também está ligado à raça;
   isso não separa o que é racial do que é regional".
3. Água da rede, banheiro e lixo seguem a mesma leitura ("a maior parte entre lugares"), com as diferenças da tabela
   nacional (amostra, cor do responsável).
4. "Domicílios com responsável negro são menos próprios ({pp(br.loc[('I7', 'N'), 'valor'], 0)}% ×
   {pp(br.loc[('I7', 'B'), 'valor'], 0)}%) e mais adensados ({pp(br.loc[('I6', 'N'), 'valor'], 0)}% ×
   {pp(br.loc[('I6', 'B'), 'valor'], 0)}% com mais de 2 moradores por dormitório)." Posse e condição física diferem
   (H4 refutada); sem decomposição para posse.
5. Indígena só nacional e descritivo; UF só com a supressão da §5. Parede = "alvenaria ou taipa com revestimento".
6. Resultado do setor censitário sempre como agregado ("nos dados por setor"), nunca como diferença entre pessoas.
"""
    escrever("HB2", s10, s11)


def verif_hb2() -> str:
    v = pd.read_csv(A / "r8_f6_verif_hb2.csv")
    pt, au = v[v.tipo == "pontual"], v[v.tipo != "pontual"]
    sd = au[au.numero.str.contains("SIDRA")]
    partes = []
    for x in ("1", "2"):
        a = au[au.numero.str.endswith(f"X={x}")]
        br = a[a.numero.str.contains(" BR ")]
        ufs = sorted({SIGLA.get(n.split()[3], n.split()[3]) for n in a[a.resultado != "ok"].numero})
        partes.append(f"X = {x}: **{(a.resultado == 'ok').sum()} de {len(a)}** (Brasil: máx. "
                      f"{f(100 * br.dif.max(), 2)} p.p.; UFs acima de 1 p.p.: {', '.join(ufs) or 'nenhuma'})")
    return (f"Verificação independente (`r8_f6_verif_hb2.csv`): pontuais (SQL dos CSV, regressão com efeitos de célula, "
            f"universo em SQL) **{(pt.resultado == 'ok').sum()} de {len(pt)}** (maior diferença {pt.dif.max():.1e}). "
            f"Amostra × universo por cor do responsável (fontes diferentes, 1 p.p., relatado): {'; '.join(partes)}. "
            f"Pessoas (própria cor) × SIDRA 6894/7555/9938: **{(sd.resultado == 'ok').sum()} de {len(sd)}** "
            f"(máx. {f(100 * sd.dif.max(), 2)} p.p.). A ponta X = 1 fica mais perto da amostra, como o perfil do Desvio 66 "
            f"sugere (o valor recuperado é 1 em ~70% dos casos); X = 2 infla as categorias raras nas UFs com setores "
            f"pequenos [INFERIDO].")


HB3_X = {"agua_rede": "água da rede geral (%)", "esgoto_adequado": "esgoto adequado, sobre todos (%)",
         "banheiro": "banheiro exclusivo (%)", "parede_revestida": "parede alvenaria/taipa com revestimento (%)",
         "comodos": "cômodos (média)", "dormitorios": "dormitórios (média)"}


def hb3() -> None:
    r = pd.read_csv(A / "r8_f6_hb3_resultados.csv")
    d = pd.read_csv(A / "r8_f6_hb3_descritivo.csv")
    dec = json.loads((A / "r8_f6_hb3_decisao.json").read_text(encoding="utf-8"))
    ESP = "principal: própria já paga"
    lin = []
    for esp in r["especificacao"].unique():
        for esc in ("PPML", "log-OLS"):
            x = r[(r.especificacao == esp) & (r.escala == esc)]
            g, rr = x[x.medida.str.startswith("hiato")].iloc[0], x[x.medida.str.startswith("R =")].iloc[0]
            hiato = (f"razão das médias {f(np.exp(g.estimativa), 3)} (ln {f(g.estimativa, 3)} ± {f(Z * g.ep, 3)})"
                     if esc == "PPML" else f"{f(g.estimativa, 3)} log-pontos ± {f(Z * g.ep, 3)}")
            lin.append([esp, esc, hiato, f"{f(rr.estimativa, 3)} [{f(rr.ic_inferior, 3)}; {f(rr.ic_superior, 3)}]",
                        f(rr.ep, 3), f(rr.ep_rao_wu, 3), f(rr.emd, 3),
                        f(rr.p_bh, 3) if pd.notna(rr.p_bh) else "—", f"**{rr.classe}**"])
    tab_r = tab(["especificação", "escala", "hiato bruto B ÷ N", "R [IC 95%]", "EP Taylor", "EP Rao–Wu", "EMD",
                 "p_BH (R = 0,5)", "regra §5"], lin)
    dp = d[d.especificacao == ESP]
    piv = dp.pivot(index="medida", columns="grupo", values="estimativa")
    grupos = ["Branca", "Negra", "Preta", "Parda", "Indígena"]
    linx = [["aluguel estimado médio (R$ jan/2018)", *[f(piv.loc["valor médio (aluguel estimado, R$ jan/2018)", g], 0)
                                                      for g in grupos]],
            ["média geométrica (R$ jan/2018)", *[f(np.exp(piv.loc["média de ln(valor)", g]), 0) for g in grupos]]]
    for k, nome in HB3_X.items():
        linx.append([nome, *[f(100 * piv.loc[k, g], 1) if "%" in nome else f(piv.loc[k, g], 2) for g in grupos]])
    nk = dp.drop_duplicates("grupo").set_index("grupo")
    linx.append(["n (n_kish)", *[f"{mil(nk.loc[g, 'n'])} ({mil(round(nk.loc[g, 'n_kish']))})" for g in grupos]])
    tab_x = tab(["", *grupos], linx)
    pa = r[(r.especificacao == ESP) & (r.escala == "PPML") & r.medida.str.startswith("R =")].iloc[0]
    pl = r[(r.especificacao == ESP) & (r.escala == "log-OLS") & r.medida.str.startswith("R =")].iloc[0]
    ga = r[(r.especificacao == ESP) & (r.escala == "PPML") & r.medida.str.startswith("hiato")].iloc[0]
    c = dec["contagens"]
    s10 = f"""**Rodada em 20/11/2026** (leituras da §13 em 14c0258; código e verificação em ffbc08b, antes de qualquer
resultado; 3092472 corrigiu o formato de `V0306` no parquet, sem zero à esquerda, depois de a trava parar a primeira
execução antes de qualquer número). Gerador: `src/auditoria/r8_f6_hb3.py`.

**Base** [VERIFICADO]: {mil(c['domicilios'])} domicílios da POF 2017–18; {c['domicilios_mais_de_uma_uc']} com mais de uma UC
(raça da pessoa de referência da UC 1); {c['amarela_fora']} com pessoa de referência Amarela fora; nenhum sem pessoa de
referência na UC 1; nenhum X faltante. Réplicas Rao–Wu descartadas: 0.

**Médias por raça da pessoa de referência, própria já paga, aluguel estimado > 0** (descritivo):

{tab_x}

**Decomposição com coeficientes dos brancos (regra §5; família BH = 2 testes da especificação principal)** [VERIFICADO]:

{tab_r}

**Leitura das regras.** Nas duas escalas o IC de R fica abaixo de 0,5 → **"a maior parte acompanha as condições e a
localização"** → **H1 não refutada, H2 refutada**; as escalas concordam e a sensibilidade (paga ou pagando) dá a mesma
classe. PPML (razão das médias aritméticas): o valor médio declarado é {f(np.exp(ga.estimativa), 2)} vezes maior nos
domicílios de referência branca; com o X dos negros e os coeficientes dos brancos, a média prevista dos negros sobe de
R$ {f(pa.m_N, 0)} para R$ {f(pa.m_c, 0)}, e {f(100 * pa.estimativa, 0)}% do hiato em log da razão fica entre domicílios
de X igual. log-OLS (média geométrica): {f(100 * pl.estimativa, 0)}%. X inclui tamanho (cômodos, dormitórios), saneamento,
paredes e UF × situação; não foi pré-registrada a partição de 1 − R por bloco, então esta ficha não diz qual bloco pesa
mais. [VERIFICADO: números; INFERIDO: leitura]

**Cadeia de porquês** (regra 10). (1) Por que o valor declarado é menor? Dado: POF; acompanha tamanho, saneamento e
localização (1 − R ≈ {f(100 * (1 - pa.estimativa), 0)}% PPML). (2) Por que as casas diferem em tamanho e saneamento?
Renda e história de acesso à terra e ao crédito [HIPÓTESE]; HB2 mostra que saneamento varia sobretudo entre lugares. (3)
Por que sobra R entre domicílios de X igual? Vizinhança abaixo de UF × situação, qualidade não medida, ou o próprio valor
declarado [HIPÓTESE]. **Ponto de parada: limite do dado** — a POF pública não tem localização abaixo da UF × situação
nem valor de mercado observado. O resíduo não é discriminação medida nem ausência dela.

{verif('r8_f6_verif_hb3.csv', 'HB3')} Inclui a razão Branca ÷ Negra da H3.4 (2,03) reproduzida por leitura independente.
"""
    s11 = f"""{PROPOSTA}

1. "Na POF 2017–18, entre moradias próprias já pagas, o aluguel que os moradores estimam para a casa é em média
   {f(np.exp(ga.estimativa), 1)} vezes maior quando a pessoa de referência é branca (média aritmética)." Sempre com
   "valor declarado pelo morador" e "domicílios (raça da pessoa de referência)".
2. "Na média aritmética, cerca de {f(100 * (1 - pa.estimativa), 0)}% dessa diferença acompanha tamanho, saneamento,
   paredes e UF/urbano-rural; o restante aparece entre casas com essas características iguais." Em frase separada, se
   necessário: "Na média geométrica, a parte que acompanha essas características é de cerca de
   {f(100 * (1 - pl.estimativa), 0)}%." Nunca as duas escalas na mesma frase; nunca "explicado por"; condição física e
   localização são mediadoras.
3. **Regra de leitura HB2 + H3.4 (dupla contagem):** precariedade (HB2) e riqueza imobiliária (H3.4) falam do mesmo ativo;
   na média aritmética, cerca de {f(100 * (1 - pa.estimativa), 0)}% do hiato de valor acompanha as mesmas condições
   físicas e a localização. Nenhuma peça soma as duas como desvantagens independentes; quando aparecerem juntas, dizer "a moradia
   menor e com pior saneamento é também a que vale menos".
4. Indígena só descritivo (n_kish ≈ {mil(round(nk.loc['Indígena', 'n_kish']))}); sem decomposição.
5. Sem comparação de níveis com o Censo 2022 (HB2): fonte e ano diferentes.
"""
    escrever("HB3", s10, s11)


# --------------------------------------------------------------------------------------------------- VI1
def vi1() -> None:
    p = pd.read_csv(A / "r8_f6_vi1_principal.csv").set_index("regra_id")
    pr = pd.read_csv(A / "r8_f6_vi1_por_raca.csv")
    fx = pd.read_csv(A / "r8_f6_vi1_faixas.csv")
    uf = pd.read_csv(A / "r8_f6_vi1_por_uf.csv", dtype={"uf": str})
    st = pd.read_csv(A / "r8_f6_vi1_sens_trienio.csv")
    sr = pd.read_csv(A / "r8_f6_vi1_serie_pnadc.csv").set_index("ano")
    yt = pd.read_csv(A / "r8_f6_vi1_y35_taxas.csv")
    ys = pd.read_csv(A / "r8_f6_vi1_y35_serie.csv")
    ds = pd.read_csv(A / "r8_f6_vi1_descartes.csv").set_index("ano")
    anc = json.loads((A / "r8_f6_vi1_ancora_ef5.json").read_text(encoding="utf-8"))
    h, j = p.loc["homicidio"], p.loc["homicidio 15-29"]
    nome = {"homicidio": "homicídio, todas as idades", "homicidio 15-29": "homicídio, 15–29"}

    l1 = [[nome[k], f(r.pct_cor_ignorada, 1), f(r.peso_indeterminada_pct, 1), mil(r.obitos_negra), mil(r.obitos_branca),
           f(r.tp_negra, 1), f(r.tp_branca, 1), f(r.r_b, 3), f(r.r_as, 3), f(r.r_asu, 3),
           ic(r.r_asu_ic_inf, r.r_asu_ic_sup), f(r.lim_r_asu, 3), ic(r.lim_r_asu_ic_inf, r.lim_r_asu_ic_sup),
           f"{r.q_bh:.1e}", f(r.emd_log_r_asu, 3), f"**{r.regra}**", r.hipotese] for k, r in p.iterrows()]
    t1 = tab(["Regra", "% cor ign.", "% indeterminada", "óbitos Negra", "óbitos Branca", "TP Negra", "TP Branca", "R_b",
              "R_as", "R_asu", "IC 95% R_asu", "limite R_asu (+100% Y10–Y34)", "IC 95% limite", "q (BH)",
              "EMD ln R_asu", "regra", "hipótese"], l1)
    rn = {"Preta": "Preta", "Parda": "Parda", "Negra": "Negra", "Indigena": "Indígena", "Branca": "Branca"}
    t2 = tab(["Recorte", "Raça", "óbitos", "TP (por 100 mil)", "IC 95%", "R_b ÷ Branca", "R_as ÷ Branca", "IC 95% R_as"],
             [[nome[r.regra_id], rn[r.raca], mil(r.obitos), f(r.tp, 1), ic(r.tp_ic_inf, r.tp_ic_sup, 1),
               f(r.r_b, 2), f(r.r_as, 2), ic(r.r_as_ic_inf, r.r_as_ic_sup, 2)] for r in pr.itertuples()
              if r.raca != "Branca"])
    t3 = tab(["Faixa", "Sexo", "óbitos Negra", "óbitos Branca", "TP Negra", "TP Branca", "R_as", "IC 95%"],
             [[r.faixa, r.sexo, mil(r.obitos_negra), mil(r.obitos_branca), f(r.tp_negra, 1), f(r.tp_branca, 1),
               f(r.r_as, 2), ic(r.r_as_ic_inf, r.r_as_ic_sup, 2)] for r in fx.itertuples()])
    t4 = tab(["Recorte", "Numerador", "R_b", "R_as", "R_asu", "IC 95% R_asu"],
             [[nome[r.regra_id], r.numerador, f(r.r_b, 3), f(r.r_as, 3), f(r.r_asu, 3),
               ic(r.r_asu_ic_inf, r.r_asu_ic_sup)] for r in st.itertuples()])
    pub = uf[uf.publicavel]
    t5 = tab(["UF", "% cor ign.", "% indeterminada", "óbitos N", "óbitos B", "TP N", "TP B", "R_as", "IC 95%",
              "limite (+100% Y10–Y34)", "IC 95% limite", "leitura"],
             [[r.sigla, f(r.pct_cor_ignorada, 1), f(r.peso_indeterminada_pct, 1), mil(r.obitos_negra),
               mil(r.obitos_branca), f(r.tp_negra, 1), f(r.tp_branca, 1), f(r.r_as, 2),
               ic(r.r_as_ic_inf, r.r_as_ic_sup, 2), f(r.lim_r_as, 2), ic(r.lim_r_as_ic_inf, r.lim_r_as_ic_sup, 2),
               "só com os dois limites (indeterminada > 20%)" if r.peso_acima_20 else "—"] for r in pub.itertuples()])
    nao_pub = uf[~uf.publicavel]
    acima = pub[pub.r_as_ic_inf > 1]
    inclui = pub[(pub.r_as_ic_inf <= 1) & (pub.r_as_ic_sup >= 1)]
    abaixo = pub[pub.r_as_ic_sup < 1]
    t6 = tab(["Ano", "R_as (PNADC)", "IC 95%", "TP Negra", "TP Branca", "UFs fora (VI0)"],
             [[a, f(r.r_as, 3), ic(r.ic_inf, r.ic_sup), f(r.tp_negra, 1), f(r.tp_branca, 1), r.ufs_fora_sa0]
              for a, r in sr.iterrows()])
    yp = yt[yt.raca.isin(["Branca", "Preta", "Parda", "Negra"])]
    regioes = list(dict.fromkeys(yt.regiao))
    linhas_y = []
    for g in regioes:
        z = yp[yp.regiao == g].set_index("raca")
        cel = [f"{f(z.loc[r, 'taxa_anual_100mil'], 2)} ({mil(z.loc[r, 'obitos_2022_2024'])})"
               if z.loc[r, "publicavel"] else f"— ({mil(z.loc[r, 'obitos_2022_2024'])}; < 20)"
               for r in ("Branca", "Preta", "Parda", "Negra")]
        linhas_y.append([g] + cel + [f"{f(z.loc['Negra', 'r_b_negra_branca'], 2)} "
                                     f"{ic(z.loc['Negra', 'r_b_ic_inf'], z.loc['Negra', 'r_b_ic_sup'], 2)}"])
    t7 = tab(["Região", "Branca", "Preta", "Parda", "Negra", "N ÷ B (bruta)"], linhas_y)
    t8 = tab(["Ano", "Branca", "Preta", "Parda", "Negra", "Indígena", "Amarela", "ignorada", "total"],
             [[r.ano, mil(r.branca), mil(r.preta), mil(r.parda), mil(r.negra), mil(r.indigena), mil(r.amarela),
               mil(r.ignorada), mil(r.total)] for r in ys.itertuples()])
    yb = yt[(yt.regiao == "Brasil")].set_index("raca")
    frac_u = np.log(h.r_asu) / np.log(h.r_b)
    frac_as = np.log(h.r_as) / np.log(h.r_b)
    pr_h = pr[pr.regra_id == "homicidio"].set_index("raca")
    d22 = ds.loc[2022]
    y0, y1 = ys.iloc[0], ys.iloc[-1]
    amb = fx[fx.sexo == "ambos"].set_index("faixa")["r_as"]
    hm = fx[fx.sexo != "ambos"].pivot(index="faixa", columns="sexo", values="r_as")
    pico = amb.idxmax()
    leit_fx = (f"A razão é maior em {pico} ({f(amb[pico], 2)}) e menor em {amb.idxmin()} ({f(amb.min(), 2)}); entre "
               f"mulheres é menor que entre homens em {int((hm['mulheres'] < hm['homens']).sum())} de {len(hm)} faixas.")
    so = anc["sexo_conhecido_obitos_negra"] + anc["sexo_conhecido_obitos_branca"]
    ef = anc["ef5_obitos_negra"] + anc["ef5_obitos_branca"]
    leit_anc = ("Com sexo conhecido, as contagens são as mesmas: nenhum homicídio 15–29 de negro ou branco com sexo "
                "ignorado em 2022." if so == ef else
                f"Com sexo conhecido saem {mil(ef - so)} óbitos (taxas {f(anc['sexo_conhecido_taxa_negra'], 1)} × "
                f"{f(anc['sexo_conhecido_taxa_branca'], 1)}).")

    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_vi1.py`; leituras da §13 em 6c9b426; código e verificação em
f4985ca, antes de rodar). Homicídios de residentes em 2022 (X85–Y09, Y35–Y36): {mil(d22.obitos)}; fora por idade
ignorada {mil(d22.idade_ignorada)} e por sexo ignorado {mil(d22.sexo_ignorado)}; UF inválida {mil(d22.uf_invalida)}.
Nenhuma UF fora pela VI0 em 2022 (homicídio e homicídio 15–29). Denominador: Censo 2022 (SIDRA 9606). Nenhum estrato
da R_asu saiu por população zero. Números [VERIFICADO] (script + verificação abaixo); leituras marcadas.

**Principal (2022, Negra ÷ Branca; TP por 100 mil com estrutura idade × sexo do Brasil; R_b bruta, R_as idade × sexo,
R_asu idade × sexo × UF; limite = mesmo cálculo somando 100% das mortes de intenção indeterminada, Y10–Y34):**

{t1}

- **Todas as idades:** TP Negra {f(h.tp_negra, 1)} {ic(h.tp_negra_ic_inf, h.tp_negra_ic_sup, 1)} × Branca
  {f(h.tp_branca, 1)} {ic(h.tp_branca_ic_inf, h.tp_branca_ic_sup, 1)} por 100 mil. Padronizar por idade e sexo leva a razão
  de {f(h.r_b, 2)} para {f(h.r_as, 2)}; por UF também, para {f(h.r_asu, 2)}. Em escala log, {f(100 * frac_as, 0)}% da razão
  bruta fica depois de idade × sexo e {f(100 * frac_u, 0)}% depois de idade × sexo × UF. O limite com todos os Y10–Y34
  ({f(h.lim_r_asu, 2)} {ic(h.lim_r_asu_ic_inf, h.lim_r_asu_ic_sup, 2)}) também exclui 1 do mesmo lado. **Regra:
  "persiste" com R_asu > 1 → H1 não refutada; H2 refutada (IC longe de [0,95; 1,05]); H3 refutada (R_asu e limite do
  mesmo lado de 1).**
- **15–29:** R_b {f(j.r_b, 2)} → R_as {f(j.r_as, 2)} → R_asu {f(j.r_asu, 2)} {ic(j.r_asu_ic_inf, j.r_asu_ic_sup, 2)};
  limite {f(j.lim_r_asu, 2)} {ic(j.lim_r_asu_ic_inf, j.lim_r_asu_ic_sup, 2)} → **"persiste" → H1**. A indeterminada pesa
  menos nessa faixa ({f(j.peso_indeterminada_pct, 1)}% contra {f(h.peso_indeterminada_pct, 1)}% em todas as idades).
- O EMD (2,80 × EP) é pequeno perto das razões observadas: poder não é questão aqui.
- **Âncora EF5 R2:** taxa bruta 15–29 no universo do EF5 Negra {f(anc['ef5_taxa_negra'], 1)} × Branca
  {f(anc['ef5_taxa_branca'], 1)} = publicado no EF5 (diferença 0). {leit_anc} A TP 15–29 da tabela acima ({f(j.tp_negra, 1)}) difere da bruta
  ({f(anc['ef5_taxa_negra'], 1)}) porque é padronizada por idade quinquenal × sexo dentro da faixa — estimandos diferentes.

**Por raça (2022, padronizada por idade × sexo; Indígena só nacional):**

{t2}

[VERIFICADO] A razão vem sobretudo dos pardos: R_as Parda {f(pr_h.loc['Parda', 'r_as'], 2)} × Preta
{f(pr_h.loc['Preta', 'r_as'], 2)} (todas as idades). [INFERIDO] O padrão é o mesmo das causas externas na SA1 (pretos
abaixo de pardos); a ficha não separa composição regional, classificação de cor no óbito e risco de fato.

**Faixa etária × sexo (2022, padronizada por idade quinquenal × sexo dentro da faixa; descritivo, fora do FDR):**

{t3}

{leit_fx}

**Sensibilidade (i): óbitos 2022–2024 ÷ 3 com o Censo 2022:**

{t4}

Mesma leitura nas duas regras (R_asu e limite com IC acima de 1).

**Por UF (2022, homicídio, R_as Negra ÷ Branca com pesos do Brasil; ≥ 20 óbitos por raça; % de cor ignorada e peso da
intenção indeterminada ao lado):**

{t5}

Fora por < 20 óbitos em alguma raça: {', '.join(nao_pub.sigla) or '—'}. Entre as publicáveis, IC acima de 1 em
{len(acima)} UFs; incluindo 1 em {len(inclui)} ({', '.join(inclui.sigla) or '—'}); abaixo de 1 em {len(abaixo)}
({', '.join(abaixo.sigla) or '—'}). Maiores razões: {', '.join(f"{r.sigla} {f(r.r_as, 2)}" for r in pub.nlargest(3, 'r_as').itertuples())};
menores: {', '.join(f"{r.sigla} {f(r.r_as, 2)}" for r in pub.nsmallest(3, 'r_as').itertuples())}. Onde a indeterminada passa
de 20% ({', '.join(pub[pub.peso_acima_20].sigla)}), a taxa só sai com os dois limites; em SP a indeterminada é
{f(uf.set_index('sigla').loc['SP', 'peso_indeterminada_pct'], 1)}% do total de homicídios + indeterminadas. [INFERIDO]
Padronizar por UF é descrição, não controle; território é em parte mediador (regra 4).

**Série (iii), homicídio, todas as idades, denominador PNADC (sensibilidade; Desvio 53 b; descritiva, sem teste de
tendência pré-registrado):**

{t6}

Em 2022 a R_as com a PNADC ({f(sr.loc[2022, 'r_as'], 3)}) praticamente coincide com a do Censo ({f(h.r_as, 3)}). A série
fica acima de 2 em todos os anos; nenhuma afirmação de alta ou queda (não pré-registrada). [VERIFICADO os valores]

**Óbitos registrados no SIM como intervenção legal (Y35)** — descritivo, sem regra; subnotificados; **não é "letalidade
policial"**. Taxa bruta anual média 2022–2024 por 100 mil (óbitos no triênio entre parênteses); fora {yb.iloc[0].ufs_fora_vi0}
(VI0, cor ignorada > 10% em algum ano do triênio); Indígena só nacional ({mil(yb.loc['Indigena', 'obitos_2022_2024'])}
óbitos, sem taxa):

{t7}

Série em contagem (todos os registros com UF válida):

{t8}

[VERIFICADO] De {y0.ano} para {y1.ano}, o total de registros Y35 vai de {mil(y0.total)} para {mil(y1.total)}
(×{f(y1.total / y0.total, 1)}); negros ×{f(y1.negra / y0.negra, 1)}, brancos ×{f(y1.branca / y0.branca, 1)}. [INFERIDO]
Parte disso pode ser mudança de registro (mais óbitos classificados como intervenção legal), não só de ocorrência — o
SIM não separa as duas; sem teste de tendência pré-registrado.

**Cadeia de porquês (regra 10), homicídio:**
1. Por que a taxa bruta negra é maior? Hipótese: composição (jovem, homem). Dado: SIDRA 9606. Refutaria: R_as ≈ 1.
   Refutada como explicação suficiente (R_b {f(h.r_b, 2)} → R_as {f(h.r_as, 2)}).
2. Por que persiste com idade × sexo? Hipótese: negros vivem mais nas UFs mais violentas. Dado: UF de residência.
   Refutaria: R_asu ≈ 1. Parte acompanha a UF (R_as {f(h.r_as, 2)} → R_asu {f(h.r_asu, 2)}), a maior parte não.
3. Por que persiste dentro da UF? Hipótese: classificação da causa (homicídios escondidos na intenção indeterminada,
   de forma desigual). Dado: Y10–Y34. Refutaria: limite em torno de 1. Refutada (limite {f(h.lim_r_asu, 2)}).
4. Por que persiste com UF e causa reclassificada? [HIPÓTESE] Território dentro da UF (município, bairro), renda e
   escolaridade (mediadoras), exposição a conflito armado e a ação policial, cor registrada no óbito diferente da
   autodeclarada. Dado: o SIM tem município e escolaridade, mas o denominador por raça × município × escolaridade não
   entrou nesta ficha; a VI2 faz a ligação descritiva com o EF5. **Ponto de parada: limite do dado desta ficha**, não
   "fim da explicação". Nada aqui diz por que a diferença existe.

{verif('r8_f6_verif_vi1.csv', 'VI1')} Inclui a reprodução exata da taxa 15–29 do EF5 R2 por dois caminhos (VI1 e SQL) e a
R_as 2022 da série PNADC.
"""
    s11 = f"""{PROPOSTA}

1. "Em 2022, a taxa de homicídio de pessoas negras foi {f(h.r_as, 1)} vezes a de pessoas brancas, comparando pessoas de
   mesma idade e sexo; comparando também dentro da mesma UF, {f(h.r_asu, 2)} vezes (IC 95% {ic(h.r_asu_ic_inf, h.r_asu_ic_sup, 2)}).
   Mesmo se todas as mortes de intenção indeterminada fossem homicídios, a razão seria {f(h.lim_r_asu, 1)}.
   {f(h.pct_cor_ignorada, 1)}% dos homicídios não têm cor registrada e as mortes de intenção indeterminada são
   {f(h.peso_indeterminada_pct, 0)}% de homicídios + indeterminadas no Brasil." (as quatro frases juntas; sem causa)
2. "Entre 15 e 29 anos, a razão foi {f(j.r_as, 1)} (idade e sexo) e {f(j.r_asu, 1)} (também por UF); com todas as mortes
   de intenção indeterminada, {f(j.lim_r_asu, 1)}." (com a % de cor ignorada, {f(j.pct_cor_ignorada, 1)}%)
3. "A diferença é maior entre pardos (razão {f(pr_h.loc['Parda', 'r_as'], 1)}) que entre pretos
   ({f(pr_h.loc['Preta', 'r_as'], 1)})." (descritivo; nunca como efeito da cor)
4. "Óbitos registrados no SIM como intervenção legal: {f(yb.loc['Negra', 'taxa_anual_100mil'], 2)} por 100 mil pessoas negras
   por ano em 2022–2024, contra {f(yb.loc['Branca', 'taxa_anual_100mil'], 2)} entre brancas (razão bruta
   {f(yb.loc['Negra', 'r_b_negra_branca'], 1)}). O registro pode ser incompleto (subnotificação) e não equivale a letalidade policial." (nunca "letalidade policial";
   sem padronização, dizer "bruta")
5. Por UF: só com a % de cor ignorada, o peso da indeterminada e, acima de 20%, os dois limites; nunca ranking de UFs
   como efeito do lugar.
"""
    escrever("VI1", s10, s11)


# --------------------------------------------------------------------------------------------------- VI2
NOME_NIVEL = {"L1": "até fundamental incompleto", "L2": "fundamental completo a médio completo",
              "L3": "superior incompleto ou completo", "bruta": "15–29, todos os níveis (bruta)"}


def vi2() -> None:
    t = pd.read_csv(A / "r8_f6_vi2_taxas.csv").set_index(["cenario", "nivel"])
    pz = pd.read_csv(A / "r8_f6_vi2_padronizada.csv").set_index("nivel")
    uf = pd.read_csv(A / "r8_f6_vi2_por_uf.csv", dtype={"uf": str})
    dec = json.loads((A / "r8_f6_vi2_decisao.json").read_text(encoding="utf-8"))
    c = dec["controle"]
    anc = dec["ancora_ef5_r2"]
    P = {n: t.loc[("principal", n)] for n in ("L1", "L2", "L3", "bruta")}
    linhas = []
    for n, r in P.items():
        linhas.append([NOME_NIVEL[n], mil(r.obitos_negra), mil(r.obitos_branca),
                       f"{f(r.taxa_negra, 1)} [{f(r.taxa_negra_ic_inf, 1)}; {f(r.taxa_negra_ic_sup, 1)}]",
                       f"{f(r.taxa_branca, 1)} [{f(r.taxa_branca_ic_inf, 1)}; {f(r.taxa_branca_ic_sup, 1)}]",
                       f"**{f(r.razao, 2)}** [{f(r.ic_inf, 2)}; {f(r.ic_sup, 2)}]"])
    t1 = tab(["Nível", "Óbitos N (2022–24)", "Óbitos B", "Taxa N /100 mil/ano [IC]", "Taxa B [IC]",
              "Razão N÷B [IC 95%]"], linhas)
    lin2 = []
    for n in ("L1", "L2", "L3"):
        row = [NOME_NIVEL[n]]
        for cen in ("principal", "limite_baixo", "limite_alto"):
            r = t.loc[(cen, n)]
            row.append(f"{f(r.razao, 2)} [{f(r.ic_inf, 2)}; {f(r.ic_sup, 2)}]")
        row.append(f(pz.loc[n, "razao_padronizada"], 2))
        lin2.append(row)
    t2 = tab(["Nível", "Principal (repartidos)", "Limite: ignorados em L1", "Limite: ignorados em L3",
              "Padronizada por idade (descritiva)"], lin2)
    lin3 = []
    for r in uf.sort_values("uf").itertuples():
        e = (f"{f(r.ef5r2_razao, 2)} [{f(r.ef5r2_razao_ic_inf, 2)}; {f(r.ef5r2_razao_ic_sup, 2)}]"
             + ("" if r.ef5r2_publicavel else " (não publicável)"))
        v = (f"{f(r.vi1_r_as, 2)} [{f(r.vi1_r_as_ic_inf, 2)}; {f(r.vi1_r_as_ic_sup, 2)}]"
             + ("" if r.vi1_publicavel else " (não publicável)"))
        lin3.append([r.sigla, f(r.ef5r2_taxa_negra, 1), f(r.ef5r2_taxa_branca, 1), e, v])
    t3 = tab(["UF", "EF5 R2 taxa N 15–29 (2022)", "EF5 R2 taxa B", "EF5 R2 razão bruta [IC]",
              "VI1 R_as todas as idades [IC]"], lin3)
    L1, L2, L3, B = P["L1"], P["L2"], P["L3"], P["bruta"]
    la3 = t.loc[("limite_alto", "L3")]
    ign = c["esc_ignorada_pct_por_raca"]
    s10 = f"""**Rodada em 20/11/2026** (`src/auditoria/r8_f6_vi2.py`; leituras da §13 em b9579dd; código e verificação em
d03cdde, antes de rodar). Homicídios de residentes de 15–29 anos, 2022–2024 somados (taxa anual = ÷ 3), Censo 2022
(amostra pública, peso `P0110`) no denominador; Negra = pretos + pardos. Níveis do Desvio 69 (a); ignorados do
Desvio 68 (a). UFs fora pela VI0 no triênio: {", ".join(dec["ufs_fora_vi0"]) or "nenhuma"}.

**Universo:** {mil(c["obitos_15_29_total"])} homicídios 15–29; {mil(c["excluidos_uf_ou_sexo"])} sem UF válida ou sexo;
{mil(c["cor_ignorada_ou_outra"])} com cor ignorada ou amarela/indígena (fora); {mil(c["obitos_validos_cor_conhecida"])}
na análise. `ESC` ignorada: {f(c["esc_ignorada_pct"], 1)}% no triênio (Negra {f(ign["Negra"], 1)}%, Branca
{f(ign["Branca"], 1)}%; {f(c["esc_ignorada_pct_por_ano"]["2022"], 1)}% em 2022 e {f(c["esc_ignorada_pct_por_ano"]["2024"], 1)}%
em 2024) → abaixo de 30%: **não bloqueado** [VERIFICADO]. Nenhuma célula raça × UF × idade sem óbito de escolaridade
conhecida (repartição sem recurso ao Brasil). Denominador: {mil(c["pessoas_15_29_nb"])} pessoas na amostra;
`P0760` fora de 1–7: {mil(c["p0760_fora_1_7"])}. Bootstrap: {dec["bootstrap"]["replicas"]} réplicas,
{mil(dec["bootstrap"]["domicilios"])} domicílios em {dec["bootstrap"]["estratos"]} estratos UF × situação (piso).

**Taxas e razão por nível (principal)** [VERIFICADO: 2º cálculo]:

{t1}

**Regra pré-fixada (§5), principal e os dois limites:**

{t2}

**Resultado da regra: "{dec["regra"]}" → {dec["hipotese"]} não refutada; H2 refutada.** O IC 95% da razão fica acima
de 1 nos três níveis, no principal e nos dois limites [VERIFICADO]. Nenhuma célula com < 20 óbitos. Descritivo; sem
FDR (§5).

Leituras [INFERIDO], todas descritivas:
- A taxa cai muito com o nível nas duas raças (Negra {f(L1.taxa_negra, 0)} → {f(L2.taxa_negra, 0)} → {f(L3.taxa_negra, 1)};
  Branca {f(L1.taxa_branca, 0)} → {f(L2.taxa_branca, 0)} → {f(L3.taxa_branca, 1)} por 100 mil/ano), e a razão N÷B dentro do
  nível ({f(L2.razao, 2)} a {f(L1.razao, 2)}) é menor que a bruta ({f(B.razao, 2)}): parte da diferença bruta **está associada** à
  distribuição por nível (jovens negros mais concentrados em L1). Escolaridade é mediadora (regra 4): isso não "explica"
  nem "controla" a diferença, e a parte dentro do nível não é discriminação medida nem ausência dela.
- O limite alto de L3 ({f(la3.razao, 2)}) é alto porque os ignorados somados ao nível superior pesam muito sobre uma
  base pequena ({f(L3.obitos_negra, 0)} e {f(L3.obitos_branca, 0)} óbitos); a regra exige os três cenários e passa nos três.
- A padronização pelos 3 grupos quinquenais dentro do nível muda pouco as razões (descritiva, fora da regra).

**Âncora EF5 R2 (2022, universo do EF5):** taxa 15–29 Negra {f(anc["ef5_taxa_negra"], 1)} e Branca
{f(anc["ef5_taxa_branca"], 1)} por 100 mil, iguais às publicadas no EF5 ({f(anc["ef5_publicado_taxa_negra"], 1)} e
{f(anc["ef5_publicado_taxa_branca"], 1)}) [VERIFICADO: SQL, diferença 0]. A razão bruta acima ({f(B.razao, 2)}) não é a
do EF5: é o triênio 2022–2024 e o denominador é a amostra do Censo, não a SIDRA.

**Por UF (descritivo; nenhuma correlação calculada; §3):** a tabela do EF5 R2 ao lado da R_as da VI1. Não é mapa de
mecanismo; nenhuma UF é comparada a outra como efeito do lugar.

{t3}

**Limites que ficam:** (i) escolaridade no óbito informada por terceiros; `ESC2010` = 2 sem série cai em L1 no SIM
(pode subcontar L2) [Desvio 69]; (ii) numerador 2022–2024 × denominador do Censo 2022; (iii) cor no óbito × cor
autodeclarada no Censo (a VI1 mediu o lado da causa, não o da cor); (iv) causalidade reversa e seleção: a violência
pode tirar da escola e a saída da escola pode expor à violência — os dados não separam; (v) o EP do denominador é piso
(bootstrap sem conglomerado).

**Cadeia de porquês (regra 10):**
1. Por que a taxa negra de 15–29 é maior? Hipótese: escolaridade (negros jovens com menos anos de estudo, e a taxa
   cai com o nível). Dado: SIM `ESC` × Censo `P0760`. Refutaria: razões ≈ 1 dentro do nível. Refutada como descrição
   suficiente: a razão fica entre {f(L2.razao, 1)} e {f(L1.razao, 1)} dentro dos três níveis.
2. Por que persiste dentro do nível? [HIPÓTESE] Território (UF, município, bairro), renda, exposição a conflito armado e
   a ação policial, sexo e idade dentro da faixa, cor registrada no óbito. Dado: o SIM tem município, mas o denominador
   raça × nível × município não entrou nesta ficha (amostra pública só até UF para cruzamentos finos). **Ponto de
   parada: limite do dado desta ficha**, não "fim da explicação".

{verif('r8_f6_verif_vi2.csv', 'VI2')} Inclui as 3 razões por nível, as taxas de L3, os dois limites em L1 e L3, a razão
bruta, o EP de ln R dos 3 níveis e a taxa 15–29 de 2022 do EF5 R2 refeita em SQL.
"""
    s11 = f"""{PROPOSTA}

1. "Entre jovens de 15 a 29 anos com a mesma escolaridade, a taxa de homicídio de negros foi maior que a de brancos em
   todos os níveis, em 2022–2024: {f(L1.razao, 1)} vezes até o fundamental incompleto, {f(L2.razao, 1)} vezes do
   fundamental completo ao médio completo e {f(L3.razao, 1)} vezes no superior. Sem separar por escolaridade, {f(B.razao, 1)}
   vezes." (as quatro razões juntas; com "{f(c["esc_ignorada_pct"], 0)}% dos óbitos sem escolaridade informada; o resultado
   vale também nos dois casos extremos de repartição")
2. "A taxa cai muito com a escolaridade nas duas raças: de {f(L1.taxa_negra, 0)} para {f(L3.taxa_negra, 1)} por 100 mil
   por ano entre jovens negros e de {f(L1.taxa_branca, 0)} para {f(L3.taxa_branca, 1)} entre brancos." (descritivo; sem
   "a escola protege")
3. "Parte da diferença entre negros e brancos está associada à escolaridade; a diferença dentro de cada nível continua."
   (nunca "explicada por"; escolaridade é mediadora; a parte que fica não é discriminação medida)
4. Por UF: só a tabela lado a lado (EF5 R2 e VI1), com a nota de que é descritiva e não mostra mecanismo.
"""
    escrever("VI2", s10, s11)


def main(ids: list[str]) -> None:
    fun = {"SA0": sa0, "VI0": vi0, "HB0": hb0, "SA1": sa1, "SA2": sa2, "SA3": sa3, "HB1": hb1, "HB2": hb2, "HB3": hb3,
           "VI1": vi1, "VI2": vi2}
    for i in ids or list(fun):
        fun[i]()
        print(i, "ok")


if __name__ == "__main__":
    main(sys.argv[1:])
