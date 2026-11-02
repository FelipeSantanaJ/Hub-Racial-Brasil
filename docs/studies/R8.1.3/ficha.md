# Ficha de pesquisa — `R8.1.3` · Tamanho do teste de degraus, data e forma da queda do hiato

| Campo | Valor |
|---|---|
| ID no plano | `R8.1.3` (`docs/rumo8/FASE_1_inferencia.md`, tarefa 1.3; problema 1 do anexo A; reabre `B1`) |
| Onda | Rumo ao 8, Fase 1 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-01 / 2026-11-01 |
| Estado de publicação | **Bloqueado** (pré-registro; aguarda resultado e aprovação do Felipe) |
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
  sob H0 sem degrau; principal = γ_2022T1.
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
  *(fórmula e crítico 11,03 a confirmar)*, com variância de longo prazo EWC.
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

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(dependem do resultado; fixadas pela regra 8)*

## 12. Afirmações proibidas

- "Degrau" se a forma escolhida não for de categoria degrau.
- "Estável" sem a margem de equivalência satisfeita.
- Ler data ou forma como efeito da pandemia, de política ou da coleta por telefone.
- Data de quebra sem IC.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-01 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

*(preenchido só com o que o Felipe disser)*
