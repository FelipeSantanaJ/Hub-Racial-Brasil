"""Deck final da Etapa 1 — junta:
  0. Leitura principal das Ondas 1 a 6 (estudos com ficha em docs/studies) — `ONDAS`
  1. Árvore cruzada de renda por raça (itens 1-10) — `manifesto['arvore']`
  2. Topo 10% / base 10% / quartis com limiares Brasil / gênero / raça×gênero — `manifesto['extremos']`
  3. Ponteiro pra tabela de crescimento (arquivo à parte)
  4. "Outras análises" — análises complementares NÃO cobertas pela árvore (sem Preta/Parda)

Em todos os blocos o texto (título/subtítulo/legenda/fonte) é CAIXA DE TEXTO e a imagem é crua. Nos blocos 0 e 4
(61 figuras, `figuras_deck.FIGURAS_DECK_EDITAVEIS`) a imagem crua é docs/img/deck/<arquivo> e título, subtítulo, nota
e fonte vêm de docs/img/deck/textos.json, ambos gravados por `graficos_fase1._salvar` (revisão 5, 22/12/2026, achado
A1; antes essas 61 traziam título, subtítulo e fonte rasterizados). Figura ausente ou sem texto registrado = erro.

Uso:
    python -m src.processing.apresentacao_final
"""
from __future__ import annotations

import json

from pptx import Presentation
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN

from src.auditoria.faseR_numeros_readme import numeros as _numeros_readme
from src.processing import apresentacao_arvore as A
from src.processing.legendas_ondas import numeros as _numeros_ondas
from src.processing.legendas_outras import numeros as _numeros_outras

# Números das legendas que o README também cita: lidos das tabelas versionadas (revisão de 17/12/2026, T1). As
# demais legendas com ficha são conferidas contra o texto da ficha por tests/test_deck_legendas.py.
N = _numeros_readme()
# Legendas de "Outras análises": números lidos das tabelas das figuras (revisão de 17/12/2026, T7, achado 19).
L = _numeros_outras()
O = _numeros_ondas()  # números das legendas de ONDAS (lidos das tabelas das figuras)
_TOPO10_RATEIO = N['topo10_com_rateio']
# arredonda (o split(',')[0] de antes truncava; revisão de 22/12/2026, achado 12)
_TOPO10_SEM = str(round(float(N['topo10_sem_rateio'].replace(',', '.'))))

REPO_ROOT = A.REPO_ROOT
MANIFESTO = A.MANIFESTO
# Cada revisão gera um arquivo versionado — não sobrescreve o
# Datahub_Racial_Brasil_Fase1.pptx publicado.
VERSAO = "v10"
DESTINO = REPO_ROOT / "docs" / f"Datahub_Racial_Brasil_Fase1_{VERSAO}.pptx"
PUBLICADO = REPO_ROOT / "docs" / "Datahub_Racial_Brasil_Fase1.pptx"   # --publicar grava aqui (Desvio 83, achado C12)

# ---- "Outras análises": curadoria do que continua (sem Preta/Parda, sem o que a
# árvore já cobre). (título da seção, nota, [(arquivo, legenda), ...]) ---------- #
OUTRAS = [
    # (a "Hiato Branca vs. Negra — série histórica" saiu daqui: a árvore agora traz a
    #  série de hiato — com Indígena — nos itens 1-8.)
    ("Decomposições antigas do hiato (comparação)",
     "Quanto se associa a idade, escolaridade e ocupação (especificação antiga; referência atual: D1).", [
        ("decomposicao_hiato_ocupacional.png", f"Padronização direta: {L['dec_bruto']}% bruto → {L['dec_escol']}% (+escolaridade) → {L['dec_ocup']}% (+ocupação, residual). Ocupação sozinha: {L['dec_so_ocup']}%."),
        ("oaxaca_blinder_decomposicao.png", f"Especificação antiga (3 controles): resíduo +{L['ob_residuo']}%. A referência atual é o D1 (Onda 3): a parte não associada é ≈{L['d1_resid_ppml']}% da renda média ({L['d1_resid_log']}% em médias geométricas) e não mede discriminação."),
        ("oaxaca_blinder_quantis.png", "Especificação antiga: resíduo em U por quantil. No D1 (Onda 3) a ordem base × topo depende da banda: nem piso pegajoso nem teto de vidro afirmados."),
        ("renda_por_raca_ocupacao.png", "Dentro de CADA categoria ocupacional, Branca ganha mais que Negra."),
     ]),
    ("Raça × A × B — combinações com ocupação (pooled 8 trimestres)",
     "Heatmaps raça × 2 dimensões. Ocupação (11 categorias) só no snapshot pooled — célula por trimestre isolado fica fina demais.", [
        ("raca_genero_geracao.png", "Renda por raça, gênero e geração."),
        ("raca_genero_ocupacao.png", "Renda por raça, gênero e ocupação."),
        ("raca_faixa_etaria_escolaridade.png", "Renda por raça, faixa etária e escolaridade."),
        ("raca_faixa_etaria_ocupacao.png", "Renda por raça, faixa etária e ocupação."),
        ("raca_geracao_escolaridade.png", "Renda por raça, geração e escolaridade."),
        ("raca_geracao_ocupacao.png", "Renda por raça, geração e ocupação."),
        ("raca_escolaridade_ocupacao.png", "Mesmo nível de instrução E mesma ocupação — o hiato ainda aparece na maioria das células."),
     ]),
    ("Região, segregação e quebras estruturais", None, [
        ("hiato_racial_por_regiao.png", f"O hiato varia MUITO por região: {L['reg_se_min']}–{L['reg_se_max']}% no Sudeste vs. {L['reg_sul_min']}–{L['reg_sul_max']}% no Sul (2012–2026)."),
        ("segregacao_ocupacional.png", f"Duncan: ~{L['duncan_ocup']}% de um grupo precisaria trocar de categoria ocupacional pra igualar o outro."),
        ("hiato_quebra_estrutural.png", "Teste tipo Chow com datas fixadas (2015T1, 2017T3, 2019T4). Com o crítico nominal da EWC o teste rejeita demais (R8.1.3), e o Hub não afirma quebra nesses eventos."),
    ]),
    ("Novas variáveis da PNAD", "Informalidade, jornada, alfabetização, desalento.", [
        ("informalidade_carteira_assinada.png", f"% com carteira (só CLT, entre empregados): Branca {L['cart_Branca']}%, Negra {L['cart_Negra']}%, Indígena {L['cart_Indígena']}% (2026 T2; Indígena em média móvel de 4 trimestres)."),
        ("renda_por_hora.png", "O hiato quase não muda na renda por hora: não vem de diferença de jornada."),
        ("alfabetizacao_60mais.png", f"60+ anos: Branca {L['alf_Branca']}%, Negra {L['alf_Negra']}%, Indígena {L['alf_Indígena']}% alfabetizados (2026 T2; Indígena em média móvel de 4 trimestres)."),
        ("desalento.png", f"Fora da força de trabalho, pessoas negras e indígenas estão em desalento {L['des_vezes_min']} a {L['des_vezes_max']} vezes mais que pessoas brancas (2026 T2)."),
    ]),
    ("Topo 10% — limiar DENTRO de cada raça (série histórica)",
     "Complementa a seção de topo 10% / base 10% / quartis (limiares Brasil / gênero / raça×gênero): aqui o P90 é calculado dentro de cada raça, 2012–2026.", [
        ("topo10_genero.png", "% de mulheres no topo 10% de cada raça."),
        ("topo10_escolaridade.png", f"% com Superior completo no topo 10% — negros {N['topo10_2012_sem']}%→{_TOPO10_SEM}% com a mesma regra de empate nos dois anos ({_TOPO10_RATEIO}% com o peso repartido), brancos {L['topo10_sup_branca_2026']}% (2012→2026)."),
        ("topo10_escolaridade_composicao.png", f"Distribuição pelos 7 níveis — o topo negro tem mais Médio completo ({L['topo10_medio_negra']}%) que o branco ({L['topo10_medio_branca']}%)."),
        ("topo10_faixa_etaria.png", "Composição por faixa etária do topo 10%."),
        ("topo10_geracao.png", "Composição por geração — topo negro pende a Millennial/Z; branco a Boomer/X."),
    ]),
    ("4 quartis — limiar DENTRO de cada raça (série histórica)",
     "Complementa a seção de topo 10% / base 10% / quartis: P25/P50/P75 dentro de cada raça, 2012–2026.", [
        ("quartis_genero.png", "% de mulheres por quartil — maioria entre as mais pobres nas duas raças."),
        ("quartis_escolaridade.png", f"% com Superior completo cresce em todo quartil, mas o hiato se abre no Q4 ({L['q4_sup_Branca']}% vs. {L['q4_sup_Negra']}%)."),
        ("quartis_escolaridade_composicao.png", "Distribuição pelos 7 níveis, um painel por quartil."),
        ("quartis_faixa_etaria.png", "Composição por faixa etária, um painel por quartil."),
        ("quartis_geracao.png", "Composição por geração, um painel por quartil."),
    ]),
    ("Desigualdade interna, setor público/privado, sobre-qualificação", None, [
        ("gini_por_raca.png", "Gini DENTRO de cada raça — Branca tem mais desigualdade interna (distribuição mais comprimida na base)."),
        ("theil_decomposicao.png", f"Decomposição de Theil: {N['theil_t']}% da desigualdade total vem da diferença entre as médias das raças ({N['theil_l']}% pelo Theil L); o resto é desigualdade dentro de cada raça. Com só 3–4 grupos, a parcela entre grupos é baixa por construção."),
        ("hiato_setor_publico_privado.png", f"Hiato menor no Público (mediana {L['setor_pub_mediana']}%) que no Privado (mediana {L['setor_priv_mediana']}%) em todos os trimestres."),
        ("segregacao_setorial.png", f"Segregação por setor ({L['duncan_setor']}%) < por ocupação ({L['duncan_ocup']}%)."),
        ("sobrequalificacao.png", f"Definição antiga (só ocupações elementares): {L['sobreq_negra']}% dos negros com diploma × {L['sobreq_branca']}% dos brancos. Na definição principal (grupos 04–09): {L['d2_sobreq_negra']}% × {L['d2_sobreq_branca']}% (D2)."),
    ]),
    ("A função quantil da renda em R$, e sua inversa", None, [
        ("funcao_quantil_racial.png", f"Em R$: P10 {L['fq_p10_branca']} vs {L['fq_p10_negra']}; P50 {L['fq_p50_branca']} vs {L['fq_p50_negra']}; P90 {L['fq_p90_branca']} vs {L['fq_p90_negra']}."),
        ("hiato_por_percentil.png", f"O hiato bruto por percentil não é uniforme — maior na base ({L['hiato_p10']}% no P10) e no topo ({L['hiato_p90']}% no P90)."),
        ("percentil_de_valor_racial.png", f"{L['pv_3000']} é a mediana entre brancos ({L['pv_branca']}% ganham até esse valor, contando quem ganha exatamente {L['pv_3000']}); entre negros, {L['pv_negra']}% ganham até ele."),
    ]),
]


# ---- Leitura principal das Ondas 1 e 2 (B1 pela R8.1.3, aprovada em 13/11/2026: a queda do hiato é uma rampa
# ao longo de 2021, não um degrau em 2022). (título, nota, [(arquivo, legenda), ...]); fichas em docs/studies. ------------- #
ONDAS = [
    ("Como o hiato mudou no tempo (Onda 2, Bloco B)",
     "Erro-padrão robusto a autocorrelação (EWC). Fichas B1–B6.", [
        ("onda2_b1_rampa_hiato.png", f"O hiato caiu cerca de {N['queda_2021_q4q4']} p.p. do fim de 2020 ao fim de 2021 (de ~{N['h_fim_2020']}% para ~{N['h_fim_2021']}%). A série tem uma mudança de patamar, com data mais provável em {N['data_queda']} (IC de {N['data_ic_ini']} a {N['data_ic_fim']}); uma queda gradual desde cerca de 2016 não é excluída. Antes e depois de 2021 não há tendência detectada (B1)."),
        # B6 (projeção de paridade) saiu do deck em 17/12/2026 (revisão, achado 2): supõe uma tendência 2012–26 que a B1 não detecta.
        ("onda2_b3_hiato_quantis_janelas.png", f"Na base (P10) o hiato aumentou ({O['b3_p10']} lp); no salário mínimo caiu pouco; no topo (P90) não mudou (B3)."),
        ("onda2_b4_efeitos_coorte.png", f"Quem nasceu depois de 1990 tem hiato menor na mesma idade (25–34: {O['b4_2012']} → {O['b4_recente']} lp), sob restrição declarada (B4)."),
     ]),
    ("Quem fica de fora e a população inteira (Onda 1, Blocos S e T)", "Fichas S0–S1.5, T, T4.", [
        ("onda1_s1_hiato_por_populacao.png", "Contando todos os adultos (quem não tem renda entra com zero), o hiato é maior, sobretudo entre mulheres (S1)."),
        ("onda1_s14_margens_hiato.png", f"Cerca de {O['s14_hora_em_10']} em 10 partes do hiato por adulto vêm da renda por hora; entre mulheres, {O['s14_mulheres_pr']}% vêm de estar menos ocupadas (S1.4)."),
        ("onda1_s15_selecao_no_tempo.png", "A desvantagem negra em estar ocupado com renda aumentou na recessão de 2015–16, ficou maior em 2017–19 e voltou ao nível de 2012–14 depois de 2022 (S1.5)."),
        ("onda1_t1_hiato_domiciliar_per_capita.png", f"Renda domiciliar per capita: hiato de {O['t1_ini']}% (2012) para {O['t1_fim']}% (2025), população inteira (T1)."),
        ("onda1_t2_pobreza_meio_sm.png", f"Abaixo de ½ salário mínimo per capita: {O['t2_negra']}% das pessoas negras e {O['t2_branca']}% das brancas em 2025 (T2)."),
        ("onda1_t4_topo_base_domiciliar.png", f"Razão de chances de estar entre os 10% com maior renda domiciliar per capita: {N['t4_rc']} em 2025 e {N['t4_rc_2012']} em 2012 (T4)."),
     ]),
    ("O que se associa à diferença? (Onda 3, Bloco D)", "Gelbach e Shapley; parte não associada às covariáveis (R5). Fichas D1–D8.", [
        ("onda3_d1_contribuicoes.png", f"Na escala da manchete (razão de médias), cerca de {O['d1_assoc_ppml']}% do hiato está associado às características observáveis; instrução, ocupação e vínculo são os maiores blocos ({O['d1_assoc_log']}% em médias geométricas, log) (D1)."),
        ("onda3_d1_serie_aninhada.png", f"A parte não associada (≈{O['d1_nao_assoc_renda']}% da renda média; ≈{O['d1_nao_assoc_lp']} lp em log) não mudou de forma detectável desde 2012 e não mede discriminação nem sua ausência (D1, D8)."),
     ]),
    ("Educação, origem e patrimônio (Onda 4, Blocos E e H)",
     "PNAD Contínua, SAEB, Censo Escolar e POF. Fichas E1–E7, H1–H3.2.", [
        ("onda4_e1_conclusao_por_idade.png", f"Médio completo aos 19: a distância caiu {O['e1_medio19']} p.p. desde 2012; diploma superior aos 25–29: subiu {O['e1_superior']} p.p. (E1)."),
        ("onda4_e3_saeb_inse_escola.png", f"No 9º ano, {O['e3_bruto']} DP de diferença; com o mesmo INSE e na mesma escola, {O['e3_escola_min']}–{O['e3_escola_max']} DP. Cresce do 5º ao 9º ano (E3)."),
        ("onda4_e7_infraestrutura_municipio.png", f"Segregação entre escolas: Duncan {O['e7_duncan']}. Na rede pública do mesmo município, a infraestrutura é igual (E7)."),
        ("onda4_h1_superior_por_origem.png", f"Com pais de mesma escolaridade, a diferença persiste; é maior entre filhos de pais com diploma ({O['h1_branca']}% × {O['h1_negra']}%; H1)."),
        ("onda4_h2_residuo_com_origem.png", f"Incluir a escolaridade e a renda dos pais reduz em {O['h2_reducao']}% (IC {O['h2_ic_ini']}–{O['h2_ic_fim']}%) a parte não associada do D1 entre jovens (H2)."),
        ("onda4_h3_patrimonio_condicional.png", f"Com a mesma renda e lugar, negros têm menos dos {O['h3_n_bens']} bens (automóvel {O['h3_auto']} p.p.) e menos casa quitada ({O['h3_quitada']}; H3, H3.2)."),
     ]),
    ("Integração: Censo 2022, riqueza e transições (Onda 6)",
     "Censo 2022 (universo e amostra), POF e painel da PNAD Contínua. Fichas D4.4, I1, H3.4, H4.2.", [
        ("onda6_i1_censo_pnadc.png", f"No Brasil, Censo 2022 e PNADC ficam a {O['i1_dif']} p.p. uma da outra no hiato (sem diferença detectada); pelo critério fixado antes, a validação falhou nas UFs (correlação {O['i1_pearson']}, abaixo de {O['i1_criterio']}). Para renda indígena, a referência é o Censo (I1, R8.2.9)."),
        ("onda6_d44_segregacao_renda_setor.png", f"Dentro da mesma cidade, setores de brancos têm renda {O['d44_renda_br']}% maior; nas capitais, {O['d44_renda_cap']}%. Segregação {O['d44_d_br']} ({O['d44_d_cap']} nas capitais; D4.4)."),
        ("onda6_h34_riqueza_imobiliaria.png", f"Mesma % de casa própria quitada, mas o valor por pessoa é {O['h34_uniforme']}–{O['h34_variavel']} vezes maior entre brancos (renda: {O['h34_renda']}; H3.4)."),
        ("onda6_h42_transicoes.png", f"Negros sem carteira obtêm carteira menos ({O['h42_negra']}% × {O['h42_branca']}%) e perdem mais; com as mesmas características, quase some (H4.2)."),
     ]),
    ("Raça × gênero (Onda 2, Bloco C)", "Fichas C1–C6.", [
        ("onda2_c1_celulas_pct_homem_branco.png", f"Entre ocupados, mulheres negras ganham {O['c1_p1']}% do que ganham homens brancos; entre todos os adultos, {O['c1_p4']}% (C1)."),
        ("onda2_c3_shapley_raca_genero.png", f"Da distância homem branco − mulher negra entre ocupados, ~{O['c3_raca']} se associam a raça e ~{O['c3_genero']} a gênero (Shapley; C3)."),
        ("onda2_c4_penalidade_maternidade.png", f"Mulheres de 25 a 44 anos com filho de 0–5 anos em casa: {O['c4_negra']} p.p. a menos de chance de estar ocupada com renda (negras) e {O['c4_branca']} (brancas), com a mesma idade, escolaridade e região; associação, não efeito (C4)."),
        ("onda2_c5_trabalho_domestico.png", f"Trabalho doméstico: {O['c5_negra']}% das ocupadas negras, {O['c5_branca']}% das brancas; a razão foi de {O['c5_razao_ini']} em 2012T1 a {O['c5_razao_fim']} em 2026T2 (médias anuais entre {O['c5_razao_min']} e {O['c5_razao_max']}; tendência não testada; C5)."),
     ]),
]


FONTE_ONDA4 = {
    "onda6_i1_censo_pnadc.png": "Fonte: IBGE, Censo 2022 (amostra, acesso público) e PNAD Contínua 2022T3. Elaboração própria.",
    "onda6_d44_segregacao_renda_setor.png": "Fonte: IBGE, Censo 2022, Agregados por setores censitários. Elaboração própria.",
    "onda6_h34_riqueza_imobiliaria.png": "Fonte: IBGE, POF 2017–2018 (aluguel estimado). Elaboração própria.",
    "onda6_h42_transicoes.png": "Fonte: IBGE, PNAD Contínua 2012–2026 (painel de 5 visitas). Elaboração própria.",
    "onda4_e1_conclusao_por_idade.png": "Fonte: IBGE, PNAD Contínua Trimestral (2012 e 2025T3–2026T2). Elaboração própria.",
    "onda4_e3_saeb_inse_escola.png": "Fonte: INEP, microdados do SAEB 2023. Elaboração própria.",
    "onda4_e7_infraestrutura_municipio.png": "Fonte: INEP, Censo Escolar 2024. Elaboração própria.",
    "onda4_h1_superior_por_origem.png": "Fonte: IBGE, PNAD Contínua Trimestral (jovens que moram com pai ou mãe). Elaboração própria.",
    "onda4_h2_residuo_com_origem.png": "Fonte: IBGE, PNAD Contínua Trimestral (ocupados de 18–29 que moram com pai ou mãe). Elaboração própria.",
    "onda4_h3_patrimonio_condicional.png": "Fonte: IBGE, POF 2017–2018 e PNAD Contínua anual 2025 (Visita 1). Elaboração própria.",
}
FONTE_ANUAL = ("Fonte: IBGE, PNAD Contínua anual (Visita 1; Visita 5 em 2020–21) e trimestral. Renda domiciliar per "
               "capita (VD5008). Elaboração própria.")


DIVISOR_ONDAS = (
    "Estudos com ficha, hipóteses escritas antes de rodar e IC design-based (docs/studies). Onda 5 (Lei de Cotas): a parcela de negros nas federais mudou entre "
    f"{O['g1_ponto_ini']} e {O['g1_ponto_fim']} p.p. em 2016–2019; com a incerteza, de {O['g1_ic_ini']} a {O['g1_ic_fim']} p.p. — não é possível afirmar que a lei "
    "aumentou nem que não aumentou a presença negra (ficha G1).")


def secao_ondas(prs, n):
    A.slide_divisor(prs, "Leitura principal (Ondas 1 a 6)", DIVISOR_ONDAS)
    n += 1
    for titulo, nota, imgs in ONDAS:
        A.slide_subdivisor(prs, titulo)
        n += 1
        for arq, legenda in imgs:
            anual = arq.startswith(("onda1_t", "onda2_c3"))
            fonte = FONTE_ONDA4.get(arq, FONTE_ANUAL if anual else None)
            _slide_outra(prs, {"tipo": "outra", "ramo": "—", "sub": titulo, "titulo": "", "subtitulo": nota or "",
                               "arquivo": arq, "legenda": legenda,
                               **({"fonte": fonte} if fonte else {})})
            n += 1
    return n


def secao_extremos(prs, manifesto, n):
    for sec in manifesto.get("extremos", []):
        A.slide_divisor(prs, sec["titulo"],
                        "Limiares calculados em 3 escopos NOVOS: Brasil inteiro / dentro de cada gênero / "
                        "dentro de cada raça×gênero. Snapshot do trimestre mais recente.")
        n += 1
        for folha in sec["folhas"]:
            A.slide_grafico(prs, folha)
            n += 1
    return n


def slide_tabela_crescimento(prs, n):
    s = A._slide(prs)
    A._txt(s, Inches(0.8), Inches(0.9), Inches(11.7), Inches(1.0),
           "Tabela de crescimento da renda por raça (2012 T1 → 2026 T2)", 26, A.ACENTO, bold=True)
    # Contagens lidas da tabela gerada (revisão de 22/12/2026, achado 4: as antigas, digitadas, não batiam com ela).
    from src.processing.tabela_crescimento import resumo
    r = resumo()
    txt = (f"Uma linha por folha de renda da árvore ({r['linhas']} linhas): renda média real Branca e Negra "
           "no primeiro e no último trimestre, % de crescimento de cada raça, e o hiato Branca-Negra em R$ "
           "no início vs. no fim (sem renda indígena: a PNAD Contínua não é usada para ela).\n\n"
           "Arquivo à parte (não cabe como slide legível):\n"
           "   •  docs/tabela_crescimento_renda.xlsx  (uma aba por item + aba 'Tudo')\n"
           "   •  docs/tabela_crescimento_renda.csv\n\n"
           f"Leitura geral: a renda Negra cresceu mais (em %) que a Branca em {r['negra_cresceu_mais']} folhas e "
           f"menos em {r['branca_cresceu_mais']} (as demais não têm dado em 2012), mas a diferença Branca-Negra "
           f"em R$ aumentou em {r['hiato_rs_subiu']} das {r['linhas']}. O hiato relativo pode cair enquanto a "
           "distância absoluta sobe.")
    A._txt(s, Inches(0.9), Inches(2.1), Inches(11.5), Inches(4.6), txt, 14, A.TINTA_SECUNDARIA)
    A._txt(s, Inches(0.55), Inches(7.16), Inches(9.0), Inches(0.3), A.FONTE_PADRAO, 8, A.TINTA_MUTED)
    return n + 1


def secao_aprofundamentos(prs, manifesto, n):
    for sec in manifesto.get("aprofundamentos", []):
        A.slide_divisor(prs, sec["titulo"],
                        "Instabilidade de renda, retorno da escolaridade, "
                        "Capital×Interior, desocupação×escolaridade, formal×informal, salários mínimos, "
                        "Oaxaca-Blinder ano a ano, dupla desvantagem.")
        n += 1
        for folha in sec["folhas"]:
            A.slide_grafico(prs, folha)
            n += 1
    return n


def secao_outras(prs, n):
    A.slide_divisor(prs, "Outras análises",
                    "Análises complementares, fora da árvore.")
    n += 1
    for titulo, nota, imgs in OUTRAS:
        A.slide_subdivisor(prs, titulo)
        n += 1
        for arq, legenda in imgs:
            folha = {"tipo": "outra", "ramo": "—", "sub": titulo, "titulo": "",
                     "subtitulo": nota or "", "arquivo": arq, "legenda": legenda}
            _slide_outra(prs, folha)
            n += 1
    return n


DECK_DIR = A.IMG_DIR / "deck"
_TEXTOS: dict | None = None


def textos_figuras() -> dict:
    """docs/img/deck/textos.json (gravado por graficos_fase1._salvar)."""
    global _TEXTOS
    if _TEXTOS is None:
        _TEXTOS = json.loads((DECK_DIR / "textos.json").read_text(encoding="utf-8"))
    return _TEXTOS


def _slide_outra(prs, folha):
    """Slide das seções 0 e 4 (revisão 5, A1): título, subtítulo (com a nota da seção e a de supressão), legenda e
    fonte em caixas de texto; a imagem é a versão crua de docs/img/deck. A fonte é o rodapé da própria figura, que
    traz a base certa de cada estudo (antes ficava rasterizada na imagem)."""
    from pptx.util import Emu
    from PIL import Image
    arq = folha["arquivo"]
    caminho = DECK_DIR / arq
    t = textos_figuras().get(arq)
    if not caminho.exists() or t is None:
        raise FileNotFoundError(f"{arq}: falta {caminho} ou a entrada em textos.json; rode o gerador da figura")
    s = A._slide(prs)
    A._txt(s, Inches(0.55), Inches(0.25), Inches(12.2), Inches(0.62), t["titulo"], 19, A.TINTA_PRIMARIA, bold=True)
    sub = " · ".join(x for x in (t["subtitulo"], t["nota"], folha["subtitulo"]) if x)
    A._txt(s, Inches(0.55), Inches(0.88), Inches(12.2), Inches(0.62), sub, 10.5, A.TINTA_SECUNDARIA)
    with Image.open(caminho) as im:
        prop = im.size[0] / im.size[1]
    max_w, max_h = Inches(12.4), Inches(5.0)
    if max_w / prop <= max_h:
        w, h = max_w, Emu(int(max_w / prop))
    else:
        h, w = max_h, Emu(int(max_h * prop))
    s.shapes.add_picture(str(caminho), Emu(int((A.LARGURA - w) / 2)), Inches(1.58), width=w, height=h)
    A._txt(s, Inches(0.7), Inches(6.68), Inches(11.9), Inches(0.5),
           folha["legenda"], 11.5, A.TINTA_SECUNDARIA, align=PP_ALIGN.CENTER, italic=True)
    A._txt(s, Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.36), folha.get("fonte") or t["rodape"] or A.FONTE_PADRAO,
           7, A.TINTA_MUTED)


def main():
    manifesto = json.loads(MANIFESTO.read_text(encoding="utf-8"))
    arvore = manifesto["arvore"]

    prs = Presentation()
    prs.slide_width, prs.slide_height = A.LARGURA, A.ALTURA
    A.slide_titulo(prs)
    A.slide_indice(prs, arvore)

    n = secao_ondas(prs, 2)
    for sec in arvore:
        n_val = sum(1 for f in sec["folhas"] if f["tipo"].startswith("valor"))
        n_hi = sum(1 for f in sec["folhas"] if f["tipo"].startswith("hiato"))
        A.slide_divisor(prs, f"{sec['item']}. {sec['titulo']}",
                        f"{n_val} de renda · {n_hi} de hiato · " + A.NOTA_ITEM.get(sec["item"], ""))
        n += 1
        ramo = None
        for folha in sec["folhas"]:
            br = A.ramo_branch(folha["ramo"])
            if br and br != ramo:
                A.slide_subdivisor(prs, f"{sec['titulo']} — {br}")
                n += 1
            ramo = br
            A.slide_grafico(prs, folha)
            n += 1

    n = secao_extremos(prs, manifesto, n)
    n = slide_tabela_crescimento(prs, n)
    n = secao_aprofundamentos(prs, manifesto, n)
    n = secao_outras(prs, n)

    prs.save(DESTINO)
    print(f"Deck final: {DESTINO.relative_to(REPO_ROOT)}  ·  {n} slides")


if __name__ == "__main__":
    import sys
    if "--publicar" in sys.argv:
        DESTINO = PUBLICADO
    main()
