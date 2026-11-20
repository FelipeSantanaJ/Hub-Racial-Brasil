"""Rumo ao 8, Fase 5: gera relatorio_fase5.md e verificacoes_fase5.md.

Todo número vem dos CSV/JSON de docs/auditoria (r8_f5_*), do git (ordem dos commits) e das fichas EF1–EF8 (lint);
nenhum é digitado aqui. Nada é estimado de novo. Rerrodar é idempotente (reescreve os dois arquivos).

Uso: python -X utf8 -m src.auditoria.r8_f5_relatorio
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
EFS = [f"EF{i}" for i in range(1, 9)]
JR = "2025T3-2026T2"

# arquivo de verificação de cada ficha (esquemas diferentes; normalizados em `verif`)
VERIF = {
    "EF1": "r8_f5_ef1_verif.csv",
    "EF2": "r8_f5_ef2_verif.csv",
    "EF3": "r8_f5_ef3_verif.csv",
    "EF4 (EF4.1/4.2)": "r8_f5_ef4_verificacao.csv",
    "EF4 (EF4.3)": "r8_f5_ef43_verificacao.csv",
    "EF5": "r8_f5_ef5_verificacao.csv",
    "EF6": "r8_f5_ef6_verif.csv",
    "EF7": "r8_f5_ef7_verif.csv",
    "EF8": "r8_f5_ef8_verif.csv",
}


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def s(x, n: int = 1) -> str:
    return ("+" if float(x) > 0 else "") + f(x, n)


def ic(lo, hi, n: int = 1) -> str:
    return f"[{f(lo, n)}; {f(hi, n)}]"


def tab(cab: list[str], linhas: list[list]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in l) + " |" for l in linhas]
    return "\n".join(out)


def js(ef: str) -> dict:
    return json.loads((A / f"r8_f5_{ef.lower()}_decisao.json").read_text(encoding="utf-8"))


def csv(nome: str) -> pd.DataFrame:
    return pd.read_csv(A / nome)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=R, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def criado(path: str) -> tuple[str, str]:
    """Primeiro commit que adicionou o arquivo: (hash curto, data ISO)."""
    linhas = git("log", "--diff-filter=A", "--format=%h %cI", "--", path).splitlines()
    h, d = linhas[-1].split(" ", 1)
    return h, d


# ---------------------------------------------------------------- verificação
def verif() -> pd.DataFrame:
    partes = []
    for ficha, nome in VERIF.items():
        d = csv(nome)
        dif = d["diferenca"] if "diferenca" in d else d["dif"]
        ok = d["passa"].astype(bool) if "passa" in d else d["resultado"].eq("ok")
        tipo = d["tipo"] if "tipo" in d else pd.Series(["absoluta"] * len(d))
        partes.append(pd.DataFrame({"ficha": ficha, "arquivo": nome, "item": d["item"], "publicado": d["publicado"],
                                    "independente": d["independente"], "dif": dif, "tol": d["tolerancia"],
                                    "tipo": tipo, "ok": ok}))
    return pd.concat(partes, ignore_index=True)


def num(x) -> str:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    return f"{v:.10g}"


V = verif()
RES = V.groupby("ficha", sort=False)["ok"].agg(["sum", "size"])
N_OK, N_TOT = int(V["ok"].sum()), len(V)

# ---------------------------------------------------------------- aceite
ordem = []
for ef in EFS:
    hf, df_ = criado(f"docs/studies/{ef}/ficha.md")
    hr, dr = criado(f"docs/auditoria/r8_f5_{ef.lower()}_decisao.json")
    ordem.append([ef, hf, df_[:16].replace("T", " "), hr, dr[:16].replace("T", " "), "sim" if df_ < dr else "**NÃO**"])
ORDEM_OK = all(o[-1] == "sim" for o in ordem)
PRE_SO_FICHAS = set(git("show", "--name-only", "--format=", ordem[0][1]).split()) == {
    f"docs/studies/{ef}/ficha.md" for ef in EFS}

hq, dq = criado("docs/auditoria/r8_f5_qualidade_raca.md")
PRIM_RES = min(o[4] for o in ordem)
QUAL_OK = dq[:16].replace("T", " ") < PRIM_RES
QUAL = csv("r8_f5_qualidade_raca_censo_escolar.csv"), csv("r8_f5_qualidade_raca_sim.csv"), csv(
    "r8_f5_qualidade_raca_sinasc.csv")

PROIB = re.compile(r"explicad[oa]s? (por|pela|pelo)|devido [àa] escolaridade", re.I)
NEGA = re.compile(r"nunca|proibid|não diz|sem \"", re.I)
lint_usos, lint_negados = [], 0
for ef in EFS:
    sec = None
    for i, l in enumerate((E / ef / "ficha.md").read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"## (\d+)\.", l)
        if m:
            sec = int(m.group(1))
        if sec in (10, 11) and PROIB.search(l):
            if NEGA.search(l):
                lint_negados += 1
            else:
                lint_usos.append(f"{ef}:{i}")
LINT_OK = not lint_usos

parada, dado_novo, mapa = csv("r8_f5_ef8_parada.csv"), csv("r8_f5_ef8_dado_novo.csv"), csv("r8_f5_ef8_mapa.csv")
ELOS = list(dict.fromkeys(mapa["elo"]))
SEM_PARADA = [e for e in ELOS if e not in set(parada["elo"])]
EF8_OK = not SEM_PARADA and len(dado_novo) > 0

meta_mod = sum("-modificado" in p.read_text(encoding="utf-8") for p in P.glob("*_meta.json"))
tabnet = csv("r8_f5_tabnet_conferencia.csv")
repl = csv("r8_f5_ef1_replicados.csv")

# ---------------------------------------------------------------- resultados por ficha
d1, d2, d3, d4, d5, d6, d7, d8 = (js(ef) for ef in EFS)
p1 = [p for p in d1["particao_principal"] if p["janela"] == JR][0]
s34 = p1["somas"]["H3 τ3+τ4"]
r22 = {(r["janela"], r["idade"]): r["classe"] for r in d2["regra_EF2.2"]}
ra = {r["janela"]: r for r in d3["regra_A"]}
r7 = d7[JR]["decisao"]["Negra"]
r7_16 = d7["2016"]["decisao"]["Negra"]
r5b = d5["R1.b_principal"] if "R1.b_principal" in d5 else d5["R1"]["b_principal"]
r5 = d5["R1"]
r3 = {r["desfecho"]: r for r in d5["R3"] if r["papel"] == "principal"}
r4 = {r["elo"][:2]: r for r in d5["R4"] if r["papel"] == "principal"}
med, sup = d4["sobra_limites"]["medio"], d4["sobra_limites"]["superior"]
Rs4 = [v["R"] for k in ("medio", "superior") for v in d4["regra"][k]["por_versao"].values()]
emd_c = [v["emd"] for v in d4["corresidencia"].values()]

feito = [
    ["EF1 — níveis e transições", "PNADC trimestral (τ1–τ4, P, T0; coortes)",
     f"H1 {d1['H1']}; partição 25–29 ({JR}) τ3+τ4 = {f(100 * s34['soma'])}% {ic(100 * s34['ic_inferior'], 100 * s34['ic_superior'])} → "
     f"{p1['decisao_H2_H3']}; elo dominante {p1['dominante']}; {d1['H4.principal (sem 2020T2–2021T4)'] if 'H4.principal (sem 2020T2–2021T4)' in d1 else d1['H4']['principal (sem 2020T2–2021T4)']}"],
    ["EF2 — trabalho precoce", "PNADC trimestral, Visita 5, Trimestre 2, painel",
     f"EF2.2 18–19: 2016 '{r22[(2016, '18–19')]}', 2025 '{r22[(2025, '18–19')]}'; 14–17 2025 '{r22[(2025, '14–17')]}'. "
     f"H5 refutada pelo sinal (trabalho como motivo {s(d2['H5'][0]['dif_n_b'])} e {s(d2['H5'][1]['dif_n_b'])} p.p.)"],
    ["EF3 — fluxo escolar", "PNADC (parte A) + Censo Escolar 2024 por escola (parte B, ecológica)",
     f"Regra A: {ra['2016']['serie_aparecimento']} em 2016 (H1), {ra[JR]['serie_aparecimento']} em {JR} (H2, frágil); "
     f"H4 {d3['H4']}"],
    ["EF4 — origem e território", "PNAD 2014 (mobilidade), PNADC, D4.4/E7 por UF",
     f"'persiste' em médio e superior (R {f(min(Rs4), 2)}–{f(max(Rs4), 2)}); sobra médio {f(med['min'])}–{f(med['max'])} p.p., "
     f"superior {f(sup['min'])}–{f(sup['max'])} p.p.; corresidência não detectada (EMD {f(min(emd_c))}–{f(max(emd_c))}); EF4.3 descritivo por UF"],
    ["EF5 — rivais R1–R6", "SINASC, SIM, Censo 2022, PNADC Trimestre 2 e Visita 5",
     f"R1 {r5['classe'] if isinstance(r5, dict) and 'classe' in r5 else d5['R1.classe']} (fecundidade 15–19 N÷B "
     f"{f(d5['R1']['a']['razao'], 2) if 'R1' in d5 and 'a' in d5['R1'] else ''}); R3 transição "
     f"'{r3['transição EF→EM (15–17)']['classe']}', EM aos 19 '{r3['N2 EM completo aos 19']['classe']}'; "
     f"R4 τ3 '{r4['τ3']['classe']}' (W÷B {f(r4['τ3']['razao_W_B'], 2)}); R5 citado; R6 não testável"],
    ["EF6 — superior", "PNADC 25–29; Censo da Educação Superior 2014–2023",
     f"{d6['acesso_evasao_principal']} (s3 {f(d6['s3_principal'], 2)}); segmentação {d6['segmentacao']} "
     f"(D 2023 {f(d6['D_2023'], 3)}); evasão: {d6['evasao_registro']} (R_N÷R_B {f(d6['R_N/R_B N+'], 2)}–{f(d6['R_N/R_B B+'], 2)})"],
    ["EF7 — escola → salário", "PNADC 25–29/25–64 (P1 da manchete)",
     f"{r7['PPML']['classe'].lower()} nas duas escalas: R PPML {f(r7['PPML']['R'], 3)} {ic(*r7['PPML']['ic_R'], n=3)}, "
     f"log {f(r7['log']['R'], 3)} {ic(*r7['log']['ic_R'], n=3)}; maior elo {r7['PPML']['maior']}; 2016 PPML {f(r7_16['PPML']['R'], 3)}"],
    ["EF8 — mapa do funil", "só CSV/JSON de EF1–EF7",
     f"elo dominante {d8['dominante_principal']} decidido nas 3 janelas; H1 {d8['H1']}; H2 {d8['H2']}; "
     f"leitura alternativa da L7: {d8['leitura_alternativa_L7']}"],
]

e1 = csv("r8_f5_ef1_reproducao_e1.csv")
alto = csv("r8_f5_ef6_alto_retorno.csv")
med23 = alto[(alto["ano"] == 2023) & alto["grupo"].str.startswith("Medicina")].set_index("grupo")["razao_N_sobre_B"]
ef7v = csv("r8_f5_ef7_verif.csv")
ancora = ef7v[ef7v["item"].str.contains("âncora|R8.3.1", regex=True)]


def rel() -> str:
    o = []
    o.append("# Relatório — Fase 5 do Rumo ao 8 (Trilha educacional, EF1–EF8)\n")
    o.append(f"Gerado por `src/auditoria/r8_f5_relatorio.py` a partir dos CSV/JSON `r8_f5_*`, do git e das fichas; nenhum número "
             f"digitado à mão. Branch `rumo8/fase5`, a partir de `rumo8/fase4` (Desvio 37), sem push. Fichas: "
             f"`docs/studies/EF1`–`EF8` (§11 das oito aprovadas pelo Felipe, ver §14 de cada uma). Verificações: "
             f"[verificacoes_fase5.md](verificacoes_fase5.md) — **{N_OK} de {N_TOT} ok**.\n")
    o.append("## Critérios do anexo C nesta fase\n")
    o.append(tab(["Critério", "Resultado"], [
        ["**C6, educação** (proibido \"explicado por\" e \"devido à escolaridade\")",
         f"{'**cumprido**' if LINT_OK else '**FALHOU**'} nas §10–§11 das 8 fichas: {len(lint_usos)} uso(s) afirmativo(s)"
         f"{' (' + ', '.join(lint_usos) + ')' if lint_usos else ''}; {lint_negados} ocorrência(s) só citam a regra (\"nunca\", \"proibido\")"],
        ["C3, cotas", "usado no EF6 só como a saída C da Fase 4 (Desvio 51 (a)); nenhuma frase afirma efeito das cotas"],
        ["C1, C2, C4, C5", "não tocados nesta fase"],
    ]) + "\n")
    o.append("## O que foi feito\n")
    o.append(tab(["Ficha", "Dados", "Resultado da regra pré-registrada"], feito) + "\n")
    o.append("Leituras e classes completas, com IC, na §10 de cada ficha; frases aprovadas na §11. Todas as classes acima "
             "são associacionais ou descritivas: nenhuma linha do mapa é quase-causal (G1 = saída C).\n")
    o.append("## Números antes e depois\n")
    linhas = [[f"E1: {r['medida']}, {r['raca']} ({JR})", f(r["e1_publicado"]), f"{f(r['ef1'])} (reproduzido; dif. {r['dif_abs']:.1e}".replace('e', ' e').replace('.', ',').replace('dif,', 'dif.').replace(' e', 'e') + ")"]
              for _, r in e1.iterrows()]
    linhas.append(["E6: Medicina, ingressantes negros ÷ brancos (2023)", f(med23.filter(like="E6").iloc[0], 2) + " (palavra-chave)",
                   f(med23.filter(like="CINE").iloc[0], 2) + " pela CINE 0912 (a palavra-chave pega Biomedicina; pendencias_textuais)"])
    for _, r in ancora.head(1).iterrows():
        linhas.append(["Hiato da manchete, 2026T2 18+ (âncora do EF7)", f(r["independente"], 2) + "% (R8.3.1)", f(r["publicado"], 2) + "% (EF7)"])
    linhas.append(["Onde a diferença de escolaridade se forma", "não medido (só níveis, E1)",
                   f"elo dominante {p1['dominante']} (ingresso no superior dado o EM); {f(100 * s34['soma'])}% nos elos do superior aos 25–29"])
    linhas.append(["Parte do hiato de renda dentro do nível (PPML)", "não medido", f"{f(100 * r7['PPML']['R'])}% "
                   f"(hiato {f(r7['PPML']['h0'])}% → {f(r7['PPML']['h4'])}% com a distribuição de escolaridade dos brancos)"])
    o.append(tab(["Número", "Antes", "Depois"], linhas) + "\n")
    o.append("## Testes de aceitação (FASE_5)\n")
    o.append(tab(["Critério", "Situação"], [
        ["Fichas EF commitadas antes dos resultados, com refutação e frases proibidas",
         f"{'**passou**' if ORDEM_OK and PRE_SO_FICHAS else '**falhou**'}: as 8 fichas em `{ordem[0][1]}` "
         f"({'só fichas' if PRE_SO_FICHAS else 'com outros arquivos'}; §1–9 e §12), antes do primeiro resultado ({PRIM_RES}); tabela abaixo"],
        ["Nenhuma frase diz \"explicado por\" nem \"devido à escolaridade\"",
         f"{'**passou**' if LINT_OK else '**falhou**'} (lint das §10–§11; ver C6 acima)"],
        ["EF8 contém o ponto de parada de cada ramo e a lista do que exige dado novo",
         f"{'**passou**' if EF8_OK else '**falhou**'}: {len(ELOS)} elos no mapa, todos com ponto de parada"
         f"{'' if not SEM_PARADA else ' (faltam: ' + ', '.join(SEM_PARADA) + ')'}; {len(dado_novo)} itens de dado novo"],
        ["Qualidade do campo raça (Censo Escolar, SIM, SINASC) documentada antes dos resultados",
         f"{'**passou**' if QUAL_OK else '**falhou**'}: `r8_f5_qualidade_raca.md` em `{hq}` ({dq[:16].replace('T', ' ')}); "
         f"{len(QUAL[0])}/{len(QUAL[1])}/{len(QUAL[2])} linhas (Censo Escolar/SIM/SINASC)"],
        ["Verificação independente de ≥ 10 números da trilha", f"{'**passou**' if N_OK >= 10 and N_OK == N_TOT else '**falhou**'}: "
         f"{N_OK} de {N_TOT} dentro da tolerância"],
    ]) + "\n")
    o.append(tab(["Ficha", "Pré-registro", "Data", "1º resultado", "Data", "Antes?"], ordem) + "\n")
    o.append("Régua (02_REGUA): **Cobertura** — trilha E → superior → salário completa (EF1–EF7) e Preta × Parda como "
             "sensibilidade em EF1/EF7; Indígena com cortes próprios em EF1 e EF4.1 (só níveis; n_kish ≥ 30 e CV ≤ 30%), suprimido onde não passa; saúde, habitação e "
             "violência ficam para a Fase 6. **Hipóteses rivais** — R1–R4 do EF5 rodadas com refutação; R5 citado de R8.3.3/E7; R6 (discriminação "
             "na escola) registrada como lacuna do dado, não como ausência. [INFERIDO]\n")
    o.append(f"Outros: `_meta.json` com \"-modificado\" em `data/processed`: {meta_mod}. Contagens SIM/SINASC × TabNet: "
             f"{len(tabnet)} células, {int((tabnet['dif'] != 0).sum())} diferenças. Replicados do IBGE ÷ Taylor (EF1): "
             f"{f(repl['razao'].min(), 3)}–{f(repl['razao'].max(), 3)}, {int(repl['dentro_10pct'].sum())} de {len(repl)} dentro de ±10%.\n")
    o.append("## O que ficou sem verificação\n")
    o.append("Ver [verificacoes_fase5.md](verificacoes_fase5.md), seção final. O principal: a DFL do EF4.2, a transição "
             "EF → EM do EF3 (fora de publicação até ter segundo cálculo), os EPs por Rao–Wu e o Shapley por elo do EF7 "
             "têm uma implementação só.\n")
    o.append("## O que exige decisão do Felipe\n")
    o.append("1. **Aprovação da Fase 5** (\"aprovo a Fase 5\"). As §11 de EF1–EF8 já estão aprovadas, uma a uma "
             "(§14 de cada ficha); a regra do gate pede aprovação ficha a ficha, o que já ocorreu.\n"
             "2. Desvio 37 (informativo): Fase 4 sem merge em `main`; `rumo8/fase5` parte de `rumo8/fase4`. O merge é seu.\n"
             "3. Herdado da Fase 4: a §11 nova do G1 (adendo 10c) segue proposta; até lá o EF6 usa só a saída C (Desvio 51 (a)).\n"
             "4. Leitura alternativa da L7 do EF8 (\"não decidido\") fica registrada na §10, fora da §11.\n"
             "5. `pendencias_textuais.md`, seção \"Fase 5, EF6\" (Medicina do E6 pega Biomedicina): só na Fase 8.\n"
             "6. `docs/auditoria/r8_f5_ef4_rodada1_descartada/r8_f5_ef4_41_replicas.csv.gz` fica fora do commit (pesado; rodada descartada).\n")
    return "\n".join(o)


SEM_SEGUNDO = [
    ("EF1", "Janela 2012 (só 2016 e 2025T3–2026T2 têm segundo cálculo); inclinações por coorte da H4; partições/Shapley das sensibilidades (30–34, Preta, Parda, "
            "Indígena); soma das parcelas = 1 é checagem por construção, não verificação."),
    ("EF2", "EPs por Rao–Wu do EF2.2 e IC dos contrastes do painel (EF2.3; os pontos têm segundo cálculo); atrito do painel; motivos do EF2.4 além de \"trabalho\" (afazeres/cuidado)."),
    ("EF3", "Transição EF → EM aos 15–17 (fora de publicação até ser verificada); sensibilidades de filtro da parte B; "
            "série com `V2009` (exploratória)."),
    ("EF4", "DFL do EF4.2 (PNADC, Visita 5); EP do Δ condicional por UF do EF4.3; Spearman do EF4.3 (descritivo)."),
    ("EF5", "IC de Poisson das taxas por UF, IC de Fisher z das correlações, sensibilidades de 2016 e com π da Negra."),
    ("EF6", "Faixas de estabilidade do D, limites cruzados, variantes k ± 1 e \"ausente = 0\", recortes por rede, t e k."),
    ("EF7", "Shapley e sequencial por elo (só a soma), EPs de Rao–Wu, quantis, reponderados por faixa × sexo × região, "
            "Preta e Parda."),
    ("EF8", "Nada estimado de novo; o mapa é refeito em DuckDB célula a célula. Os números de origem herdam o que ficou "
            "sem segundo cálculo nas fichas acima."),
]


def ver() -> str:
    o = ["# Verificações — Fase 5 do Rumo ao 8\n"]
    o.append(f"Regra 3 do mestre. Gerado por `src/auditoria/r8_f5_relatorio.py` a partir dos CSV de verificação de cada "
             f"ficha (`r8_f5_ef*_verif*.csv`); o segundo cálculo de cada ficha está em `src/auditoria/r8_f5_ef*_verif.py`, "
             f"sem importar o código das análises (DuckDB SQL direto do microdado/CSV, linearização reescrita, "
             f"`statsmodels`, `lstsq`). Resultado: **{N_OK} de {N_TOT} ok**.\n")
    o.append("Tolerâncias (fixadas nas fichas antes de rodar): pontuais 1e-9; EP entre implementações da mesma fórmula "
             "1e-6 (relativa); o tipo (absoluta/relativa) está em cada linha.\n")
    o.append(tab(["Ficha", "Itens", "Ok"], [[k, int(r["size"]), int(r["sum"])] for k, r in RES.iterrows()]) + "\n")
    for ficha, g in V.groupby("ficha", sort=False):
        o.append(f"### {ficha} ({int(g['ok'].sum())} de {len(g)} ok; `{g['arquivo'].iloc[0]}`)\n")
        o.append(tab(["Item", "Publicado", "Independente", "Dif.", "Tolerância", "Resultado"],
                     [[r["item"], num(r["publicado"]), num(r["independente"]), f"{float(r['dif']):.1e}" if pd.notna(r["dif"]) else "—",
                       f"{num(r['tol'])} ({r['tipo']})", "ok" if r["ok"] else "**FALHA**"] for _, r in g.iterrows()]) + "\n")
    o.append("## Outras checagens\n")
    o.append(f"- Contagens SIM/SINASC (`.dbc` lidos com pyreaddbc) × TabNet: {len(tabnet)} células, "
             f"{int((tabnet['dif'] != 0).sum())} diferenças (`r8_f5_tabnet_conferencia.csv`).\n"
             f"- EP por replicados do IBGE ÷ Taylor (EF1, 2025T2 e 2026T2): {f(repl['razao'].min(), 3)}–{f(repl['razao'].max(), 3)}; "
             f"{int(repl['dentro_10pct'].sum())} de {len(repl)} dentro de ±10% (Desvio 41).\n"
             f"- Reprodução do E1 publicado pelo EF1: {int(e1['passa_1e-9'].sum())} de {len(e1)} a 1e-9.\n"
             f"- `_meta.json` com \"-modificado\" em `data/processed`: {meta_mod}.\n"
             f"- Somas de parcelas e de Shapley iguais ao total são checagens por construção, não verificação.\n")
    o.append("## O que NÃO tem segundo cálculo\n")
    o.append("\n".join(f"- **{k}:** {v}" for k, v in SEM_SEGUNDO) + "\n")
    return "\n".join(o)


if __name__ == "__main__":
    (A / "relatorio_fase5.md").write_text(rel(), encoding="utf-8")
    (A / "verificacoes_fase5.md").write_text(ver(), encoding="utf-8")
    print(f"verificação {N_OK}/{N_TOT}; ordem {ORDEM_OK}; só fichas {PRE_SO_FICHAS}; lint {LINT_OK} "
          f"(usos {lint_usos}, negados {lint_negados}); EF8 {EF8_OK}; qualidade {QUAL_OK}; meta_mod {meta_mod}")
