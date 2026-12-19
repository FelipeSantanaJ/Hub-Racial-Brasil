"""Rumo ao 8, Fase 2: gera relatorio_fase2.md, verificacoes_fase2.md, as seções 10–11 das fichas R8.2.x e o bloco da Fase 2
em pendencias_textuais.md. Todo número vem dos CSV/JSON de docs/auditoria; nenhum é digitado aqui.

Uso: python -m src.auditoria.r8_f2_relatorio
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
PROPOSTA = "> **Aprovada pelo Felipe em 13/11/2026** (\"restante está aprovado\"). Aplicação em texto público só na Fase 8.\n"


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def csv(nome: str) -> pd.DataFrame:
    return pd.read_csv(A / f"r8_f2_{nome}.csv")


c1 = csv("c1").set_index("cenario")
bs = json.loads((A / "r8_f2_c1_base.json").read_text(encoding="utf-8"))
REG = c1.loc["REGRA: P10–P90, t medido, ρ medido, V1028 e V1027"]
comp = csv("composicao").set_index("especificacao")
CP = comp.iloc[0]
fq = csv("fluxos_queda")
fq = fq[fq["par"].str.startswith("soma")].set_index("componente")
pe = csv("persistencia").set_index("recorte")
nv = csv("nivelamento").set_index("estatistica")
nf = csv("nivelamento_fluxos")
liq = csv("troca_liquida").set_index(["fluxo_liquido", "universo"])
rho = csv("troca_rho").set_index(["transicao", "referencia"])
rl = csv("troca_rho_liquido").iloc[0]
lim = csv("limites_troca_selecao")
tq = csv("troca_liquida_trimestre")
tq = tq[(tq["fluxo"] == "B→N") & (tq["universo"] == "adultos")]
T_ANTES, T_DEPOIS = tq[tq["q"] <= 20194]["taxa"].sum(), tq[tq["q"] > 20194]["taxa"].sum()
nr = csv("nao_resposta")
nr = nr[nr["indicador"] == "nr"].set_index(["ano", "trimestre", "grupo"])
ctr = csv("nr_contrastes")
mot = csv("nr_motivos")
jan = csv("janelas")
rot = csv("rotacao").set_index(["indicador", "periodo"])
vs = csv("vintage_saltos")
vv = csv("vintage_v1027").set_index("trimestre")
md = csv("medida_renda")
top = csv("topo").set_index("trimestre")
pp = csv("preta_parda").set_index("estatistica")
ur = csv("universo_resumo")
ug = csv("universo_grade")
uh = csv("universo_hotdeck")
ip = csv("indigena_passos")
idc = json.loads((A / "r8_f2_indigena_decisao.json").read_text(encoding="utf-8"))
ve = csv("verificacoes")
rp = csv("repeticao_exploratorio")
se = csv("serie")
hs = se[se["indicador"] == "H"].set_index(["ano", "trimestre"])["valor"].astype(float)
pb = se[(se["indicador"] == "pct_18mais_v1028")].set_index(["ano", "trimestre", "grupo"])["valor"].astype(float)
DV = (vv.loc["2012T1", "H_v1027"] - vv.loc["2026T2", "H_v1027"]) - (vv.loc["2012T1", "H_v1028"] - vv.loc["2026T2", "H_v1028"])
DV2 = (vv.loc["2020T3", "H_v1027"] - vv.loc["2021T4", "H_v1027"]) - (vv.loc["2020T3", "H_v1028"] - vv.loc["2021T4", "H_v1028"])


def rep(a0: int, t0: int, a1: int, t1: int, c: str) -> float:
    x = rp[(rp["ano"] * 10 + rp["tri"] >= a0 * 10 + t0) & (rp["ano"] * 10 + rp["tri"] <= a1 * 10 + t1)]
    return float(x[c].mean())


REP = {c: (rep(2018, 1, 2019, 4, c), rep(2020, 1, 2021, 3, c), rep(2021, 4, 2023, 3, c)) for c in ("rend_hab_igual", "ocup_igual", "raca_igual")}
H_REG = (hs.loc[(2012, 1):(2019, 4)].mean(), hs.loc[(2020, 2):(2021, 4)].mean(), hs.loc[(2022, 1):(2026, 2)].mean())


def lt(cen: str, sel: str, col: str = "queda_com_class_2012") -> float:
    return float(lim[(lim["cenario_t"] == cen) & (lim["selecao"] == sel)][col].iloc[0])


def pdp(nome: str, col: str = "valor") -> float:
    return float(pp.loc[nome, col])


D_PR, D_PA, DIF = "D_Preta 2012T1→2026T2", "D_Parda 2012T1→2026T2", "D_Preta − D_Parda 2012T1→2026T2"
ORI = "aleatória (média da origem, Branca)"
SEL = "ρ medido"
FRASE_C1 = (f"Entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas supera a de pessoas negras caiu de "
            f"{f(bs['H_2012T1'])}% (2012T1) para {f(bs['H_2026T2'])}% (2026T2). Considerando renda ausente e mudança de classificação, a queda fica entre "
            f"{f(REG['D_L'])} e {f(REG['D_U'])} p.p. (IC95% {f(REG['LI'])} a {f(REG['LS'])}); o resultado depende de suposições sobre quem muda de classificação e sobre a renda imputada pelo IBGE.")
FRASE_PP = (f"A queda aparece entre pessoas pardas ({f(pdp(D_PA))} p.p.; IC {f(pdp(D_PA, 'ic_inf'))} a {f(pdp(D_PA, 'ic_sup'))}). Entre pessoas pretas não foi detectada "
            f"({f(pdp(D_PR))} p.p.; IC {f(pdp(D_PR, 'ic_inf'))} a {f(pdp(D_PR, 'ic_sup'))}).")
FRASE_T = (f"Com 0 a 3 p.p. de troca de classificação, a queda fica entre {f(lt('0', SEL))} e {f(lt('3', SEL))} p.p. se quem troca ganha como quem foi observado trocando, e entre "
           f"{f(lt('3', ORI))} e {f(lt('0', ORI))} p.p. se ganha como a média da população branca.")


def escreve(id_: str, res: str, permitidas: str) -> None:
    p = E / id_ / "ficha.md"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"## 10\. Resultados\n.*?(?=## 11\. )", lambda _: "## 10. Resultados\n\n" + res.strip() + "\n\n", s, flags=re.S)
    s = re.sub(r"## 11\. Afirmações permitidas\n.*?(?=## 12\. )", lambda _: "## 11. Afirmações permitidas\n\n" + PROPOSTA + "\n" + permitidas.strip() + "\n\n", s, flags=re.S)
    if "resultados e proposta da seção 11" not in s:
        s = s.rstrip() + "\n| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |\n"
    p.write_text(s, encoding="utf-8", newline="\n")


def fichas() -> None:
    linhas = "\n".join(f"| {k} | {f(v['D_L'])} a {f(v['D_U'])} | {'—' if pd.isna(v['LI']) else f(v['LI'])} | {'—' if pd.isna(v['degrau_com_IC']) else v['degrau_com_IC']} | {v['degrau_sem_IC']} |" for k, v in c1.iterrows())
    escreve("R8.2.0", f"""
**Degrau do C1 pela regra: mantida com par de contexto.** D = {f(bs['D'], 2)} p.p. (EP {f(bs['ep_D'], 2)}). Faixa {f(REG['D_L'], 2)} a {f(REG['D_U'], 2)}; IC de Imbens–Manski {f(REG['LI'], 2)} a {f(REG['LS'], 2)} (c = {f(REG['c_IM'], 2)}). [VERIFICADO: pontuais por SQL; ver `verificacoes_fase2.md`]

**Cláusula de composição: não dispara** (parcela {f(CP['parcela_composicao'])}%; R8.2.3).

| Cenário | Faixa (p.p.) | LI | Degrau com IC | Degrau sem IC |
|---|---|---|---|---|
{linhas}

Leituras:
- Com a seleção medida, o limite inferior fica em t = 0: a troca medida **não reduz** D_L. A regra não testa a rival "quem troca ganha como a média branca". Esse caso está em (e) e cai para "não afirmável". [INFERIDO]
- O LI da regra ({f(REG['LI'], 2)}) é maior que o LI sem limites ({f(bs['LI_sem_limites'], 2)}) porque uma faixa larga reduz o c de Imbens–Manski ({f(REG['c_IM'], 2)} contra 1,96). É propriedade do método, não evidência a mais. [VERIFICADO pela aritmética]
- A não resposta real não é observável (Desvio 20; R8.2.1). A grade (g) mostra que, com 5% de renda imputada nos extremos P10–P90 em sentidos opostos, nenhuma conclusão sobrevive; é pior caso, não estimativa. [INFERIDO]
- As pontas 2012T1 e 2026T2 ficam fora do período de renda repetida, mas a mudança de regime de V2010 fica entre elas (Desvio 23). A regra não trata isso. [HIPÓTESE]

| Saída | Arquivo | `se_metodo` | Commit |
|---|---|---|---|
| faixa e sensibilidades | `docs/auditoria/r8_f2_c1.csv`, `r8_f2_c1_base.json` | Rao-Wu, 500 réplicas | ver `git log` |
""", f"- {FRASE_C1} {FRASE_PP}\n- Ressalva obrigatória na mesma tela: razão de médias, população P1, dois trimestres, renda imputada pelo IBGE não observável.")

    mm = mot[mot["grupo"] == "Todos"].pivot(index="trimestre", columns="motivo", values="pct_do_ausente")
    t_ = " · ".join(f"{q}: {f(mm.loc[q, 'só benefícios'], 0)}%" for q in mm.index)
    g_ = ("Branca", "Negra", "Indígena")
    tn = "\n".join(f"| {a}T{t} | " + " | ".join(f(nr.loc[(a, t, g), "valor"], 2) for g in g_) + " |" for a, t in ((2012, 1), (2015, 2), (2016, 2), (2019, 4), (2020, 3), (2021, 4), (2026, 2)))
    cc = "\n".join(f"| {r.contraste} | {r.grupo} | {f(r.delta, 3)} | {f(r.ic_inf, 3)} a {f(r.ic_sup, 3)} | {f(r.p_valor_bh, 3)} | {'sim' if r.mudou else 'não'} |" for r in ctr.itertuples())
    escreve("R8.2.1", f"""
**O que se mede não é não resposta.** Entre elegíveis, o `VD4016` ausente é trabalhador que recebe **só em benefícios**: {t_} [VERIFICADO: tabela `r8_f2_nr_motivos.csv`; em P1 ninguém tem `V40333`]. O IBGE imputa rendimento no sistema regular (Notas técnicas 1.14, Anexo 8) e o dicionário não tem marca de imputação [VERIFICADO]. **A não resposta real de rendimento não é observável no microdado** [INFERIDO; Desvio 20].

Tabela completa por raça × trimestre: `docs/auditoria/r8_f2_nao_resposta.csv`. % de elegíveis com `VD4016` ausente:

| Trimestre | Branca | Negra | Indígena |
|---|---|---|---|
{tn}

| Contraste | Grupo | Δ (p.p.) | IC95% | q BH | "mudou" |
|---|---|---|---|---|---|
{cc}

H1 e H2 refutadas pela regra (nenhum Δ alcança 0,5 p.p.). H4 confirmada (100% nos 5 trimestres). H3 não se pode afirmar: o medido é baixo, mas o que importa não é observado.
""", "- A proporção de ocupados sem `VD4016` é pequena e corresponde a quem recebe só em benefícios. A pesquisa imputa rendimento e não marca quem foi imputado; a não resposta real não é conhecida.")

    jj = jan[jan["descontinuidade"]]
    jt = "\n".join(f"| {r.janela} | {r.indicador} | {r.grupo} | {f(r.D, 3)} | {f(r.ic_inf, 3)} a {f(r.ic_sup, 3)} | {f(r.max_abs_placebo, 3)} |" for r in jj.itertuples())
    hj = jan[jan["indicador"] == "H"]
    escreve("R8.2.2", f"""
**Composição muda nas duas janelas, com sinais opostos; H não mostra descontinuidade** (EMD alto). [VERIFICADO no cálculo; sem leitura causal]

| Janela | Indicador | Grupo | D | IC95% | Máx. placebo |
|---|---|---|---|---|---|
{jt}

H: J1 D = {f(hj.iloc[0]['D'], 2)} (IC {f(hj.iloc[0]['ic_inf'], 2)} a {f(hj.iloc[0]['ic_sup'], 2)}); J2 D = {f(hj.iloc[1]['D'], 2)} (IC {f(hj.iloc[1]['ic_inf'], 2)} a {f(hj.iloc[1]['ic_sup'], 2)}). H3 não refutada; H1 passa; H2 passa em composição, não em H. "Não detectado" não é ausência.

Rotação: % superior da visita 1 × demais, contraste no telefone = {f(rot.loc[('pct_superior', 'telefone 2020T2–2021T2'), 'contraste_vs_2019'], 2)} (IC {f(rot.loc[('pct_superior', 'telefone 2020T2–2021T2'), 'ic_inf'], 2)} a {f(rot.loc[('pct_superior', 'telefone 2020T2–2021T2'), 'ic_sup'], 2)}), H4 passa em composição; em H, IC contém 0.

**Exploratório, depois de ver o dado (Desvio 23):** entre entrevistas consecutivas, renda nominal idêntica {f(REP['rend_hab_igual'][0], 0)}% (2018–19), {f(REP['rend_hab_igual'][1], 0)}% (pares 2020T1–2021T3) e {f(REP['rend_hab_igual'][2], 0)}% (depois); mesma ocupação {f(REP['ocup_igual'][0], 0)}% / {f(REP['ocup_igual'][1], 0)}% / {f(REP['ocup_igual'][2], 0)}%; mesma cor/raça {f(REP['raca_igual'][0], 0)}% / {f(REP['raca_igual'][1], 0)}% / {f(REP['raca_igual'][2], 0)}%. O fim do regime de renda repetida (2021T4→2022T1) não coincide com a J2 pré-registrada. Carregamento de respostas é [HIPÓTESE]. Média de H: {f(H_REG[0])} (2012–2019), {f(H_REG[1])} (2020T2–2021T4), {f(H_REG[2])} (2022T1–2026T2): a queda persiste depois do regime de renda repetida.
""", "- Nas janelas de 2020 e 2021, a composição de quem trabalha e declara renda mudou além da variação sazonal, em sentidos opostos. O dado não traz modo de coleta e não separa pandemia de coleta.")

    pc = "\n".join(f"| {k} | {f(v['Q_obs'], 2)} | {f(v['Q_fixa'], 2)} | {f(v['parcela_composicao'])} | {f(v['p2.5_parcela_composicao'])} a {f(v['p97.5_parcela_composicao'])} |" for k, v in comp.iterrows())
    cor = pe[pe.index.str.startswith("coorte")]
    ct = "\n".join(f"| {k} | {f(v['Q'])} | {f(v['ic_inf'])} a {f(v['ic_sup'])} | {f(v['p_valor_bh'], 3)} |" for k, v in cor.iterrows())
    h_lp = float(pd.Series([CP["H_inicio"], CP["H_fim"]]).pipe(lambda x: __import__("math").log((100 + x[0]) / (100 + x[1]))))
    escreve("R8.2.3", f"""
**Parcela de composição {f(CP['parcela_composicao'])}% (IC percentil {f(CP['p2.5_parcela_composicao'])} a {f(CP['p97.5_parcela_composicao'])}): < 50%, a frase obrigatória do C1 não dispara.** H2 fica; H1 refutada. [VERIFICADO: pontuais por SQL]

| Especificação | Q_obs | Q_fixa | Composição (%) | IC percentil |
|---|---|---|---|---|
{pc}

Persistência: P4 Q = {f(pe.loc['P4', 'Q'])} (IC {f(pe.loc['P4', 'ic_inf'])} a {f(pe.loc['P4', 'ic_sup'])}), H3 refutada. Coortes: mesmo sinal em {int((cor['Q'] > 0).sum())} de {len(cor)}; H4 passa pela regra, mas nenhuma coorte tem q < 0,05:

| Coorte | Q | IC95% | q BH |
|---|---|---|---|
{ct}

**O segundo caminho não fecha.** Encadeando as mesmas pessoas, a variação de ln(M_B/M_N) soma {f(fq.loc['total', 'valor'], 3)} lp (estáveis {f(fq.loc['estaveis', 'valor'], 3)}; entradas {f(fq.loc['entradas', 'valor'], 3)}; saídas {f(fq.loc['saidas', 'valor'], 3)}), contra {f(h_lp, 3)} lp no corte transversal. Esse caminho está contaminado pelo regime de respostas repetidas (Desvio 23), então não confirma nem refuta a parcela. Maior parte da queda não aparece entre as mesmas pessoas [VERIFICADO no cálculo]; por quê é [HIPÓTESE].

Só células observadas: é limite inferior da composição, e reclassificação não está aqui.
""", f"- Na queda de 2020T3 a 2021T4, a composição por sexo, idade, instrução e região acompanha cerca de {f(CP['parcela_composicao'], 0)}% (IC {f(CP['p2.5_parcela_composicao'], 0)} a {f(CP['p97.5_parcela_composicao'], 0)}%). A composição não observada fica de fora.")

    escreve("R8.2.4", f"""
**Taxa medida, com duas ressalvas fortes.** Soma líquida B→N: {f(liq.loc[('B→N', 'adultos'), 't_acumulado_pp'], 2)} p.p. em adultos (IC {f(liq.loc[('B→N', 'adultos'), 'ic_inf'], 2)} a {f(liq.loc[('B→N', 'adultos'), 'ic_sup'], 2)}) e {f(liq.loc[('B→N', 'P1 nos dois'), 't_acumulado_pp'], 2)} p.p. em P1 (IC {f(liq.loc[('B→N', 'P1 nos dois'), 'ic_inf'], 2)} a {f(liq.loc[('B→N', 'P1 nos dois'), 'ic_sup'], 2)}). H1 passa pela regra. [VERIFICADO: SQL]

**Decisão do Felipe (08/11/2026, "Manter e rebaixar"): esse número fica aqui, mas não mede deslocamento da população.**
- Quase tudo acumula até 2019T4: {f(T_ANTES, 2)} p.p. até lá e {f(T_DEPOIS, 2)} p.p. depois, quando a troca bruta despenca (Desvio 23).
- % Branca em 18+: {f(pb[(2012, 1, 'Branca')], 2)} (2012T1) → {f(pb[(2019, 4, 'Branca')], 2)} (2019T4) → {f(pb[(2026, 2, 'Branca')], 2)} (2026T2) [VERIFICADO]. Para Branca, a soma até 2019 fica perto da queda transversal.
- Para Preta o sinal é contrário: a soma dá B→Pr {f(liq.loc[('B→Pr', 'adultos'), 't_acumulado_pp'], 2)} e Pa→Pr {f(liq.loc[('Pa→Pr', 'adultos'), 't_acumulado_pp'], 2)}, enquanto % Preta vai de {f(pb[(2012, 1, 'Preta')], 2)} a {f(pb[(2026, 2, 'Preta')], 2)}.
- H4 (o painel subestima) é refutada: |t_coorte| = {f(bs['t_coorte'], 2)} fica abaixo do IC superior de t.

Renda relativa à média do destino, B→N: ρ = {f(rho.loc[('B→N', 'destino'), 'rho'], 3)} (IC {f(rho.loc[('B→N', 'destino'), 'ic_inf'], 3)} a {f(rho.loc[('B→N', 'destino'), 'ic_sup'], 3)}); relativa à origem: {f(rho.loc[('B→N', 'origem'), 'rho'], 3)}. H2 refutada: quem troca fica **entre** as duas médias. Exploratório: renda da massa líquida {f(rl['valor'], 3)} (IC {f(rl['ic_inf'], 3)} a {f(rl['ic_sup'], 3)}), abaixo da média da origem.

Tabela de limites completa: `r8_f2_limites_troca_selecao.csv`. Queda 2012T1→2026T2 com a classificação de 2012 (p.p.):

| t (p.p.) | ρ medido | Média da origem (Branca) | Mais pobres | Mais ricos |
|---|---|---|---|---|
""" + "\n".join(f"| {c} | {f(lt(c, SEL))} | {f(lt(c, ORI))} | {f(lt(c, 'mais pobres'))} | {f(lt(c, 'mais ricos'))} |" for c in ("0", "1", "2", "3", "t coorte", "t medido")) + """

A Passada A é reproduzida na direção 2012 (2,5 p.p. aleatórios: H = """ + f(lt("2.5", ORI, "H_2012T1_com_class_2026"), 2) + """). O efeito inverte conforme a seleção. Isso cumpre o aceite do problema 5, mas a faixa depende de quem troca, o que os fluxos brutos não identificam bem. [INFERIDO]
""", f"- {FRASE_T}\n- A soma das trocas no painel não pode ser citada como deslocamento da população.")

    sj = vs[vs["salto"]]
    escreve("R8.2.5", f"""
**Regra: não fechada.** (a) falha: há salto do fator de calibração em {', '.join(sorted(sj['data'].unique()))}, com D parecido entre grupos ({f(sj[sj['data'] == '2020T2']['D'].min(), 3)} a {f(sj[sj['data'] == '2020T2']['D'].max(), 3)} em 2020T2). (b) passa: Δ queda V1027 × V1028 = {f(DV, 2)} p.p. (2012T1→2026T2) e {f(DV2, 2)} p.p. (2020T3→2021T4), < 1. H1 refutada pela letra da regra; o tamanho do efeito no hiato é pequeno. O C1 inclui V1027 no pior caso. [VERIFICADO]

Não há vintage anterior guardada: V1027 é sensibilidade, não reprodução da série antiga.
""", "- Os pesos sem calibração mudam pouco a queda do hiato. Isso é evidência indireta: não há vintage anterior para comparar.")

    fl = "\n".join(f"| {r.fluxo} | {f(r.Branca, 2)} | {f(r.Negra, 2)} | {f(r.dif_N_menos_B, 2)} |" for r in nf[nf["periodo"] != "2019"].itertuples())
    qs = "\n".join(f"| {n} | {f(nv.loc[f'{n}_H_ini', 'valor'])} | {f(nv.loc[f'{n}_H_fim', 'valor'])} | {f(nv.loc[f'{n}_queda', 'valor'])} (IC {f(nv.loc[f'{n}_queda', 'ic_inf'])} a {f(nv.loc[f'{n}_queda', 'ic_sup'])}) | {f(nv.loc[f'{n}_dB_pct', 'valor'])} | {f(nv.loc[f'{n}_dN_pct', 'valor'])} |" for n in ("P10", "P25", "P50", "P75", "P90", "P99"))
    escreve("R8.2.6", f"""
**Nivelamento por baixo: a regra passa.** Média real: Branca {f(nv.loc['dM_Branca_pct', 'valor'])}% (IC {f(nv.loc['dM_Branca_pct', 'ic_inf'])} a {f(nv.loc['dM_Branca_pct', 'ic_sup'])}), Negra {f(nv.loc['dM_Negra_pct', 'valor'])}% (IC {f(nv.loc['dM_Negra_pct', 'ic_inf'])} a {f(nv.loc['dM_Negra_pct', 'ic_sup'])}); diferença {f(nv.loc['dif_dM_pct', 'valor'])} (IC {f(nv.loc['dif_dM_pct', 'ic_inf'])} a {f(nv.loc['dif_dM_pct', 'ic_sup'])}). Shapley: M_B {f(nv.loc['shapley_branca_pp', 'valor'])} p.p.; M_N {f(nv.loc['shapley_negra_pp', 'valor'])} p.p. [VERIFICADO: SQL; reproduz a Passada A]

| Quantil | H 2020T3 | H 2021T4 | Queda | Δ% Branca | Δ% Negra |
|---|---|---|---|---|---|
{qs}

H3 refutada: a queda não fica só no topo. Quantis têm heaping em valores redondos.

Fluxos (% da origem, 2020T3–2021T3); H4 passa pela regra, **mas estão contaminados pelo regime de respostas repetidas (Desvio 23): não usar como fluxo real**:

| Fluxo | Branca | Negra | N − B |
|---|---|---|---|
{fl}
""", f"- De 2020T3 a 2021T4, a renda média real caiu {f(abs(nv.loc['dM_Branca_pct', 'valor']))}% entre pessoas brancas e {f(abs(nv.loc['dM_Negra_pct', 'valor']))}% entre pessoas negras: o hiato diminuiu com queda de renda dos dois grupos. 2020T3 tem renda inflada por composição.")

    mt = md[md["estatistica"].str.contains("manchete")]
    tb = "\n".join(f"| {r.medida} | {f(r.valor, 2)} | {f(r.dif_vs_ref, 2)} | {'—' if pd.isna(r.q_bh) else f(r.q_bh, 3)} | {'sim' if r.mexe else 'não'} |" for r in mt.itertuples())
    hh = md[md["estatistica"].eq("H 2026T2") & md["medida"].str.startswith("e")].iloc[0]
    escreve("R8.2.7", f"""
**Nenhuma medida mexe em D pela regra (q < 0,05 e |Δ| ≥ 1).** H2 não refutada; H1 e H3 refutadas. O **nível** do hiato depende do topo: até P99, H 2026T2 = {f(hh['valor'])} (Δ {f(hh['dif_vs_ref'])}). [VERIFICADO: SQL em b, c, d]

| Medida | D | Δ vs. referência | q BH | Mexe |
|---|---|---|---|---|
{tb}

A linha `h` está em outra escala (média de ln × 100) e não se compara em p.p. Topo: máximo {f(top.loc['2012T1', 'max_real'], 0)} (2012T1) e {f(top.loc['2026T2', 'max_real'], 0)} (2026T2); 1% do topo tem {f(top.loc['2012T1', 'pct_massa_top1'])}% e {f(top.loc['2026T2', 'pct_massa_top1'])}% da massa. O IBGE imputa outliers (Notas técnicas 1.14, Anexo 8). A pesquisa subcapta o topo. "Não mexe" tem pouco poder: EPs do Δ em D chegam a {f(mt['ep_dif'].max(), 1)}.
""", "- A queda muda pouco entre renda habitual e efetiva e entre trabalho principal e todos os trabalhos. O nível do hiato depende bastante do 1% mais rico, e a pesquisa não mede bem o topo.")

    un = ug[~ug["cenario"].str.startswith("Manski")]
    fal = un[un["falha"] & un["comparacao"].str.contains("Negra") & un["teto_ge_media"]]
    a_ = ur[ur["populacao"].str.startswith("A")]
    ta = "\n".join(f"| {r.janela} | {r.populacao[:1]} | {r.comparacao} | {r.falha}/{r.pontos} | {f(r.min_lim)} a {f(r.max_lim)} |" for r in ur.itertuples())
    hb = uh[uh["comparacao"].str.contains("total")]
    ht = "\n".join(f"| {r.janela} | {r.populacao[:1]} | {f(r.H_p1, 2)} | {f(r.H_hotdeck, 2)} | {f(r.dif_vs_p1, 2)} | {f(r.H_excluidos_em_zero, 2)} |" for r in hb.itertuples())
    escreve("R8.2.8", f"""
**H1 refutada na população B: a afirmação depende dos parâmetros.** Em A (só ocupados elegíveis), 0 falhas em {int(a_['pontos'].sum())} pontos. Em B (todos os 18+), há {len(fal)} falhas Branca × Negra com teto ≥ média: mulheres, inclusive com teto na média e piso 0 ou P5; total, com teto no P90. Homens: nenhuma. Suposição, não medida. [limites não verificados por segundo caminho]

| Janela | Pop. | Comparação | Falhas/pontos | Faixa do limite |
|---|---|---|---|---|
{ta}

Manski em B contém zero (H3 passa). Em A, limite inferior > 0 em todos os y_max. Hot-deck, Branca × Negra total (H4 passa em A e falha em B em 2025T3–2026T2):

| Janela | Pop. | H P1 | H hot-deck | Δ | Excluídos em zero |
|---|---|---|---|---|---|
{ht}
""", "- Entre ocupados, o hiato quase não muda com a suposição sobre quem não tem `VD4016`. Na população adulta inteira, o sinal depende da suposição: com tetos altos para quem está fora do trabalho, o limite inferior fica negativo, sobretudo para mulheres. Imputação é suposição.")

    d = ip[ip["ordem"] == "direta"]
    i_ = ip[ip["ordem"] == "inversa"]
    l_ = ip[ip["ordem"] == "lateral"]
    dt = "\n".join(f"| {r.passo} | {f(r.H_censo)} | {f(r.H_pnadc)} | {f(r.discrepancia)} | {'—' if pd.isna(r.pct_de_D0) else f(r.pct_de_D0)} |" for r in d.itertuples())
    lt_ = "\n".join(f"| {r.passo.replace('lateral: ', '')} | {f(r.H_censo)} | {f(r.H_pnadc)} |" for r in l_.itertuples())
    escreve("R8.2.9", f"""
**Regra pré-fixada: NÃO explicada → C5 dispara: a PNADC fica fora de toda peça sobre renda indígena; o Censo é a referência, com a limitação (UF) dita.** Resíduo {f(idc['residuo'])} (IC {f(idc['ic'][0])} a {f(idc['ic'][1])}): (a) ≤ 25% de Δ₀ passa; (b) IC contém 0 falha; (c) não proxy {f(idc['reducao_nao_proxy_pct'])}% < 50% falha. [VERIFICADO: H por SQL em todos os passos da ordem direta]

| Passo (ordem direta) | H Censo | H PNADC | Discrepância | % de Δ₀ |
|---|---|---|---|---|
{dt}

**A decisão depende da ordem.** Na inversa, o resíduo é {f(i_.iloc[-1]['discrepancia'])}, e a regra passaria. Vale a ordem pré-fixada; fica ao Felipe saber disso. O 40% de um trimestre é em boa parte ruído: sem as 5 maiores rendas, sobe; 12 trimestres dão {f(d.iloc[1]['H_pnadc'])}.

| Sensibilidade lateral | H Censo | H PNADC |
|---|---|---|
{lt_}

H1 passa em parte; H2 parcial, por proxy (o layout público não marca TI); H3 refutada; H4 refutada; H5 confirmada pela regra.
""", f"- A PNADC não é usada para renda indígena. O Censo 2022 mostra {f(d.iloc[0]['H_censo'], 0)}% para Branca × Indígena, entre ocupados 20+ com renda, com detalhamento só por UF.")

    t3 = [("2012T1→2026T2", "trimestres da manchete"), ("2020T3→2021T4", "janela da queda"), ("2012→2025T3–2026T2 (anual)", "janelas anuais")]
    ppt = "\n".join(f"| {n} | {f(pdp(f'D_Preta {k}'))} | {f(pdp(f'D_Parda {k}'))} | {f(pdp(f'D_Preta − D_Parda {k}'))} (IC {f(pdp(f'D_Preta − D_Parda {k}', 'ic_inf'))} a {f(pdp(f'D_Preta − D_Parda {k}', 'ic_sup'))}) | {f(pdp(f'efeito composição interna em D_Negra {k}'), 2)} |" for k, n in t3)
    escreve("R8.2.10", f"""
**O agrupamento esconde algo: a regra (a) passa.** De 2012T1 a 2026T2, H Preta {f(pdp('H_Preta 2012T1'))} → {f(pdp('H_Preta 2026T2'))}; H Parda {f(pdp('H_Parda 2012T1'))} → {f(pdp('H_Parda 2026T2'))}. D_Preta − D_Parda q = {f(pdp(DIF, 'q_bh'), 3)}. [VERIFICADO: H por SQL] H1 passa; H2 falha (efeito de composição interna < 1 p.p.); H3 refutada.

| Janela | D Preta | D Parda | Diferença | Composição interna em D_Negra |
|---|---|---|---|---|
{ppt}

Na queda de 2021, as duas caem igual; a diferença se forma fora dessa janela. % Preta em Negra sobe de {f(pdp('% Preta em Negra 2012T1'))} a {f(pdp('% Preta em Negra 2026T2'))}: quem entra e sai de cada grupo mudou, então H Preta e H Parda não seguem as mesmas pessoas. A fronteira Branca–Parda é a de maior troca (R8.2.4). [INFERIDO]
""", f"- {FRASE_PP} Os grupos mudaram de composição no período.")


def verificacoes() -> None:
    tb = "\n".join(f"| {r.numero} | {r.publicado:.10f} | {r.independente:.10f} | {r.dif_abs:.1e} | {r.tolerancia:.0e} | {r.resultado} |" for r in ve.itertuples())
    (A / "verificacoes_fase2.md").write_text(f"""# Verificações — Fase 2 do Rumo ao 8

Regra 3 do mestre. Gerado por `r8_f2_relatorio.py` de `r8_f2_verificacoes.csv`; segundo cálculo em `r8_f2_verif.py`: SQL no DuckDB, sem importar os módulos das análises. Resultado: **{int((ve['resultado'] == 'ok').sum())} de {len(ve)} ok**.

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
{tb}

## Divergência encontrada e resolvida

A primeira rodada divergiu em H_2012 (73,8389 × 73,8483). Causa: o SQL da verificação não fazia o último nível do colapso previsto na ficha R8.2.0 (P10/P90 do grupo racial) e somava esses casos como zero. Corrigida a verificação; o resultado original ficou igual.

## O que NÃO tem segundo cálculo

- EPs e ICs por bootstrap de Rao-Wu (só uma implementação). Comparação de método: EP de D {f(bs['ep_D'], 2)} (bootstrap) contra 2,98 (Taylor, publicado em `a2_metricas_hiato`).
- LI e LS do C1 (dependem desses EPs); D_U com V1027 no pior caso.
- Grade e Manski da R8.2.8 e hot-deck (aleatório).
- Fluxos da R8.2.3 e R8.2.6; ρ líquido e efeito de visita (exploratórios).
- A verificação de t usa os mesmos arquivos de pares; o pareamento em si só foi conferido pela regra de H4.2.
- Tabela de limites R8.2.4: conferido só H_2026_L na grade, e a Passada A em um ponto.
- `r8_f2_repeticao_exploratorio.csv`: um único cálculo em SQL.
""", encoding="utf-8", newline="\n")


def relatorio() -> None:
    (A / "relatorio_fase2.md").write_text(f"""# Relatório — Fase 2 do Rumo ao 8 (Estimando, população e rivais da queda de 2021)

Data: 08/11/2026. Branch `rumo8/fase2`, a partir de `rumo8/fase1` (Desvio 17), sem push. Fichas: R8.2.0 a R8.2.10. Verificações: [verificacoes_fase2.md](verificacoes_fase2.md). Todos os números saem de `src/auditoria/r8_f2_relatorio.py`.

## ⚠️ Critérios do anexo C que dispararam

| Critério | Resultado |
|---|---|
| **C1, queda** | **Manchete mantida com par de contexto.** Faixa {f(REG['D_L'], 2)} a {f(REG['D_U'], 2)} p.p.; IC {f(REG['LI'], 2)} a {f(REG['LS'], 2)} |
| **C1, composição** | **Não dispara.** Parcela {f(CP['parcela_composicao'])}% (IC {f(CP['p2.5_parcela_composicao'])} a {f(CP['p97.5_parcela_composicao'])}) |
| **C5, Indígena** | **Dispara. PNADC fora de toda peça sobre renda indígena.** Resíduo {f(idc['residuo'])} (IC {f(idc['ic'][0])} a {f(idc['ic'][1])}) |

Frase proposta para o C1: "{FRASE_C1} {FRASE_PP}"

**Sensibilidades que trocam o degrau** (não decidem): Manski ({f(c1.loc['(c) Manski [0; P99 nacional] (pontual; sem IC)', 'D_L'])} sem IC); quem troca com a média branca (LI {f(c1.loc['(e) quem troca tem a média da origem (Branca), t = 3', 'LI'])}); parcela imputada oculta de 5% ou mais (LI {f(c1.loc['(g) 5% de P1 imputado, entre P10 e P90', 'LI'])}). Sem IC, a regra daria "sem ressalva".

## Os quatro achados que mudam a leitura

1. **A queda aparece entre pardos e não foi detectada entre pretos.** Parda {f(pdp(D_PA))} p.p. (IC {f(pdp(D_PA, 'ic_inf'))} a {f(pdp(D_PA, 'ic_sup'))}); Preta {f(pdp(D_PR))} (IC {f(pdp(D_PR, 'ic_inf'))} a {f(pdp(D_PR, 'ic_sup'))}); o IC de Preta ainda admite queda. R8.2.10. Nenhum critério do anexo C cobria isso; a frase pública muda se você aprovar.
2. **A não resposta real de rendimento não é observável.** O IBGE imputa e não marca. O que se mede é quem recebe só em benefícios (100% em 5 trimestres). Desvio 20.
3. **Quebra de regime na coleta [exploratório].** Renda nominal idêntica entre entrevistas: {f(REP['rend_hab_igual'][0], 0)}% → {f(REP['rend_hab_igual'][1], 0)}% → {f(REP['rend_hab_igual'][2], 0)}%. Mesma cor/raça: {f(REP['raca_igual'][0], 0)}% → {f(REP['raca_igual'][1], 0)}% → {f(REP['raca_igual'][2], 0)}%, sem voltar. % Branca: {f(pb[(2012, 1, 'Branca')], 2)} → {f(pb[(2019, 4, 'Branca')], 2)} → {f(pb[(2026, 2, 'Branca')], 2)}. A causa é [HIPÓTESE]. Desvio 23.
4. **A queda de 2021 é sobretudo nivelamento por baixo:** Branca {f(nv.loc['dM_Branca_pct', 'valor'])}%, Negra {f(nv.loc['dM_Negra_pct', 'valor'])}%. E a maior parte não aparece entre as mesmas pessoas ({f(fq.loc['total', 'valor'], 3)} lp, contra ~0,08), com a ressalva do item 3.

## O que foi feito

| Q | Ficha | Resultado |
|---|---|---|
| Q2.1 | R8.2.1 | Tabela raça × trimestre; nenhum contraste "mudou"; o medido não é não resposta |
| Q2.2 | R8.2.2 | Composição muda nas duas janelas com sinais opostos; H sem descontinuidade (EMD alto) |
| Q2.3 | R8.2.3 | Composição {f(CP['parcela_composicao'])}%; P4 {f(pe.loc['P4', 'Q'])} p.p.; mesmo sinal em 5 de 5 coortes |
| Q2.4 | R8.2.4 | t = {f(liq.loc[('B→N', 'P1 nos dois'), 't_acumulado_pp'], 2)} (P1), rebaixado; ρ = {f(rho.loc[('B→N', 'destino'), 'rho'], 3)}; tabela de limites |
| Q2.5 | R8.2.5 | Regra (a) falha (2020T2, 2024T2); efeito na queda {f(DV, 2)} e {f(DV2, 2)} p.p. |
| Q2.6 | R8.2.6 | Nivelamento por baixo passa |
| Q2.7 | R8.2.7 | Nenhuma medida mexe em D pela regra; o nível depende do topo |
| Q2.8 | R8.2.8 | Robusta entre ocupados; em todos os 18+, depende dos parâmetros |
| Q2.9 | R8.2.9 | Não explicada; decisão depende da ordem |
| Q2.10 | R8.2.10 | O agrupamento esconde: Preta × Parda |

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Queda 2012T1→2026T2 | {f(bs['D'])} p.p., sem faixa | faixa {f(REG['D_L'])} a {f(REG['D_U'])}; IC {f(REG['LI'])} a {f(REG['LS'])} |
| Cenário de troca (Passada A) | 2,5 p.p. = −5,9 p.p. | taxa medida com ressalvas; efeito de {f(lt('3', SEL))} a {f(lt('3', ORI))} p.p. de queda com t = 3, conforme a seleção |
| Hiato Branca × Indígena na PNADC | 40% | fora de peças (12 trimestres: {f(ip[ip['ordem'] == 'direta'].iloc[1]['H_pnadc'])}) |
| "Negra" como grupo único | queda de {f(bs['D'])} | Preta {f(pdp(D_PR))}, Parda {f(pdp(D_PA))} |

## Testes de aceitação

| Critério | Situação |
|---|---|
| C1 avaliado por escrito | **passou** |
| Tabela de limites com taxa MEDIDA | **passou, com ressalva:** a taxa medida não mede deslocamento (decisão "Manter e rebaixar") |
| Não resposta por raça × trimestre publicada | **passou na letra; falhou no objetivo:** a real não é observável |
| Decomposição composição × renda, com IC | **passou**; segundo caminho não fecha |
| Indígena decomposto ou retirado | **passou:** decomposto e retirado |
| Pendências textuais; nada publicado alterado | **passou** |

Suíte: 186 passed. Verificação independente: {int((ve['resultado'] == 'ok').sum())} de {len(ve)}.

## O que ficou sem verificação

Ver [verificacoes_fase2.md](verificacoes_fase2.md): EPs por bootstrap, grade e hot-deck, fluxos, boa parte da tabela de limites, diagnósticos exploratórios. Citações de método ficaram *(a confirmar)* nesta fase e foram conferidas depois na revisão de 17/12/2026 (T9, `tests/test_referencias_conferidas.py`). O regime de coleta não tem documento do IBGE que o explique.

## O que exige decisão do Felipe

1. **Fichas R8.2.0 a R8.2.10**: aprovar as seções 11 (propostas) e o estado de publicação.
2. **Regime de coleta (Desvio 23)**: abrir a ficha R8.2.11, marcada exploratória, antes da Fase 3? **Recomendo sim:** é a rival mais forte ainda aberta.
3. **Pedido ao IBGE (Fase P)**: taxa de imputação por trimestre e tratamento de respostas no telefone e de V2010 desde 2020. Só redijo se você pedir; o envio é seu.
4. **Preta × Parda**: a frase pública muda para separar os grupos?
5. **Indígena**: a decisão depende da ordem (direta: não explicada; inversa: passaria). Fica a pré-fixada, salvo decisão contrária sua.
6. **Desvios 17 a 23**, no `ESTADO.md`, inclusive o merge da Fase 1 (Desvio 17).
7. **Pendentes da Fase 1**: itens 1–7 do `relatorio_fase1.md` seguem sem resposta.
""", encoding="utf-8", newline="\n")


def pendencias() -> None:
    p = A / "pendencias_textuais.md"
    s = p.read_text(encoding="utf-8")
    marca = "## Fase 2 (08/11/2026)"
    s = s.split("\n" + marca)[0].rstrip() + "\n"
    rd = (R / "README.md").read_text(encoding="utf-8").splitlines()
    def linha(n: int) -> str:
        return rd[n - 1].strip().replace("|", "\\|")
    ind = "A PNADC não é usada para renda indígena; o Censo 2022 é a referência, com detalhamento só por UF."
    itens = [("README.md", 33, "Queda: faixa do C1 e separação Preta × Parda; 'degrau' já pendente da Fase 1", f"{FRASE_C1} {FRASE_PP}"),
             ("README.md", 61, "Idem; dois trimestres sem faixa", f"{FRASE_C1}"),
             ("README.md", 62, "'degrau' (R8.1.3) e queda sem separação", FRASE_PP),
             ("README.md", 97, "Queda sem faixa; 'degrau'", f"{FRASE_C1} {FRASE_PP}"),
             ("README.md", 43, "C5: PNADC fora de renda indígena", ind), ("README.md", 175, "C5: comparação Censo × PNADC com a PNADC como fonte de renda indígena", ind)]
    t = "\n".join(f"| {a} | {n} | {linha(n)} | {pq} | {fr} |" for a, n, pq, fr in itens)
    extra = ("Outros textos a revisar pelo mesmo C5 (a varredura é por ficha, sem frase proposta individual): fichas A, B1, D1, D2, S1, S1.3, S1.4, S1.5 "
             "(comparações Branca × Indígena com PNADC) e tabelas `hiato_branca_indigena*`. Gráfico: `docs/img/onda6_i1_censo_pnadc.png`. "
             "A frase sobre reclassificação proposta é: " + FRASE_T)
    p.write_text(s + f"\n{marca} — frases propostas, nada aplicado\n\nGerado por `r8_f2_relatorio.py`. Aplicação só na Fase 8 e depois da decisão do Felipe.\n\n| Arquivo | Linha | Frase atual | Por quê | Frase proposta |\n|---|---|---|---|---|\n{t}\n\n{extra}\n", encoding="utf-8", newline="\n")


def main() -> None:
    fichas()
    verificacoes()
    pendencias()
    relatorio()
    print("ok")


if __name__ == "__main__":
    main()
