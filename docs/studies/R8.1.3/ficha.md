# Ficha de pesquisa — `R8.1.3` · Tamanho do teste de degraus, data e forma da queda do hiato

| Campo | Valor |
|---|---|
| ID no plano | `R8.1.3` (`docs/rumo8/FASE_1_inferencia.md`, tarefa 1.3; problema 1 do anexo A; reabre `B1`) |
| Onda | Rumo ao 8, Fase 1 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-01 / 2026-11-01 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase1` |

> Seções 1–9 escritas **antes** de rodar qualquer simulação ou varredura de datas nesta fase (01/11/2026).
> **Não é pré-registro cego:** conheço os resultados de `B1` (degrau 2022T1 = −5,0 p.p.; inclinação desde 2022 =
> +0,55 p.p./ano, IC −0,14 a 1,25) e os da Passada A (tamanho 19,5/23,5/27% com 400 réplicas; SSR mínimo em
> 2021T2; AIC rampa 222,6 × degrau 264,8). As regras abaixo foram escritas para poder contrariar esses números.

## 1. Pergunta

(a) O teste de degrau que o Hub publicou (`tendencia.degraus_ewc`: tendência + degraus em 2015T1, 2020T1 e 2022T1,
EWC com ν = 5) rejeita ~5% das vezes quando não há degrau? (b) Quando o hiato caiu, e a queda foi um degrau, uma rampa
ou uma tendência?

## 2. Tipo

`D`. Datas e formas são descritivas, sem leitura causal (pandemia, coleta por telefone e composição ficam para a
Fase 2).

## 3. Estimando

- **Tamanho:** taxa de rejeição a 5% nominal do teste t (EWC, t de Student com ν = 5) de cada γ_k no modelo publicado,
  sob H0 sem degrau; principal = γ_2022T1. <!-- lint-ok: descrição do teste do modelo publicado, objeto desta ficha -->
- **Data:** τ̂ = argmin SSR de y_t = a + b·t + γ·1[t ≥ τ] + u_t (data de mudança de patamar com tendência comum),
  com IC 95%.
- **Forma:** o modelo de menor AIC entre os da seção 5.
- **Estabilidade:** inclinação (p.p./ano) antes e depois do período de queda estimado.

Série principal: hiato % P1 Branca × Negra (`hiato_racial.parquet`, coluna `hiato_percentual`, 2012T1–2026T2,
T = 58; parquet de commit limpo c1202a1). Secundárias (mesmo procedimento, sem regra de decisão própria): log-pontos
P1 Branca × Negra (`a2_metricas_hiato`) e hiato % P4 Branca × Negra (`sensibilidade_hiato_populacao`).

## 4. População

P1 (ocupados 18+ com `VD4016` > 0); P4 nas secundárias. Cada ponto da série é a estimativa design-based publicada.

## 5. Método

**(A) Monte Carlo do tamanho, no modelo exato publicado.**
- DGP sob H0: y_t = u_t, u_t AR(1) gaussiano estacionário, ρ ∈ {0; 0,5; 0,8}. (A estatística t de γ_k é invariante a
  a, b e σ porque constante e tendência estão no modelo; por isso o DGP não precisa deles.)
- Estimação: a mesma função `tendencia.degraus_ewc` com as mesmas três datas e T = 58 (mesmos trimestres).
- 5.000 réplicas por ρ (≥ 2.000 exigidas), semente 20261101. Erro de Monte Carlo a 5%: ≈ 0,3 p.p.
- Reporto o tamanho de cada γ_k e o de "pelo menos um dos três" (familiar).
- Conferência independente: segunda implementação do EWC e do t em numpy puro, sem importar `tendencia.py`, nas
  mesmas séries simuladas (tolerância 1e-9 no t).

**(B) Correção, se o tamanho sair de [4%; 7%] em qualquer ρ.** Crítico simulado: para cada teste, o quantil 95% de
|t| (ou da sup-Wald) sob AR(1) com ρ na grade {0; 0,5; 0,8; ρ̂}, onde ρ̂ é o AR(1) dos resíduos do modelo estimado na
série real; usa-se **o maior** dos quatro (conservador). Bootstrap em blocos móveis (bloco de 8 trimestres) como
sensibilidade. Depois, re-estimação dos ICs/p-valores de B1 com o crítico corrigido.

**(C) Data estimada.**
- sup-Wald (Andrews) de uma mudança de patamar com tendência comum: sup_τ t_γ(τ)², t com EWC; τ em [15%; 85%] da
  amostra (obs. 9 a 50). Crítico pelo procedimento (B). Data = argmin SSR.
- Sensibilidade: sup-Wald de mudança de patamar **e** inclinação (Chow, 2 restrições).
- IC 95% da data: bootstrap paramétrico (modelo ajustado com τ̂, resíduo AR(1) com ρ̂, 2.000 réplicas, τ̂* re-estimado
  por argmin SSR; percentis 2,5 e 97,5). Sensibilidade: IC de Bai (1997) para mudança de patamar
  (Bai 1997, *Review of Economics and Statistics* 79(4), 551–563; 11,03 = quantil 97,5% de argmax W(s) − |s|/2, conferido pela distribuição fechada), com variância de longo prazo EWC.
- Bai-Perron: mudanças de patamar (tendência comum), m ≤ 3, segmento mínimo h = 8 trimestres, datas por minimização
  global do SSR (programação dinâmica), m escolhido por BIC (LWZ como sensibilidade).

**(D) Forma.** Mesmos 58 pontos; AIC = T·ln(SSR/T) + 2k, k = coeficientes + datas estimadas; BIC ao lado.

| # | Modelo | k | Categoria |
|---|---|---|---|
| i | Tendência + 3 degraus datados (2015T1, 2020T1, 2022T1) — o publicado | 5 | degrau |
| ii | Tendência + rampa: 0 antes de τ1, linear entre τ1 e τ2, 1 depois de τ2 (τ1 < τ2, τ2 − τ1 ≥ 2 trimestres; grade em toda a amostra aparada) | 3 + 2 | rampa |
| ii-b | Rampa sem tendência ("estável antes e depois") | 2 + 2 | rampa |
| iii | Tendência única | 2 | tendência |
| iv | Joinpoint: linear por partes contínuo, J ∈ {1, 2, 3} nós (espaço mínimo de 4 trimestres), J por BIC | 2 + 2J | rampa/segmentos |
| v | Tendência + 1 degrau na data estimada (C) | 3 + 1 | degrau |
| vi | Bai-Perron (C) | 2 + 2m | degrau |

**(E) Estabilidade antes/depois.** Na forma escolhida, tendência EWC (`tendencia.tendencia_hac`) separada no trecho
antes e no trecho depois da queda; reporto inclinação, IC 95% e EMD = (t_{0,975;ν} + t_{0,80;ν})·EP.

- **Família FDR:** {sup-Wald patamar, sup-Wald patamar+inclinação, teste de Bai-Perron do m escolhido contra m = 0} —
  BH dentro da família "R8.1.3-quebra". A comparação de AIC não é teste.
- **Especificações:** 1 Monte Carlo (3 ρ × 3 coeficientes); 3 testes de quebra; 7 modelos de forma; 2 trechos de
  estabilidade; 3 séries (1 principal, 2 secundárias). Tudo listado em `registro_especificacoes.csv` (tarefa 1.4).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Hub (derivado da PNAD Contínua v2) | hiato_percentual; log_pontos | 2012T1–2026T2 | `hiato_racial`, `a2_metricas_hiato`, `sensibilidade_hiato_populacao` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | O teste publicado tem o tamanho certo | tamanho de γ_2022T1 ∈ [4%; 7%] nos três ρ |
| H2 | O teste é sobredimensionado (EWC com ν = 5 e 5 regressores em 58 pontos) | tamanho > 7% em algum ρ |
| H3 | Queda em **degrau** (mudança de patamar num trimestre) | modelo de categoria "degrau" com menor AIC por ≥ 2; IC da data curto (≤ 2 trimestres) |
| H4 | Queda em **rampa** ao longo de ~1 ano, com patamar estável antes e depois | categoria "rampa" com menor AIC por ≥ 2 |
| H5 | **Tendência** contínua, sem episódio | modelo iii com menor AIC, ou sup-Wald não rejeita |
| H6 | A data é 2022T1 (como publicado) | τ̂ = 2022T1 ou IC da data contém 2022T1 |

## 8. Critério de decisão e o que refutaria

- **Tamanho:** H1 não refutada se o tamanho de γ_2022T1 estiver em [4%; 7%] para ρ = 0; 0,5 e 0,8. Fora disso em
  qualquer ρ: H1 refutada, aplica-se (B) e os ICs/p-valores de B1 são refeitos com o crítico corrigido.
- **Existência de quebra:** se a sup-Wald (crítico corrigido, p ajustado por BH) não rejeitar a 5%, a frase é "não há
  evidência de mudança de patamar"; vale H5.
- **Forma:** a forma é a do menor AIC **se** a diferença para o melhor modelo de outra categoria for ≥ 2. Se for < 2:
  "forma não identificada entre X e Y". A palavra **"degrau" só aparece** se a categoria escolhida for "degrau".
- **Data:** reporto τ̂ e IC 95%. H6 refutada se o IC 95% não contiver 2022T1.
- **Estabilidade:** "estável" só se o IC 95% da inclinação do trecho estiver dentro de ±0,5 p.p./ano (margem de
  equivalência fixada aqui, ~2/3 da inclinação de 2012–2026 de B1). IC que inclui 0 mas sai da margem:
  "sem tendência detectada (EMD = X p.p./ano)", nunca "estável".

Cada regra pode dar os dois resultados.

## 9. Armadilhas

- Pré-registro não cego (ver nota no topo).
- 58 pontos com ρ alto: nenhum método é bem calibrado com ρ ≥ 0,9 (`tendencia.py`); a grade para em 0,8 por decisão
  da tarefa; reporto ρ̂.
- Rampa de 4 trimestres e degrau num trimestre são quase indistinguíveis com ruído amostral de ~1 p.p. por ponto: o
  ΔAIC < 2 é resultado possível e honesto.
- A série tem coleta por telefone em 2020–21 e composição mudando (Fase 2): data e forma descrevem a série publicada,
  não o mecanismo.
- Varredura de datas aumenta a chance de achar quebra: por isso crítico simulado, não t tabelado.
- Dependentes: `B6` ("2110"), `D1`-H4 e os textos com "degrau de 2022T1" (`pendencias_textuais.md`).

## 10. Resultados

Rodado em 01/11/2026 (`python -m src.auditoria.r8_quebra`, semente 20261101). Saídas: `docs/auditoria/r8_quebra_tamanho.csv`,
`r8_quebra_degraus_corrigidos.csv`, `r8_quebra_formas.csv`, `r8_quebra_resumo.json`. Conferência do t: reimplementação do EWC
× `tendencia.degraus_ewc` em 600 réplicas por série, diferença máxima 8,6e-13 (tolerância 1e-9: passou).

**(A) Tamanho a 5% nominal, modelo publicado, 5.000 réplicas (série principal):**
<!-- lint-ok-inicio: tamanho do teste de degraus do modelo publicado, objeto desta ficha -->

| ρ | degrau 2015T1 | degrau 2020T1 | degrau 2022T1 | algum dos 3 | crítico simulado de 2022T1 (nominal 2,571) |
|---|---|---|---|---|---|
| 0 | 17,6% | 17,9% | **21,5%** | 41,1% | 4,84 |
| 0,5 | 19,7% | 21,0% | **23,6%** | 47,0% | 5,06 |
| 0,8 | 20,3% | 24,1% | **28,0%** | 52,5% | 5,30 |
<!-- lint-ok-fim -->

**H1 refutada; H2 confirmada** [VERIFICADO]: o teste publicado rejeita 21–28% das vezes sem degrau (Passada A: 19,5/23,5/27%
com 400 réplicas). Mesmo padrão nas secundárias (log-pontos e P4: 21–27%).

**(B) Degraus de B1 com crítico corrigido** (máximo na grade ρ ∈ {0; 0,5; ρ̂ = 0,51; 0,8}):

| Série | Termo | Estimativa | IC nominal | IC corrigido | Rejeita com crítico corrigido? | IC bootstrap em blocos |
|---|---|---|---|---|---|---|
| P1 hiato % | 2015T1 | +1,18 | — | −2,45 a 4,81 | não | −2,03 a 4,44 |
| P1 hiato % | 2020T1 | −2,52 | — | −10,40 a 5,36 | não | −9,28 a 6,03 |
| P1 hiato % | 2022T1 | −4,99 | −6,85 a −3,13 | **−8,71 a −1,27** | sim (t = −6,90; crítico 5,14) | −8,32 a −1,39 |
| P4 hiato % | 2022T1 | −10,26 | −16,94 a −3,57 | **−24,11 a 3,60** | **não** | −22,35 a 1,81 |
| P4 hiato % | 2015T1 | +4,76 | +0,53 a 9,00 | −3,01 a 12,53 | **não** | −1,89 a 11,43 |

Os "degraus" de P4 (2015T1 +4,8; 2022T1 −10,3), que B1 dava como significativos, **deixam de ser** com o crítico correto.

**(C) Data** (série principal):
- sup-Wald de patamar: 329,2; crítico 95% entre 105 e 121 conforme ρ; p conservador 0,006 (BH na família: 0,011). Data
  argmin SSR = **2021T2**; IC 95% por bootstrap paramétrico: 2021T2–2021T2 (1.951 de 2.000 réplicas em 2021T2); IC de Bai
  (1997): **2020T4 a 2021T4**.
- sup-Wald de patamar + inclinação: p = 0,29 (não rejeita; com ν = 5 e 2 restrições o teste tem pouco poder).
- Bai-Perron: m = 1 por BIC e LWZ, em 2021T2; supF p conservador 0,0075.
- **H6 refutada** [VERIFICADO]: nenhum IC contém 2022T1. A data estimada cai em 2021 (teste de aceite do anexo A).

**(D) Forma** (série principal; AIC, Δ em relação ao melhor):

| Modelo | Categoria | ΔAIC |
|---|---|---|
| iv joinpoint J = 2, nós em 2020T4 e 2021T4 | rampa/segmentos | 0 |
| ii-b rampa 2020T4→2021T4 sem tendência | rampa | 3,4 |
| ii rampa 2020T4→2021T4 + tendência | rampa | 3,7 |
| v tendência + 1 degrau em 2021T2 | degrau | 12,8 |
| i publicado (3 degraus datados) | degrau | 43,7 |
| iii tendência única | tendência | 70,5 |

Forma escolhida: **rampa** (segmentos lineares), ΔAIC = 12,8 para o melhor modelo de degrau, ou seja, identificada (≥ 2).
Ajuste do joinpoint: 74,1% (2012T1) → 74,5% (2020T4) → **64,3% (2021T4)** → 67,1% (2026T2); inclinação na rampa de
−10,3 p.p./ano, ou seja, ~10 p.p. em 4 trimestres. Mesma forma nas secundárias (log-pontos ΔAIC 13,5; P4 ΔAIC 3,3,
nós 2020T3 e 2021T4).

**(E) Estabilidade** (série principal; trecho da queda = segmento do joinpoint com inclinação mais negativa):

| Trecho | Inclinação (p.p./ano) | IC 95% EWC | EMD | Leitura pela regra 8 |
|---|---|---|---|---|
| 2012T1–2020T4 | +0,05 | −0,23 a 0,32 | 0,37 | **estável** (IC dentro de ±0,5) |
| 2021T4–2026T2 | +0,66 | −0,12 a 1,44 | 0,97 | **sem tendência detectada (EMD = 1,0 p.p./ano); NÃO "estável"** |

P4: antes, +1,02 p.p./ano (0,31 a 1,72; subia); depois, +0,04 (−0,28 a 0,36; estável). A margem de ±0,5 está em p.p. e não
se aplica à série em log-pontos (o "estável" calculado lá não vale).

**Nota de implementação** (registrada antes de olhar as inclinações dos trechos): o código (E) não tratava o joinpoint; a regra
"trecho da queda = segmento entre nós de inclinação mais negativa" foi acrescentada depois de ver que a forma escolhida era o
joinpoint, mas antes de calcular os trechos. A busca de Bai-Perron foi exaustiva, não por programação dinâmica (mesmo mínimo
global).

## 11. Afirmações permitidas

> **Redação vigente (revisão 5, 22/12/2026; só apontador, nenhum texto apagado).** A primeira frase abaixo ("~10 p.p.",
> "queda gradual", "estável") e os adendos F1, R2.1 e D80 ficam como registro. A redação vigente é a da ficha
> [B1](../B1/ficha.md) §11 ("Redação vigente", aprovada pelo Felipe em 17/12/2026): "~12 p.p." de 2020T4 a 2021T4
> (`queda_2021_q4q4`), mudança de patamar com data mais provável em 2021T2, forma não distinguível, sem tendência
> detectada antes e depois de 2021.

- "O hiato de renda entre pessoas brancas e negras ocupadas caiu cerca de 10 p.p. ao longo de 2021 (de ~75% no fim de 2020
  para ~64% no fim de 2021), numa queda gradual de cerca de um ano, não num salto de um trimestre. De 2012 a 2020 ficou
  estável; depois de 2021 não há tendência detectada (o dado não detectaria mudanças menores que ~1 p.p. por ano)."
  [VERIFICADO: R8.1.3; data estimada por sup-Wald/Bai-Perron com crítico simulado]
- "O teste de 'degraus' publicado antes rejeitava 21–28% das vezes quando não há degrau; com o valor crítico corrigido,
  a mudança de patamar de P1 continua significativa e as de P4 deixam de ser." [VERIFICADO]

> **Adendo Fase R, F1 (27/11/2026), aprovado pelo Felipe em 27/11/2026 ("aprovado").** A frase acima (com "estável") deixa de valer pela regra 8 desta ficha quando o erro amostral entra: o EP de desenho da inclinação, com a covariância entre trimestres (Taylor e Rao–Wu conjuntos, razão 0,99 a 1,03), é 4,2× o da EWC em 2012T1–2020T4 (IC conservador −0,78 a 0,87; EMD 1,18 p.p./ano, fora de ±0,5) e 3,4× em 2021T4–2026T2 (EMD 1,73). Regra fixada antes de rodar em `docs/auditoria/faseR_f1_desenho.md` (a); resultados em `docs/auditoria/faseR_f1.md`. Redação proposta (já no README): "O hiato caiu cerca de 10 p.p. ao longo de 2021 (de ~75% no fim de 2020 para ~63% no fim de 2021), numa queda gradual de cerca de um ano. Antes e depois de 2021 não há tendência detectada: contando o erro amostral, que se repete entre trimestres, o dado não detectaria mudanças menores que ~1 p.p. por ano de 2012 a 2020 e ~1,7 p.p. por ano depois de 2021." [VERIFICADO]. Data e forma (sup-Wald, Bai-Perron, AIC) não foram refeitas com esse erro [INFERIDO: a queda de 2021, 13,9 ± 4,3 p.p., é grande perto dele].

> **Adendo Roteiro 2, R2.1 (28/11/2026), aprovado pelo Felipe em 28/11/2026.** Data e forma refeitas com o erro amostral entre trimestres (Σ_desenho por Taylor conjunto; desenho fixado antes em `docs/auditoria/faseR2_r21_desenho.md`; relatório `docs/auditoria/faseR2_r21.md`). Mudança de patamar **existe** (p = 0,013); data 2021T2 com IC 95% de **2016T3 a 2021T4** (2022T1 segue fora); **forma não identificada**: o ΔAIC de 12,8 a favor da rampa fica abaixo do quantil 95% sob degrau (15,9; p = 0,07; poder 22%). "Queda gradual" sai do texto público; redação nova no README: "a queda se concentra entre 2020T4 e 2021T4, mas não dá para distinguir uma queda gradual de uma mudança de patamar".

## 12. Afirmações proibidas

- "Degrau" se a forma escolhida não for de categoria degrau.
- "Estável" sem a margem de equivalência satisfeita.
- Ler data ou forma como efeito da pandemia, de política ou da coleta por telefone.
- Data de quebra sem IC.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-01 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 02/11/2026: "desvio 7 e 8 aprovados" — aprovados a regra do trecho da queda no joinpoint (segmento entre nós com a
  inclinação mais negativa), a busca exaustiva no Bai-Perron e a ressalva de que a margem de ±0,5 p.p./ano não vale para
  log-pontos (Desvio 7 do ESTADO). A ficha como um todo ainda não foi aprovada (gate da Fase 1).
- 13/11/2026: "restante está aprovado" — ficha aprovada (forma de rampa, data 2021T2); crítico simulado adotado como inferência oficial do B1.

> **Adendo Desvio 80 (05/12/2026), aprovado pelo Felipe em 05/12/2026.** O IC da data da R2.1 foi refeito com B = 20.000 e um envelope de 10 sementes (achado B1 da R2.3; desenho fixado antes em `docs/auditoria/faseR2_d80_desenho.md`). Data mais provável 2021T2; IC 2016T4 a 2021T4 (principal) e 2016T1 a 2021T4 (envelope). 2022T1 segue fora pela regra, mas perto do corte (p + 1,96·EP = 0,024 contra 0,025); o IC básico, só de sensibilidade, contém 2022T1. Com Σ deflacionado em 7% (achado B2), a forma segue não identificada. Números em `docs/auditoria/faseR2_d80.md`.
