# Relatório — Fase 3 do Rumo ao 8 (Decomposição, mediadoras e escala)

Data: 14/11/2026. Branch `rumo8/fase3`, a partir de `rumo8/fase2` (Desvio 26), sem push. Fichas: R8.3.1 a R8.3.8;
adendos em D1, D8, E3, I1 (e remissões em H4.2, H3.4, D4.4). Verificações: [verificacoes_fase3.md](verificacoes_fase3.md).
Todos os números saem de `src/auditoria/r8_f3_relatorio.py`.

## Critérios do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C2, resíduo** | Agora publicável nas duas escalas: parte não associada 16,2% de renda média (PPML) e 9,9% (log-OLS). "Discriminação" segue proibida; "associado a" em todas as propostas |
| **C4, I1** | **Dispara. "H1 refutada pelo critério"** (Pearson 0,586 < 0,6); disatenuada 0,78 só como ressalva |
| **C6, educação** | E3 sem "explicado por"; o que sobra (d) não é discriminação medida nem ausência dela |

## Os achados que mudam a leitura

1. **A escala muda a decomposição.** Na escala da manchete (PPML), 70,6% do hiato está associado às
   covariáveis, contra 77,9% em log (diferença −7,3 p.p.; IC
   −8,7 a −6,0). A parte não associada é 16,2% de renda
   média, não "~10%". O território cai de 20,4% para 10,1% do bruto (R8.3.1).
2. **A sensibilidade a omitidas do D1.4 não valia:** foi calculada com mediadoras. Só com pré-tratamento, idade, sexo
   e coorte **não** reduzem o hiato (PT1/E0 1,008 em log, 0,986 em PPML); RV
   22,6%. Entre corresidentes, a escolaridade dos pais está associada a 28,3–33,2%
   do hiato (R8.3.2). A frase "o resíduo não é robusto" sai.
3. **E3: "H2 refutada" não se sustenta com o contexto da escola.** Com o INSE médio da escola, r_d < 0,5 em 4 de
   6 combinações; nas outras 2, não distinguível de metade. "Mesma escola" ≈ "mesmo INSE médio da escola" em todas
   (R8.3.3).
4. **I1 refutada pelo critério**, com o Brasil a 3,3 p.p. e cortes de renda a ≤ 1,1 p.p. (R8.3.4).
5. **H4.2: o sinal da diferença de formalização não é identificado** sem suposições fortes sobre os ~17% não
   reencontrados; a definição de origem/destino não importa (R8.3.5).
6. **Bens duráveis são menos desiguais que a moradia:** 1,63 contra
   2,03 → a razão ≈ 2 do H3.4 não é confirmada por outra proxy (R8.3.6).
7. **Segregação é de vizinhança:** D − aleatório 0,179 no setor e
   0,065 no distrito (R8.3.7).
8. **Supressão:** 883.099 → 809.946 células publicáveis; nenhum valor muda; nenhuma
   publicável com n_kish < 30. Mas **nenhum gráfico filtra `publicavel`** (Desvio 31) (R8.3.8).

## O que foi feito

| Tarefa | Ficha | Resultado |
|---|---|---|
| 3.1 | R8.3.1 → D1 | E0 PPML = ln(M_B/M_N) (≤ 1e-14); H1 (escala importa) confirmada; H3 refutada |
| 3.2 | R8.3.2 → D1, D8 | Pré-tratamento não reduz o hiato; δ < 0 → H1 (Desvio 27); tabela D8; PT2 28,3% |
| 3.3 | R8.3.3 → E3 | (d) com INSE da escola; H2' em 4/6, H3' em 6/6; EP por Rao–Wu (Desvio 28) |
| 3.4 | R8.3.4 → I1 | Pearson 0,586 → refutada pelo critério; cortes por exclusão (Desvio 29) |
| 3.5 | R8.3.5 → H4.2 | H2 (a definição não importa); condicional mantida; sinal não identificado (Manski) |
| 3.6 | R8.3.6 → H3.4 | 1,627 → H1 refutada → H2 (veículos pelo quadro 51, Desvio 30) |
| 3.7 | R8.3.7 → D4.4 | distrito ÷ setor 0,362 → H1; H3 refutada |
| 3.8 | R8.3.8 | n_kish ≥ 30 + CV do estimando; 62 tabelas regeneradas com árvore limpa |

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Parte associada às covariáveis (D1, 2025–26) | 77,9% (log, sem dizer a escala) | 70,6% na escala da manchete; 77,9% em log |
| Parte não associada | "~9 lp, ≈ 10% de renda" | 16,2% de renda média (PPML); 9,9% (log) |
| Território no hiato | 20,4% (log, Shapley) | 10,1% (PPML, Shapley) |
| Robustez a omitidas | Oster/C-H com mediadoras (D1.4): "não robusta" | sem teste válido para a sobra; hiato bruto: RV 22,6%, δ < 0 |
| E3, 9º LP (DP) | + INSE do aluno 0,286; "H2 refutada" | + INSE da escola 0,207; não distinguível de metade |
| I1 | "confirmada no Brasil, refutada nas UFs" | refutada pelo critério |
| H3.4 × inventário | não validado | bens duráveis 1,63 × moradia 2,03 |
| D4.4 | um D (setor) | três escalas: 0,179 / 0,076 / 0,065 |
| Células publicáveis | 883.099 | 809.946 (saem 72.519 por n_kish e 634 só pelo CV) |
| Passada A, Indígena/Amarela × UF | 24 aprovadas, 9 com n_kish < 30 | 15 aprovadas (exploratório; fora de tabela publicada) |

## Testes de aceitação (FASE_3)

| Critério | Situação |
|---|---|
| E0 do D1 fecha com ln(razão de médias), tol. 1e-6 | **passou** (máx. 2e-16) |
| D8 separa mediadoras de pré-tratamento; nenhuma ficha usa "controle de confusão" para mediadora | **passou** (tabela no adendo 10B do D8; busca textual) |
| Nenhuma célula publicada com n_kish < 30 | **passou na tabela; falta no gráfico:** 0 publicáveis com n_kish < 30, mas os gráficos não filtram `publicavel` (Desvio 31, Fase 8) |
| I1 diz "refutada" quando o critério falha | **passou** (§10 corrigida e adendo 10B) |
| Ficha do E3 contém a especificação com contexto da escola | **passou** (adendo 10B) |

Régua (02_REGUA): decomposição — PPML e log-OLS lado a lado, Oster/C-H só com pré-tratamento, mediadoras tratadas
como tais, E3 com INSE médio, "associado" — **atendida nas fichas**; robustez — I1 com critério honesto, D4.4 em 3
escalas, H3.4 com INVENTARIO — **atendida**. Textos públicos só na Fase 8.

Suíte: 253 passed. Verificação independente: 180 de 183 (3 falhas registradas e substituídas,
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
