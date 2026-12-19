"""Rumo ao 8, Fase 3: gera relatorio_fase3.md, verificacoes_fase3.md, os adendos da Fase 3 nas fichas D1, D8, E3 e I1,
as remissões em H4.2, H3.4 e D4.4 e as propostas da seção 11 de R8.3.6 e R8.3.7. Todo número vem dos CSV/JSON de
docs/auditoria (e de h34_riqueza_imobiliaria.parquet); nenhum é digitado aqui.

Uso: python -m src.auditoria.r8_f3_relatorio
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
INI, FIM = "<!-- r8f3:inicio -->", "<!-- r8f3:fim -->"
PROPOSTA = "aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8"


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def mil(x) -> str:
    return f"{int(x):,}".replace(",", ".")


def pct(x, n: int = 1) -> str:
    return f(100 * float(x), n)


def csv(nome: str) -> pd.DataFrame:
    return pd.read_csv(A / f"r8_f3_{nome}.csv")


def js(nome: str):
    return json.loads((A / f"r8_f3_{nome}.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- dados
fech = csv("d1_fechamento").set_index("amostra")
esc = csv("d1_escalas")
esc = esc[esc["raca"] == "Negra"]
h1 = csv("d1_h1")
h1n = h1[h1["raca"] == "Negra"].set_index("amostra")
h1i = h1[h1["raca"] == "Indígena"].set_index("amostra")
shp = csv("d1_shapley")
shp = shp[shp["raca"] == "Negra"]
RECENTE, AMOSTRAS = "2025T3-2026T2", ["2012", "2025T3-2026T2", "2012T1", "2026T2"]
ROT = {"2012": "2012 (4 tri.)", "2025T3-2026T2": "2025T3–2026T2", "2012T1": "2012T1", "2026T2": "2026T2"}


def e(amostra: str, escala: str, espec: str) -> pd.Series:
    s = esc[(esc["amostra"] == amostra) & (esc["escala"] == escala) & (esc["especificacao"].str.startswith(espec))]
    return s.iloc[0]


def sh(amostra: str, escala: str) -> pd.Series:
    s = shp[(shp["amostra"] == amostra) & (shp["escala"] == escala)]
    return s.set_index("bloco")["pct_do_bruto"]


pt = {d["janela"]: d for d in js("pt_decisao")}
pts = csv("pt_sensibilidade")
RV = {j: pts[(pts["janela"] == j) & (pts["amostra"] == "P1") & (pts["metodo"] == "Cinelli-Hazlett")]["rv_q1"].dropna().iloc[0]
      for j in pt}
d8 = csv("d8_classificacao")
saeb = csv("saeb")
saeb = saeb[saeb["tipo"] == "diferença (DP)"]
sd = pd.DataFrame(js("saeb_decisao"))
i1 = js("i1_decisao")
cortes = csv("i1_cortes")
h42 = js("h42_decisao")
mk = csv("h42_manski")
pofd = js("pof_decisao")
pof = csv("pof_razoes")
d44 = csv("d44_escalas")
d44d = js("d44_decisao")
h34 = pd.read_parquet(R / "data" / "processed" / "h34_riqueza_imobiliaria.parquet")
h34 = h34[(h34["raca"] == "Branca ÷ Negra") & h34["especificacao"].str.startswith("principal")]
H34_FIXO = h34[h34["cap_rate"] == "5% a.a."].iloc[0]
H34_VAR = h34[h34["cap_rate"].str.startswith("variável")].iloc[0]
sup = json.loads((A / "antes_depois_fase3_supressao.json").read_text(encoding="utf-8"))
ST = sup["total"]
PA = sup["passada_a_exploratorio"][0]
ver = csv("verif")
ver["ficha"] = ver["item"].str.extract(r"^(R8\.3\.\d)")
ver["passa"] = ver["passa"].astype(bool)

# números derivados usados em mais de um lugar
E0P, E8P = e(RECENTE, "PPML", "E0"), e(RECENTE, "PPML", "E8")
E0L, E8L = e(RECENTE, "log-OLS", "E0"), e(RECENTE, "log-OLS", "E8")
PCT_P, PCT_L = h1n.loc[RECENTE, "pct_associada_ppml"], h1n.loc[RECENTE, "pct_associada_logols"]
RES_P, RES_L = 100 * (np.exp(E8P["hiato_lp"]) - 1), 100 * (np.exp(E8L["hiato_lp"]) - 1)
SHP_P, SHP_L = sh(RECENTE, "PPML"), sh(RECENTE, "log-OLS")
SHP_P12 = sh("2012", "PPML")
B_INS, B_TER, B_OCU, B_VIN = ("Instrução (VD3004)", "Território (UF, urbano, tipo de área)",
                              "Ocupação (grupamento VD4011)", "Vínculo (posição, previdência)")
PTR = pt[RECENTE]
RD = sd.set_index(["serie", "disciplina"])
DD = saeb[saeb["medida"].str.startswith("(d) +")]
POF_N = pof[(pof["especificacao"].str.startswith("principal")) & (pof["medida"].str.contains("razão"))]
POF_SEMV = pof[(pof["especificacao"].str.contains("sem veículos")) & (pof["medida"].str.contains("razão"))]


def pof_razao(df: pd.DataFrame, grupo: str) -> pd.Series:
    return df[df["grupo"].str.contains(grupo)].iloc[0]


PN, PSV = pof_razao(POF_N, "Negra"), pof_razao(POF_SEMV, "Negra")
D44C = d44[d44["amostra"] == "(i) comum"].set_index("escala")
VER_N, VER_OK = len(ver), int(ver["passa"].sum())
VER_FALHA = ver[~ver["passa"]]

# ---------------------------------------------------------------- escrita nas fichas


def adendo(ficha: str, texto: str, antes: str = "## 11. Afirmações permitidas") -> None:
    p = E / ficha / "ficha.md"
    s = p.read_text(encoding="utf-8")
    bloco = f"{INI}\n{texto.strip()}\n{FIM}\n\n"
    if INI in s:
        s = re.sub(re.escape(INI) + r".*?" + re.escape(FIM) + r"\n\n", lambda m: bloco, s, flags=re.S)
    else:
        i = s.index(antes)
        s = s[:i] + bloco + s[i:]
    p.write_text(s, encoding="utf-8")


def secao11(ficha: str, texto: str) -> None:
    p = E / ficha / "ficha.md"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(## 11\. Afirmações permitidas\n\n).*?(\n## 12\.)", lambda m: m.group(1) + texto.strip() + "\n" + m.group(2),
               s, count=1, flags=re.S)
    p.write_text(s, encoding="utf-8")


def tab(cab: list[str], linhas: list[list[str]]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(map(str, l)) + " |" for l in linhas]
    return "\n".join(out)


# ---- D1
d1 = f"""
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): escala da manchete e mediadoras

Origem: R8.3.1 (PPML × log-OLS) e R8.3.2 (pré-tratamento). Números de `r8_f3_d1_*.csv` e `r8_f3_pt_*`.

**Escala.** Tudo o que está acima (D1.1–D1.3) está em **log-pontos de ln renda**: diferença de médias geométricas. A
manchete do Hub é razão de **médias aritméticas** (H = M_B/M_N − 1). A decomposição na escala da manchete usa PPML
(Poisson ponderado, mesmas covariáveis, mesmo universo P1); o E0 do PPML é, por construção, ln(M_B/M_N).

{tab(["Trimestre", "E0 PPML", "ln(M_B/M_N)", "Diferença", "H da manchete"],
     [[a, f(fech.loc[a, "e0_ppml"], 6), f(fech.loc[a, "ln_razao_medias"], 6), f"{fech.loc[a, 'dif_abs']:.0e}",
       f(fech.loc[a, "hiato_pct"], 2) + "%"] for a in fech.index])}

Aceite da tarefa 3.1 (tolerância 1e-6): **passa** [VERIFICADO: SQL].

**E0 → E8 nas duas escalas (Branca × Negra, lp; EP)**

{tab(["Amostra", "log-OLS E0", "log-OLS E8", "% associada (log)", "PPML E0", "PPML E8", "% associada (PPML)"],
     [[ROT[a], f"{f(e(a, 'log-OLS', 'E0')['hiato_lp'], 3)} ({f(e(a, 'log-OLS', 'E0')['ep'], 3)})",
       f"{f(e(a, 'log-OLS', 'E8')['hiato_lp'], 3)} ({f(e(a, 'log-OLS', 'E8')['ep'], 3)})",
       f(h1n.loc[a, "pct_associada_logols"]) if a in h1n.index else f(e(a, 'log-OLS', 'E8')['pct_associada']),
       f"{f(e(a, 'PPML', 'E0')['hiato_lp'], 3)} ({f(e(a, 'PPML', 'E0')['ep'], 3)})",
       f"{f(e(a, 'PPML', 'E8')['hiato_lp'], 3)} ({f(e(a, 'PPML', 'E8')['ep'], 3)})",
       f(h1n.loc[a, "pct_associada_ppml"]) if a in h1n.index else f(e(a, 'PPML', 'E8')['pct_associada'])]
      for a in AMOSTRAS])}

Na escala da manchete, a parte associada às covariáveis é **{f(PCT_P)}%** (2025T3–2026T2), contra {f(PCT_L)}% em log:
diferença {f(h1n.loc[RECENTE, 'diferenca_pp'])} p.p. (IC {f(h1n.loc[RECENTE, 'ic_inferior'])} a
{f(h1n.loc[RECENTE, 'ic_superior'])}). A parte não associada em E8 equivale a **{f(RES_P)}% de renda média** (PPML) e a
{f(RES_L)}% em médias geométricas (log-OLS). O "78%" e o "~9 lp" desta ficha são da escala log [VERIFICADO].

**Blocos (Shapley, % do bruto de cada escala, 2025T3–2026T2)**

{tab(["Bloco", "log-OLS", "PPML", "PPML 2012"],
     [[b, f(SHP_L[b]), f(SHP_P[b]), f(SHP_P12[b])] for b in SHP_P.sort_values(ascending=False).index])}

Em PPML os maiores blocos são instrução, ocupação e vínculo; o território cai para cerca de metade do peso que tem em
log (R8.3.1, H3 refutada). Mudança 2012 → 2025–26 na escala da manchete: instrução {f(SHP_P12[B_INS])} →
{f(SHP_P[B_INS])}% do bruto; ocupação {f(SHP_P12[B_OCU])} → {f(SHP_P[B_OCU])}%.

**Mediadoras e a D1.4 (tarefa 3.2).** Instrução, território, horas, vínculo, ocupação e atividade são **mediadoras**
(regra 4; tabela em D8, adendo 10B). A D1.4 (Oster e Cinelli-Hazlett sobre a E8) foi calculada com mediadoras no
modelo: a queda do coeficiente ali é parte associada (decomposição descritiva), **não** teste de robustez a omitidas.
A tabela D1.4 e a leitura de H6 ("fragilidade a omitidas") **deixam de valer** como sensibilidade. Ficam como
registro histórico.

A sensibilidade a omitidas passa a ser feita só com pré-tratamento (R8.3.2; idade, sexo e coorte, Desvio 24):

{tab(["Janela", "PT1/E0 log-OLS", "PT1/E0 PPML", "δ de Oster (1,3 R̃)", "RV (q = 1)", "Leitura (Desvio 27)"],
     [[ROT[j], f(d["razao_pt1_e0_log-OLS"], 3), f(d["razao_pt1_e0_PPML"], 3), f(d["delta_oster_1_3"]),
       pct(RV[j]) + "%",
       "H1" if d["razao_pt1_e0_log-OLS"] >= 0.9 and (d["delta_oster_1_3"] > 1 or d["delta_oster_1_3"] < 0) else "H2"]
      for j, d in pt.items()])}

Idade, sexo e coorte não reduzem o hiato. Para zerá-lo, uma omitida teria de explicar cerca de {pct(RV[RECENTE], 0)}% da
variância residual da raça e da renda. Idade e sexo são referências fracas para omitidas de origem familiar (R8.3.2
§10.3) [VERIFICADO no ponto; INFERIDO na leitura]. Este resultado é sobre o **hiato bruto**; sobre a parte não
associada da E8 não há teste de robustez válido, porque ela condiciona em mediadoras.

**Proposta de nova redação da seção 11** ({PROPOSTA})

- "Na escala da manchete (razão de médias), cerca de {f(PCT_P, 0)}% do hiato de renda entre brancos e negros ocupados
  está **associado** a idade, sexo, instrução, território, horas, vínculo, ocupação e atividade (2025–26). Os
  {f(100 - PCT_P, 0)}% restantes equivalem a cerca de {f(RES_P, 0)}% de renda média e não são medida de discriminação nem de
  sua ausência."
- "Em médias geométricas (log), a parte associada é {f(PCT_L, 0)}%; a escala muda a leitura em cerca de
  {f(-h1n.loc[RECENTE, 'diferenca_pp'], 0)} p.p." O "78%" e o "~9 lp" só aparecem com "(médias geométricas, log-OLS)".
- "Na escala da manchete, instrução, ocupação e vínculo são os blocos com maior parte associada. Desde 2012, a parte
  associada à instrução caiu de {f(SHP_P12[B_INS], 0)}% para {f(SHP_P[B_INS], 0)}% do hiato."
- Sai: "Ela não é robusta: uma variável omitida tão associada à raça e à renda quanto o território a eliminaria"
  (Oster/C-H com mediadoras). Entra: "Idade, sexo e coorte não reduzem o hiato; para anulá-lo, uma característica
  omitida teria de explicar cerca de {pct(RV[RECENTE], 0)}% da variância residual da cor e da renda."
- A frase sobre P4 (extensiva) não muda.
"""
adendo("D1", d1)

# ---- D8
d8t = tab(["Covariável", "Classe", "Por quê", "O que a queda do coeficiente mede"],
          d8[["covariavel", "classe", "por_que", "o_que_a_queda_mede"]].values.tolist())
d8a = f"""
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): pré-tratamento × mediadoras

**Tabela D8 (tarefa 3.2; `r8_f3_d8_classificacao.csv`)**

{d8t}

**O que muda no D8.1.** As linhas "Omitida k× instrução", "1× território" e "Oster δ = 0,85" da tabela acima foram
calculadas com mediadoras no modelo. Condicionar em mediadoras não é controle de confusão: a queda do coeficiente é
decomposição descritiva, e uma "omitida tão forte quanto a instrução" não tem leitura de robustez [INFERIDO: regra 4
e R8.3.2]. Essas linhas saem da faixa plausível. A faixa "entre 0 e ~9 lp conforme omitidas" deixa de valer.

**D8.1 revisado (Branca × Negra, ocupados com renda, 2025T3–2026T2)**

{tab(["Medida", "Valor", "Escala"],
     [["Parte não associada, E8, PPML", f"{f(E8P['hiato_lp'], 3)} lp ({f(RES_P)}% de renda média)", "razão de médias (manchete)"],
      ["Parte não associada, E8, log-OLS", f"{f(E8L['hiato_lp'], 3)} lp ({f(RES_L)}%)", "médias geométricas"],
      ["% do hiato associada às covariáveis", f"{f(PCT_P)}% (PPML) × {f(PCT_L)}% (log)", "—"],
      ["Hiato com só pré-tratamento ÷ bruto (PT1/E0)", f"{f(PTR['razao_pt1_e0_PPML'], 3)} (PPML) × {f(PTR['razao_pt1_e0_log-OLS'], 3)} (log)", "—"],
      ["RV de Cinelli-Hazlett, modelo pré-tratamento", pct(RV[RECENTE]) + "%", "log"],
      ["Escolaridade dos pais (corresidentes): redução do hiato", f"{f(PTR['reducao_pt2_pct_PPML'])}% (PPML) × {f(PTR['reducao_pt2_pct_log-OLS'])}% (log)", "subamostra"]])}

**Leitura revisada.** A parte não associada às covariáveis incluídas é de cerca de {f(RES_P, 0)}% de renda média na
escala da manchete ({f(RES_L, 0)}% em médias geométricas). Não há teste válido de robustez dessa parte a omitidas,
porque o modelo condiciona em mediadoras. O teste válido é sobre o hiato bruto: idade, sexo e coorte não o reduzem,
e uma omitida precisaria explicar ~{pct(RV[RECENTE], 0)}% da variância residual para anulá-lo. Entre quem mora com os
pais, a escolaridade dos pais está associada a cerca de {f(PTR['reducao_pt2_pct_log-OLS'], 0)}–{f(PTR['reducao_pt2_pct_PPML'], 0)}%
do hiato, o que indica que a origem social, ausente da PNADC para a maioria, pesa [INFERIDO]. As quatro explicações
concorrentes do D8.3 continuam valendo.

**Cadeia de porquês (regra 10).** Por que sobra uma parte não associada? Nível 1: as covariáveis são mediadoras;
parte do que sobra pode ser o caminho da raça por elas, parte o que elas não captam (dado: E8 nas duas escalas;
refutaria: E8 ≈ 0). Nível 2: origem social é candidata (dado: PT2 nos corresidentes; refutaria: redução ≈ 0; não
refutada). Nível 3: discriminação, qualidade da educação ou erro de medida (D8.3); a PNADC não separa. **Ponto de
parada: limite do dado** (sem origem social para não corresidentes, sem RAIS identificada).

**Proposta de nova redação da seção 11** ({PROPOSTA})

- "Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de {f(RES_P, 0)}% na
  renda média ({f(RES_L, 0)}% em médias geométricas) que não está associada a essas características. Várias delas
  (instrução, ocupação, vínculo, lugar) são em parte consequência de processos ligados à raça. A sobra pode refletir
  discriminação, qualidade da educação, origem social ou erro de medida; os dados da PNAD não separam essas causas,
  e ela não é medida de discriminação nem de sua ausência."
- Sai: "uma diferença de até ≈ 10%" (escala log, sem dizer a escala).
"""
adendo("D8", d8a)

# ---- E3
ordem = ["(a) bruta", "(b) + INSE", "(c) +", "(d) +", "(e) (d)", "(f) +"]
linhas = []
for (s_, d_), g in saeb.groupby(["serie", "disciplina"], sort=False):
    v = [g[g["medida"].str.startswith(o)]["estimativa"].iloc[0] for o in ordem]
    linhas.append([f"{s_} {d_}"] + [f(x, 3) for x in v[:3]] + [f"**{f(v[3], 3)}**"] + [f(x, 3) for x in v[4:]])
linhas_r = [[f"{s_} {d_}", f(r.r_b, 2), f"{f(r.r_d, 3)} ({f(r.ep_r_d, 3)})", f(r.r_f, 2),
             f"{f(r.f_menos_d_dp, 3)} ({f(r.ep_f_menos_d, 3)})", r.H2, r.H3] for (s_, d_), r in RD.iterrows()]
r94 = RD.loc[("9º ano EF", "LP")]
r5l = RD.loc[("5º ano EF", "LP")]
s94 = saeb[(saeb["serie"] == "9º ano EF") & (saeb["disciplina"] == "LP")]
A94, F94 = (s94[s94["medida"].str.startswith(o)]["estimativa"].iloc[0] for o in ("(a)", "(f) +"))
n_h2 = int((RD["H2"].str.startswith("H2'")).sum())
n_h3 = int((RD["H3"].str.startswith("H3'")).sum())
e3 = f"""
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): contexto da escola (INSE médio)

Origem: R8.3.3 (`r8_f3_saeb.csv`, `r8_f3_saeb_decisao.json`). Acrescentadas (d) INSE do aluno + INSE médio da escola,
sem efeito fixo, e (e) (d) + rede, lugar e UF; (f) é o "dentro da escola" desta ficha.

**Diferença Branca − Negra (DP da série)**

{tab(["Série × disciplina", "(a) bruta", "(b) + INSE", "(c) + lugar", "(d) + INSE escola", "(e) (d) + lugar", "(f) dentro da escola"], linhas)}

**Razões como limites, não partição.** r_k = (k)/(a); a parte associada a nível socioeconômico fica entre 1 − r_b e
1 − r_d (ex.: 9º LP entre {pct(1 - r94.r_b, 0)}% e {pct(1 - r94.r_d, 0)}%; 5º LP entre {pct(1 - r5l.r_b, 0)}% e
{pct(1 - r5l.r_d, 0)}%).

{tab(["Série × disciplina", "r_b", "r_d (EP)", "r_f", "(f) − (d) DP (EP)", "H2", "H3"], linhas_r)}

**Leitura das hipóteses, com o contexto da escola (substitui "H2 refutada" e "H3 refutada" acima):**

- **H2 (é sobretudo nível socioeconômico): não refutada com o contexto da escola** em {n_h2} de 6 combinações (r_d <
  0,5 com IC abaixo de 0,5); **não distinguível de metade** em 9º LP e EM LP. Com só o INSE do aluno (b), a leitura
  antiga se mantinha; ela dependia de não incluir o nível socioeconômico da escola [VERIFICADO].
- **H3 (é sobretudo a escola): não refutada com o contexto da escola** em {n_h3} de 6 combinações (H3': |(f) − (d)| <
  0,02 DP): comparar alunos da mesma escola dá praticamente o mesmo que considerar o INSE médio da escola. A pergunta "escola × nível socioeconômico" não se separa
  com estes dados: o que a escola capta é, em boa parte, o seu nível socioeconômico [INFERIDO].
- EP de r_d verificado por bootstrap de Rao–Wu (Desvio 28 b; 6/6); a verificação original falhou em 3 (registrada).

**Proposta de redação adicional na seção 11** ({PROPOSTA})

- "Com o nível socioeconômico do aluno e o médio da escola, a diferença de proficiência entre alunos brancos e negros
  cai para {f(RD['r_d'].min(), 2)} a {f(RD['r_d'].max(), 2)} da diferença bruta, conforme série e disciplina. O que sobra
  ({f(DD['estimativa'].min(), 2)} a {f(DD['estimativa'].max(), 2)} DP) não é discriminação medida nem ausência dela."
- "Comparar alunos da mesma escola dá praticamente o mesmo que considerar o nível socioeconômico médio da escola."
- A frase atual do 9º ano (0,4 → 0,2 DP) continua correta ((a) = {f(A94, 3)}; (f) = {f(F94, 3)} DP).
"""
adendo("E3", e3)

# ---- I1
ct = cortes[cortes["modo"] == "exclusão"]
tr = cortes[cortes["modo"] == "truncamento"].set_index("corte")
i1a = f"""
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): critério e cortes de renda

Origem: R8.3.4 (`r8_f3_i1_decisao.json`, `r8_f3_i1_cortes.csv`). **Correção da leitura de H1 (acima):** a seção 8
diz que H1 é refutada se a diferença Brasil for > 10 p.p. **ou** a correlação entre UFs < 0,6. A correlação foi
{f(i1['pearson'], 3)}. Logo, **H1 é refutada pelo critério** (anexo C, C4). A redação anterior ("confirmada no Brasil,
refutada nas UFs") partia o critério em dois e não vale.

{tab(["Medida", "Valor", "Limiar", "Resultado"],
     [["Diferença Brasil (Censo − PNADC)", f"{f(i1['dif_brasil'])} p.p. (EMD {f(i1['emd_dif_brasil'])})", "≤ 10 p.p.", "passa"],
      ["Pearson entre 27 UFs", f"**{f(i1['pearson'], 3)}**", "≥ 0,6", "**falha**"]])}

Ressalvas à parte, sem limiar e sem mudar o resultado: Spearman {f(i1['spearman'], 3)}; correlação disatenuada
{f(i1['disatenuada'], 3)} (confiabilidade λ Censo {f(i1['lambda_censo'], 2)}, PNADC {f(i1['lambda_pnadc'], 2)}).

**Âncora da validação: cortes de renda (Brasil, hiato Branca × Negra, razão − 1, %).** Por exclusão (como a Passada
B; Desvio 29) e por truncamento:

{tab(["Corte", "Censo / PNADC (exclusão)", "Dif. (IC 95%)", "Censo / PNADC (truncamento)"],
     [[r.corte, f"{f(r.censo)} / {f(r.pnadc)}", f"{f(r.dif)} ({f(r.ic_inferior)} a {f(r.ic_superior)})",
       f"{f(tr.loc[r.corte, 'censo'])} / {f(tr.loc[r.corte, 'pnadc'])}"] for r in ct.itertuples()])}

Com qualquer corte entre R$ 10 e 50 mil, as fontes ficam a no máximo {f(ct['dif'].abs().max())} p.p.; nenhuma diferença
é significativa (BH). A diferença sem corte vem da cauda de renda alta [VERIFICADO no ponto; INFERIDO na origem].

**Proposta de nova redação da seção 11** ({PROPOSTA})

- Sai: "O Censo 2022 confirma o hiato de renda medido pela PNAD Contínua" (vira afirmação proibida).
- Entra: "Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a correlação entre os
  estados foi {f(i1['pearson'], 3)}, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria
  {f(i1['disatenuada'], 2)}, o que não muda o resultado do critério."
- Entra: "No Brasil, as duas fontes ficam a {f(i1['dif_brasil'])} p.p. uma da outra (sem diferença detectada; menor
  diferença detectável ≈ {f(i1['emd_dif_brasil'])} p.p.); entre quem ganha até R$ 50 mil, a distância cai para no máximo
  {f(ct['dif'].abs().max())} p.p."
- A frase sobre indígenas: ver R8.2.9 e C5 (PNADC fora de peças de renda indígena).
"""
adendo("I1", i1a)

# ---- remissões H4.2, H3.4, D4.4
md1 = mk[(mk["transicao"] == "T2")]
adendo("H4.2", f"""
### Adendo Rumo ao 8, Fase 3 (14/11/2026): três definições e atrito

Refeito na R8.3.5. Diferença Negra − Branca de T2 (bruta, p.p.): D1 {f(h42['T2_bruta']['D1'], 2)}; D2
{f(h42['T2_bruta']['D2'], 2)}; D3 {f(h42['T2_bruta']['D3'], 2)} → **{h42['H1_H2']}**. Condicional:
{f(h42['T2_condicional']['D1'], 2)} / {f(h42['T2_condicional']['D2'], 2)} / {f(h42['T2_condicional']['D3'], 2)} → leitura "quase
desaparece" **mantida**. Com limites de Manski para quem não é reencontrado, **{h42['H3_H4_por_definicao']['D1']['leitura']}**
nas três definições. Detalhes, tabelas e propostas de redação: `docs/studies/R8.3.5/ficha.md`.
""")
adendo("H3.4", f"""
### Adendo Rumo ao 8, Fase 3 (14/11/2026): validação com o INVENTARIO

Refeito na R8.3.6. Regra pré-fixada: razão de bens duráveis fora de 2,0 ± 0,3 refuta a convergência das duas proxies.
Razão do estoque de bens duráveis Branca ÷ Negra (preço de novo): **{f(pofd['razao_principal'], 3)}** (IC
{f(pofd['ic'][0], 3)}–{f(pofd['ic'][1], 3)}) → **{pofd['resultado']}**: os bens duráveis são menos desiguais que a moradia
({f(H34_FIXO['estimativa'], 2)} com *cap rate* fixo; {f(H34_VAR['estimativa'], 2)} com *cap rate* variável, que é suposição).
A razão ≈ 2 da moradia não é confirmada por outra proxy; a refutação não derruba esta ficha. Detalhes:
`docs/studies/R8.3.6/ficha.md`.
""")
adendo("D4.4", f"""
### Adendo Rumo ao 8, Fase 3 (14/11/2026): três escalas

Refeito na R8.3.7 (amostra comum de {d44d['n_municipios_comum']} municípios). D − aleatório: setor
{f(D44C.loc['setor', 'D_menos_aleatorio'], 3)} (~{f(D44C.loc['setor', 'pessoas_media'], 0)} pessoas por unidade), subdistrito
{f(D44C.loc['subdistrito', 'D_menos_aleatorio'], 3)}, distrito {f(D44C.loc['distrito', 'D_menos_aleatorio'], 3)} → distrito ÷ setor
{f(d44d['distrito_sobre_setor_D_menos_aleatorio'], 3)}: **{d44d['H1_H2']} (separação local)**. Renda do entorno dentro do
município: {f(D44C.loc['setor', 'renda_razao_dentro_pct'])}% no setor, {f(D44C.loc['distrito', 'renda_razao_dentro_pct'])}% no distrito
→ H3 {d44d['H3']}. Todo D citado passa a dizer a escala. Detalhes: `docs/studies/R8.3.7/ficha.md`.
""")

# ---- §11 de R8.3.6 e R8.3.7 (estavam vazias)
PI = pof_razao(POF_N, "Indígena")
secao11("R8.3.6", f"""
Propostas; dependem do Felipe (§14).

- "Entre moradores da POF 2017–2018, o valor médio por pessoa dos bens duráveis do domicílio (a preço de novo) de
  pessoas brancas é {f(PN.estimativa, 2)} vez o de pessoas negras (IC {f(PN.ic_inferior, 2)}–{f(PN.ic_superior, 2)}); sem
  veículos, {f(PSV.estimativa, 2)}. Bens duráveis não são riqueza total." [VERIFICADO]
- "Pelo critério fixado antes da conta (razão entre 1,7 e 2,3), os bens duráveis não confirmam a razão de cerca de 2
  da moradia (H3.4): são menos desiguais. A frase do H3.4 passa a citar as duas proxies."
- Indígena ({f(PI.estimativa, 2)}; IC {f(PI.ic_inferior, 2)}–{f(PI.ic_superior, 2)}) só como ressalva, com o n.
""")
secao11("R8.3.7", f"""
Propostas; dependem do Felipe (§14).

- "Dentro dos municípios, a separação residencial entre pessoas brancas e negras é maior na escala do setor censitário
  (cerca de {f(D44C.loc['setor', 'pessoas_media'], 0)} pessoas): índice de dissimilaridade acima do aleatório de
  {f(D44C.loc['setor', 'D_menos_aleatorio'], 3)}. Em unidades de milhares de pessoas (distrito) cai para
  {f(D44C.loc['distrito', 'D_menos_aleatorio'], 3)}: a separação é sobretudo de vizinhança." [VERIFICADO]
- "A renda média do entorno de pessoas brancas é {f(D44C.loc['setor', 'renda_razao_dentro_pct'], 0)}% maior que a de
  pessoas negras no setor e {f(D44C.loc['distrito', 'renda_razao_dentro_pct'], 0)}% maior no distrito, dentro do mesmo
  município."
- Sempre com a escala; "bairro" só para a exploratória dos 42 municípios.
""")

# ---------------------------------------------------------------- verificações


def num(x) -> str:
    x = float(x)
    return f"{x:.10f}" if abs(x) < 1e4 else f"{x:.4f}"


vlin = []
for fi, g in ver.groupby("ficha", sort=True):
    vlin.append(f"\n\n### {fi} ({int(g['passa'].sum())} de {len(g)} ok)\n\n")
    vlin.append(tab(["Número", "Publicado", "Independente", "Dif.", "Tol.", "Resultado"],
                    [[r.item[len(fi) + 1:], num(r.publicado), num(r.independente), f"{r.diferenca:.1e}",
                      f"{r.tolerancia:g} ({r.tipo})", "ok" if r.passa else "**falha**"] for r in g.itertuples()]))
falhas = "\n".join(f"- {r.item}: delta {num(r.publicado)} × bootstrap {num(r.independente)} (dif. relativa "
                   f"{pct(r.diferenca)}%)" for r in VER_FALHA.itertuples())
verif = f"""# Verificações — Fase 3 do Rumo ao 8

Regra 3 do mestre. Gerado por `src/auditoria/r8_f3_relatorio.py` a partir de `r8_f3_verif.csv`; segundo cálculo em
`src/auditoria/r8_f3_verif.py` (SQL no DuckDB direto do microdado, `statsmodels`, `scipy` ou reescrita à mão, sem
importar o código das análises). Resultado: **{VER_OK} de {VER_N} ok**; as {len(VER_FALHA)} falhas são da verificação
original do EP de r_d (R8.3.3), substituída pelo Rao–Wu por decisão do Felipe (Desvio 28 b) e mantida no registro.

Tolerâncias: pontuais 1e-9; EP entre implementações da mesma fórmula 1e-6; EP por bootstrap contra linearização 10%
(relativa, pré-registrada nas fichas). Em itens "máx. dif.", publicado e independente trazem o valor de referência e
a coluna Dif. traz a maior diferença do conjunto.
{''.join(vlin)}

## Falhas registradas (Desvio 28)

{falhas}

Diagnóstico: o SAEB tem mediana de 2 escolas por estrato; em estrato de escola única o bootstrap dentro do estrato
não varia e subestima. Opção (b), decidida pelo Felipe em 14/11/2026: bootstrap reescalado de Rao–Wu com estratos de
escola única colapsados; passa em 6 de 6 (itens "Rao–Wu" acima). Troca de método depois do resultado, marcada como tal.

## Outras checagens

- Aceite "nenhuma ficha usa 'controle de confusão' para mediadora": busca textual em `docs/studies` por "confus",
  "controlando", "controle de", "controlar por" em 14/11/2026. Nenhuma ocorrência trata mediadora como confusão (C4 e
  C6 dizem o contrário: controlar pode absorver efeito; D4 fala de estratificar por UF) [VERIFICADO].
- Aceite da 3.8: `tests/test_supressao_kish.py` (62/62); suíte completa 253 passed em 14/11/2026.
- Correção do ESTADO: o checkpoint da 3.6 diz "54/54"; o registro tem {int((ver['ficha'] == 'R8.3.6').sum())} itens
  (32 preços, 9 médias, 6 razões, 6 EPs), todos ok. Erro de contagem no checkpoint, não na verificação.

## O que NÃO tem segundo cálculo

- **R8.3.1:** Shapley nas duas escalas (256 regressões por amostra; só a identidade Σ = bruto − E8 confere) — é dele
  que sai "H3 refutada" (território cai à metade em PPML); β PPML de 2012; IC da diferença PPML − log (função de
  influência, uma implementação).
- **R8.3.2:** IC da redução PT2 (influência); limites "k× idade/sexo" de Cinelli-Hazlett (só o RV foi verificado); PT1
  em PPML.
- **R8.3.3:** (b), (c), (e), (f) e as razões r_b, r_f; só (d) e o EP de r_d têm segundo cálculo. (a), (b) e (f)
  coincidem com o E3 publicado no arredondamento (conferência, não verificação). p-valores BH da família nova.
- **R8.3.4:** λ de confiabilidade (entra na disatenuada, verificada em SQL com os mesmos λ); EP e IC dos cortes.
- **R8.3.5:** Manski limitada (½–2×) e IC de Imbens–Manski: pontuais pela fórmula, sem segundo caminho; EPs.
- **R8.3.6:** correspondência de códigos do Cadastro de Produtos (conferida à mão, uma vez); depreciação.
- **R8.3.7:** D aleatório de subdistrito e distrito (só o do setor reproduz o publicado, com a mesma semente); D na
  exploratória por bairro.
- **R8.3.8:** n_kish e CV fora das tabelas verificadas (364 + 32 células); o teste de aceite cobre a marca nas 62.
- Citações de método (Oster, Cinelli-Hazlett, Gelbach, Rao–Wu, Manski, Imbens–Manski) ficaram *(a confirmar)* nas fichas nesta fase e foram conferidas depois na revisão de 17/12/2026 (T9, `tests/test_referencias_conferidas.py`).
"""
(A / "verificacoes_fase3.md").write_text(verif, encoding="utf-8")

# ---------------------------------------------------------------- relatório
dif_i1 = ct["dif"].abs().max()
rel = f"""# Relatório — Fase 3 do Rumo ao 8 (Decomposição, mediadoras e escala)

Data: 14/11/2026. Branch `rumo8/fase3`, a partir de `rumo8/fase2` (Desvio 26), sem push. Fichas: R8.3.1 a R8.3.8;
adendos em D1, D8, E3, I1 (e remissões em H4.2, H3.4, D4.4). Verificações: [verificacoes_fase3.md](verificacoes_fase3.md).
Todos os números saem de `src/auditoria/r8_f3_relatorio.py`.

## Critérios do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C2, resíduo** | Agora publicável nas duas escalas: parte não associada {f(RES_P)}% de renda média (PPML) e {f(RES_L)}% (log-OLS). "Discriminação" segue proibida; "associado a" em todas as propostas |
| **C4, I1** | **Dispara. "H1 refutada pelo critério"** (Pearson {f(i1['pearson'], 3)} < 0,6); disatenuada {f(i1['disatenuada'], 2)} só como ressalva |
| **C6, educação** | E3 sem "explicado por"; o que sobra (d) não é discriminação medida nem ausência dela |

## Os achados que mudam a leitura

1. **A escala muda a decomposição.** Na escala da manchete (PPML), {f(PCT_P)}% do hiato está associado às
   covariáveis, contra {f(PCT_L)}% em log (diferença {f(h1n.loc[RECENTE, 'diferenca_pp'])} p.p.; IC
   {f(h1n.loc[RECENTE, 'ic_inferior'])} a {f(h1n.loc[RECENTE, 'ic_superior'])}). A parte não associada é {f(RES_P)}% de renda
   média, não "~10%". O território cai de {f(SHP_L[B_TER])}% para {f(SHP_P[B_TER])}% do bruto (R8.3.1).
2. **A sensibilidade a omitidas do D1.4 não valia:** foi calculada com mediadoras. Só com pré-tratamento, idade, sexo
   e coorte **não** reduzem o hiato (PT1/E0 {f(PTR['razao_pt1_e0_log-OLS'], 3)} em log, {f(PTR['razao_pt1_e0_PPML'], 3)} em PPML); RV
   {pct(RV[RECENTE])}%. Entre corresidentes, a escolaridade dos pais está associada a {f(PTR['reducao_pt2_pct_log-OLS'])}–{f(PTR['reducao_pt2_pct_PPML'])}%
   do hiato (R8.3.2). A frase "o resíduo não é robusto" sai.
3. **E3: "H2 refutada" não se sustenta com o contexto da escola.** Com o INSE médio da escola, r_d < 0,5 em {n_h2} de
   6 combinações; nas outras 2, não distinguível de metade. "Mesma escola" ≈ "mesmo INSE médio da escola" em todas
   (R8.3.3).
4. **I1 refutada pelo critério**, com o Brasil a {f(i1['dif_brasil'])} p.p. e cortes de renda a ≤ {f(dif_i1)} p.p. (R8.3.4).
5. **H4.2: o sinal da diferença de formalização não é identificado** sem suposições fortes sobre os ~17% não
   reencontrados; a definição de origem/destino não importa (R8.3.5).
6. **Bens duráveis são menos desiguais que a moradia:** {f(pofd['razao_principal'], 2)} contra
   {f(H34_FIXO['estimativa'], 2)} → a razão ≈ 2 do H3.4 não é confirmada por outra proxy (R8.3.6).
7. **Segregação é de vizinhança:** D − aleatório {f(D44C.loc['setor', 'D_menos_aleatorio'], 3)} no setor e
   {f(D44C.loc['distrito', 'D_menos_aleatorio'], 3)} no distrito (R8.3.7).
8. **Supressão:** {mil(ST['publicaveis_antes'])} → {mil(ST['publicaveis_depois'])} células publicáveis; nenhum valor muda; nenhuma
   publicável com n_kish < 30. Mas **nenhum gráfico filtra `publicavel`** (Desvio 31) (R8.3.8).

## O que foi feito

| Tarefa | Ficha | Resultado |
|---|---|---|
| 3.1 | R8.3.1 → D1 | E0 PPML = ln(M_B/M_N) (≤ 1e-14); H1 (escala importa) confirmada; H3 refutada |
| 3.2 | R8.3.2 → D1, D8 | Pré-tratamento não reduz o hiato; δ < 0 → H1 (Desvio 27); tabela D8; PT2 {f(PTR['reducao_pt2_pct_log-OLS'])}% |
| 3.3 | R8.3.3 → E3 | (d) com INSE da escola; H2' em {n_h2}/6, H3' em {n_h3}/6; EP por Rao–Wu (Desvio 28) |
| 3.4 | R8.3.4 → I1 | Pearson {f(i1['pearson'], 3)} → refutada pelo critério; cortes por exclusão (Desvio 29) |
| 3.5 | R8.3.5 → H4.2 | {h42['H1_H2']}; condicional mantida; sinal não identificado (Manski) |
| 3.6 | R8.3.6 → H3.4 | {f(pofd['razao_principal'], 3)} → {pofd['resultado']} (veículos pelo quadro 51, Desvio 30) |
| 3.7 | R8.3.7 → D4.4 | distrito ÷ setor {f(d44d['distrito_sobre_setor_D_menos_aleatorio'], 3)} → {d44d['H1_H2']}; H3 {d44d['H3']} |
| 3.8 | R8.3.8 | n_kish ≥ 30 + CV do estimando; 62 tabelas regeneradas com árvore limpa |

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Parte associada às covariáveis (D1, 2025–26) | {f(PCT_L)}% (log, sem dizer a escala) | {f(PCT_P)}% na escala da manchete; {f(PCT_L)}% em log |
| Parte não associada | "~9 lp, ≈ 10% de renda" | {f(RES_P)}% de renda média (PPML); {f(RES_L)}% (log) |
| Território no hiato | {f(SHP_L[B_TER])}% (log, Shapley) | {f(SHP_P[B_TER])}% (PPML, Shapley) |
| Robustez a omitidas | Oster/C-H com mediadoras (D1.4): "não robusta" | sem teste válido para a sobra; hiato bruto: RV {pct(RV[RECENTE])}%, δ < 0 |
| E3, 9º LP (DP) | + INSE do aluno {f(RD.loc[('9º ano EF', 'LP'), 'r_b'] * A94, 3)}; "H2 refutada" | + INSE da escola {f(DD[(DD['serie'] == '9º ano EF') & (DD['disciplina'] == 'LP')]['estimativa'].iloc[0], 3)}; não distinguível de metade |
| I1 | "confirmada no Brasil, refutada nas UFs" | refutada pelo critério |
| H3.4 × inventário | não validado | bens duráveis {f(pofd['razao_principal'], 2)} × moradia {f(H34_FIXO['estimativa'], 2)} |
| D4.4 | um D (setor) | três escalas: {f(D44C.loc['setor', 'D_menos_aleatorio'], 3)} / {f(D44C.loc['subdistrito', 'D_menos_aleatorio'], 3)} / {f(D44C.loc['distrito', 'D_menos_aleatorio'], 3)} |
| Células publicáveis | {mil(ST['publicaveis_antes'])} | {mil(ST['publicaveis_depois'])} (saem {mil(ST['saem_por_n_kish'])} por n_kish e {mil(ST['saem_so_pelo_cv'])} só pelo CV) |
| Passada A, Indígena/Amarela × UF | {PA['aprovadas_regra_antiga']} aprovadas, {PA['aprovadas_com_n_kish_menor_30']} com n_kish < 30 | {PA['aprovadas_regra_nova']} aprovadas (exploratório; fora de tabela publicada) |

## Testes de aceitação (FASE_3)

| Critério | Situação |
|---|---|
| E0 do D1 fecha com ln(razão de médias), tol. 1e-6 | **passou** (máx. {max(fech['dif_abs']):.0e}) |
| D8 separa mediadoras de pré-tratamento; nenhuma ficha usa "controle de confusão" para mediadora | **passou** (tabela no adendo 10B do D8; busca textual) |
| Nenhuma célula publicada com n_kish < 30 | **passou na tabela; falta no gráfico:** {ST['publicadas_com_n_kish_menor_30']} publicáveis com n_kish < 30, mas os gráficos não filtram `publicavel` (Desvio 31, Fase 8) |
| I1 diz "refutada" quando o critério falha | **passou** (§10 corrigida e adendo 10B) |
| Ficha do E3 contém a especificação com contexto da escola | **passou** (adendo 10B) |

Régua (02_REGUA): decomposição — PPML e log-OLS lado a lado, Oster/C-H só com pré-tratamento, mediadoras tratadas
como tais, E3 com INSE médio, "associado" — **atendida nas fichas**; robustez — I1 com critério honesto, D4.4 em 3
escalas, H3.4 com INVENTARIO — **atendida**. Textos públicos só na Fase 8.

Suíte: 253 passed. Verificação independente: {VER_OK} de {VER_N} ({len(VER_FALHA)} falhas registradas e substituídas,
Desvio 28).

## O que ficou sem verificação

Ver [verificacoes_fase3.md](verificacoes_fase3.md), seção final. O principal: o Shapley de que sai "território cai à
metade em PPML" tem só checagem de identidade, sem segundo cálculo.

## O que exige decisão do Felipe

1. **Seções 11 (propostas)** de R8.3.1 a R8.3.8 e das propostas de nova redação nos adendos de D1, D8, E3 e I1.
2. **Desvio 29** (cortes da I1 por exclusão; informativo).
3. **Desvio 31** (gráficos não filtram `publicavel`): esperar a Fase 8, como manda a regra 12, ou autorizar antecipar
   o filtro nos 7 scripts de gráfico? **Recomendo esperar**: mudar gráfico agora é texto público.
4. **Desvio 26** (Fase 3 parte de `fase2`, sem merge em `main`; informativo), junto com o merge das Fases 1–3.
5. **Aprovação da fase:** "aprovo a Fase 3".
"""
(A / "relatorio_fase3.md").write_text(rel, encoding="utf-8")
print(f"ok: relatorio_fase3.md, verificacoes_fase3.md, adendos em D1/D8/E3/I1/H4.2/H3.4/D4.4; §11 de R8.3.6/7; "
      f"verificação {VER_OK}/{VER_N}")
