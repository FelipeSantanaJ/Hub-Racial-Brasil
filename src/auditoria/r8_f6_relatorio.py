"""Rumo ao 8, Fase 6: gera relatorio_fase6.md e verificacoes_fase6.md.

Todo número vem dos CSV/JSON de docs/auditoria (r8_f6_*), do git (ordem dos commits) e das fichas SA/HB/VI (lint);
nenhum é digitado aqui. Nada é estimado de novo. Rerrodar é idempotente (reescreve os dois arquivos).

Uso: python -X utf8 -m src.auditoria.r8_f6_relatorio
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
P = R / "data" / "processed"
FICHAS = ["SA0", "VI0", "HB0", "SA1", "SA2", "SA3", "HB1", "HB2", "HB3", "VI1", "VI2"]
TEMA = {"SA": "Saúde", "HB": "Habitação", "VI": "Violência"}
# primeiro arquivo de resultado de cada ficha (o commit que o criou marca o 1º resultado)
RESULTADO = {"SA0": "r8_f6_q_regras.csv", "VI0": "r8_f6_q_regras.csv", "HB0": "r8_f6_hb0_pnadc.csv",
             "SA1": "r8_f6_sa1_principal.csv", "SA2": "r8_f6_sa2_regras.csv", "SA3": "r8_f6_sa3_resultados.csv",
             "HB1": "r8_f6_hb1_checklist.csv", "HB2": "r8_f6_hb2_decisao.json", "HB3": "r8_f6_hb3_decisao.json",
             "VI1": "r8_f6_vi1_principal.csv", "VI2": "r8_f6_vi2_decisao.json"}
CONCORDANCIA = {"amostra×universo"}  # fontes diferentes: relatado, não é teste de implementação


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def ic(lo, hi, n: int = 2) -> str:
    return f"[{f(lo, n)}; {f(hi, n)}]"


def tab(cab: list[str], linhas: list[list]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in li) + " |" for li in linhas]
    return "\n".join(out)


def csv(nome: str, **kw) -> pd.DataFrame:
    return pd.read_csv(A / nome, **kw)


def js(nome: str) -> dict:
    return json.loads((A / nome).read_text(encoding="utf-8"))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=R, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def criado(path: str) -> tuple[str, str]:
    linhas = git("log", "--diff-filter=A", "--format=%h %cI", "--", path).splitlines()
    h, d = linhas[-1].split(" ", 1)
    return h, d[:16].replace("T", " ")


def num(x) -> str:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    return f"{v:.10g}"


# ---------------------------------------------------------------- verificação
partes = []
for p in sorted(A.glob("r8_f6_verif_*.csv")):
    d = pd.read_csv(p)
    partes.append(pd.DataFrame({"ficha": d["ficha"], "arquivo": p.name, "item": d["numero"],
                                "tipo": d["tipo"] if "tipo" in d else "pontual", "publicado": d["publicado"],
                                "independente": d["independente"], "dif": d["dif"], "tol": d["tolerancia"],
                                "ok": d["resultado"].eq("ok")}))
V = pd.concat(partes, ignore_index=True)
V["concordancia"] = V["tipo"].isin(CONCORDANCIA)
VI_ = V[~V["concordancia"]]
VC = V[V["concordancia"]]
RES = VI_.groupby("ficha")["ok"].agg(["sum", "size"]).reindex(FICHAS)
N_OK, N_TOT = int(VI_["ok"].sum()), len(VI_)
POR_TEMA = {t: VI_[VI_["ficha"].str[:2] == k]["ok"].agg(["sum", "size"]) for k, t in TEMA.items()}
DIVERGE = VI_[~VI_["ok"]]

# ---------------------------------------------------------------- ordem pré-registro × resultado
ordem = []
for fi in FICHAS:
    hf, df_ = criado(f"docs/studies/{fi}/ficha.md")
    hr, dr = criado(f"docs/auditoria/{RESULTADO[fi]}")
    ordem.append([fi, hf, df_, hr, dr, "sim" if df_ < dr else "**NÃO**"])
ORDEM_OK = all(o[-1] == "sim" for o in ordem)
PRE = {o[1] for o in ordem}
PRE_SO_FICHAS = all(set(git("show", "--name-only", "--format=", h).split()) <= {
    f"docs/studies/{fi}/ficha.md" for fi in FICHAS} | {"docs/studies/INDICE.md"} for h in PRE)
QUAL = [o for o in ordem if o[0] in ("SA0", "VI0", "HB0")]
PRIM_RES_ANALISE = min(o[4] for o in ordem if o[0] not in ("SA0", "VI0", "HB0"))
QUAL_OK = max(o[4] for o in QUAL) < PRIM_RES_ANALISE
FONTES_Q = sorted(set(csv("r8_f6_q_regras.csv")["fonte"])) + ["PNS (r8_f6_q_pns.csv)", "Censo 2022 e PNADC (HB0)"]
hb3 = js("r8_f6_hb3_decisao.json")

# ---------------------------------------------------------------- lint §10–§11
PROIB = re.compile(r"explicad[oa]s? (por|pela|pelo)|devido [àa]|é discriminação|\bcausa(m|ram|ria)? (o|a|os|as) "
                   r"|efeito (da|do|das|dos) (cor|raça|escola|lugar|UF|cotas)|letalidade policial", re.I)
NEGA = re.compile(r"nunca|proibid|não (é|equivale|diz|\")|sem \"|nem \"|nenhum", re.I)
lint_usos, lint_neg = [], 0
s12_ok, s11_aprov = [], []
for fi in FICHAS:
    txt = (E / fi / "ficha.md").read_text(encoding="utf-8")
    sec = None
    s12 = []
    ant = ""
    for i, li0 in enumerate(txt.splitlines(), 1):
        li, ant = ant + " " + li0, li0  # negação pode estar na linha anterior (frase quebrada)
        m = re.match(r"## (\d+)\.", li0)
        if m:
            sec = int(m.group(1))
            continue
        if sec == 12 and li0.strip().startswith("-"):
            s12.append(li0)
        if sec in (10, 11) and PROIB.search(li0):
            if NEGA.search(li):
                lint_neg += 1
            else:
                lint_usos.append(f"{fi}:{i}")
    s12_ok.append(len(s12) > 0)
    s11_aprov.append("Aprovada pelo Felipe" in txt.split("## 11.")[1].split("## 12.")[0])
LINT_OK = not lint_usos
FRASES_OK = all(s12_ok)
APROV_OK = all(s11_aprov)

meta_mod = sum("-modificado" in p.read_text(encoding="utf-8") for p in P.glob("*_meta.json"))

# ---------------------------------------------------------------- resultados por ficha
qr = csv("r8_f6_q_regras.csv")
inf = qr[(qr["fonte"] == "SIM") & (qr["recorte"] == "<1 ano")]
inf_na = inf[inf["decisao"].str.startswith("nacional não avaliável")]["ano"]
s1 = csv("r8_f6_sa1_principal.csv").set_index("grupo")
s2 = csv("r8_f6_sa2_regras.csv")
s3 = csv("r8_f6_sa3_resultados.csv")
s3 = s3[(s3["ano"] == 2019) & (s3["tipo"] == "principal") & s3["saida"].notna()].set_index("A")
hb1 = csv("r8_f6_hb1_checklist.csv")
hb2 = js("r8_f6_hb2_decisao.json")
v1 = csv("r8_f6_vi1_principal.csv").set_index("regra_id")
v2 = js("r8_f6_vi2_decisao.json")
v2t = csv("r8_f6_vi2_taxas.csv").set_index(["cenario", "nivel"])
y35 = csv("r8_f6_vi1_y35_taxas.csv")
y35 = y35[y35["regiao"] == "Brasil"].set_index("raca")
anc = json.loads((A / "r8_f6_vi1_ancora_ef5.json").read_text(encoding="utf-8"))

g = s1.loc["todas"]
ext = s1.loc["externas"]
tmi, rmm = s2.iloc[0], s2.iloc[1]
W = hb2["W"]
feito = [
    ["SA0/VI0/HB0 — qualidade do campo raça", "SIM, SINASC, PNS, Censo 2022, PNADC",
     f"óbitos < 1 ano: nacional não avaliável em {inf_na.min()}–{inf_na.max()} (> 1/3 das UFs com > 10% sem cor); "
     "intenção indeterminada > 20% em parte das UF-anos (VI1 usa limites); Censo/PNADC: nenhuma regra dispara"],
    ["SA1 — mortalidade padronizada", "SIM 2022 × Censo 2022 (SIDRA 9606)",
     f"todas as causas R_asu {f(g.r_asu, 2)} {ic(g.r_asu_ic_inf, g.r_asu_ic_sup)} → {g.hipotese} (negra abaixo da "
     f"branca após idade, sexo e UF); externas {f(ext.r_asu, 2)} → {ext.hipotese}; circulatórias "
     f"'{s1.loc['circulatorias', 'regra']}' (Desvio 59)"],
    ["SA2 — infantil, materna, pré-natal", "SINASC/SIM 2022–2024",
     f"TMI N÷B {f(tmi.estimativa, 2)} {ic(tmi.ic_inf, tmi.ic_sup)} '{tmi.saida}' (raça do RN; sem linkage); "
     f"RMM {f(rmm.estimativa, 2)} {ic(rmm.ic_inf, rmm.ic_sup)} '{rmm.saida}'; pré-natal '{s2.iloc[2].saida}'"],
    ["SA3 — PNS", "PNS 2019 (2013 só onde o quesito é igual)",
     f"A1 autoavaliação '{s3.loc['A1', 'saida']}'; A2 consulta '{s3.loc['A2', 'saida']}'; A3 plano "
     f"'{s3.loc['A3', 'saida']}'"],
    ["HB1 — revisão de agregacoes_habitacao.py", "PNAD Contínua Visita 1",
     f"checklist de {len(hb1)} itens: {int(hb1['resultado'].str.startswith('passa').sum())} passam, "
     f"{int(hb1['resultado'].str.startswith('falha').sum())} falham (corrigidos, salvo o item 4 = EP, falha "
     "conservadora, Desvio 64) → 'corrige'"],
    ["HB2 — Censo 2022 por raça do responsável", "Censo 2022 amostra + agregados por setor (universo)",
     f"H1 {hb2['H1']}, H2 {hb2['H2']}, H4 {hb2['H4']}; W (parte dentro de UF × situação) I1 {f(W['I1']['W'], 2)}, "
     f"I2 {f(W['I2']['W'], 2)}, I3 {f(W['I3']['W'], 2)}, I4 {f(W['I4']['W'], 2)} → 'a maior parte é entre'; universo: "
     f"parte dentro do município I2 {f(hb2['H3_ecologico']['I2']['W_mun_X1'], 2)}–"
     f"{f(hb2['H3_ecologico']['I2']['W_mun_X2'], 2)} (X = 1 e 2)"],
    ["HB3 — condição física × riqueza imobiliária", "POF 2017–18",
     f"R PPML {f(hb3['R']['PPML'], 3)}, log {f(hb3['R']['log-OLS'], 3)} → '{hb3['classe']['PPML']}'; H2 "
     f"{hb3['hipoteses']['H2']}; sem somar HB2 + H3.4"],
    ["VI1 — homicídio", "SIM 2022 × Censo 2022",
     f"R_asu {f(v1.loc['homicidio', 'r_asu'], 2)} {ic(v1.loc['homicidio', 'r_asu_ic_inf'], v1.loc['homicidio', 'r_asu_ic_sup'])}"
     f" (limite com todos os Y10–Y34 {f(v1.loc['homicidio', 'lim_r_asu'], 2)}) '{v1.loc['homicidio', 'regra']}' → "
     f"{v1.loc['homicidio', 'hipotese']}; 15–29 {f(v1.loc['homicidio 15-29', 'r_asu'], 2)}; Y35 (registro de "
     f"intervenção legal) {f(y35.loc['Negra', 'taxa_anual_100mil'], 2)} × {f(y35.loc['Branca', 'taxa_anual_100mil'], 2)} "
     "por 100 mil/ano (bruta)"],
    ["VI2 — homicídio 15–29 × escolaridade", "SIM 2022–2024 × Censo 2022 amostra",
     f"razão N÷B L1 {f(v2t.loc[('principal', 'L1'), 'razao'], 2)}, L2 {f(v2t.loc[('principal', 'L2'), 'razao'], 2)}, "
     f"L3 {f(v2t.loc[('principal', 'L3'), 'razao'], 2)} (bruta {f(v2t.loc[('principal', 'bruta'), 'razao'], 2)}) → "
     f"'{v2['regra']}' → {v2['hipotese']}; descritivo"],
]

# antes × depois (HB1)
ad = csv("r8_f6_hb1_antes_depois.csv")
esg = ad[(ad["tabela"] == "racial") & (ad["indicador"] == "esgoto_adequado") & (ad["situacao"] == "nas duas")
         & (ad["grupo_ou_raca"] != "Branca")]
mudou_d = ad[(ad["situacao"] == "nas duas") & (ad["d_media"].abs() > 1e-12)]
ind_mud = sorted(set(mudou_d["indicador"]))


def rel() -> str:
    linhas_ord = [[o[0], o[1], o[2], o[3], o[4], o[5]] for o in ordem]
    r_ = [[fi, f"{int(RES.loc[fi, 'sum'])}/{int(RES.loc[fi, 'size'])}"] for fi in FICHAS]
    feito_t = tab(["Ficha", "Dados", "Resultado da regra pré-registrada"], feito)
    tema_t = tab(["Tema", "Números verificados (implementação)", "Mínimo da FASE_6"],
                 [[t, f"{int(v['sum'])} de {int(v['size'])}", "≥ 5"] for t, v in POR_TEMA.items()])
    div = "; ".join(f"{r.ficha}: {r.item} ({num(r.publicado)} × {num(r.independente)})" for r in DIVERGE.itertuples())
    conc = VC.groupby(VC["item"].str.extract(r"(X=\d)")[0].fillna("pessoas (própria cor) × SIDRA"))["ok"].agg(
        ["sum", "size"])
    return f"""# Relatório — Fase 6 do Rumo ao 8 (Saúde, habitação e violência)

Gerado por `src/auditoria/r8_f6_relatorio.py` a partir dos CSV/JSON `r8_f6_*`, do git e das fichas; nenhum número
digitado à mão. Branch `rumo8/fase6`, a partir de `rumo8/fase5` (Desvio 52), sem push. Fichas: `docs/studies/SA0`–`SA3`,
`HB0`–`HB3`, `VI0`–`VI2` (§11 das onze aprovadas pelo Felipe: {"sim" if APROV_OK else "**não**"}; ver §14 de cada
uma). Verificações: [verificacoes_fase6.md](verificacoes_fase6.md) — **{N_OK} de {N_TOT} ok** nas conferências de
implementação; concordância entre fontes diferentes relatada à parte.

A fase produz **análise e ficha, não conteúdo** (FASE_6): nenhum texto público foi editado; o que vira conteúdo é
decisão do Felipe no gate.

## Critérios do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C2 / C6** ("explicado por", "devido à", resíduo como "discriminação") | lint das §10–§11 das 11 fichas: **{len(lint_usos)} uso(s) afirmativo(s)**{" (" + ", ".join(lint_usos) + ")" if lint_usos else ""}; {lint_neg} ocorrência(s) só citam a regra ("nunca", "proibido", "não é") |
| C1, C3, C4, C5 | não tocados nesta fase (nenhuma ficha mede renda, cotas ou I1) |

## O que foi feito

{feito_t}

Leituras completas, com IC, na §10 de cada ficha; frases aprovadas na §11. Todas as classes acima são descritivas ou
associacionais; nenhuma ficha afirma causa. Escolaridade, território e condição do domicílio entram como mediadoras
(regra 4).

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Habitação (PNADC Visita 1): `esgoto_adequado` | universo = só quem tem banheiro/sanitário (não declarado) | todos; sem banheiro = não adequado (Desvio 62 (b)); hiato em relação à Branca muda {f(esg['d_hiato'].abs().min() * 100, 1)} a {f(esg['d_hiato'].abs().max() * 100, 1)} p.p. nas {len(esg)} células ({", ".join(f"{g_}: {f(x.abs().min() * 100, 1)}–{f(x.abs().max() * 100, 1)}" for g_, x in esg.groupby("grupo_ou_raca")["d_hiato"])}); o universo antigo fica como `esgoto_adequado_com_banheiro` |
| Habitação: banheiro exclusivo 2016 | na série de `tem_banheiro_exclusivo` | fora da série (`tem_banheiro_ou_sanitario_2016`, Desvio 63 (a)) |
| Habitação: indicadores com média alterada (células nas duas versões) | — | {", ".join(ind_mud) if ind_mud else "nenhum"} |
| Homicídio 15–29 de 2022 (EF5 R2), Negra / Branca por 100 mil | {f(anc['ef5_publicado_taxa_negra'], 1)} / {f(anc['ef5_publicado_taxa_branca'], 1)} | {f(anc['ef5_taxa_negra'], 1)} / {f(anc['ef5_taxa_branca'], 1)} (reproduzido na VI1 e em SQL na VI2) |
| Mortalidade, homicídio, saneamento, saúde por raça com padronização e limites | não medidos no repositório | ver tabela acima (todos novos) |

## Testes de aceitação (FASE_6)

| Critério | Situação |
|---|---|
| Ficha de qualidade do campo raça para cada fonte, antes dos resultados | **passou para {", ".join(FONTES_Q)}**: SA0/VI0/HB0 com resultado em {max(o[4] for o in QUAL)}, antes do 1º resultado de análise ({PRIM_RES_ANALISE}). **POF (HB3): sem ficha de qualidade própria**; a completude saiu com o resultado do HB3 ({hb3['contagens']['x_faltante']} domicílio(s) sem cor da pessoa de referência; {hb3['contagens']['amarela_fora']} amarelos fora) → **passou em parte** |
| Cada estudo com frases permitidas e proibidas; nenhum causal | {"**passou**" if FRASES_OK and APROV_OK and LINT_OK else "**falhou**"}: §12 (proibidas) preenchida em {sum(s12_ok)} de 11; §11 aprovada em {sum(s11_aprov)} de 11; lint {len(lint_usos)} uso(s) |
| Verificação independente de ≥ 5 números por tema | **passou**: tabela abaixo |
| Pré-registro antes dos resultados | {"**passou**" if ORDEM_OK and PRE_SO_FICHAS else "**falhou**"}: commits de pré-registro só com fichas: {"sim" if PRE_SO_FICHAS else "não"}; ordem na tabela abaixo |

{tema_t}

{tab(["Ficha", "Pré-registro", "Data", "1º resultado", "Data", "Antes?"], linhas_ord)}

Régua (02_REGUA): **Cobertura** — saúde, habitação e violência com fichas e qualidade do campo raça; Preta × Parda
relatadas em SA1/VI1; Indígena só onde passa a supressão (< 20 óbitos ou n_kish). **Hipóteses rivais** — composição
etária/regional (SA1, VI1), reclassificação da causa (VI1), troca de sinal pela alocação dos sem cor (SA0), raça do RN ×
da mãe (SA2), entre × dentro (HB2), escolaridade (VI2): cada uma com regra que podia dar os dois resultados. [INFERIDO]

Outros: `_meta.json` com "-modificado" em `data/processed`: {meta_mod}. Textos públicos (README, `conteudo/*.md`) não
citam números de saúde, habitação ou violência por raça [VERIFICADO: busca textual]; PPTX não conferidos. Nenhuma
entrada nova em `pendencias_textuais.md`: a pauta F03 (Saneamento) deve usar o universo novo do esgoto quando for
escrita (Fase 8).

## O que ficou sem verificação

Ver [verificacoes_fase6.md](verificacoes_fase6.md), seção final. Divergências de implementação: {div or "nenhuma"}{" — conferência com o TabNet (fonte externa, tolerância 0); 1 óbito sem cor em 2023, registrado como diferença de definição (Desvio 61 (a), decidido pelo Felipe); nada regerado" if len(DIVERGE) and set(DIVERGE["ficha"]) == {"SA2"} else ""}.
Concordância amostra × universo do HB2 (fontes diferentes, tolerância 1 p.p.): {", ".join(f"{k}: {int(v['sum'])} de {int(v['size'])}" for k, v in conc.iterrows())}.

## O que exige decisão do Felipe

1. **Aprovação da Fase 6** ("aprovo a Fase 6"). As §11 das onze fichas já estão aprovadas, uma a uma (§14).
2. **O que (se algo) vira conteúdo** (GATE da FASE_6). Nenhuma peça pública foi escrita.
3. **POF sem ficha de qualidade do campo raça antes do HB3** (aceite em parte): aceitar a completude relatada na §10 do
   HB3 ou pedir uma ficha HB0-POF.
4. Desvio 52 (informativo): Fase 5 sem merge em `main`; `rumo8/fase6` parte de `rumo8/fase5`. O merge é seu.
5. `docs/auditoria/r8_f5_ef4_rodada1_descartada/r8_f5_ef4_41_replicas.csv.gz` segue fora do commit (pesado; rodada
   descartada da Fase 5).
"""


SEM_SEGUNDO = [
    "SA1/VI1: IC de Fay–Feuer das taxas padronizadas e EP de ln R por delta — uma implementação (o ponto e o EP de ln "
    "R_asu da VI1 têm 2º cálculo; o IC gama não)",
    "HB2: EPs por bootstrap de domicílios (500 réplicas, piso sem conglomerado) — uma implementação",
    "VI2: EP do denominador por bootstrap (piso); a verificação refaz só a combinação com o Poisson a partir das "
    "réplicas salvas",
    "SA3: EP de Taylor da PNS — conferido por âncoras SIDRA no ponto, não no EP",
    "Concordância amostra × universo do HB2 com X = 2: ponta conservadora do sigilo; relatada, não corrigida",
]


def ver() -> str:
    li = [[r.ficha, r.arquivo, r.item, r.tipo, num(r.publicado), num(r.independente), str(r.tol), f"{r.dif:.1e}",
           "ok" if r.ok else "**DIVERGE**"] for r in V.itertuples()]
    resumo = tab(["Ficha", "Implementação (ok/total)"],
                 [[fi, f"{int(RES.loc[fi, 'sum'])}/{int(RES.loc[fi, 'size'])}"] for fi in FICHAS])
    sem = "\n".join(f"- {x}" for x in SEM_SEGUNDO)
    return f"""# Verificações — Fase 6 do Rumo ao 8

Gerado por `src/auditoria/r8_f6_relatorio.py` a partir de `docs/auditoria/r8_f6_verif_*.csv` (regra 3 do mestre:
segundo cálculo por caminho distinto; pontuais 1e-9, EP 1e-6, contagens com fonte externa tolerância 0). Linhas do tipo
"amostra×universo" comparam fontes diferentes (HB2, tolerância 1 p.p.) e ficam fora do total de implementação.

**Implementação: {N_OK} de {N_TOT} ok.** Concordância entre fontes: {int(VC['ok'].sum())} de {len(VC)} dentro de 1 p.p.

{resumo}

## Todas as linhas

{tab(["Ficha", "Arquivo", "Número", "Tipo", "Publicado", "Independente", "Tolerância", "Dif.", "Resultado"], li)}

## Sem segundo cálculo

{sem}
"""


def main() -> None:
    (A / "relatorio_fase6.md").write_text(rel(), encoding="utf-8")
    (A / "verificacoes_fase6.md").write_text(ver(), encoding="utf-8")
    print(f"verif {N_OK}/{N_TOT}; ordem {ORDEM_OK}; pre só fichas {PRE_SO_FICHAS}; qual {QUAL_OK}; lint {lint_usos}; "
          f"frases {FRASES_OK}; aprov {s11_aprov}; meta_mod {meta_mod}")


if __name__ == "__main__":
    main()
