"""Rumo ao 8, Fase 5: escreve a seção 10 (resultados) das fichas EF a partir dos CSVs da auditoria; nenhum número é
digitado à mão. Cada ficha recebe um bloco entre `<!-- r8f5:<id>:inicio -->` e `<!-- r8f5:<id>:fim -->`, no lugar do
texto "(Preenchido depois de rodar.)"; rerrodar substitui o bloco (idempotente). A seção 11 recebe só uma PROPOSTA,
que vale com a decisão do Felipe.

Uso:
    python -m src.auditoria.r8_f5_fichas [EF1 ...]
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
# §11 aprovada pelo Felipe (texto citado da mensagem); ficha fora daqui continua com PROPOSTA
APROVADA = {"EF1": 'Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF1 aprovada"; ver seção 14). Texto público só na '
                   "Fase 8.",
            "EF2": 'Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF2 aprovada"; ver seção 14). Texto público só na '
                   "Fase 8.",
            "EF3": 'Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF3 aprovada"; ver seção 14). Texto público só na '
                   "Fase 8.",
            "EF4": 'Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF4 aprovada"; item do EF4.3 incluído com "proposta '
                   'do EF4.3 aprovada, pode incluir na seção 11"; ver seção 14). Texto público só na Fase 8.',
            "EF5": 'Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF5 aprovada"; ver seção 14). Texto público só na '
                   "Fase 8.",
            "EF6": 'Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF6 aprovada"; Desvio 51 (a); ver seção 14). Texto '
                   "público só na Fase 8.",
            "EF7": 'Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF7 aprovada"; ver seção 14). Texto público só na '
                   "Fase 8.",
            "EF8": 'Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF8 aprovada; vale a leitura principal"; ver seção '
                   "14). Texto público só na Fase 8."}
JAN = {"2012": "2012", "2016": "2016", "2025T3-2026T2": "2025T3–2026T2"}


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def sci(x) -> str:
    return f"{float(x):.1e}".replace(".", ",").replace("-", "−")


def tab(cab: list[str], linhas: list[list]) -> str:
    esc = lambda x: str(x).replace("|", "\\|")  # noqa: E731
    out = ["| " + " | ".join(map(esc, cab)) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(map(esc, li)) + " |" for li in linhas]
    return "\n".join(out)


def ic(lo, hi, n: int = 3) -> str:
    return f"[{f(lo, n)}; {f(hi, n)}]"


def escrever(ficha: str, sec10: str, sec11: str) -> None:
    p = E / ficha / "ficha.md"
    s = p.read_text(encoding="utf-8")
    ini, fim = f"<!-- r8f5:{ficha.lower()}:inicio -->", f"<!-- r8f5:{ficha.lower()}:fim -->"
    bloco = f"{ini}\n{sec10.strip()}\n{fim}"
    if ini in s:
        s = re.sub(re.escape(ini) + r".*?" + re.escape(fim), lambda m: bloco, s, flags=re.S)
    else:
        s = s.replace("## 10. Resultados\n\n(Preenchido depois de rodar.)", f"## 10. Resultados\n\n{bloco}", 1)
    ini11, fim11 = f"<!-- r8f5:{ficha.lower()}:s11:inicio -->", f"<!-- r8f5:{ficha.lower()}:s11:fim -->"
    b11 = f"{ini11}\n{sec11.strip()}\n{fim11}"
    if ini11 in s:
        s = re.sub(re.escape(ini11) + r".*?" + re.escape(fim11), lambda m: b11, s, flags=re.S)
    else:
        s = s.replace("## 11. Afirmações permitidas\n\n(Depois dos resultados.)", f"## 11. Afirmações permitidas\n\n{b11}", 1)
    assert ini in s and ini11 in s, f"{ficha}: marcadores não inseridos"
    p.write_text(s, encoding="utf-8")


# ===================================================================================================== #
def ef1() -> None:
    t = pd.read_csv(A / "r8_f5_ef1_niveis_elos.csv")
    p = pd.read_csv(A / "r8_f5_ef1_particao.csv")
    inc = pd.read_csv(A / "r8_f5_ef1_inclinacoes.csv")
    co = pd.read_csv(A / "r8_f5_ef1_coortes.csv")
    rep = pd.read_csv(A / "r8_f5_ef1_reproducao_e1.csv")
    rpl = pd.read_csv(A / "r8_f5_ef1_replicados.csv")
    ver = pd.read_csv(A / "r8_f5_ef1_verif.csv")
    dec = json.loads((A / "r8_f5_ef1_decisao.json").read_text(encoding="utf-8"))
    res = {(r["janela"], r["rival"], r["faixa"], r["def_ingresso"]): r for r in dec["resumos_todos"]}

    def val(jan, medida, comp, col="estimativa"):
        s = t[(t["janela"] == jan) & (t["medida"] == medida) & (t["comparacao"] == comp)]
        return s[col].iloc[0]

    # 10.1 reprodução
    l1 = [[r["medida"], r["raca"], f(r["e1_publicado"], 6), f(r["ef1"], 6), sci(r["dif_abs"]),
           "passa" if r["passa_1e-9"] else "**falha**"] for _, r in rep.iterrows()]
    # 10.2 níveis e elos Branca × Negra
    linhas = []
    for jan in ("2016", "2025T3-2026T2"):
        for tipo, med in [("nível", m) for m in ("N1 EF completo aos 16", "N2 EM completo aos 19",
                                                   "N3 ingressou no superior, 18–24", "N4 superior completo aos 25–29")] + \
                         [("elo no tempo", m) for m in t[t["tipo"] == "elo no tempo"]["medida"].unique()]:
            s = t[(t["janela"] == jan) & (t["medida"] == med) & (t["comparacao"] == "Branca / Negra")].iloc[0]
            fam = "sim" if str(s.get("familia", "")).startswith("EF1 conf") else "—"
            q = f(s["p_valor_bh"], 4) if fam == "sim" else "—"
            linhas.append([JAN[jan], med, f(val(jan, med, "Branca")), f(val(jan, med, "Negra")), f(s["dif_pp"]),
                           f(s["estimativa"], 3), ic(s["ic_inferior"], s["ic_superior"]), f(s["emd"], 3), q,
                           s["classe"] if tipo == "elo no tempo" else "—"])
    # 10.3 partição
    lp = []
    for jan in ("2012", "2016", "2025T3-2026T2"):
        q = p[(p["janela"] == jan) & (p["rival"] == "Negra") & (p["faixa"] == "25–29") & (p["def_ingresso"] == "c3")]
        for _, r in q.iterrows():
            lp.append([JAN[jan], r["elo"], f(r["ln_razao"], 3), f(r["parcela"] * 100), ic(100 * r["ic_inferior"],
                       100 * r["ic_superior"], 1), f(r["ep_parcela"] * 100, 2), f(r["ep_parcela_rao_wu"] * 100, 2),
                       f(r["shapley_pp"], 2), f(r["ep_shapley_pp"], 2)])
    ls = []
    for jan in ("2012", "2016", "2025T3-2026T2"):
        r = res[(jan, "Negra", "25–29", "c3")]
        h2, h3 = r["somas"]["H2 τ1+τ2"], r["somas"]["H3 τ3+τ4"]
        ls.append([JAN[jan], f(r["N4_Branca_pct"]), f(r["N4_rival_pct"]), f(r["L_total"], 3), f(r["ep_L"], 3),
                   f(100 * h2["soma"]) + " " + ic(100 * h2["ic_inferior"], 100 * h2["ic_superior"], 1),
                   f(100 * h3["soma"]) + " " + ic(100 * h3["ic_inferior"], 100 * h3["ic_superior"], 1),
                   r["dominante"], r["decisao_H2_H3"]])
    rw = p.dropna(subset=["razao_rw_delta"])
    # 10.4 coortes
    lc = []
    for amostra in inc["amostra"].unique():
        for _, r in inc[inc["amostra"] == amostra].iterrows():
            lc.append([amostra, r["elo"], f(r["inclinacao_por_5anos"], 4), ic(r["ic_inferior"], r["ic_superior"], 4),
                       "converge" if r["converge"] else ("diverge" if r["diverge"] else "IC inclui 0")])
    c25 = co[(co["amostra"].str.startswith("principal")) & (co["faixa"] == "25–29") & (co["comparacao"] == "Branca / Negra")]
    lcc = []
    for c in c25["coorte"].unique():
        g = c25[c25["coorte"] == c].set_index("elo")
        lcc.append([c, g.loc["N4", "anos_observados"].replace(",", ", "), f(g.loc["N4", "tau_Branca_pct"]),
                    f(g.loc["N4", "tau_rival_pct"])] + [f(g.loc[k, "ln_razao"], 3) for k in ("τ1", "τ2", "τ3", "τ4", "N4")])
    # 10.5 secundárias
    lsec = []
    for jan in ("2016", "2025T3-2026T2"):
        for rv in ("Preta", "Parda", "Indígena"):
            for k in ("τ1", "τ2", "τ3", "τ4", "P"):
                s = t[(t["janela"] == jan) & (t["tipo"] == "elo no tempo") & (t["elo_id"] == k) &
                      (t["comparacao"] == f"Branca / {rv}")].iloc[0]
                lsec.append([JAN[jan], f"Branca / {rv}", k, f(s["estimativa"], 3), ic(s["ic_inferior"], s["ic_superior"]),
                             f(s["p_valor_bh"], 3), s["classe"], "sim" if s["publicavel"] else "**não**"])
    lpar = []
    for jan in ("2016", "2025T3-2026T2"):
        for rv in ("Preta", "Parda", "Indígena"):
            r = res[(jan, rv, "25–29", "c3")]
            lpar.append([JAN[jan], rv, f(100 * r["somas"]["H3 τ3+τ4"]["soma"]),
                         ic(100 * r["somas"]["H3 τ3+τ4"]["ic_inferior"], 100 * r["somas"]["H3 τ3+τ4"]["ic_superior"], 1),
                         r["dominante"], r["decisao_H2_H3"].split(" (")[0]])
    # 10.6 sensibilidades
    lsen = []
    for jan in ("2016", "2025T3-2026T2"):
        for k, med30 in (("τ3", "τ3 ingresso | EM, 30–34"), ("τ4", "τ4 superior | ingresso, 30–34")):
            s = t[(t["janela"] == jan) & (t["medida"] == med30) & (t["comparacao"] == "Branca / Negra")].iloc[0]
            lsen.append([JAN[jan], med30, f(s["estimativa"], 3), ic(s["ic_inferior"], s["ic_superior"]), s["classe"]])
        r30 = res[(jan, "Negra", "30–34", "c3")]
        lsen.append([JAN[jan], "partição aos 30–34: τ3+τ4", f(100 * r30["somas"]["H3 τ3+τ4"]["soma"]) + "%",
                     ic(100 * r30["somas"]["H3 τ3+τ4"]["ic_inferior"], 100 * r30["somas"]["H3 τ3+τ4"]["ic_superior"], 1),
                     r30["decisao_H2_H3"].split(" (")[0]])
    so_grad = t[t["medida"].str.contains("só graduação") & (t["comparacao"] == "Branca / Negra")]
    base = t[t["medida"].isin(["τ3 ingresso | EM, 18–24", "τ4 superior | ingresso, 25–29"]) &
             (t["comparacao"] == "Branca / Negra")]
    dif_grad = float(np.max(np.abs(np.sort(so_grad["estimativa"].to_numpy()) - np.sort(base["estimativa"].to_numpy()))))
    conf = t[t["familia"].fillna("").str.startswith("EF1 conf")]
    n_dif = int((conf["classe"] == "difere").sum())
    igual = conf[conf["classe"] == "igual"]
    vp = ver[ver["tolerancia"] == 1e-9]
    ve = ver[ver["tolerancia"] == 1e-6]
    r26 = res[("2025T3-2026T2", "Negra", "25–29", "c3")]
    r16 = res[("2016", "Negra", "25–29", "c3")]
    p26 = p[(p["janela"] == "2025T3-2026T2") & (p["rival"] == "Negra") & (p["faixa"] == "25–29") &
            (p["def_ingresso"] == "c3")].set_index("elo")
    i_pr = inc[inc["amostra"].str.startswith("principal")].set_index("elo")
    sup = t[~t["publicavel"].astype(bool)]

    sec10 = f"""
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef1.py`; verificação `src/auditoria/r8_f5_ef1_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef1_*.csv`). Tudo abaixo sai dos CSVs (`src/auditoria/r8_f5_fichas.py`). Proporções em % do
universo da idade indicada; ln-razão = ln(τ_Branca/τ_Negra); IC 95% por linearização Estrato/UPA (método delta);
EMD = 2,80 × EP. Coorte = ano da entrevista − idade (aproximada; corte repetido, não painel).

**Leituras fixadas antes de rodar** (a §5 não dizia; nenhuma depois de ver número): (i) a família confirmatória de 10
testes usa os elos "no tempo" da tabela da §3 (τ1 aos 16, τ2 aos 19, τ3 aos 18–24, τ4 aos 25–29, P aos 15–17); as
versões aos 25–29 entram só na partição; (ii) T0 é relatado, fora da família (a §5 não o lista); (iii) as famílias
secundárias (Branca/Preta, Branca/Parda, Branca/Indígena) usam os mesmos 5 elos × 2 janelas; (iv) o ingresso (c3) é
definido dentro de quem tem EM completo, para a cadeia ser aninhada e a identidade exata; (v) estimativas de janela
empilham os 4 trimestres com o peso `V1028`, como o E1; (vi) a coorte 1980–84 aos 25–29 só tem os nascidos em
1983–84 (28–29 anos em 2012–13): parcial, mas dentro da regra da §3 ("algum trimestre"), então entra; está marcada
na tabela.

#### 10.1 Reprodução do E1 (aceite)

{tab(["medida", "raça", "E1 publicado", "EF1", "dif. absoluta", "tolerância 1e-9"], l1)}

#### 10.2 Níveis e elos, Branca × Negra

{tab(["janela", "medida", "Branca %", "Negra %", "dif. p.p.", "ln-razão", "IC 95%", "EMD", "q (BH, 10)", "regra §5"], linhas)}

Regra §5 nos 10 testes confirmatórios: **{n_dif} "difere"**, {len(igual)} "igual"
({", ".join(f"{r['elo_id']} em {JAN[r['janela']]}" for _, r in igual.iterrows())}: IC dentro de ±0,05 em log),
{int((conf["classe"] == "indeterminado").sum())} "indeterminado". Maior q entre os "difere":
{f(conf[conf["classe"] == "difere"]["p_valor_bh"].max(), 4)}. Acesso aos 6–14 (T0) é quase universal nos dois grupos (fora da
família; ln-razão {f(val("2025T3-2026T2", "T0 frequenta (6–14)", "Branca / Negra"), 3)} em 2025T3–2026T2).

#### 10.3 Partição multiplicativa aos 25–29 (identidade exata) e Shapley aditivo

{tab(["janela", "elo", "ln-razão", "parcela %", "IC 95% (delta)", "EP delta (p.p.)", "EP Rao–Wu (p.p.)", "Shapley p.p.", "EP"], lp)}

{tab(["janela", "N4 Branca %", "N4 Negra %", "ln(N4_B/N4_N)", "EP", "τ1+τ2 % [IC]", "τ3+τ4 % [IC]", "elo dominante", "H2 × H3"], ls)}

Soma das parcelas = 1 e soma do Shapley = N4_B − N4_N em todas as janelas (checagem por construção, não verificação).
Rao–Wu (200 réplicas, semente fixa, estratos de UPA única num pseudoestrato) ÷ delta: de {f(rw["razao_rw_delta"].min(), 2)}
a {f(rw["razao_rw_delta"].max(), 2)} nas 12 parcelas.

#### 10.4 Coortes aparentes (B4) e H4

Aos 25–29, sem 2020T2–2021T4 (principal):

{tab(["coorte", "anos observados", "N4 Branca %", "N4 Negra %", "ln τ1", "ln τ2", "ln τ3", "ln τ4", "ln N4"], lcc)}

Inclinação de ln(τ_B/τ_N) por grupo de 5 anos de nascimento (contraste OLS não ponderado nos pontos médios; EP pelo
desenho, com a covariância entre coortes que dividem UPAs):

{tab(["amostra", "elo", "inclinação", "IC 95%", "leitura"], lc)}

Aos 30–34 e 35–39 (coortes 1970–74 a 1995–99), só sensibilidade: `r8_f5_ef1_coortes.csv`.

#### 10.5 Preta, Parda e Indígena (famílias próprias, descritivas)

{tab(["janela", "comparação", "elo", "ln-razão", "IC 95%", "q (BH, família)", "regra §5", "publicável"], lsec)}

{tab(["janela", "rival", "τ3+τ4 %", "IC 95%", "elo dominante", "H2 × H3"], lpar)}

Células suprimidas pela regra R8.3.8 (n_kish ≥ 30 e CV ≤ 30%): {len(sup)} linhas
({"; ".join(f"{JAN[j]}: {n}" for j, n in sup.groupby("janela").size().items())}); comparações envolvidas:
{", ".join(sorted(sup["comparacao"].unique()))}; medidas: {", ".join(sorted(sup["medida"].unique()))}.

#### 10.6 Sensibilidades obrigatórias (§4)

{tab(["janela", "medida", "estimativa", "IC 95%", "regra / decisão"], lsen)}

"Frequenta graduação excluindo pós" (c3 só com graduação): idêntico à principal (maior diferença {sci(dif_grad)} em
log), porque quem frequenta pós já tem `VD3004` = 7.

#### 10.7 Verificação independente (regra 3)

- Pontuais (N_k, τ_k, ln-razões e parcelas de 2016 e 2025T3–2026T2) em DuckDB SQL direto do parquet com os códigos
  brutos: {int(vp["passa"].sum())} de {len(vp)} dentro de 1e-9 (maior diferença {sci(vp['diferenca'].max())}).
- EP das 10 ln-razões confirmatórias por linearização reescrita linha a linha: {int(ve["passa"].sum())} de {len(ve)}
  dentro de 1e-6 relativo (maior {sci(ve['diferenca'].max())}), **no mesmo universo de linhas** (6–34, com Indígena).
  Na primeira rodada a verificação lia 15–29 sem Indígena e divergia até 6,4e-5: o conjunto de UPAs por estrato muda
  n_h e a média das UPAs únicas. Não é erro de fórmula; a diferença fica em `r8_f5_ef1_ep_universo.csv`.
- Pesos replicados do IBGE contra Taylor, razão EP replicados ÷ Taylor nos 6 itens (τ1–τ4, P, N4), regra [0,9; 1,1]:
  **2025T2** (o trimestre da ficha; replicados baixados em 19/11/2026 pela decisão (b) do Desvio 41)
  {f(rpl[rpl["trimestre"] == "2025T2"]["razao"].min(), 3)} a {f(rpl[rpl["trimestre"] == "2025T2"]["razao"].max(), 3)},
  {int(rpl[rpl["trimestre"] == "2025T2"]["dentro_10pct"].sum())} de 6 dentro; 2026T2 (1ª rodada, mantida ao lado)
  {f(rpl[rpl["trimestre"] == "2026T2"]["razao"].min(), 3)} a {f(rpl[rpl["trimestre"] == "2026T2"]["razao"].max(), 3)},
  {int(rpl[rpl["trimestre"] == "2026T2"]["dentro_10pct"].sum())} de 6 dentro.

#### 10.8 Decisões pela regra pré-registrada

- **H1 (acesso inicial / herança de nível): {"refutada" if n_dif else "não refutada"}.** {n_dif} de 10 elos "difere"
  ({", ".join(f"{r['elo_id']} em {JAN[r['janela']]}" for _, r in conf[conf["classe"] == "difere"].iterrows())}). A
  permanência aos 15–17 (P) é "igual" pela regra; as transições de conclusão e ingresso, não.
- **H2 × H3:** τ3 + τ4 = {f(100 * r16["somas"]["H3 τ3+τ4"]["soma"])}% (2016) e
  {f(100 * r26["somas"]["H3 τ3+τ4"]["soma"])}% (2025T3–2026T2) de ln(N4_B/N4_N); decisão: 2016 "{r16["decisao_H2_H3"]}",
  2025T3–2026T2 "{r26["decisao_H2_H3"]}". **Elo dominante: {r16["dominante"]} (2016) e {r26["dominante"]}
  (2025T3–2026T2)**; parcela de τ3 = {f(100 * p26.loc["τ3", "parcela"])}% em 2025T3–2026T2 (τ3 = ingresso no superior
  dado o médio completo).
- **H4: {dec["H4"]["principal (sem 2020T2–2021T4)"]}** (com 2020–21: {dec["H4"]["sensibilidade (com 2020–21)"]}).
  Entre as coortes 1980–84 e 1995–99 (aos 25–29), inclinação de ln(τ_B/τ_N) por 5 anos: τ1
  {f(i_pr.loc["τ1", "inclinacao_por_5anos"], 3)}, τ2 {f(i_pr.loc["τ2", "inclinacao_por_5anos"], 3)}, τ3
  {f(i_pr.loc["τ3", "inclinacao_por_5anos"], 3)}, τ4 {f(i_pr.loc["τ4", "inclinacao_por_5anos"], 3)} (ICs na tabela 10.4).
- **Escalas lado a lado (descritivo, sem IC da mudança entre janelas):** de 2016 para 2025T3–2026T2, a parcela de
  τ3 + τ4 subiu e ln τ1 aos 25–29 foi de
  {f(p[(p["janela"] == "2016") & (p["rival"] == "Negra") & (p["faixa"] == "25–29") & (p["def_ingresso"] == "c3") & (p["elo"] == "τ1")]["ln_razao"].iloc[0], 3)}
  para {f(p26.loc["τ1", "ln_razao"], 3)}; a parcela é relativa, então ela sobe no superior também quando os elos da
  básica encolhem. Em N4, a razão caiu (ln {f(r16["L_total"], 3)} → {f(r26["L_total"], 3)}) e a diferença em p.p. foi
  de {f(r16["N4_Branca_pct"] - r16["N4_rival_pct"])} para {f(r26["N4_Branca_pct"] - r26["N4_rival_pct"])}. As duas escalas
  ficam juntas em qualquer frase.
- **Limites (§9):** razões de estoques, não trajetórias; a convergência por coorte pode ser composição de quem se
  declara negro (Fase 2: reclassificação) [HIPÓTESE, não testada aqui]; elos anteriores ao fundamental (pré-escola,
  aprendizado) não são vistos pela PNADC. Por que τ3 difere é a pergunta de EF2–EF6.
"""
    sec11 = f"""
{APROVADA["EF1"]}

- "Entre jovens de 25 a 29 anos (PNAD Contínua, 2025T3–2026T2), {f(r26['N4_Branca_pct'])}% dos brancos e
  {f(r26['N4_rival_pct'])}% dos negros têm superior completo. Na razão entre esses dois números, cerca de
  {f(100 * p26.loc['τ3', 'parcela'], 0)}% está associada à passagem do médio completo ao ingresso no superior e cerca de
  {f(100 * r26['somas']['H2 τ1+τ2']['soma'], 0)}% à conclusão do fundamental e do médio" — decomposição contábil
  multiplicativa, com a escala dita. [VERIFICADO: pontos por SQL independente]
- "Em cada transição de conclusão e ingresso observada, do fundamental à conclusão do superior, a proporção de quem
  passa é maior entre brancos do que entre negros. O acesso à escola dos 6 aos 14 anos e a frequência aos 15–17 de
  quem está entre o fundamental e o médio completos são praticamente iguais nos dois grupos (diferença dentro de ±5%,
  com o IC)." Sem "a diferença nasce em": elos anteriores ao fundamental não são vistos. [VERIFICADO]
- "Entre os nascidos em 1980–84 e em 1995–99, a razão branco/negro diminuiu em todas as transições, inclusive no
  ingresso e na conclusão do superior." Sempre com a ressalva: coorte aproximada em corte repetido; parte pode ser
  mudança de quem se declara negro. [INFERIDO]
"""
    escrever("EF1", sec10, sec11)


def ef2() -> None:
    P = "r8_f5_ef2_"
    sit = pd.read_csv(A / f"{P}situacao.csv")
    cond = pd.read_csv(A / f"{P}condicional.csv")
    cor = pd.read_csv(A / f"{P}corresidencia.csv")
    pai = pd.read_csv(A / f"{P}painel.csv")
    con = pd.read_csv(A / f"{P}painel_contrastes.csv")
    atr = pd.read_csv(A / f"{P}painel_atrito.csv")
    mot = pd.read_csv(A / f"{P}motivo.csv")
    ti = pd.read_csv(A / f"{P}trabalho_infantil.csv")
    fdr = pd.read_csv(A / f"{P}fdr.csv").set_index("teste")["q_bh"]
    ver = pd.read_csv(A / f"{P}verif.csv")
    rw = pd.read_csv(A / f"{P}ep_rao_wu.csv")
    dec = json.loads((A / f"{P}decisao.json").read_text(encoding="utf-8"))

    s = sit[sit["secundaria"].isna() & (sit["sexo"] == "Total") & sit["idade"].isin(["14–17", "18–19"])]
    l1 = [[JAN.get(r["janela"], r["janela"]), r["idade"], r["medida"], f(r["branca"]), f(r["negra"]),
           f(r["dif_n_b"]), ic(r["ic_inferior"], r["ic_superior"], 1), f(r["emd"])] for _, r in s.iterrows()]
    sx = sit[sit["secundaria"].isna() & (sit["sexo"] != "Total") & (sit["idade"] == "18–19") &
             sit["medida"].isin(["só trabalha", "nem estuda nem trabalha", "estuda e trabalha"])]
    l1s = [[JAN.get(r["janela"], r["janela"]), r["sexo"], r["medida"], f(r["branca"]), f(r["negra"]), f(r["dif_n_b"]),
            ic(r["ic_inferior"], r["ic_superior"], 1)] for _, r in sx.iterrows()]

    l2 = []
    for _, r in cond.iterrows():
        q = ""
        if r["especificacao"] == "(iii)":
            q = f(fdr.get(f"EF2.2 condicional (iii) {r['idade']} {r['janela']}", np.nan), 3)
        elif r["universo"] == "corresidentes":
            q = f(fdr.get(f"EF2.2 bruta {r['idade']} {r['janela']}", np.nan), 3)
        l2.append([r["janela"], r["idade"], r["universo"], r["especificacao"], r["estimador"], f(r["dif_n_b"], 2),
                   ic(r["ic_inferior"], r["ic_superior"], 2), f(r["emd"], 2),
                   f(r["R"], 2) if pd.notna(r.get("R")) else "—",
                   f(r["mqo_coef"], 2) if pd.notna(r.get("mqo_coef")) else "—", q])
    l2r = [[d["janela"], d["idade"], f(d["bruta"], 2), ic(*d["ic_bruta"], 2), f(d["condicional_iii"], 2),
            ic(*d["ic_cond"], 2), f(d["R"], 2), f"**{d['classe']}**"] for d in dec["regra_EF2.2"]]
    l2c = [[r["janela"], r["idade"], r["raca"], f(r["pct_corresidente"]), f(r["trabalha_corresidente"]),
            f(r["trabalha_nao_corresidente"]), f(r["dif_cor_menos_nao"]) + " ± " + f(Z95 * r["ep_dif"])]
           for _, r in cor.iterrows()]

    l3 = [[r["janela"], r["raca"], r["medida"], f(r["estimativa"], 2), f(r["ep"], 2), int(r["n"]),
           "sim" if r["publicavel"] else "não"] for _, r in pai.iterrows()]
    l3c = [[r["janela"], r["raca"], r["contraste"], f(r["estimativa"], 2), ic(r["ic_inferior"], r["ic_superior"], 2),
            f(r["emd"], 2), f(fdr.get(f"EF2.3 {r['contraste']} {r['raca']} {r['janela']}", np.nan), 3)]
           for _, r in con.iterrows()]
    l3a = [[r["janela"], r["raca"], int(r["n0"]), f(r["pareados_pct_n"]), f(r["pareados_pct_ponderado"])]
           for _, r in atr.iterrows()]

    m = mot[mot["secundaria"].isna() & ~mot["serie"].str.contains("·") & (mot["sexo"] != "Homem")]
    l4 = [[r["serie"], r["sexo"], r["motivo"], f(r["branca"]), f(r["negra"]), f(r["dif_n_b"]),
           ic(r["ic_inferior"], r["ic_superior"], 1)] for _, r in m.iterrows()]
    l4h = [[d["serie"], f(d["dif_n_b"], 2), ic(*d["ic"], 2), f"**{d['H5']}**"] for d in dec["H5"]]

    t = ti[ti["secundaria"].isna()]
    l5 = [[int(r["ano"]), r["idade"], f(r["branca"], 2), f(r["negra"], 2), f(r["dif_n_b"], 2),
           ic(r["ic_inferior"], r["ic_superior"], 2)] for _, r in t[t["idade"] == "5–17"].iterrows()]
    l5f = [[int(r["ano"]), r["idade"], f(r["branca"], 2), f(r["negra"], 2), f(r["dif_n_b"], 2),
            ic(r["ic_inferior"], r["ic_superior"], 2)]
           for _, r in t[t["idade"].isin(["14–15", "16–17"]) & t["ano"].isin([2016, 2025])].iterrows()]

    h = dec["hipoteses"]
    lh = [[k, f"**{v}**"] for k, v in h.items() if not k.startswith("nota")]
    l23 = [[d["janela"], "sim" if d["trabalho_precede_saida"] else "não",
            "; ".join(f"{k}: {'inclui 0' if v else 'exclui 0'}" for k, v in d["sem_ordem_detectada_por_raca"].items()),
            "; ".join(f"{k}: {'c > a' if v else 'não'}" for k, v in d["c_maior_que_a_por_raca"].items())]
           for d in dec["regra_EF2.3"]]
    pv = ver[ver["tolerancia"] == 1e-9]
    ev = ver[ver["tolerancia"] == 1e-6]

    sec10 = f"""
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef2.py`; verificação `src/auditoria/r8_f5_ef2_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef2_*.csv`; regras em `r8_f5_ef2_decisao.json`). Leituras fixadas antes de rodar: seção 13
(0e6fdf3). Desvios 42 (EF2.2 na Visita 5, 2016 e 2025) e 43 (EF2.4 em duas séries), decididos pelo Felipe antes de
qualquer resultado. Proporções em %, diferenças Negra − Branca em p.p.; EMD = 2,80 × EP.

**Hipóteses (§7–§8)**

{tab(["Hipótese", "Resultado pela regra"], lh)}

**EF2.1 — situação aos 14–17 e 18–19 (PNADC trimestral; sexo total)**

{tab(["Janela", "Idade", "Medida", "Branca", "Negra", "N − B", "IC 95%", "EMD"], l1)}

Por sexo, 18–19:

{tab(["Janela", "Sexo", "Situação", "Branca", "Negra", "N − B", "IC 95%"], l1s)}

**EF2.2 — diferença em Pr(trabalha), bruta e condicional (Visita 5; DFL com EP Rao–Wu, 200 réplicas)**

{tab(["Ano", "Idade", "Universo", "Espec.", "Estimador", "N − B (p.p.)", "IC 95%", "EMD", "R", "MQO (p.p.)", "q BH"], l2)}

Regra §5 (sobre (iii) e a bruta dos corresidentes):

{tab(["Ano", "Idade", "Bruta", "IC", "Condicional (iii)", "IC", "R", "Classe"], l2r)}

Viés de corresidência (% corresidente e Pr(trabalha) entre corresidentes × não):

{tab(["Ano", "Idade", "Raça", "% corresidente", "Trabalha (cores.)", "Trabalha (não cores.)", "Dif. ± 1,96 EP"], l2c)}

EP da bruta (corresidentes), Rao–Wu ÷ linearização: {", ".join(f(x, 3) for x in rw["razao_rw_taylor"])}.

**EF2.3 — ordem temporal no painel (14–17 em t; pares t → t+1)**

{tab(["Janela", "Raça", "Medida", "%", "EP", "n", "Publicável"], l3)}

{tab(["Janela", "Raça", "Contraste", "p.p.", "IC 95%", "EMD", "q BH"], l3c)}

{tab(["Janela", "Trabalho precede saída (b1 − b0 > 0 nas duas raças)", "b1 − b0", "c − a"], l23)}

Atrito (pessoas de 14–17 em t com visita ≤ 4, pareadas em t+1):

{tab(["Janela", "Raça", "n em t", "% pareado (n)", "% pareado (peso)"], l3a)}

**EF2.4 — motivo de não frequentar (14–29, fora da escola, sem médio; Trimestre 2; Desvio 43)**

{tab(["Série", "Sexo", "Motivo", "Branca", "Negra", "N − B", "IC 95%"], l4)}

H5 ("trabalho" pesa mais para negros):

{tab(["Série", "N − B em trabalho (p.p.)", "IC 95%", "H5"], l4h)}

Séries não comparáveis em nível através de 2019 (redação e códigos mudam). `V3034B` (motivo de ter deixado a escola)
só exploratória: `r8_f5_ef2_motivo_v3034b_exploratoria.csv`.

**EF2.5 — trabalho infantil (`SD06004`, Nota técnica 01/2020; Visita 5)**

{tab(["Ano", "Idade", "Branca", "Negra", "N − B", "IC 95%"], l5)}

{tab(["Ano", "Idade", "Branca", "Negra", "N − B", "IC 95%"], l5f)}

**Verificação (regra 3):** {int(ver["passa"].sum())} de {len(ver)}; pontuais {int(pv["passa"].sum())}/{len(pv)}
(máx. {sci(pv["diferenca"].max())}); EPs {int(ev["passa"].sum())}/{len(ev)} (máx. rel. {sci(ev["diferenca"].max())}).
"""
    def g(jan, fx, med, col="dif_n_b"):
        r = sit[(sit["janela"] == jan) & (sit["idade"] == fx) & (sit["medida"] == med) & (sit["sexo"] == "Total") &
                sit["secundaria"].isna()].iloc[0]
        return r
    J = "2025T3-2026T2"
    so_t, nn, est = g(J, "18–19", "só trabalha"), g(J, "18–19", "nem estuda nem trabalha"), g(J, "18–19", "só estuda")
    et = g(J, "18–19", "estuda e trabalha")
    nn16 = g("2016", "14–17", "nem estuda nem trabalha")
    r22 = {(d["janela"], d["idade"]): d for d in dec["regra_EF2.2"]}
    a25, b16 = r22[(2025, "14–17")], r22[(2016, "18–19")]
    q25 = fdr["EF2.2 bruta 14–17 2025"]
    bb = con[con["contraste"] == "b1 − b0"]
    ca = con[con["contraste"] == "c − a"]
    mt = {d["serie"]: d for d in dec["H5"]}
    af = mot[mot["secundaria"].isna() & (mot["motivo"] == "afazeres/cuidado") & ~mot["serie"].str.contains("·")]
    afm = af[af["sexo"] == "Mulher"]
    t517 = t[t["idade"] == "5–17"]
    sec11 = f"""
{PROPOSTA}

- "Aos 18–19 anos (PNAD Contínua, 2025T3–2026T2), a parcela de jovens negros que só trabalha é
  {f(so_t['dif_n_b'])} p.p. maior que a de brancos ({f(so_t['negra'])}% × {f(so_t['branca'])}%) e a que nem estuda nem
  trabalha, {f(nn['dif_n_b'])} p.p. maior ({f(nn['negra'])}% × {f(nn['branca'])}%); a que estuda (só estuda ou estuda e
  trabalha) é menor ({f(est['dif_n_b'] + et['dif_n_b'])} p.p.)." Aos 14–17, as diferenças ficam abaixo de 1 p.p. na janela
  recente (em 2016, nem-nem {f(nn16['dif_n_b'])} p.p.). Descritivo. [VERIFICADO: SQL independente]
- "Trabalhar não é, de forma robusta, mais frequente entre jovens negros: aos 18–19, negros trabalham menos que brancos
  (diferença bruta {f(b16['bruta'])} p.p. em 2016, IC {ic(*b16['ic_bruta'], 1)}); aos 14–17, a diferença bruta é de
  {f(a25['bruta'])} p.p. em 2025 (IC {ic(*a25['ic_bruta'], 1)}; q BH {f(q25, 3)}, não sobrevive à correção) e de
  {f(r22[(2016, '14–17')]['bruta'])} p.p. em 2016 (IC inclui 0)." A diferença racial aos 18–19 está em **não estudar**,
  não em trabalhar. [VERIFICADO]
- Regra EF2.2: "persiste" só em 2025, 14–17 (condicional {f(a25['condicional_iii'])} p.p., IC
  {ic(*a25['ic_cond'], 1)}, R = {f(a25['R'], 2)}): entre jovens de 14–17 com a mesma renda domiciliar per capita (sem a
  renda deles), a mesma escolaridade dos pais, UF, área, idade e sexo, a diferença não diminui. Frase permitida só com a
  bruta frágil ao lado e "no dado disponível"; nunca "não é pobreza". [INFERIDO: associação; covariáveis ligadas à raça
  (regra 4)]
- "No painel, entre quem frequenta a escola aos 14–17, quem trabalha sai da escola no trimestre seguinte com mais
  frequência ({f(bb['estimativa'].min())} a {f(bb['estimativa'].max())} p.p. a mais, nas duas raças e nas duas janelas),
  e quem já está fora da escola começa a trabalhar mais do que quem está dentro ({f(ca['estimativa'].min())} a
  {f(ca['estimativa'].max())} p.p.). As duas ordens aparecem juntas; a diferença racial em b1 − b0 é pequena." Proibido
  "abandonam porque trabalham" (choque comum não separado; atrito do painel 2–3 p.p. maior entre negros). [INFERIDO]
- "Entre jovens de 14–29 fora da escola sem o médio, 'precisa trabalhar' é motivo declarado com frequência um pouco
  **menor** entre negros ({f(mt['2016–18 (V3034)']['dif_n_b'])} p.p. em 2016–18; {f(mt['2019–25 (V3034C)']['dif_n_b'])}
  p.p. em 2019–25): H5 refutada pelo sinal. Afazeres domésticos e cuidado são mais declarados por negros
  ({f(af[af['sexo'] == 'Total']['dif_n_b'].min())} a {f(af[af['sexo'] == 'Total']['dif_n_b'].max())} p.p.), sobretudo
  por mulheres negras ({f(afm['dif_n_b'].min())} a {f(afm['dif_n_b'].max())} p.p.)." Motivo declarado (muitas vezes
  por outro morador) não é causa; liga-se ao R1 do EF5. [VERIFICADO: SQL independente para "trabalho"]
- "O trabalho infantil (conceito da Nota técnica 01/2020 do IBGE) atinge entre {f(t517['dif_n_b'].min(), 2)} e
  {f(t517['dif_n_b'].max(), 2)} p.p. a mais de crianças e adolescentes negros de 5–17 do que brancos, em todos os anos de
  2016 a 2025." [VERIFICADO]
"""
    if "EF2" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF2"])
    escrever("EF2", sec10, sec11)


# ===================================================================================================== #
def ef3() -> None:
    P = "r8_f5_ef3_"
    ser = pd.read_csv(A / f"{P}series.csv")
    et = pd.read_csv(A / f"{P}etapas.csv")
    den = pd.read_csv(A / f"{P}dentro.csv")
    exc = pd.read_csv(A / f"{P}exclusoes.csv")
    eco = pd.read_csv(A / f"{P}ecologico.csv")
    qual = pd.read_csv(A / f"{P}ecologico_qualidade.csv")
    ver = pd.read_csv(A / f"{P}verif.csv")
    dec = json.loads((A / f"{P}decisao.json").read_text(encoding="utf-8"))
    pp = lambda x: f(100 * x)  # noqa: E731
    icp = lambda lo, hi: ic(100 * lo, 100 * hi, 1)  # noqa: E731

    l_ser = [[JAN[r["janela"]], r["recorte"], pp(r["p_branca"]), pp(r["p_negra"]), pp(r["dif_negra_menos_branca"]),
              icp(r["ic_inferior"], r["ic_superior"]), f(r["p_valor_bh"], 3), "sim" if r["publicavel"] else "não"]
             for _, r in ser.iterrows()]
    l_ra = [[JAN[d["janela"]], d["serie_aparecimento"] or "—", f"**{d['classe']}**"] for d in dec["regra_A"]]
    l_rv = [[JAN[d["janela"]], d["serie_aparecimento"] or "—", d["classe"]] for d in dec["regra_A_v2009_exploratoria"]]
    l_den = [[JAN[r["janela"]], r["etapa"], pp(r["bruta"]), pp(r["dentro"]), f(r["R"], 2),
              ic(*json.loads(r["ic_R"]), 2), f(r["pct_negros_fora"], 2), f"**{r['classe']}**"] for _, r in den.iterrows()]
    l_et = [[JAN[r["janela"]], r["recorte"], pp(r["p_branca"]), pp(r["p_negra"]), pp(r["dif_negra_menos_branca"]),
             icp(r["ic_inferior"], r["ic_superior"])] for _, r in et.iterrows() if r["grupo"] != "transição"]
    l_tr = [[JAN[r["janela"]], pp(r["p_branca"]), pp(r["p_negra"]), pp(r["dif_negra_menos_branca"]),
             icp(r["ic_inferior"], r["ic_superior"])] for _, r in et.iterrows() if r["grupo"] == "transição"]
    l_ex = [[JAN[r["janela"]], r["raca"], f(r["pct_sem_data_nascimento"], 2), f(r["pct_sem_serie_valida"], 2)]
            for _, r in exc.iterrows()]
    pr = eco[eco["amostra"] == "principal (≥ 50% declaradas)"]
    l_b = [[r["etapa"], r["desfecho"], r["especificacao"], f(r["beta"], 2), ic(r["ic_inferior"], r["ic_superior"], 2),
            f(r["p_valor_bh"], 3) if pd.notna(r["p_valor_bh"]) else "—", f(r["emd"], 2), f(r["media_y"], 1),
            f"{int(r['escolas']):,}".replace(",", ".")] for _, r in pr.iterrows()]
    l_rb = [[d["etapa"], d["desfecho"], f"**{d['classe']}**"] for d in dec["regra_B"]
            if d["amostra"].startswith("principal")]
    sens = eco[~eco["amostra"].str.startswith("principal") & (eco["especificacao"] == "b2") &
               eco["desfecho"].isin(["reprovação", "abandono", "TDI"])]
    l_sb = [[r["amostra"], r["etapa"], r["desfecho"], f(r["beta"], 2), ic(r["ic_inferior"], r["ic_superior"], 2)]
            for _, r in sens.iterrows()]
    l_q = [[r["etapa"], f"{int(r['escolas_com_30+']):,}".replace(",", "."), f(r["pct_escolas_filtro_50"]),
            f(r["pct_nd_matriculas_todas"]), f(r["pct_nd_matriculas_filtro_50"]), f(r["corr_pct_nd_pct_negra"], 3)]
           for _, r in qual.iterrows()]
    pv, ev = ver[ver["tipo"] == "absoluta"], ver[ver["tipo"] == "relativa"]
    ok = ver["resultado"] == "ok"
    sec10 = f"""
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef3.py`; verificação `src/auditoria/r8_f5_ef3_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef3_*.csv`; regras em `r8_f5_ef3_decisao.json`). Leituras fixadas antes de rodar: seção 13
(79cae22); código commitado antes de rodar (84102f9). Desvio 45 (método da verificação do b2) registrado antes de rodar.

**Parte A — distorção idade-série (2+ anos; idade em 31/03), PNADC trimestral, frequenta EF/EM regular, 6–19 anos.**
Percentuais de quem está em cada série (corte repetido: quem já saiu da escola não entra).

{tab(["Janela", "Série", "Branca %", "Negra %", "N − B (p.p.)", "IC 95%", "q BH (24)", "Publicável"], l_ser)}

Regra A (§5; leitura 4 da §13):

{tab(["Janela", "Série de aparecimento", "Classe"], l_ra)}

Exclusões (% de quem frequenta EF/EM regular): sem data de nascimento e sem série válida (EM 4ª série, não seriado,
EF de 8 anos em 2016).

{tab(["Janela", "Raça", "Sem data de nascimento %", "Sem série válida %"], l_ex)}

Sensibilidade exploratória (fora do FDR): idade `V2009` para todos, inclusive quem não tem data de nascimento.

{tab(["Janela", "Série de aparecimento", "Classe"], l_rv)}

**Dentro de rede × área × UF (108 células), por etapa.** D_dentro = média das diferenças nas células ponderada pelos
estudantes negros; R = D_dentro ÷ bruta.

{tab(["Janela", "Etapa", "Bruta (p.p.)", "Dentro (p.p.)", "R", "IC 95% de R", "% negros fora", "Classe"], l_den)}

Por rede e área (descritivo):

{tab(["Janela", "Recorte", "Branca %", "Negra %", "N − B (p.p.)", "IC 95%"], l_et)}

**Transição EF → EM (15–17; frequenta EM ou tem EM completo | EF completo):**

{tab(["Janela", "Branca %", "Negra %", "N − B (p.p.)", "IC 95%"], l_tr)}

**Parte B — ecológica, escola a escola, 2024 (Censo Escolar + indicadores do INEP).** β = p.p. da taxa da escola por
10 p.p. a mais de matrículas negras (entre as declaradas, Educação Básica inteira); ponderado pelas matrículas da etapa;
EP CR1 por município. Não há amostra: o EP trata as escolas como realização de uma superpopulação. **Associação entre
escolas, não diferença entre alunos.**

{tab(["Etapa", "Desfecho", "Esp.", "β", "IC 95%", "q BH (18)", "EMD", "Média da taxa %", "Escolas"], l_b)}

Regra B (§5):

{tab(["Etapa", "Desfecho", "Classe"], l_rb)}

Sensibilidades de filtro (b2; exploratórias):

{tab(["Amostra", "Etapa", "Desfecho", "β", "IC 95%"], l_sb)}

Qualidade do campo cor/raça na amostra analítica (escolas em atividade com ≥ 30 matrículas na etapa):

{tab(["Etapa", "Escolas", "% com ≥ 50% declaradas", "% matrículas sem cor (todas)", "% sem cor (filtro 50%)",
      "Correlação % sem cor × % negra"], l_q)}

**Hipóteses:** H1 (atraso cedo) {dec['H1']['2016']} em 2016 e {dec['H1']['2025T3-2026T2']} em 2025T3–2026T2; H2
(atraso tardio) {dec['H2']['2016']} em 2016 e {dec['H2']['2025T3-2026T2']} em 2025T3–2026T2; H3 (onde se estuda):
"concentrado" em {sum(v == 'não refutada' for v in dec['H3'].values())} de 6 combinações etapa × janela, "persiste
dentro" em {sum(v == 'refutada' for v in dec['H3'].values())}, indeterminado nas demais; H4 (ecológica): {dec['H4']}.
O teste da fase "a diferença some dentro da mesma escola e série" não é executável (Desvio 38): **ponto de parada**.

**Verificação (regra 3):** {int(ok.sum())} de {len(ver)}; absolutas {int((pv['resultado'] == 'ok').sum())}/{len(pv)}
(máx. {sci(pv['diferenca'].max())}); relativas {int((ev['resultado'] == 'ok').sum())}/{len(ev)} (máx.
{sci(ev['diferenca'].max())}).
"""
    s = {(r["janela"], r["s"]): r for _, r in ser.iterrows()}
    J = "2025T3-2026T2"
    d = {(r["janela"], r["etapa"]): r for _, r in den.iterrows()}
    tr = {r["janela"]: r for _, r in et[et["grupo"] == "transição"].iterrows()}
    b2 = {(r["etapa"], r["desfecho"]): r for _, r in pr[pr["especificacao"] == "b2"].iterrows()}
    rv = {x["janela"]: x for x in dec["regra_A_v2009_exploratoria"]}
    e16, e25 = et[(et["grupo"] == "etapa") & (et["janela"] == "2016")], et[(et["grupo"] == "etapa") & (et["janela"] == J)]
    sec11 = f"""
{PROPOSTA}

- "Entre estudantes de 6 a 19 anos do ensino regular (PNAD Contínua), a parcela com 2 anos ou mais de atraso em relação
  à série é maior entre negros em quase todas as séries; em 2025T3–2026T2 a diferença fica entre
  {pp(ser[ser['janela'] == J]['dif_negra_menos_branca'].min())} e {pp(ser[ser['janela'] == J]['dif_negra_menos_branca'].max())}
  p.p. (em 2016, entre {pp(ser[ser['janela'] == '2016']['dif_negra_menos_branca'].min())} e
  {pp(ser[ser['janela'] == '2016']['dif_negra_menos_branca'].max())} p.p.)." Por etapa, a diferença caiu de
  {pp(e16['dif_negra_menos_branca'].min())}–{pp(e16['dif_negra_menos_branca'].max())} p.p. (2016) para
  {pp(e25['dif_negra_menos_branca'].min())}–{pp(e25['dif_negra_menos_branca'].max())} p.p. Corte repetido: cada série tem
  alunos diferentes, e quem saiu da escola não entra. [VERIFICADO: SQL independente em 3 séries]
- "Pela regra pré-fixada (3 p.p.), a diferença aparece no {dec['regra_A'][0]['serie_aparecimento']} em 2016 (anos
  iniciais) e no {dec['regra_A'][1]['serie_aparecimento']} em 2025T3–2026T2 (anos finais)." Obrigatório ao lado: no 4º e
  no 5º ano de 2025T3–2026T2 a diferença é {pp(s[(J, 4)]['dif_negra_menos_branca'])} e
  {pp(s[(J, 5)]['dif_negra_menos_branca'])} p.p., logo abaixo do limiar, e com a idade `V2009` (sensibilidade
  exploratória) a série de aparecimento recente passa a {rv[J]['serie_aparecimento']} (anos iniciais). Leitura permitida:
  "em 2016 o atraso já se formava nos anos iniciais; na janela recente ele é menor e cruza 3 p.p. por volta da passagem
  para os anos finais, com o limiar sensível à definição de idade". Proibido "o problema começa nos anos finais".
  [INFERIDO: depende do limiar]
- "Dentro da mesma rede, área e UF, a diferença de distorção nos anos iniciais e finais de 2016 é cerca de
  {f(d[('2016', 'anos iniciais')]['R'] * 100, 0)}% e {f(d[('2016', 'anos finais')]['R'] * 100, 0)}% da diferença bruta
  (a maior parte acompanha onde se estuda); no médio de 2016 e em todas as etapas da janela recente, a parcela que fica
  dentro ({f(min(d[(J, e)]['R'] for e in ('anos iniciais', 'anos finais', 'médio')) * 100, 0)}% a
  {f(max(d[(J, e)]['R'] for e in ('anos iniciais', 'anos finais', 'médio')) * 100, 0)}% em 2025T3–2026T2) não se
  distingue de metade." Rede, área e UF são mediadoras ligadas à raça (regra 4): "acompanha", nunca "explicado por".
  [INFERIDO]
- "A passagem do fundamental para o médio aos 15–17 quase não difere: entre quem concluiu o fundamental,
  {pp(tr[J]['p_negra'])}% dos negros e {pp(tr[J]['p_branca'])}% dos brancos estão no médio ou já o concluíram
  (2025T3–2026T2; diferença {pp(tr[J]['dif_negra_menos_branca'])} p.p., IC {icp(tr[J]['ic_inferior'], tr[J]['ic_superior'])};
  em 2016, {pp(tr['2016']['dif_negra_menos_branca'])} p.p., IC {icp(tr['2016']['ic_inferior'], tr['2016']['ic_superior'])})."
  [INFERIDO: descritivo sem segundo cálculo; fica fora de publicação até ser verificado]
- "Dentro do mesmo município, escolas com mais estudantes negros têm taxas maiores de reprovação, abandono e distorção:
  10 p.p. a mais de matrículas negras acompanham {f(b2[('anos finais', 'TDI')]['beta'], 1)} p.p. a mais de distorção nos
  anos finais e {f(b2[('médio', 'TDI')]['beta'], 1)} p.p. no médio (2024; associação entre escolas)." Obrigatório: "não
  mostra que o aluno negro reprova ou abandona mais (falácia ecológica); a cor/raça é da Educação Básica inteira da
  escola, e {f(qual['pct_nd_matriculas_todas'].min(), 0)}–{f(qual['pct_nd_matriculas_todas'].max(), 0)}% das matrículas
  dessas escolas não têm cor declarada". [VERIFICADO: β e EP por caminho independente (Desvio 45)]
- Ponto de parada: o fluxo individual por raça (reprovação, abandono, transição série a série do mesmo aluno) e a
  comparação dentro da mesma escola e série não existem no dado público (Desvio 38). O que seria preciso: microdado de
  matrícula com cor/raça e identificador de aluno (INEP, acesso restrito/SEDAP [a confirmar]). Disciplina, expectativa de
  professores e discriminação na escola não são observadas: lacuna, não ausência (EF5-R6).
"""
    if "EF3" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF3"])
    escrever("EF3", sec10, sec11)


# ===================================================================================================== #
def ef4() -> None:
    P = "r8_f5_ef4_"
    r = pd.read_csv(A / f"{P}41_resultados.csv")
    sup = pd.read_csv(A / f"{P}41_suporte.csv")
    cor = pd.read_csv(A / f"{P}41_corresidencia.csv")
    ind = pd.read_csv(A / f"{P}41_indigena.csv")
    e42 = pd.read_csv(A / f"{P}42_pnadc.csv")
    ver = pd.read_csv(A / f"{P}verificacao.csv")
    r1 = pd.read_csv(A / f"{P}rodada1_descartada" / f"{P}41_resultados.csv")
    dec = json.loads((A / f"{P}decisao.json").read_text(encoding="utf-8"))
    NOME = {"medio": "médio completo", "superior": "superior completo", "anos": "anos de estudo"}
    UN = {"medio": "p.p.", "superior": "p.p.", "anos": "anos"}
    p = r[(r["grupo"] == "25–64") & (r["comparacao"] == "Branca − Negra")]

    def linha(q, rotulo):
        return [rotulo, f(q["delta"], 2), ic(q["ic_inf"], q["ic_sup"], 2), f(q["ep"], 2),
                f(q["R"], 2) if pd.notna(q.get("R")) else "—"]

    l_pr = []
    for v in ("A", "B"):
        for y in ("medio", "superior", "anos"):
            u = r[(r["versao"] == v) & (r["grupo"] == "universo") & (r["desfecho"] == y)].iloc[0]
            l_pr.append([v, NOME[y]] + linha(u, "Δ0 universo")[0:1] + linha(u, "")[1:])
            for cod in ("max", "sep"):
                q = p[(p["versao"] == v) & (p["codigo"] == cod) & (p["desfecho"] == y)]
                for _, z in q.iterrows():
                    if cod == "sep" and z["spec"] in ("Δ0", "S1", "S2", "S3"):
                        continue
                    rot = f"{z['spec']} {z['estimador']}" if z["spec"] != "Δ0" else "Δ0 suporte"
                    l_pr.append([v, NOME[y], f"{rot} ({'máx.' if cod == 'max' else 'sep.'})"] + linha(z, "")[1:])
    l_regra = [[NOME[y], v, f(d["delta_s4"], 2), ic(*d["ic"], 2), f(d["R"], 2), d["classe"]]
               for y, dd in dec["regra"].items() for v, d in dd["por_versao"].items()]
    l_fin = [[NOME[y], f"**{dd['classe_final']}**", dd["hipoteses"],
              f"{f(dec['sobra_limites'][y]['min'], 1)} a {f(dec['sobra_limites'][y]['max'], 1)}"]
             for y, dd in dec["regra"].items()]
    l_cor = [[q["versao"], NOME[q["desfecho"]], q["idades"], f(q["delta_s1_todos"], 2), f(q["delta_s1_filhos"], 2),
              f(q["dif_filhos_menos_todos"], 2), ic(q["ic_inf"], q["ic_sup"], 2), f(q["emd"], 2),
              dec["corresidencia"][f"{q['versao']}|{q['desfecho']}"]["classe"]] for _, q in cor.iterrows()]
    l_fdr = [[v, n, f(x["p"], 4), f(x["q"], 4), "sim" if x["rejeita"] else "não"]
             for v, dd in dec["fdr"].items() for n, x in dd.items()]
    l_sup = [[q["versao"], "máx." if q["codigo"] == "max" else "sep.", q["comparacao"], f(q["pct_peso_fora_branca"], 2),
              f(q["pct_peso_fora_negra"], 2), q["n_fora"], q["n_dentro"]] for _, q in sup.iterrows()]
    co = r[(r["codigo"] == "max") & r["grupo"].isin(["25–34", "35–44", "45–64"])]
    l_co = []
    for (v, g, y), q in co.groupby(["versao", "grupo", "desfecho"], sort=False):
        b0, s4 = q[q["spec"] == "Δ0"].iloc[0], q[q["spec"] == "S4"].iloc[0]
        l_co.append([v, g, NOME[y], f(b0["delta"], 2), f(s4["delta"], 2), ic(s4["ic_inf"], s4["ic_sup"], 2),
                     f(s4["R"], 2)])
    pp_ = r[(r["grupo"] == "25–64") & r["comparacao"].isin(["Branca − Preta", "Branca − Parda"])]
    l_pp = []
    for (v, cod, c, y), q in pp_.groupby(["versao", "codigo", "comparacao", "desfecho"], sort=False):
        b0, s4 = q[q["spec"] == "Δ0"].iloc[0], q[q["spec"] == "S4"].iloc[0]
        l_pp.append([v, "máx." if cod == "max" else "sep.", c, NOME[y], f(b0["delta"], 2), f(s4["delta"], 2),
                     ic(s4["ic_inf"], s4["ic_sup"], 2), f(s4["R"], 2)])
    s4d = p[(p["spec"] == "S4") & (p["estimador"] == "DFL")]
    l_apar = [[q["versao"], "máx." if q["codigo"] == "max" else "sep.", NOME[q["desfecho"]], f(q["delta"], 2),
               f(q["dfl_aparado_1_99"], 2)] for _, q in s4d.iterrows()]
    l_ind = [[NOME[q["desfecho"]], f(q["indigena"], 1), f(q["ep"], 1), f(q["n_kish"], 0),
              "sim" if q["publicavel"] else "não"] for _, q in ind.iterrows()]
    l_42 = [[q["ano"], NOME[q["desfecho"]], q["idades"], q["universo"], q["spec"], f(q["delta"], 2),
             ic(q["ic_inf"], q["ic_sup"], 2), f(q["R"], 2) if pd.notna(q["R"]) else "—",
             f(q["mqo"], 2) if pd.notna(q["mqo"]) else "—"] for _, q in e42.iterrows()]
    k = ["versao", "codigo", "grupo", "comparacao", "desfecho", "spec", "estimador"]
    mm = r1.merge(r, on=k, suffixes=("_r1", "_r2"))
    mm = mm[(mm["grupo"] == "25–64") & (mm["comparacao"] == "Branca − Negra") & (mm["spec"] == "S4")
            & mm["desfecho"].isin(["medio", "superior"])]
    l_r1 = [[q["versao"], "máx." if q["codigo"] == "max" else "sep.", NOME[q["desfecho"]], q["estimador"],
             f(q["delta_r1"], 2), f(q["ep_r1"], 2), f(q["delta_r2"], 2), f(q["ep_r2"], 2)] for _, q in mm.iterrows()]
    dmax = float((r1.merge(r, on=k, suffixes=("_r1", "_r2")).eval("abs(delta_r2 - delta_r1)")).max())
    ok = ver["resultado"] == "ok"
    sec10 = f"""
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef4.py`; verificação `src/auditoria/r8_f5_ef4_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef4_*.csv`; regra em `r8_f5_ef4_decisao.json`). Leituras e codificação fixadas antes de rodar
(seção 13; Desvios 46 (c) e 47 (a)); código commitado antes de rodar (51c4401); correção do Desvio 48 (a) commitada
antes da rodada 2 (04e6aa3). Δ = Branca − Negra (p.p.; anos de estudo em anos). IC 95% = ± 1,96 × EP; EP de Rao–Wu
(200 réplicas) na DFL, linearização nas brutas, cluster por PSU no MQO.

**EF4.1 — PNAD 2014, Suplemento de Mobilidade, 25–64 anos.** Versão A = morava com ao menos um dos pais aos 15; B =
todos ("não morava" como categoria). Códigos de origem: "máx." = maior escolaridade dos dois; "sep." = pai e mãe
separados (só S4 abaixo). R = Δ ÷ Δ0 na mesma amostra de estimação (suporte).

{tab(["Versão", "Desfecho", "Especificação", "Δ", "IC 95%", "EP", "R"], l_pr)}

Regra §5 (Δ_S4 DFL, código "máx."):

{tab(["Desfecho", "Versão", "Δ_S4", "IC 95%", "R", "Classe"], l_regra)}

{tab(["Desfecho", "Classe final", "Hipóteses", "Sobra em limites (p.p.; 8 estimativas)"], l_fin)}

Viés de corresidência atual (2014; Δ_S1 DFL "máx."; filhos = `V0402` = 3):

{tab(["Versão", "Desfecho", "Idades", "Δ_S1 todos", "Δ_S1 filhos", "Filhos − todos", "IC 95%", "EMD", "Classe"], l_cor)}

FDR (BH, 6 testes por versão):

{tab(["Versão", "Teste", "p", "q", "Rejeita"], l_fdr)}

Suporte comum (células de S1 com ≥ 30 brancos e ≥ 30 negros):

{tab(["Versão", "Código", "Comparação", "% peso fora (Branca)", "% peso fora (Negra)", "n fora", "n dentro"], l_sup)}

Por coorte (descritivo, "máx."):

{tab(["Versão", "Coorte", "Desfecho", "Δ0", "Δ_S4 DFL", "IC 95%", "R"], l_co)}

Preta e Parda separadas (S4 DFL; secundárias):

{tab(["Versão", "Código", "Comparação", "Desfecho", "Δ0", "Δ_S4", "IC 95%", "R"], l_pp)}

Sensibilidade: pesos DFL aparados em 1%/99% (S4):

{tab(["Versão", "Código", "Desfecho", "Δ_S4", "Δ_S4 aparado"], l_apar)}

Indígena (25–64, só níveis; n_kish ≥ 30 e CV ≤ 30%):

{tab(["Desfecho", "Nível", "EP", "n_kish", "Publicável"], l_ind)}

**EF4.2 — PNADC Visita 5 (Desvio 47 (a)), descritivo, sem regra.** Corresidentes = filho/enteado com origem observada;
DFL e MQO com origem, décimo T4 da renda per capita sem o jovem, UF, área, idade e sexo.

{tab(["Ano", "Desfecho", "Idades", "Universo", "Especificação", "Δ", "IC 95%", "R", "MQO"], l_42)}

**Rodada 1 descartada por bug (Desvio 48).** Dummies exatamente colineares na DFL e no MQO; as réplicas do
Newton–Raphson ficaram instáveis e inflaram os EP. Números lado a lado (S4, Branca − Negra); maior diferença de ponto
entre as rodadas, em todas as linhas: {f(dmax, 3)} p.p. Nenhuma classe da regra muda com os números da rodada 1.

{tab(["Versão", "Código", "Desfecho", "Estimador", "Δ rodada 1", "EP rodada 1", "Δ rodada 2", "EP rodada 2"], l_r1)}

{ef43_sec10()}

**Verificação (regra 3):** EF4.1/4.2 {int(ok.sum())} de {len(ver)} dentro da tolerância (rodada 1: 46 de 64); EF4.3
{ef43_verif()}.
"""
    rg = dec["regra"]
    sl = dec["sobra_limites"]
    c42 = {(q["ano"], q["desfecho"]): q for _, q in e42[e42["estimador"] == "DFL"].iterrows()}
    sec11 = f"""
{PROPOSTA}

- "Entre adultos de 25 a 64 anos em 2014 com pais de mesma escolaridade e ocupação quando tinham 15 anos, criados na
  mesma UF e no mesmo tipo de área, e com mesma idade e sexo, a diferença Branca − Negra de médio completo continua
  entre {f(sl['medio']['min'], 1)} e {f(sl['medio']['max'], 1)} p.p., e a de superior completo entre
  {f(sl['superior']['min'], 1)} e {f(sl['superior']['max'], 1)} p.p." Pela regra pré-fixada, "persiste" nos dois
  desfechos e nas duas versões de universo (R de {f(min(d['R'] for y in rg for d in rg[y]['por_versao'].values()), 2)}
  a {f(max(d['R'] for y in rg for d in rg[y]['por_versao'].values()), 2)}). Obrigatório ao lado: origem e território
  são, em parte, consequência de processos ligados à raça (regra 4); a sobra não é discriminação medida nem ausência
  dela; um só ano (2014) e origem lembrada pelo entrevistado. [VERIFICADO: brutas, S1 e MQO S4 por caminho
  independente; 64 de 64]
- "Com a mesma origem, território, idade e sexo, a diferença fica entre
  {f(100 * min(d['R'] for y in rg for d in rg[y]['por_versao'].values()), 0)}% e
  {f(100 * max(d['R'] for y in rg for d in rg[y]['por_versao'].values()), 0)}% da diferença bruta" só como leitura de R
  (DFL, código "máx."), nunca como partição ("X% é origem, Y% é raça"). [INFERIDO]
- "Em 2014, restringir a quem ainda morava com os pais não mudou a diferença condicional à origem de forma detectável
  (filhos − todos entre {f(cor['ic_inf'].min(), 1)} e {f(cor['ic_sup'].max(), 1)} p.p.)", com a ressalva obrigatória de
  que o teste não tem poder para descartar vieses de até {f(cor['emd'].min(), 1)}–{f(cor['emd'].max(), 1)} p.p. (EMD):
  H3 não refutada nem confirmada. [INFERIDO]
- "Na PNADC de 2025, entre jovens que moram com os pais, a diferença condicional a origem, renda da família, UF, área,
  idade e sexo é {f(c42[(2025, 'medio')]['delta'], 1)} p.p. no médio completo (19–24) e
  {f(c42[(2025, 'superior')]['delta'], 1)} p.p. no superior completo (25–29)." Descritivo, corresidentes, sem regra;
  proibido comparar com 2014 como tendência. [INFERIDO: Δ0 verificado; DFL do EF4.2 sem segundo cálculo]
{ef43_sec11()}
- Ponto de parada: a PNAD 2014 não observa qualidade da escola, rede, renda dos pais aos 15 nem discriminação; o
  suplemento só existe em 2014. O que seria preciso: um suplemento de mobilidade recente ou painel longitudinal com
  origem e trajetória escolar (lacuna, não fim da explicação).
"""
    if "EF4" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF4"])
    escrever("EF4", sec10, sec11)


def ef43_verif() -> str:
    v = pd.read_csv(A / "r8_f5_ef43_verificacao.csv")
    return f"{int((v['resultado'] == 'ok').sum())} de {len(v)}"


def ef43_sec10() -> str:
    P = "r8_f5_ef43_"
    la = pd.read_csv(A / f"{P}lado_a_lado.csv").sort_values("uf")
    sp = pd.read_csv(A / f"{P}spearman.csv")
    d = pd.read_csv(A / f"{P}delta_uf.csv")
    linhas = []
    for _, q in la.iterrows():
        cel = []
        for s in ("medio", "superior"):
            dc, ep = q[f"delta_cond_{s}"], q[f"ep_delta_cond_{s}"]
            pub = bool(q[f"publicavel_{s}"])
            cel += [f(q[f"delta0_{s}"], 1) if pub else "supr.",
                    f"{f(dc, 1)} {ic(dc - Z95 * ep, dc + Z95 * ep, 1)}" if pub else "supr."]
        linhas.append([q["nm_uf"], f(q["D_res_menos_aleatorio"], 3), f(q["renda_setor_dentro_mun_pct"], 1),
                       f(q["D_esc"], 3), f(q["pct_mat_sem_cor_raca"], 1)] + cel)
    IND = {"D_res_menos_aleatorio": "D − aleatório residencial", "D_esc": "D escolar"}
    l_sp = [["médio completo" if q["desfecho"] == "medio" else "superior completo", IND[q["indice"]], q["ufs"],
             f(q["spearman"], 2)] for _, q in sp.iterrows()]
    sup = int((~d["publicavel"].astype(bool)).sum())
    rr = {s: d[d["desfecho"] == s]["R"] for s in ("médio completo", "superior completo")}
    return f"""**EF4.3 — território (ecológico, descritivo, sem regra; leituras na seção 13, commit 39469c7; código
`src/auditoria/r8_f5_ef43.py` commitado antes de rodar, fe8c58b; tabelas `docs/auditoria/r8_f5_ef43_*.csv`).** Por UF:
segregação residencial (Censo 2022, setor, D dentro do município − aleatório; renda do responsável no setor, Branca ÷
Negra − 1 dentro do município), segregação escolar (Censo Escolar 2024, D médio dentro dos municípios, peso = matrículas
negras; % das matrículas sem cor/raça) e Δ Branca − Negra na PNADC 2025T3–2026T2, 25–64 anos (Δ0 e Δ condicional a
idade, sexo, situação e tipo de área dentro da UF; MQO, EP linearizado). Este Δ não tem origem (a PNADC não a observa
para adultos) e não se compara ao Δ_S4 da EF4.1. UFs suprimidas (n_kish < 30 ou CV > 30%): {sup}.

{tab(["UF", "D − aleat. resid.", "Renda entorno (%)", "D escolar", "% sem cor/raça (escola)", "Δ0 médio",
      "Δ cond. médio [IC 95%]", "Δ0 superior", "Δ cond. superior [IC 95%]"], linhas)}

Spearman entre UFs (descritivo, sem IC nem teste; 27 pontos, falácia ecológica: não é efeito do território):

{tab(["Desfecho", "Índice", "UFs", "ρ"], l_sp)}

Δ condicional ÷ Δ0 por UF: médio {f(rr['médio completo'].min(), 2)} a {f(rr['médio completo'].max(), 2)}; superior
{f(rr['superior completo'].min(), 2)} a {f(rr['superior completo'].max(), 2)} (dentro da UF, idade, sexo, situação e tipo
de área quase não mudam o Δ). Leitura [INFERIDO]: as UFs com mais segregação residencial (Sul e Sudeste, DF) são também
as de Δ maior; a ordem acompanha a região e a composição racial da UF, que este desenho não separa. A segregação escolar
dentro do município quase não ordena as UFs pelo Δ do médio. A média das UFs reproduz os nacionais publicados (D4.4
0,2126; E7 0,264) — ver verificação.

Afirmação do EF4.3: ver seção 11 (aprovada pelo Felipe em 19/11/2026)."""


def ef43_sec11() -> str:
    sp = pd.read_csv(A / "r8_f5_ef43_spearman.csv")
    rho = sp[(sp["desfecho"] == "superior") & (sp["indice"] == "D_res_menos_aleatorio")]["spearman"].iloc[0]
    return f"""- "Entre as UFs, onde a segregação residencial Branca × Negra dentro dos municípios é maior, a diferença de
  escolaridade entre adultos brancos e negros também tende a ser maior (Spearman {f(rho, 2)} no superior completo); é
  associação entre 27 UFs, acompanha região e composição, e não mostra efeito do território." (EF4.3; descritivo, sem
  regra) [INFERIDO; números verificados, 201 de 201]"""


# ===================================================================================================== #
def ef5() -> None:
    P = "r8_f5_ef5_"
    dec = json.loads((A / f"{P}decisao.json").read_text(encoding="utf-8"))
    a_uf = pd.read_csv(A / f"{P}r1a_uf.csv", dtype={"uf": str})
    serie = pd.read_csv(A / f"{P}r1a_serie_contagem.csv")
    r1b = pd.read_csv(A / f"{P}r1b.csv")
    r1c = pd.read_csv(A / f"{P}r1c.csv")
    r2 = pd.read_csv(A / f"{P}r2_uf.csv", dtype={"uf": str})
    cor = pd.read_csv(A / f"{P}r2_correlacoes.csv")
    r3 = pd.read_csv(A / f"{P}r3.csv")
    r4 = pd.read_csv(A / f"{P}r4.csv")
    fdr = pd.read_csv(A / f"{P}fdr.csv")
    ver = pd.read_csv(A / f"{P}verificacao.csv")
    a, n2 = dec["R1"]["a"], dec["R2"]["nacional"]
    b = r1b[r1b["papel"] == "principal"].iloc[0]

    l_a = [[q["sigla"], f(q["taxa_negra_por_mil"], 1), f(q["taxa_branca_por_mil"], 1),
            f"{f(q['razao'], 2)} {ic(q['razao_ic_inf'], q['razao_ic_sup'], 2)}" if q["publicavel"] else
            ("fora (Passo 0)" if q["fora_passo0"] else "supr."), f(q["pct_raca_mae_ignorada"], 1)]
           for _, q in a_uf.iterrows()]
    l_serie = [[int(q["ano"]), f"{int(q['nasc_branca']):,}".replace(",", "."), f"{int(q['nasc_negra']):,}".replace(",", "."),
                f"{int(q['nasc_ignorada']):,}".replace(",", ".")] for _, q in serie.iterrows()]
    l_b = [[q["serie"], q["papel"], f(q["branca"], 1), f(q["negra"], 1), f(q["dif_n_b"], 1),
            ic(q["ic_inferior"], q["ic_superior"], 1), f(q["emd"], 1)] for _, q in r1b.iterrows()]
    l_c = [[q["sexo"], q["indicador"], f(q["branca"], 1), f(q["negra"], 1), f(q["dif_n_b"], 2),
            ic(q["ic_inferior"], q["ic_superior"], 2)] for _, q in r1c.iterrows()]
    l_2 = [[q["sigla"], f(q["taxa_negra_100mil"], 1), f(q["taxa_branca_100mil"], 1),
            f"{f(q['razao'], 2)} {ic(q['razao_ic_inf'], q['razao_ic_sup'], 2)}" if q["publicavel"] else "supr.",
            f(q["pct_raca_ignorada_hom"], 1), f(q["dif_b_n_pp"], 1) if q["n2_publicavel"] else "supr.",
            f(q["D_res_menos_aleatorio"], 3)] for _, q in r2.iterrows()]
    sup2 = ", ".join(r2[~r2["publicavel"]]["sigla"])
    l_cor = [[q["correlacao"], int(q["n_ufs"]), f(q["r_ponderado"], 2), ic(q["ic_inferior"], q["ic_superior"], 2),
              f(q["r_spearman"], 2), q["leitura"]] for _, q in cor.iterrows()]
    l_3 = [[JAN[q["janela"]], q["papel"], q["desfecho"], f(q["hiato_urbana"], 1), f(q["hiato_rural"], 1),
            f(q["D_rural_menos_urbano"], 1), ic(q["ic_inferior"], q["ic_superior"], 1), f(q["emd"], 1),
            f"**{q['classe']}**" if q["papel"] == "principal" else q["classe"]] for _, q in r3.iterrows()]
    l_3c = [[JAN[q["janela"]], q["desfecho"]] + [f(q[f"{r}_{ar}"], 1) for ar in ("urbana", "rural")
                                                for r in ("branca", "negra")] for _, q in r3.iterrows()]
    l_4 = [[int(q["ano"]), "conjunta" if q["peso_pi"] == "conjunta" else "Negra", q["elo"], f(q["bruta_pp"], 1),
            f(q["dentro_pp"], 1), f(q["razao_W_B"], 2), ic(q["ic_inferior"], q["ic_superior"], 2),
            f"**{q['classe']}**" if q["papel"] == "principal" else q["classe"]] for _, q in r4.iterrows()]
    p4 = r4[r4["papel"] == "principal"]
    l_4t = [[q["elo"]] + [f(q[f"tau_{r}_t{t}"], 1) for t in (1, 2, 3) for r in ("branca", "negra")] +
            [" / ".join(f(q[f"pi_t{t}"], 2) for t in (1, 2, 3))] for _, q in p4.iterrows()]
    l_f = [[q["teste"], sci(q["p"]) if q["p"] < 1e-4 else f(q["p"], 4), sci(q["q_bh"]) if q["q_bh"] < 1e-4 else
            f(q["q_bh"], 4), "sim" if q["rejeita"] else "não"] for _, q in fdr.iterrows()]
    lim = dec["R4_limiares_tercos"]
    ok = ver["passa"].astype(bool)
    sec10 = f"""
Leituras fixadas na seção 13 antes de rodar (0a6383b; Desvio 49 (a): família de 7 testes). Código e verificação
commitados antes de rodar (78d5dc4); depois disso só correções de leitura que não mudam o estimando (cada ano da
Visita 5 lido do seu próprio diretório, porque os esquemas diferem; `V3003` ausente tratado como vazio), feitas antes
de qualquer resultado ser lido. Script: `src/auditoria/r8_f5_ef5.py`; tabelas `docs/auditoria/{P}*.csv`.

**Passo 0 (qualidade do campo raça; `docs/auditoria/r8_f5_qualidade_raca.md`):** SIM 2022, óbitos 15–29 com raça
ignorada 1,24%, nenhuma UF acima de 10%; SINASC 2022, mães 15–19 com raça ignorada 2,63%, CE e DF acima de 10% (fora
das taxas do R1(a)). A regra de 1/3 das UFs não dispara: R1(a) e R2 avaliáveis.

**R1(a) — fecundidade adolescente (SINASC 2022 ÷ Censo 2022; {a['ufs']} UFs).** Nascidos vivos de mães de 15–19 por
mil mulheres de 15–19 da mesma raça: Negra {f(a['taxa_negra_por_mil'], 1)}, Branca {f(a['taxa_branca_por_mil'], 1)};
razão Negra ÷ Branca **{f(a['razao'], 2)}** {ic(a['ic_inferior'], a['ic_superior'], 2)} (Poisson, denominadores fixos)
→ (a) **{"passa" if dec['R1']['a_passa'] else "não passa"}** (≥ 1,2 com IC excluindo 1). Numerador (raça da mãe na
declaração de nascido vivo) e denominador (Censo) vêm de fontes diferentes (§9); o IC só cobre a variação da contagem.

{tab(["UF", "Negra (‰)", "Branca (‰)", "Razão N÷B [IC 95%]", "% raça da mãe ignorada"], l_a)}

As razões por UF variam de {f(a_uf['razao'].min(), 2)} a {f(a_uf['razao'].max(), 2)}; as maiores estão onde nascem
poucos filhos de mães brancas (Norte e Nordeste), e é aí que a diferença de classificação entre registro e Censo pesa
mais [HIPÓTESE]. Série em contagem (sem denominador anual por raça; não é taxa):

{tab(["Ano", "Mãe Branca", "Mãe Negra", "Raça ignorada"], l_serie)}

**R1(b) — motivo de não frequentar "gravidez" ou "afazeres/cuidado", mulheres 15–29 fora da escola sem médio
(Trimestre 2).** Principal = série 2019–25 (`V3034C`):

{tab(["Série", "Papel", "Branca (%)", "Negra (%)", "N − B (p.p.)", "IC 95%", "EMD"], l_b)}

(b) **{"passa" if dec['R1']['b_passa'] else "não passa"}** (> 0 com IC excluindo 0). **R1 = {dec['R1']['classe']}**
pela regra (a e b). Motivo é o declarado por quem respondeu (pode ser outro morador).

**R1(c) — afazeres domésticos e cuidados aos 14–17 (Visita 5 2025; descritivo, fora da regra).** Horas semanais =
soma das horas declaradas (quem não fez = 0):

{tab(["Sexo", "Indicador", "Branca", "Negra", "N − B", "IC 95%"], l_c)}

**R2 — homicídio 15–29 (SIM 2022; descritivo).** Taxa por 100 mil: Negra {f(n2['taxa_negra_100mil'], 1)}, Branca
{f(n2['taxa_branca_100mil'], 1)}; razão {f(n2['razao'], 2)} {ic(n2['ic_inferior'], n2['ic_superior'], 2)}; raça
ignorada em {f(n2['pct_raca_ignorada_hom'], 1)}% dos homicídios 15–29. UFs com menos de 20 homicídios de brancos (razão
não publicada, fora das correlações): {sup2}. Dif. N2 = EM completo aos 19, Branca − Negra, PNADC 2025T3–2026T2 (ano
diferente do SIM).

{tab(["UF", "Negra /100 mil", "Branca /100 mil", "Razão N÷B [IC 95%]", "% raça ignorada (homicídios)",
      "Dif. N2 B−N (p.p.)", "D − aleat. resid."], l_2)}

Correlações entre UFs (Pearson ponderado pela população negra 15–29; IC por Fisher z; ecológico, 27 pontos no
máximo):

{tab(["Par", "UFs", "r", "IC 95%", "Spearman", "Leitura"], l_cor)}

O sinal é negativo nos dois pares: onde a razão de homicídio é maior, o hiato de EM aos 19 e a segregação residencial
tendem a ser menores. No segundo par o IC exclui 0 por pouco e o Spearman é {f(cor['r_spearman'].iloc[1], 2)}. Não é
efeito de nada sobre nada (§12) [INFERIDO].

**R3 — rural × urbano (PNADC; hiato = Branca − Negra em p.p.; D = hiato rural − hiato urbano).**

{tab(["Janela", "Papel", "Desfecho", "Hiato urbano", "Hiato rural", "D", "IC 95%", "EMD", "Classe"], l_3)}

Níveis (%):

{tab(["Janela", "Desfecho", "Branca urbana", "Negra urbana", "Branca rural", "Negra rural"], l_3c)}

Infraestrutura (E7 §10, Censo Escolar, exposição; já publicada e verificada, nada novo): a diferença Branca − Negra
cai muito dentro do município (ex.: esgoto 18,0 → 2,5 p.p.; laboratório de ciências 8,5 → 4,8) e quase some dentro do
município na rede pública.

**R4 — τ1–τ3 dentro dos terços nacionais de renda domiciliar per capita (`VD5008`, domicílio atual; Visita 5).**
Limiares dos terços (R$ de 2025): {f(lim['2025'][0], 0)} e {f(lim['2025'][1], 0)}. W ÷ B = diferença média dentro dos
terços ÷ diferença bruta; π = peso dos terços.

{tab(["Ano", "π", "Elo", "Bruta (p.p.)", "Dentro (p.p.)", "W ÷ B", "IC 95%", "Classe"], l_4)}

τ por terço, 2025 (%; t1 = terço mais pobre) e π da base conjunta:

{tab(["Elo", "B t1", "N t1", "B t2", "N t2", "B t3", "N t3", "π t1 / t2 / t3"], l_4t)}

**R5 — qualidade da escola.** Sem nova estimação: R8.3.3 (Fase 3, aprovada) dá H2' em 4 das 6 combinações série ×
disciplina do SAEB (com o INSE médio da escola, a diferença restante é menos da metade da bruta) e H3' em todas (o passo
"dentro da escola" é do tamanho do contexto socioeconômico); E7 dá H2 "confirmada pelo critério" na infraestrutura.

**R6 — discriminação na escola** (disciplina, suspensão, expectativa docente, material didático): **não testável**;
nenhuma base disponível observa. Seria preciso: registro escolar de ocorrências disciplinares por cor/raça (Censo
Escolar não coleta) ou pesquisa com alunos e professores com essas perguntas.

**FDR (BH 5%, 7 testes; Desvio 49 (a)).** p de R1(a) contra razão 1, R1(b) e R3 contra 0, R4 contra 0,5:

{tab(["Teste", "p", "q (BH)", "Rejeita"], l_f)}

Nenhuma classe depende de teste não rejeitado: os "não relevante" e "indeterminado" do R3/R4 não exigem rejeição.

**Verificação (regra 3):** {int(ok.sum())} de {len(ver)} dentro da tolerância (maior diferença relativa
{sci(ver['diferenca'].max())}): taxas e razões nacionais e por UF (R1(a), R2) em DuckDB SQL; R1(b), R1(c), R3, R4 em SQL;
EPs de R1(b), R3 e W ÷ B por linearização analítica reescrita; correlações por `statsmodels` WLS. Contagens SIM/SINASC
× TabNet: 648 células, 0 diferenças (696fd64). Sem segundo cálculo: IC de Poisson das taxas por UF, IC de Fisher z,
sensibilidades de 2016 e com π da Negra.
"""
    c_b = r1b[r1b["papel"] == "principal"].iloc[0]
    p3 = {q["desfecho"]: q for _, q in r3[r3["papel"] == "principal"].iterrows()}
    t3 = p4[p4["elo"].str.startswith("τ3")].iloc[0]
    cm = r1c[(r1c["sexo"] == "Mulher") & (r1c["indicador"].str.startswith("horas"))].iloc[0]
    sec11 = f"""
{PROPOSTA}

- R1: "Em 2022, a taxa de nascimentos de mães de 15 a 19 anos foi {f(a['razao'], 1)} vezes maior entre negras do que
  entre brancas (25 UFs; registro de nascimento ÷ Censo, fontes diferentes)" e "entre mulheres de 15 a 29 anos fora da
  escola sem o médio, {f(c_b['negra'], 0)}% das negras e {f(c_b['branca'], 0)}% das brancas dizem não estudar por
  gravidez ou por afazeres e cuidado (2019–2025)". Gravidez e cuidado pesam mais para meninas negras pela regra
  pré-fixada; é associação, não causa do abandono (parte das mães já tinha saído da escola). Ao lado: meninas negras de
  14–17 fazem {f(cm['dif_n_b'], 1)} h a mais por semana de afazeres e cuidado (2025). [VERIFICADO: números; leitura
  INFERIDO]
- R2: "A taxa de homicídio de jovens negros de 15 a 29 anos foi {f(n2['razao'], 1)} vezes a de jovens brancos em 2022
  (raça ignorada em {f(n2['pct_raca_ignorada_hom'], 1)}% dos casos)." Entre UFs, não se detectou co-variação com o hiato
  de médio completo; com a segregação residencial a correlação é negativa e frágil. Proibido ligar homicídio a
  escolaridade como causa. [VERIFICADO: taxas; correlações INFERIDO]
- R3: "A diferença Branca − Negra na passagem do fundamental para o médio não é maior no campo do que na cidade (D
  {f(p3['transição EF→EM (15–17)']['D_rural_menos_urbano'], 1)} p.p., IC dentro de ±3)"; no médio completo aos 19 o
  dado não distingue (indeterminado). [VERIFICADO]
- R4: "Comparando jovens na mesma faixa de renda familiar (terços), a diferença de ingresso no superior entre quem
  terminou o médio continua em cerca de {f(100 * t3['razao_W_B'], 0)}% da diferença bruta" (não suficiente: a renda
  atual da família não acompanha a maior parte); no fundamental e no médio o dado não distingue. Renda do domicílio
  atual pode ser consequência da trajetória (§9). [VERIFICADO]
- R5: só as afirmações já aprovadas da R8.3.3 e do E7. R6: "o dado não observa discriminação na escola" — nunca "não
  há discriminação na escola".
- Ponto de parada: nenhuma rival é testada causalmente; um "relevante" não exclui os outros nem se soma a eles; faltam
  registro escolar de disciplina por cor/raça, gravidez com data relativa ao abandono (painel) e homicídio no entorno
  da escola (lacuna, não fim da explicação).
"""
    if "EF5" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF5"])
    escrever("EF5", sec10, sec11)


def ef6() -> None:
    pn = pd.read_csv(A / "r8_f5_ef6_pnadc.csv")
    seg = pd.read_csv(A / "r8_f5_ef6_segmentacao.csv")
    ar = pd.read_csv(A / "r8_f5_ef6_alto_retorno.csv")
    dc = pd.read_csv(A / "r8_f5_ef6_declaracao.csv")
    pc = pd.read_csv(A / "r8_f5_ef6_pseudocoorte.csv")
    ver = pd.read_csv(A / "r8_f5_ef6_verif.csv")
    dec = json.loads((A / "r8_f5_ef6_decisao.json").read_text(encoding="utf-8"))
    ok = ver["passa"].astype(bool)

    l_pn = [[JAN[r["janela"]], f(r["L3"], 3), f(r["L4"], 3), f(r["L3_mais_L4"], 3), f(r["s3_parcela_acesso"], 3),
             f(r["ep_s3"], 3), ic(r["ic_inferior"], r["ic_superior"]), r["classe"]] for _, r in pn.iterrows()]
    l_seg = [[int(r["ano"]), r["recorte"], int(r["celulas"]), f(r["D"], 3), ic(r["estab_p2_5"], r["estab_p97_5"])]
             for _, r in seg.iterrows()]
    l_ar = [[int(r["ano"]), r["grupo"], f(r["pct_dos_ing_negros"], 1), f(r["pct_dos_ing_brancos"], 1),
             f(r["razao_N_sobre_B"], 2)] for _, r in ar.iterrows()]
    piv = dc.pivot_table(index="ano", columns=["fluxo", "rede"], values="pct_nao_declarada")
    l_dc = [[a] + [f(piv.loc[a, (fl, rd)], 1) for fl in ("ingressantes", "concluintes")
                   for rd in ("Total", "federal", "estadual/municipal", "privada")] for a in piv.index]
    cols = ["R_N central", "R_B central", "R_N/R_B central", "R_N/R_B N+", "R_N/R_B B+", "R_N/R_B cruzado min",
            "R_N/R_B cruzado max"]
    l_pc = [[r["variante"], r["recorte"], r["grupo"], int(r["cursos_ano"]), f(r["pct_ing_mantidos_presentes"], 1)] +
            [f(r[c], 2) for c in cols] + [r["classe"]] for _, r in pc.iterrows()]
    ag = pc[(pc["variante"] == "principal (k da §13)") & (pc["recorte"] == "agregado")].iloc[0]
    nd_i = 100 * ag["ING_ND"] / (ag["ING_B"] + ag["ING_N"] + ag["ING_ND"])
    nd_c = 100 * ag["CONC_ND"] / (ag["CONC_B"] + ag["CONC_N"] + ag["CONC_ND"])
    p_rec = pn[pn["janela"] == "2025T3-2026T2"].iloc[0]
    s23 = seg[(seg["ano"] == 2023) & (seg["recorte"] == "todas as modalidades")].iloc[0]
    s23p = seg[(seg["ano"] == 2023) & (seg["recorte"] == "só presencial")].iloc[0]
    s14 = seg[(seg["ano"] == 2014) & (seg["recorte"] == "todas as modalidades")].iloc[0]
    tr = {a: ar[(ar["ano"] == a) & (ar["grupo"] == "Três cursos (Medicina pela CINE)")].iloc[0] for a in (2014, 2023)}
    tn = {a: ar[(ar["ano"] == a) & (ar["grupo"] == "Três cursos (E6)")].iloc[0] for a in (2014, 2023)}
    me23 = ar[(ar["ano"] == 2023) & (ar["grupo"] == "Medicina (CINE 0912, sensibilidade)")].iloc[0]
    sec10 = f"""
Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `docs/auditoria/r8_f5_ef6_*.csv` (código e verificação
commitados antes de rodar: 4a2eb57; leituras L1–L12 na §13: a262391). Censo Superior = contagens administrativas, sem
erro amostral; as faixas de "estabilidade" do D não são IC.

**A. Acesso × evasão (PNADC, 25–29, Branca × Negra; L10).** s3 = L3 ÷ (L3 + L4), L_k = ln(τk_B/τk_N); EP delta com a
covariância dos totais do EF1.

{tab(["Janela", "L3 (ingresso | EM)", "L4 (conclusão | ingresso)", "L3 + L4", "s3", "EP", "IC 95%", "Classe (§5)"], l_pn)}

**B. Tipo de curso/IES (Censo Superior, ingressantes declarados; L4).** D de Duncan entre Negros e Brancos nas células
rede × modalidade × área geral CINE (células sem ingressante declarado não aparecem).

{tab(["Ano", "Recorte", "Células", "D", "Estabilidade (1.000 réplicas de cursos)"], l_seg)}

Cursos de alto retorno (% dos ingressantes declarados de cada raça; Direito e Engenharias por nome; Medicina pela
CINE 0912 ou por nome, L5):

{tab(["Ano", "Grupo", "% dos negros", "% dos brancos", "Negros ÷ brancos"], l_ar)}

Medicina = CINE 0912 é a definição principal desde o Desvio 86 (L5): a razão de 2023 é
{f(me23['razao_N_sobre_B'], 2)}. Pela definição do E6 por nome, que pega também Biomedicina, é
{f(ar[(ar['ano'] == 2023) & (ar['grupo'] == 'Medicina (E6: nome)')].iloc[0]['razao_N_sobre_B'], 2)} (sensibilidade). O rótulo "sensibilidade" da CINE no CSV é o fixado antes de rodar.
Três cursos com Medicina pela CINE (Desvio 86 (a), 19/12/2026): razão {f(tr[2014]['razao_N_sobre_B'], 2)} em 2014 e
{f(tr[2023]['razao_N_sobre_B'], 2)} em 2023. Com Medicina por nome (rótulo "Três cursos (E6)", fixado antes de rodar):
{f(tn[2014]['razao_N_sobre_B'], 2)} e {f(tn[2023]['razao_N_sobre_B'], 2)}.

**C. Declaração de cor (L9).** % sem cor declarada:

{tab(["Ano", "Ing. total", "Ing. federal", "Ing. est./mun.", "Ing. privada", "Conc. total", "Conc. federal",
      "Conc. est./mun.", "Conc. privada"], l_dc)}

**D. Pseudo-coorte (L6–L8; k pelo grau, Desvio 50 (a)).** R_r = Σ concluintes_r(t + k) ÷ Σ ingressantes_r(t) nos
mesmos cursos. **Não é taxa de conclusão:** mistura evasão, transferência, retenção, ingressantes de outros anos e
mudança de declaração. Limites: N+ = sem cor somados a Negra (ingresso e conclusão); B+ = somados a Branca; cruzados =
sem cor do ingresso para uma raça e o da conclusão para a outra (fora da regra). No agregado principal, {f(nd_i, 1)}%
dos ingressantes e {f(nd_c, 1)}% dos concluintes dos pares estão sem cor.

{tab(["Variante", "Recorte", "Grupo", "Cursos-ano", "% ing. com curso presente em t + k", "R_N", "R_B", "R_N ÷ R_B",
      "N+", "B+", "cruzado mín.", "cruzado máx.", "Classe (§5)"], l_pc)}

**Regras da §5 e hipóteses (§7–§8).**

- Acesso × evasão: **{dec['acesso_evasao_principal']}** (s3 {f(dec['s3_principal'], 2)}, IC
  {ic(p_rec['ic_inferior'], p_rec['ic_superior'], 2)}); em 2016 também "{dec['acesso_evasao_2016']}".
- Segmentação: D 2023 = {f(dec['D_2023'], 3)} → **{dec['segmentacao']}** (só presencial {f(s23p['D'], 3)}; 2014
  {f(s14['D'], 3)}). A queda de 2014 para 2023 vem quase toda do recorte com EaD (só presencial:
  {f(seg[(seg['ano'] == 2014) & (seg['recorte'] == 'só presencial')].iloc[0]['D'], 3)} → {f(s23p['D'], 3)}); por quê,
  não foi testado. [INFERIDO]
- Evasão no registro: R_N ÷ R_B {f(ag['R_N/R_B central'], 2)} entre declarados, mas {f(dec['R_N/R_B N+'], 2)} (N+) e
  {f(dec['R_N/R_B B+'], 2)} (B+) → **{dec['evasao_registro']}**, em todas as variantes, todos os t, todas as redes e
  todos os k.
- **H1 (acesso): {dec['H1']}. H2 (evasão): {dec['H2']}** (s3 dá "acesso domina"; e R_N ÷ R_B ≥ 0,9 no limite B+).
  **H3 (tipo): {dec['H3']}** (D {f(dec['D_2023'], 3)} < 0,10).
- Ao lado da regra, descritivo: a diferença de presença em cursos de alto retorno existe e diminuiu (três cursos,
  com Medicina pela CINE: negros ÷ brancos de {f(tr[2014]['razao_N_sobre_B'], 2)} em 2014 para
  {f(tr[2023]['razao_N_sobre_B'], 2)} em 2023); Medicina (CINE) segue com a metade da proporção.

**FDR:** nenhum teste novo (§5); a regra de s3 usa IC, não p-valor. **EMD:** herdado do EF1.

**Verificação (regra 3):** {int(ok.sum())} de {len(ver)} dentro da tolerância (maior diferença pontual
{sci(ver.loc[ver['tolerancia'] == 1e-9, 'diferenca'].max())}; EP relativo
{sci(ver.loc[ver['tolerancia'] == 1e-6, 'diferenca'].max())}): D 2014/2023 e % de alto retorno em DuckDB SQL direto do
CSV do INEP; R_N, R_B e razões (central, N+, B+) de t = 2014 e do agregado em SQL; ingressantes Brancos e Negros = E6
publicado; L3, L4 e s3 por totais SQL e EP por linearização reescrita. Sem segundo cálculo: faixas de estabilidade do
D, limites cruzados, variantes k ± 1 e "ausente = 0", recortes por rede, t e k.
"""
    sec11 = f"""
{PROPOSTA}

- Acesso × evasão: "Entre jovens de 25 a 29 anos que terminaram o médio, cerca de {f(100 * p_rec['s3_parcela_acesso'], 0)}%
  da diferença Branca × Negra no superior completo (em log) está no ingresso e cerca de
  {f(100 * p_rec['s4_parcela_evasao'], 0)}% na conclusão de quem ingressou (2025T3–2026T2; em 2016, o mesmo)." A
  diferença no superior é sobretudo de **acesso** pela regra pré-fixada; a conclusão também difere. [VERIFICADO]
- Tipo: "Ingressantes negros e brancos se distribuem de forma parecida entre redes, modalidades e áreas (D
  {f(dec['D_2023'], 2)} em 2023; segmentação baixa pelo limiar pré-fixado)." Ao lado: em cursos de alto retorno,
  negros ainda estão menos presentes (Medicina com cerca da metade da proporção dos brancos). [VERIFICADO]
- Evasão: "Pelo registro do INEP não é possível dizer se estudantes negros concluem menos do que os brancos: entre os
  declarados, a razão é {f(ag['R_N/R_B central'], 2)}, mas, conforme se contem os sem cor, vai de
  {f(dec['R_N/R_B N+'], 2)} a {f(dec['R_N/R_B B+'], 2)}." Nunca "taxa de conclusão". [VERIFICADO]
- Cotas: só a saída C do C3 (anexo C): "não identificado: o conjunto identificado inclui 0 e +24,9 p.p.", com os dois
  limites; nenhuma frase de efeito das cotas sobre ingresso ou conclusão (Desvio 51 (a): até o Felipe decidir a §11
  nova do G1).
- Ponto de parada: o Censo Superior não acompanha o aluno (sem trajetória individual nem cor estável entre ingresso
  e conclusão); a PNADC não separa abandono de transferência nem diz o curso. Seria preciso o painel de alunos do
  INEP (trajetória por aluno, acesso restrito [a confirmar]) com a cor do ingresso fixada.
"""
    if "EF6" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF6"])
    escrever("EF6", sec10, sec11)


def ef7() -> None:
    nv = pd.read_csv(A / "r8_f5_ef7_niveis.csv")
    rw = pd.read_csv(A / "r8_f5_ef7_niveis_reponderado.csv")
    qt = pd.read_csv(A / "r8_f5_ef7_quantis.csv")
    sb = pd.read_csv(A / "r8_f5_ef7_sobrequalificacao.csv")
    fdr = pd.read_csv(A / "r8_f5_ef7_fdr.csv")
    cam = pd.read_csv(A / "r8_f5_ef7_caminhos.csv")
    ver = pd.read_csv(A / "r8_f5_ef7_verif.csv")
    dec = json.loads((A / "r8_f5_ef7_decisao.json").read_text(encoding="utf-8"))
    P, J16 = "2025T3-2026T2", "2016"
    ok = ver["passa"].astype(bool)
    mil = lambda x: f"{int(x):,}".replace(",", ".")  # noqa: E731

    def nivel(jan, cod, esc, col="estimativa"):
        return nv[(nv["janela"] == jan) & (nv["grupo"] == "Negra") & (nv["codigo"] == cod) & (nv["escala"] == esc)].iloc[0][col]

    def cel(jan, cod, esc, n):
        x = nv[(nv["janela"] == jan) & (nv["grupo"] == "Negra") & (nv["codigo"] == cod) & (nv["escala"] == esc)].iloc[0]
        return f"{f(x['estimativa'], n)} {ic(x['ic_inferior'], x['ic_superior'], n)}"

    def rwv(jan, cod, esc, n):
        x = rw[(rw["janela"] == jan) & (rw["codigo"] == cod) & (rw["escala"] == esc)].iloc[0]
        return f"{f(x['estimativa'], n)} (EP {f(x['ep_linearizado'], n)})"

    rot = {0: "Todos (C0)", 1: "Sem instrução", 2: "Fundamental incompleto", 3: "Fundamental completo",
           4: "Médio incompleto", 5: "Médio completo", 6: "Superior incompleto", 7: "Superior completo"}
    l_nv = [[rot[c], cel(P, c, "PPML", 1), cel(P, c, "log", 3), cel(J16, c, "PPML", 1), cel(J16, c, "log", 3),
             rwv(P, c, "PPML", 1) if c else "—", rwv(P, c, "log", 3) if c else "—"] for c in range(8)]
    l_q = [[JAN[r["janela"]], r["nivel"], r["quantil"], f(r["Q_branca"], 0), f(r["Q_negra"], 0),
            f"{f(r['razao_pct'], 1)} {ic(r['ic_pct_inf'], r['ic_pct_sup'], 1)}",
            f"{f(r['ln_dif'], 3)} {ic(r['ic_ln_inf'], r['ic_ln_sup'], 3)}"] for _, r in qt.iterrows()]
    l_s = []
    for (jan, de), g in sb.groupby(["janela", "definicao"], sort=False):
        v = g.set_index("medida")
        l_s.append([JAN[jan], de, f(v.loc["% Branca", "estimativa"], 1), f(v.loc["% Negra", "estimativa"], 1),
                    f"{f(v.loc['Negra − Branca bruta (p.p.)', 'estimativa'], 1)} (EP {f(v.loc['Negra − Branca bruta (p.p.)', 'ep_linearizado'], 1)})",
                    f"{f(v.loc['Negra − Branca reponderada (p.p.)', 'estimativa'], 1)} (EP {f(v.loc['Negra − Branca reponderada (p.p.)', 'ep_linearizado'], 1)})"])

    def caminho(jan, g, esc):
        return cam[(cam["janela"] == jan) & (cam["grupo"] == g) & (cam["escala"] == esc)].set_index(["tipo", "elo"])

    l_c, l_sec = [], []
    for g in ("Negra", "Preta", "Parda"):
        for jan in (P, J16):
            for esc in ("PPML", "log"):
                d = dec[jan]["decisao"][g][esc]
                n = 1 if esc == "PPML" else 3
                c = caminho(jan, g, esc)
                parc = " / ".join(f"{f(100 * c.loc[('parc', k), 'estimativa'], 0)}" for k in ("τ1", "τ2", "τ3", "τ4"))
                l_c.append([g, JAN[jan], esc, f(d["h0"], n), f(d["h4"], n),
                            f"{f(d['R'], 3)} {ic(*d['ic_R'], 3)}", d["classe"], parc,
                            d["elo_identificado"] or "não identificado", d["H3"], f(d["R_C4_linha"], 3)])
                if g == "Negra":
                    seq = " / ".join(f(c.loc[("seq", k), "estimativa"], n) for k in ("τ1", "τ2", "τ3", "τ4"))
                    shp = " / ".join(f(c.loc[("shap", k), "estimativa"], n) for k in ("τ1", "τ2", "τ3", "τ4"))
                    l_sec.append([JAN[jan], esc, seq, shp, f"{f(d['dif_maior_segundo'], n)} (EP {f(d['ep_dif'], n)})",
                                  f"{f(d['superior_menos_basica'], n)} (EP {f(d['ep_superior_menos_basica'], n)})"])
    dp, d16 = dec[P]["decisao"]["Negra"], dec[J16]["decisao"]["Negra"]
    sup = dec[P]["supressao"]
    sp = sb[(sb["janela"] == P) & (sb["definicao"] == "principal: grupos 04–09")].set_index("medida")["estimativa"]
    q90 = qt[(qt["janela"] == P) & (qt["nivel"] == "Superior completo") & (qt["quantil"] == "P90")].iloc[0]
    eprw = cam[(cam["grupo"] == "Negra") & (cam["tipo"] == "R")]
    razao_ep = (eprw["ep_rao_wu"] / eprw["ep_linearizado"])
    parc_p = caminho(P, "Negra", "PPML")
    parc_l = caminho(P, "Negra", "log")
    sec10 = f"""
Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `docs/auditoria/r8_f5_ef7_*.csv` (leituras L1–L11 na §13:
981f1d0; código e verificação commitados antes de rodar: 5694436). P1 da manchete, 25–64 anos, Branca × Negra;
{mil(dec[P]['n_linhas'])} pessoas-trimestre em 2025T3–2026T2 ({mil(dec[P]['n_upa'])} UPAs) e {mil(dec[J16]['n_linhas'])} em 2016;
nenhuma sem `VD3004`. PPML = M_B ÷ M_N − 1 (%, razão de médias aritméticas); log = L̄_B − L̄_N (lp). As duas escalas
nunca na mesma frase.

**A. EF7.1 — hiato bruto por nível (Negra; IC 95% linearizado, Estrato/UPA).** "Reponderado" = negros com a
distribuição de faixa × sexo × grande região dos brancos **dentro do nível** (descritivo, não "controle"; nenhuma
célula fora do suporte).

{tab(["Nível (VD3004)", "PPML 2025–26 (%)", "log 2025–26 (lp)", "PPML 2016 (%)", "log 2016 (lp)",
      "Reponderado PPML 2025–26", "Reponderado log 2025–26"], l_nv)}

Todos os níveis passam a supressão (n_kish ≥ {mil(nv[nv['codigo'] > 0][['n_kish_branca', 'n_kish_rival']].min().min())}; CV ≤
{f(100 * nv[nv['codigo'] > 0]['cv_max'].max(), 1)}%).

Quantis da renda dentro do nível (Rao–Wu 200; IC percentil). Os valores redondos (R$ 1.000, 2.500, 4.000) são
amontoamento de declaração (heaping): IC estreito nesses pontos não é precisão.

{tab(["Janela", "Nível", "Quantil", "Q Branca (R$)", "Q Negra (R$)", "Q_B ÷ Q_N − 1 (%)", "ln Q_B − ln Q_N"], l_q)}

Sobrequalificação de diplomados (superior completo, `VD4011`; D2.4):

{tab(["Janela", "Definição", "% Branca", "% Negra", "Negra − Branca bruta (p.p.)", "Reponderada (p.p.)"], l_s)}

**B. EF7.2 — caminhos descritivos (DFL elo a elo; IC de Rao–Wu 200, L7).** h(C0) = hiato observado; h(C4) = hiato
com a distribuição de instrução dos brancos em cada faixa de idade ("dentro do nível"); R = [h(C0) − h(C4)] ÷ h(C0).
Parcelas = Shapley ÷ [h(C0) − h(C4)], em % (τ1 EF / τ2 EM | EF / τ3 ingresso | EM / τ4 conclusão | ingresso). R′ =
sensibilidade "só transições" (L4).

{tab(["Grupo", "Janela", "Escala", "h(C0)", "h(C4)", "R [IC]", "Classe (§5)", "Parcelas τ1/τ2/τ3/τ4 (%)",
      "Elo de maior contribuição", "H3", "R′"], l_c)}

Negra, contribuições absolutas (mesma unidade de h):

{tab(["Janela", "Escala", "Sequencial τ1/τ2/τ3/τ4", "Shapley τ1/τ2/τ3/τ4", "Maior − segundo (Shapley)",
      "(τ3 + τ4) − (τ1 + τ2)"], l_sec)}

Supressão (L6): células negras que falham {sup['Negra']['celulas_que_falham']} (Preta {sup['Preta']['celulas_que_falham']},
peso contrafactual {f(100 * sup['Preta']['parcela_peso_C4_nelas'], 1)}%); nenhuma janela "frágil". Nenhuma célula vazia com
brancos presentes (L5); nenhuma réplica de Rao–Wu com valor indefinido. EP de Rao–Wu ÷ EP linearizado de R:
{f(razao_ep.min(), 2)} a {f(razao_ep.max(), 2)}.

**Regras da §5 e hipóteses (§7–§8).**

- Janela principal: R = {f(dp['PPML']['R'], 3)} {ic(*dp['PPML']['ic_R'], 3)} (PPML) e {f(dp['log']['R'], 3)}
  {ic(*dp['log']['ic_R'], 3)} (log) → **"{dp['PPML']['classe']}" nas duas escalas**. **H1 refutada; H2 não
  refutada.** **H4 {dec['H4']['H4']}** (mesma classe nas duas escalas).
- 2016 (mesma regra, ao lado): PPML {f(d16['PPML']['R'], 3)} {ic(*d16['PPML']['ic_R'], 3)} → "{d16['PPML']['classe']}";
  log {f(d16['log']['R'], 3)} → "{d16['log']['classe']}". Em 2016 as escalas discordam.
- Elo de maior contribuição, janela principal: **{dp['PPML']['elo_identificado']}** nas duas escalas → **H3
  {dp['PPML']['H3']}**. Em log, porém, a soma τ3 + τ4 é menor que τ1 + τ2
  ({f(dp['log']['superior_menos_basica'], 3)}, EP {f(dp['log']['ep_superior_menos_basica'], 3)}): o maior elo único é o
  ingresso, mas a educação básica junta pesa mais nessa escala. Em 2016 o maior elo é τ1 (H3 refutada nessa janela).
- [INFERIDO] De 2016 para 2025–26, a parte "dentro do nível" quase não muda (h(C4) {f(d16['PPML']['h4'], 1)}% →
  {f(dp['PPML']['h4'], 1)}%); o que cai é a parte associada ao EF (τ1, {f(caminho(J16, 'Negra', 'PPML').loc[('shap', 'τ1'), 'estimativa'], 1)} →
  {f(parc_p.loc[('shap', 'τ1'), 'estimativa'], 1)} p.p. no Shapley). Corte repetido: isso mistura coortes (§9).
- R′ ≈ R em todas as linhas: atribuir as repartições s1/s2 aos elos (L4) não muda a leitura.

**FDR (BH 5%, 18 testes, L9):** {int(fdr['rejeita'].sum())} de {len(fdr)} rejeitam (maior q {sci(fdr['q_bh'].max())});
nenhuma classe depende de teste não rejeitado. **EMD** (2,80 × EP): R {f(2.8 * dp['PPML']['ep_R'], 3)} (PPML) e
{f(2.8 * dp['log']['ep_R'], 3)} (log); hiato do superior completo {f(nivel(P, 7, 'PPML', 'emd'), 1)}% (PPML).

**Verificação (regra 3):** {int(ok.sum())} de {len(ver)} dentro da tolerância (maior diferença pontual
{sci(ver.loc[ver['tolerancia'] == 1e-9, 'diferenca'].max())}; somas {sci(ver.loc[ver['tolerancia'] == 1e-12, 'diferenca'].max())};
EP relativo {sci(ver.loc[ver['tolerancia'] == 1e-6, 'diferenca'].max())}): hiato PPML por nível em DuckDB SQL e por GLM
Poisson do statsmodels; hiato log por nível em SQL; h(C4) por reponderação linha a linha; somas sequencial e Shapley;
âncora 2026T2 18+ = R8.3.1 (65,66%); EP de h(C0) log por influência linha a linha; % sobrequalificado em SQL. Sem
segundo cálculo: Shapley e sequencial por elo (só a soma), EPs de Rao–Wu, quantis, reponderados por faixa × sexo ×
região, Preta e Parda.
"""
    sec11 = f"""
{PROPOSTA}

- Trilha × dentro do nível (PPML): "Entre ocupados de 25 a 64 anos com renda (2025T3–2026T2), a renda média dos
  brancos é {f(dp['PPML']['h0'], 0)}% maior que a dos negros. Numa conta descritiva que dá aos negros, em cada idade, a
  distribuição de instrução dos brancos, a diferença cai para {f(dp['PPML']['h4'], 0)}%: cerca de
  {f(100 * dp['PPML']['R'], 0)}% do hiato acompanha a diferença de instrução e cerca de {f(100 - 100 * dp['PPML']['R'], 0)}%
  fica entre pessoas do mesmo nível." Não é "o que aconteceria se". [VERIFICADO]
- Mesma leitura em log, em frase separada: "Na média do logaritmo da renda, a parte que acompanha a instrução é cerca de
  {f(100 * dp['log']['R'], 0)}%." [VERIFICADO]
- Elo: "Na trilha, o ingresso no superior (entre quem terminou o médio) é o elo com a maior parcela associada ao hiato de
  renda (cerca de {f(100 * parc_p.loc[('parc', 'τ3'), 'estimativa'], 0)}% da parte associada à instrução, PPML), seguido
  da conclusão do fundamental." Em log, dizer junto que a educação básica (τ1 + τ2) soma mais que o superior (τ3 + τ4).
  [VERIFICADO]
- Mesmo diploma: "Entre diplomados, a renda média dos brancos é {f(nivel(P, 7, 'PPML'), 0)}% maior; nos níveis
  intermediários, de {f(min(nivel(P, c, 'PPML') for c in (3, 4, 5, 6)), 0)}% a {f(max(nivel(P, c, 'PPML') for c in (3, 4, 5, 6)), 0)}%.
  No topo dos diplomados, o percentil 90 da renda dos brancos é {f(q90['razao_pct'], 0)}% maior que o dos negros." E: "{f(sp['% Negra'], 0)}% dos diplomados negros trabalham em
  ocupações abaixo do nível do diploma, contra {f(sp['% Branca'], 0)}% dos brancos." [VERIFICADO]
- Tempo: "Em 2016 a conta dava cerca de metade (escala de médias); a parte entre pessoas do mesmo nível ficou parecida,
  e o que encolheu foi a parte associada ao fundamental." [INFERIDO; corte repetido]
- Proibido (§12): "explicado por"/"devido à escolaridade"; "se tivessem a escolaridade dos brancos ganhariam X"; chamar
  a parte dentro do nível de discriminação ou de ausência dela.
- Ponto de parada: dentro do nível, a PNADC não vê qualidade da escola, curso, instituição, rede de contatos nem o
  tratamento no mercado de trabalho; "dentro do nível" não é "mesma educação". Seria preciso ligar, por pessoa, a
  trajetória escolar (Censo Escolar/Censo Superior: escola, curso, IES) ao vínculo e salário (RAIS) — acesso restrito
  [a confirmar].
"""
    if "EF7" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF7"])
    escrever("EF7", sec10, sec11)


# ===================================================================================================== #
def ef8() -> None:
    mp = pd.read_csv(A / "r8_f5_ef8_mapa.csv", dtype={"janela": str})
    cf = pd.read_csv(A / "r8_f5_ef8_conflitos.csv", dtype={"janela": str})
    cad = pd.read_csv(A / "r8_f5_ef8_cadeia.csv")
    par = pd.read_csv(A / "r8_f5_ef8_parada.csv")
    dn = pd.read_csv(A / "r8_f5_ef8_dado_novo.csv")
    ver = pd.read_csv(A / "r8_f5_ef8_verif.csv")
    dec = json.loads((A / "r8_f5_ef8_decisao.json").read_text(encoding="utf-8"))
    P, J16 = "2025T3-2026T2", "2016"
    nok = int((ver["resultado"] == "ok").sum())

    def dif(x) -> str:
        if x["elo"] == "S":
            return (f"{f(x['dif'])}% {ic(x['dif_ic_inf'], x['dif_ic_sup'], 1)} (PPML); "
                    f"{f(x['dif_log'], 3)} lp {ic(x['dif_log_ic_inf'], x['dif_log_ic_sup'])}")
        return f"{f(x['dif'])} p.p. {ic(x['dif_ic_inf'], x['dif_ic_sup'], 1)}"

    def lnr(x) -> str:
        if x["elo"] == "S":
            return f"R = {f(x['fator_R'], 3)} (PPML), {f(x['R_log'], 3)} (log)"
        return f"{f(x['ln_razao'], 3)} {ic(x['ln_ic_inf'], x['ln_ic_sup'])} · {x['classe_ef1']}"

    def fat(x) -> str:
        if not isinstance(x["fator_fonte"], str) or not x["fator_fonte"]:
            return x["fator"]
        return f"{x['fator']} — R {f(x['fator_R'], 3)}, {x['fator_classe']} ({x['fator_fonte']}; {x['fator_desfecho']})"

    def tabela(jan: str) -> str:
        m = mp[mp["janela"] == jan].sort_values("ordem")
        return tab(["Elo", "Diferença Branca − Negra [IC 95%]", "ln-razão [IC] · EF1", "Classe da diferença",
                    "Classe da evidência", "Fator mais associado (R = condicional ÷ bruta)", "Ponto de parada"],
                   [[f"{x['elo']} {x['descricao']}", dif(x), lnr(x), x["classe_diferenca"], f"**{x['classe_evidencia']}**",
                     fat(x), "PP " + x["parada_fontes"].replace("+", ", ")] for _, x in m.iterrows()])

    num = lambda s: re.sub(r"-?\d+\.\d+", lambda m_: f(float(m_.group()), 4 if abs(float(m_.group())) < 1 else 2), s)  # noqa: E731
    ctab = tab(["Checagem", "Janela", "Leitura A", "Leitura B", "Situação", "Bloqueia a decisão?"],
               [[x.checagem, JAN[x.janela], num(x.leitura_a), num(x.leitura_b), x.situacao,
                 "sim" if (x.mesma_pergunta and x.situacao == "conflito" and x.janela == P) else "não"]
                for x in cf.itertuples()])
    cadtab = tab(["Elo", "Nível", "Pergunta", "Dado", "Hipótese", "O que refutaria", "Resultado"],
                 [[x.elo, x.nivel, x.pergunta, x.dado, x.hipotese, x.refutaria, num(x.resultado)] for x in cad.itertuples()])
    pp = "\n".join(f"- **PP {x.fonte}** ({', '.join(par[par.fonte == x.fonte]['elo'])}): {x.ponto_de_parada}"
                   for x in par.drop_duplicates("fonte").itertuples())
    dntab = tab(["Fonte", "Dado que falta", "Pedido"], [[x.fonte, x.dado, x.pedido] for x in dn.itertuples()])
    dj = dec["dominante_por_janela"]
    domtab = tab(["Janela", "Elo dominante (ln N4, 25–29)", "Decidido (IC da diferença ao 2º exclui 0)"],
                 [[JAN[k], v[0], "sim" if v[1] else "não (empate)"] for k, v in dj.items()])

    m = mp[mp["janela"] == P].sort_values("ordem")
    nos = []
    for i, x in enumerate(m.itertuples()):
        fx = (f"{x.fator.split(' (')[0]} R {f(x.fator_R, 2)}" if isinstance(x.fator_fonte, str) and x.fator_fonte
              else x.fator)
        d = f"{f(x.dif)}%" if x.elo == "S" else f"{f(x.dif)} p.p."
        nos.append(f'  N{i}["{x.elo} {x.descricao}<br/>B − N: {d}<br/>{x.classe_evidencia} · {fx}<br/>'
                   f'parada: {x.parada_fontes.replace("+", ", ")}"]')
    seta = "\n".join(f"  N{i} --> N{i + 1}" for i in range(len(nos) - 1))
    mermaid = "```mermaid\nflowchart LR\n" + "\n".join(nos) + "\n" + seta + "\n```"

    r_dec = m[m["fator_R"].notna() & (m["elo"] != "S")]
    sec10 = f"""Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `r8_f5_ef8_*.csv/json` (que `r8_f5_ef8.py` monta dos
CSV/JSON de EF1–EF7, leituras L1–L10 da §13). Nada estimado de novo. Cada linha na escala da origem; **nenhuma soma
entre linhas**. "Fator mais associado" = menor R (diferença condicional ÷ bruta) entre as análises da L4 com classe
decidida; é associação, não causa (regra 4).

**Mapa do funil — janela principal 2025T3–2026T2** (S = salário, EF7, P1 da manchete, 25–64):

{tabela(P)}

**Mapa — 2016:**

{tabela(J16)}

Leitura das colunas: a diferença de cada elo é **descritiva** (sem condicionamento). A classe da evidência é a da
linha (L6): associacional quando alguma análise ligada decidiu; não identificada quando as análises ligadas não
decidiram; descritiva sem análise ligada. Nenhuma linha é quase-causal: o único desenho com variação exógena da
fase (G1, cotas) tem saída C do C3 (não identificado) e fica em "outros testados" do τ3. EF4 (origem) entra em τ2 e
τ4 como **nível acumulado aos 25–64 na PNAD 2014** — não é a transição do elo nem a janela da linha; está dito na
coluna.

**Elo dominante e decisão (§7–§8, L3 e L7):**

{domtab}

Na janela principal, τ3 supera o 2º elo em {f(dec['dif_maior_segunda'], 3)} da parcela {ic(*dec['ic'])}: **H2 (difusa)
refutada**. A linha τ3 tem classe **{dec['classe_linha_dominante']}** (fator: {dec['fator_linha_dominante']}) →
**H1 {dec['H1']}**. Conflitos que bloqueiam pela L7 (mesma pergunta, janela principal): {dec['conflitos_que_bloqueiam']}.
**Leitura alternativa da L7** (qualquer conflito c1–c2, em qualquer janela, bloqueia): {dec['leitura_alternativa_L7']}.
A diferença entre as duas leituras é toda do EF7: no hiato de **renda**, a educação básica (τ1 + τ2) pesa mais que o
superior em log nas duas janelas e em PPML em 2016, e o maior elo de 2016 é τ1. Na pergunta do EF1 (escolaridade), τ3
é dominante nas três janelas.

**Conflitos (L7; listados com as duas leituras, sem escolher):**

{ctab}

**Cadeia de porquês (regra 10), janela principal, elos que diferem:**

{cadtab}

**Pontos de parada** (copiados da §11 aprovada de cada ficha; o de EF1 fixado na L8):

{pp}

**O que exige dado novo** (união dos itens acima; pedidos [a confirmar]):

{dntab}

**Diagrama** (gerado do `r8_f5_ef8_mapa.csv`, janela principal):

{mermaid}

**Verificação (regra 3, L10):** {nok} de {len(ver)} células refeitas em DuckDB SQL direto das fontes (sem importar o
script de síntese): números a 1e-9, textos idênticos (`r8_f5_ef8_verif.csv`). A verificação refaz as diferenças,
IC, ln-razões e classes do EF1, as células de S, a seleção do fator (EF3, EF5 R4, EF4) e o elo dominante. Os números
de origem já tinham segundo cálculo nas fichas EF1–EF7."""

    sec11 = f"""{PROPOSTA}

- Mapa: "Na trajetória escolar (PNAD Contínua, 2025T3–2026T2), o acesso à escola aos 6–14 anos e a frequência aos
  15–17 de quem está entre o fundamental e o médio são praticamente iguais entre brancos e negros. A diferença aparece
  na conclusão e no ingresso: {f(m.iloc[2]['dif'])} p.p. na conclusão do fundamental aos 16, {f(m.iloc[3]['dif'])} p.p. na
  conclusão do médio aos 19 (entre quem terminou o fundamental), {f(m.iloc[4]['dif'])} p.p. no ingresso no superior aos
  18–24 (entre quem terminou o médio) e {f(m.iloc[5]['dif'])} p.p. na conclusão do superior aos 25–29 (entre quem
  ingressou)." Cada número é a diferença na proporção que passa **naquele** elo; não se somam. [VERIFICADO]
- Elo dominante: "Na diferença de superior completo aos 25–29, o ingresso no superior entre quem terminou o médio é o
  elo de maior peso, em 2012, 2016 e 2025–26." Sempre com o par: "no hiato de renda, a educação básica pesa tanto ou
  mais (em log; e em 2016 nas duas escalas)". [VERIFICADO; conflito c1/c2 dito]
- Fatores: "Entre os fatores observados com regra decidida, nenhum deixa menos de
  {f(r_dec['fator_R'].min() * 100, 0)}% da diferença do elo na janela recente: renda domiciliar per capita no ingresso no
  superior ({f(m.iloc[4]['fator_R'] * 100, 0)}%) e origem familiar nos níveis médio e superior de adultos em 2014
  ({f(m.iloc[3]['fator_R'] * 100, 0)}% e {f(m.iloc[5]['fator_R'] * 100, 0)}%). No fundamental, nenhum fator decidiu em
  2025–26 (em 2016, rede × área × UF deixava {f(mp[(mp.janela == J16) & (mp.elo == 'τ1')]['fator_R'].iloc[0] * 100, 0)}%
  da diferença de distorção)." "Deixa X%" = diferença condicional ÷ bruta, associação no dado disponível, não "o que
  aconteceria se". [INFERIDO; covariáveis ligadas à raça, regra 4]
- Classe: "Nenhum elo tem evidência quase-causal nesta trilha; o efeito das cotas no ingresso segue não identificado
  (Fase 4, C3 = C)." [VERIFICADO]
- Pontos de parada: cada elo tem o seu (tabela da §10), sempre como "limite do dado, não fim da explicação";
  a lista do que exige dado novo vai junto em qualquer versão pública do mapa (§12).
- Proibido (§12): "o funil explica o hiato de renda"; somar elos de escalas diferentes; omitir as colunas de classe ou
  de ponto de parada; fechar qualquer ramo com "isso é/não é racismo"; "fator mais associado" como causa."""
    if "EF8" in APROVADA:
        sec11 = sec11.replace(PROPOSTA, APROVADA["EF8"])
    escrever("EF8", sec10, sec11)


Z95 = 1.959963984540054
FICHAS = {"EF1": ef1, "EF2": ef2, "EF3": ef3, "EF4": ef4, "EF5": ef5, "EF6": ef6, "EF7": ef7, "EF8": ef8}

if __name__ == "__main__":
    for nome in (sys.argv[1:] or list(FICHAS)):
        FICHAS[nome]()
        print(f"{nome}: seções 10 e 11 escritas", flush=True)
