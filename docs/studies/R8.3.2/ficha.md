# Ficha de pesquisa — `R8.3.2` · Sensibilidade a omitidas só com pré-tratamento; mediadoras como decomposição descritiva

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.2` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.2; Anexo A, problema 7; refaz `D1.4`/`D8.1`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o Oster e o
> Cinelli-Hazlett atuais, feitos com mediadoras (δ = 0,85; RV 7,0%; omitida 1× território leva a −0,051) e o
> diagnóstico da Passada A (o movimento do coeficiente até a E8 mede mediação, não viés).
>
> **Desvio 24 (aguarda o Felipe):** a tarefa pede "idade, região de nascimento, coorte". A PNAD Contínua trimestral
> **não tem** UF nem região de nascimento [VERIFICADO: dicionário `dicionario_PNADC_microdados_trimestral.xls`, busca
> por "nasc", "natural", "migr": só dia, mês e ano de nascimento]. O modelo pré-tratamento principal fica sem região de
> nascimento; uma sensibilidade com a UF de **residência** (não é pré-tratamento: migração depende de renda) entra só
> como exploratória.

## 1. Pergunta

Com um modelo que só contém variáveis determinadas antes da entrada no mercado de trabalho, quanto do hiato Branca ×
Negra sobra, e quão forte teria de ser uma omitida **pré-tratamento** para anulá-lo? E o que Oster e Cinelli-Hazlett
deixam de significar quando o "controle" é uma mediadora?

## 2. Tipo

`C`. Oster e Cinelli-Hazlett medem a robustez de um coeficiente a confundidores omitidos; só fazem sentido quando os
controles são confundidores (pré-tratamento). Para mediadoras, a queda do coeficiente é **decomposição descritiva**
(quanto do hiato passa por diferenças de instrução, lugar, ocupação…), e não diz nada sobre viés de omitida.

## 3. Estimando

- **PT1 (principal):** coeficiente de Negra (Branca = referência) em ln renda (log-OLS) e em PPML (R8.3.1) com idade
  (faixas de 5 anos, como no D1), sexo e **coorte** (década de nascimento, `V20082`; colunas colineares com idade saem
  pelo `montar_x`).
- **PT2 (educação dos pais):** PT1 + escolaridade de origem (maior `VD3004` entre responsável e cônjuge, 4 grupos, como
  no H1) na subamostra **corresidente** (`V2005` 04/05/06), com E0 recalculado na mesma subamostra.
- **Oster:** δ que zeraria o coeficiente e β* com δ = 1, com R²max = min(1,3 R̃, 1) e R²max = 1; curto = E0, longo =
  PT1 (e PT2 na subamostra).
- **Cinelli-Hazlett:** RV (q = 1) do coeficiente em PT1; limites para omitida k = 1, 2, 3 vezes tão forte quanto
  **idade** e quanto **sexo** (os únicos blocos de referência pré-tratamento; não se usa instrução nem território).
- **Tabela D8 nova:** cada covariável classificada como `pré-tratamento` (idade, sexo, coorte, educação dos pais) ou
  `mediadora` (instrução própria, território de residência, horas, vínculo, ocupação, atividade), com a coluna "o que a
  queda do coeficiente mede": robustez a omitidas (pré-tratamento) ou parte associada / decomposição descritiva
  (mediadora).

## 4. População

P1 (ocupados 18+, `VD4016` > 0), Branca × Negra; janelas do D1 (2012; 2025T3–2026T2). PT2: só os corresidentes
(adultos que moram com pai/mãe — sobretudo jovens; seleção forte).

## 5. Método

- Estimadores: `bloco_d.Sistema` (log-OLS), IRLS de Poisson do R8.3.1 (PPML), `bloco_d.oster`,
  `bloco_d.valor_robustez`, `bloco_d.limite_ch` (fórmulas inalteradas; conferidas contra o código do `sensemakr`, `ovb_partial_r2_bound` e `bias`).
- Oster em PPML: não se aplica (a aproximação é de MQO); PPML entra só para o coeficiente PT1.
- **Exploratória (fora do FDR):** PT1 + UF de residência ("proxy contaminado" da região de nascimento).
- **Família FDR:** nenhum teste de zero novo; uma regra de decisão (H1/H2 abaixo).
- **Verificação independente:** coeficientes PT1 por `statsmodels` WLS (1e-9); δ de Oster recalculado à mão a partir
  dos R² e β das duas implementações (1e-9); RV pela fórmula fechada em outra reescrita (1e-9).

## 6. Dados

PNAD Contínua trimestral v2: as variáveis do D1 mais `V20082` (ano de nascimento) e `V2005` (condição no domicílio);
escolaridade dos pais pela ligação do H1 (`bloco_eh`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O hiato é robusto a confundidores pré-tratamento observáveis** | coeficiente PT1 ≥ 90% do E0 e δ de Oster (R²max = 1,3 R̃) > 1 |
| H2 | **Parte relevante do hiato acompanha diferenças pré-tratamento** | coeficiente PT1 < 90% do E0, ou δ ≤ 1 |
| H3 | **Origem familiar pesa** (PT2) | na subamostra corresidente, PT2 reduz o coeficiente em ≥ 20% em relação ao E0 da subamostra |

## 8. O que refutaria

- H1 refutada se PT1/E0 < 0,90 ou δ ≤ 1 (então H2). Uma das duas sempre sai.
- H3 refutada se a redução for < 20% ou o IC da redução incluir 20% de forma que não se distinga (então "não
  distinguível").
- **Regra de texto (decidida agora):** Oster e Cinelli-Hazlett deixam de ser citados com mediadoras em qualquer ficha;
  a faixa "0 a ~9 lp" do D8 é reescrita como "decomposição descritiva sob hipóteses sobre mediadoras", não como
  "sensibilidade a omitidas".

## 9. Armadilhas

- Sem região de nascimento (Desvio 24), PT1 é fraco: idade, sexo e coorte quase não mudam o hiato (E1–E2 do D1). Um
  δ alto aqui diz pouco sobre robustez a omitidas de **origem** (riqueza familiar, escola dos pais, região de
  nascimento), que não estão no modelo.
- PT2: corresidência seleciona jovens que ainda moram com os pais (H1: viés de corresidência); o resultado vale só
  para essa subamostra.
- Coorte e idade são quase colineares numa janela de 4 trimestres.
- R²max = 1,3 R̃ é convenção de Oster, não um valor identificado.

## 10. Resultados

Rodado em 13/11/2026 (`src/auditoria/r8_f3_pretrat.py`; saídas `docs/auditoria/r8_f3_pt_*.csv`,
`r8_f3_pt_decisao.json`, `r8_f3_d8_classificacao.csv`; verificação em `r8_f3_verif.csv`). Universo: P1 (manchete),
Branca × Negra.

**10.1 Coeficiente pré-tratamento (hiato em lp; EP).** [VERIFICADO: PT1 log-OLS por statsmodels WLS, 1e-14]

| Janela | Escala | E0 | PT1 | PT1/E0 (EP) | PT1 + UF (exploratória) |
|---|---|---|---|---|---|
| 2012 | log-OLS | 0,464 (0,007) | 0,472 (0,007) | 1,017 (0,002) | 0,323 |
| 2012 | PPML | 0,559 (0,012) | 0,554 (0,011) | 0,991 (0,002) | 0,477 |
| 2025T3–2026T2 | log-OLS | 0,427 (0,006) | 0,431 (0,006) | 1,008 (0,002) | 0,312 |
| 2025T3–2026T2 | PPML | 0,511 (0,010) | 0,504 (0,009) | 0,986 (0,003) | 0,437 |

Idade, sexo e coorte **não** reduzem o hiato: em log-OLS ele sobe ~1%, em PPML cai ~1–1,5% [VERIFICADO].

**10.2 Oster (log-OLS; curto = E0, longo = PT1).** [VERIFICADO: δ à mão a partir do WLS]

| Janela | R̃ (PT1) | β* (δ = 1; R²max = 1,3 R̃) | δ que zera (1,3 R̃) | β* (δ = 1; R²max = 1) | δ que zera (R²max = 1) |
|---|---|---|---|---|---|
| 2012 | 0,122 | −0,477 | **−92,6** | −0,595 | −3,84 |
| 2025T3–2026T2 | 0,106 | −0,433 | **−188,5** | −0,495 | −6,71 |

O δ é **negativo** porque os observáveis afastam o coeficiente de zero (β̊ = −0,427 → β̃ = −0,431). Sob a hipótese
de seleção proporcional de Oster, uma omitida que se comporte como os observáveis também afastaria de zero; para zerar,
a omitida teria de agir no sentido **oposto** ao dos observáveis, com 93 a 189 vezes a força deles (R²max = 1,3 R̃)
[INFERIDO: leitura da fórmula].

**10.3 Cinelli-Hazlett (log-OLS, PT1).** [VERIFICADO: RV por t²/(t² + gl)]

- RV (q = 1): **24,2%** (2012) e **22,6%** (janela recente). Uma omitida teria de explicar ≥ ~23% da variância
  residual de raça **e** de ln renda para zerar o hiato.
- Omitida 3× tão forte quanto idade: hiato ajustado 0,468 (2012) e 0,425 (recente). 3× tão forte quanto sexo: 0,435 e
  0,404. Nenhuma referência chega perto de zerar.
- Idade e sexo são referências **fracas** (R² parcial com raça ≤ 0,005): o limite diz pouco sobre omitidas de
  **origem** (riqueza familiar, escola dos pais, região de nascimento), que é o que importa (§9).

**10.4 PT2 (corresidentes; viés de corresidência).** Hiato log-OLS na subamostra: E0 0,278 → PT1 0,268 → PT2 0,199
(janela recente); 0,366 → 0,363 → 0,274 (2012).

| Janela | Escala | Redução PT2 vs E0 (subamostra) | IC 95% | H3 |
|---|---|---|---|---|
| 2025T3–2026T2 | log-OLS | 28,3% | 26,0 a 30,6 | confirmada |
| 2025T3–2026T2 | PPML | 33,2% | 30,1 a 36,2 | confirmada |
| 2012 | log-OLS | 25,2% | 23,5 a 27,0 | confirmada |
| 2012 | PPML | 30,9% | 28,7 a 33,1 | confirmada |

**H3 confirmada** [VERIFICADO no ponto; IC por influência sem segundo cálculo]: entre corresidentes, a escolaridade dos
pais está associada a ~28% (log) a ~33% (PPML) do hiato. Vale só para quem mora com os pais (sobretudo jovens; hiato
bruto menor que em P1). Oster nessa subamostra (curto = E0, longo = PT2): δ = 6,2 (1,3 R̃) e 0,32 (R²max = 1); RV
13,9%.

**10.5 H1 × H2 — regra literal dá H2; Desvio 27.**

| Janela | PT1/E0 | Regra "≥ 0,90" | δ (1,3 R̃) | Regra "δ > 1" | Regra literal |
|---|---|---|---|---|---|
| 2012 | 1,017 | passa | −92,6 | **falha** | H2 |
| 2025T3–2026T2 | 1,008 | passa | −188,5 | **falha** | H2 |

A regra da §8 não previu δ negativo. Lida literalmente, ela diz "parte relevante do hiato acompanha diferenças
pré-tratamento" (H2) justamente quando os pré-tratamento **aumentam** o hiato. A regra não foi reinterpretada: o
resultado literal está registrado (H2) e a questão vai ao Felipe como Desvio 27 (ESTADO.md). A proposta é ler a
condição como δ > 1 ou δ < 0 (nenhuma omitida com seleção proporcional zera), o que daria H1.

**Decisão (Felipe, 13/11/2026: "ler a condição"):** a condição passa a ser δ > 1 ou δ < 0. Nas duas janelas,
PT1/E0 ≥ 0,90 e δ < 0 → **H1** (o hiato é robusto a confundidores pré-tratamento **observáveis**; vale a ressalva da
§9 sobre omitidas de origem). A leitura literal (H2) fica registrada acima.

**10.6 Exploratória (fora do FDR): + UF de residência.** O hiato cai para 0,312 (log-OLS; razão 0,73) e 0,437 (PPML;
0,85). A UF de residência é mediadora contaminada (migração depende de renda) e não substitui a região de nascimento
(Desvio 24).

**10.7 Tabela D8 (pré-tratamento × mediadora):** `docs/auditoria/r8_f3_d8_classificacao.csv`. Pré-tratamento: idade,
sexo, coorte, escolaridade dos pais (subamostra). Mediadoras: instrução própria, território, horas, vínculo, ocupação,
atividade. Para as mediadoras, a queda do coeficiente é "parte associada (decomposição descritiva)", nunca robustez a
omitidas.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Idade, sexo e coorte não reduzem o hiato (log-OLS: razão 1,01; PPML: 0,99)."
- "Para anular o hiato, uma característica omitida teria de explicar cerca de 23% da variância residual da cor e da
  renda (Cinelli-Hazlett, modelo só com idade, sexo e coorte). Esse limite não cobre bem omitidas de origem
  familiar, porque idade e sexo são referências fracas."
- "Entre adultos que moram com os pais, a escolaridade dos pais está associada a cerca de 28% (log) a 33% (razão de
  médias) do hiato; o resultado vale só para esse grupo."
- "Instrução, ocupação, território e vínculo são mediadoras: a queda do hiato ao incluí-las é decomposição descritiva,
  não teste de robustez." Oster e Cinelli-Hazlett com mediadoras (δ = 0,85; RV 7,0% do D1.4) saem das fichas.

## 12. Afirmações proibidas

- "O resíduo é robusto (ou frágil) a omitidas" com base em Oster/RV calculados com mediadoras.
- "Controlando por instrução/ocupação" no sentido de confusão (regra 4).
- "O hiato causal é X" (é `C`).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | seções 10–11 depois de rodar; Desvio 27 (δ negativo) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 13/11/2026, antes de rodar: "aceito as sugestões" — Desvio 24 aceito: modelo pré-tratamento = idade, sexo e coorte;
  educação dos pais só na subamostra corresidente; UF de residência só como exploratória.
- 13/11/2026, depois de rodar: "ler a condição, pode seguir" — Desvio 27: condição de H1 lida como δ > 1 ou δ < 0;
  resultado H1 nas duas janelas. Seção 11 ainda sem decisão.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
