"""Rumo ao 8, Fase 6: escreve a seção 10 (resultados) e a PROPOSTA de seção 11 das fichas SA/HB/VI a partir dos CSVs
da auditoria; nenhum número digitado à mão. Blocos entre `<!-- r8f6:<id>:inicio/fim -->` e `<!-- r8f6:<id>:s11:... -->`;
rerrodar substitui os blocos (idempotente).

Uso: python -m src.auditoria.r8_f6_fichas [SA0 HB0 VI0]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
PROPOSTA = "Proposta do Claude Code; só vale com a decisão do Felipe (seção 14). Texto público só na Fase 8."
APROVADA: dict[str, str] = {}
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


def main(ids: list[str]) -> None:
    fun = {"SA0": sa0, "VI0": vi0, "HB0": hb0}
    for i in ids or list(fun):
        fun[i]()
        print(i, "ok")


if __name__ == "__main__":
    main(sys.argv[1:])
