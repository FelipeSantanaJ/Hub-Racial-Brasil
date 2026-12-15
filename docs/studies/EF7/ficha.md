# Ficha de pesquisa — `EF7` · Da escola ao salário: quanto da trilha chega ao hiato de renda

| Campo | Valor |
|---|---|
| ID no plano | `EF7` (`docs/rumo8/FASE_5_trilha_educacional.md`; revê o D2) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço o D2 publicado (hiato por nível, quantis,
> sobrequalificação) e a R8.3.1 (PPML × log-OLS; instrução no top-3). Nenhum contrafactual por elo foi calculado.

## 1. Pergunta

Com o mesmo nível de instrução, a renda difere entre brancos e negros? E, numa contabilidade descritiva, quanto do hiato
de renda acompanha cada elo da trilha (EF1) — fundamental, médio, ingresso e conclusão do superior — e quanto fica dentro
do nível?

## 2. Tipo

`C`, contabilidade descritiva por reponderação. Não é decomposição causal: dar aos negros a distribuição de instrução dos
brancos não diz o que aconteceria com a renda deles (equilíbrio geral, qualidade, seleção). Instrução é mediadora
(regra 4).

## 3. Estimando

- **Escala (regra 5):** razão de médias aritméticas (M_B ÷ M_N − 1, em %; PPML) como principal e diferença de médias
  de ln (log-OLS) ao lado; nunca na mesma frase.
- **População:** P1 (ocupados com renda habitual do trabalho principal > 0), 25–64 anos, janela 2025T3–2026T2; 2016
  como segunda janela.
- **EF7.1 — D2 revisto:** hiato por nível de `VD3004` (7 níveis) nas duas escalas; quantis P10/P50/P90 no superior
  completo e no médio completo; sobrequalificação (D2.4) com a mesma definição. Sem "controle": idade, sexo e território
  só como reponderação descritiva ao lado.
- **EF7.2 — caminhos descritivos (sequencial):** contrafactuais por reponderação DFL da distribuição de instrução dos
  negros, elo a elo, na ordem do funil: C0 = observado; C1 = negros com a probabilidade de EF completo dos brancos
  (mesma idade); C2 = C1 + τ2 dos brancos; C3 = C2 + τ3; C4 = C3 + τ4 (= distribuição de instrução completa dos brancos,
  dentro de faixas de idade de 5 anos). Contribuição do elo k = hiato(C_{k−1}) − hiato(C_k). "Dentro do nível" =
  hiato(C4).
- **Sensibilidade:** Shapley sobre os 4 elos (24 ordens), porque a sequência depende da ordem.

## 4. População

P1, 25–64, Branca × Negra; Preta e Parda secundárias; Indígena fora da PNADC para renda (C5).

## 5. Método

- **Incerteza:** bootstrap de Rao–Wu (200 réplicas) reestimando os pesos DFL; linearização para os hiatos observados.
- **Regra (pré-fixada, nas duas escalas separadamente):**
  - **"A maior parte acompanha a trilha"** se [hiato(C0) − hiato(C4)] ÷ hiato(C0) ≥ 0,5 com IC excluindo 0,5;
  - **"A maior parte fica dentro do nível"** se a mesma razão ≤ 0,5 com IC excluindo 0,5;
  - senão **"comparáveis"**.
  - **Elo de maior contribuição** = o de maior parcela no Shapley, se o IC da diferença para o segundo excluir 0.
- **Família de testes (FDR):** {razão da trilha} × {PPML, log} × {2016, 2025–26} = 4, mais hiato por nível (7 × 2
  escalas, janela recente) = 18, BH.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** n_kish ≥ 30, CV ≤ 30% (célula raça × nível × faixa de idade).
- **Verificação independente:** hiato por nível (7 níveis, PPML) por `statsmodels` GLM Poisson com pesos (1e-9 ponto)
  contra a razão de médias direta em DuckDB SQL (1e-9); C4 (distribuição completa) contra a reponderação por células
  (frequências) em numpy (1e-9); contribuições somam o total (checagem).

## 6. Dados

PNAD Contínua trimestral v2: `VD3004`, `V2009`, `V2010`, `V2007`, `VD4016`, `VD4002`, `VD4011`, `V1028`, `Estrato`,
`UPA`; população P1 (`populacao.na_populacao_referencia`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A trilha acompanha a maior parte** do hiato de renda | razão ≥ 0,5 |
| H2 | **O hiato fica sobretudo dentro do nível** | razão ≤ 0,5 |
| H3 | **O superior é o elo de maior contribuição** (prêmio do diploma alto e diferença de τ3/τ4) | maior parcela Shapley em τ3 + τ4 |
| H4 | **Escala importa:** as conclusões H1/H2 diferem entre PPML e log (como na R8.3.1) | regras com saídas diferentes nas duas escalas |

## 8. O que refutaria

H1 refutada se a razão ≤ 0,5 (IC); H2 se ≥ 0,5 (IC); H3 se a maior parcela for τ1 ou τ2; H4 se as saídas coincidirem
nas duas escalas.

## 9. Armadilhas

- **Ordem dos elos** muda as contribuições (por isso Shapley).
- **Qualidade/curso/instituição** dentro do nível não observados (EF6, E3): "dentro do nível" não é "mesma educação".
- **Seleção em P1** (S0/S1.3): quem trabalha com renda difere por raça.
- **Corte repetido:** a instrução de 25–64 hoje reflete coortes antigas.
- **Escala** (regra 5).

## 10. Resultados

<!-- r8f5:ef7:inicio -->
Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `docs/auditoria/r8_f5_ef7_*.csv` (leituras L1–L11 na §13:
981f1d0; código e verificação commitados antes de rodar: 5694436). P1 da manchete, 25–64 anos, Branca × Negra;
731.991 pessoas-trimestre em 2025T3–2026T2 (25.430 UPAs) e 754.873 em 2016;
nenhuma sem `VD3004`. PPML = M_B ÷ M_N − 1 (%, razão de médias aritméticas); log = L̄_B − L̄_N (lp). As duas escalas
nunca na mesma frase.

**A. EF7.1 — hiato bruto por nível (Negra; IC 95% linearizado, Estrato/UPA).** "Reponderado" = negros com a
distribuição de faixa × sexo × grande região dos brancos **dentro do nível** (descritivo, não "controle"; nenhuma
célula fora do suporte).

| Nível (VD3004) | PPML 2025–26 (%) | log 2025–26 (lp) | PPML 2016 (%) | log 2016 (lp) | Reponderado PPML 2025–26 | Reponderado log 2025–26 |
|---|---|---|---|---|---|---|
| Todos (C0) | 67,6 [64,5; 70,8] | 0,446 [0,433; 0,459] | 77,3 [71,3; 83,3] | 0,494 [0,475; 0,514] | — | — |
| Sem instrução | 49,3 [38,5; 60,0] | 0,367 [0,307; 0,427] | 49,9 [40,6; 59,1] | 0,327 [0,283; 0,371] | 29,9 (EP 4,7) | 0,188 (EP 0,028) |
| Fundamental incompleto | 30,5 [27,5; 33,5] | 0,265 [0,248; 0,282] | 32,8 [30,7; 34,9] | 0,294 [0,282; 0,307] | 16,1 (EP 1,4) | 0,109 (EP 0,008) |
| Fundamental completo | 31,7 [17,5; 45,9] | 0,226 [0,200; 0,252] | 27,7 [25,0; 30,4] | 0,238 [0,221; 0,254] | 17,3 (EP 6,5) | 0,075 (EP 0,012) |
| Médio incompleto | 23,6 [13,8; 33,3] | 0,246 [0,219; 0,272] | 29,3 [25,5; 33,1] | 0,244 [0,220; 0,269] | 13,3 (EP 4,0) | 0,118 (EP 0,012) |
| Médio completo | 27,8 [25,5; 30,0] | 0,222 [0,209; 0,234] | 30,1 [27,4; 32,8] | 0,246 [0,233; 0,259] | 18,0 (EP 1,0) | 0,117 (EP 0,006) |
| Superior incompleto | 25,5 [20,6; 30,3] | 0,203 [0,176; 0,230] | 34,3 [27,0; 41,6] | 0,263 [0,224; 0,302] | 18,1 (EP 2,3) | 0,118 (EP 0,014) |
| Superior completo | 43,0 [39,4; 46,6] | 0,313 [0,295; 0,331] | 46,0 [39,1; 52,8] | 0,335 [0,305; 0,365] | 38,0 (EP 1,8) | 0,263 (EP 0,009) |

Todos os níveis passam a supressão (n_kish ≥ 1.267; CV ≤
15,9%).

Quantis da renda dentro do nível (Rao–Wu 200; IC percentil). Os valores redondos (R$ 1.000, 2.500, 4.000) são
amontoamento de declaração (heaping): IC estreito nesses pontos não é precisão.

| Janela | Nível | Quantil | Q Branca (R$) | Q Negra (R$) | Q_B ÷ Q_N − 1 (%) | ln Q_B − ln Q_N |
|---|---|---|---|---|---|---|
| 2025T3–2026T2 | Superior completo | P10 | 2059 | 1631 | 26,2 [24,6; 27,4] | 0,233 [0,220; 0,243] |
| 2025T3–2026T2 | Superior completo | P50 | 5140 | 4000 | 28,5 [27,5; 30,3] | 0,251 [0,243; 0,265] |
| 2025T3–2026T2 | Superior completo | P90 | 15608 | 10405 | 50,0 [48,6; 56,1] | 0,405 [0,396; 0,445] |
| 2025T3–2026T2 | Médio completo | P10 | 1551 | 1000 | 55,1 [52,2; 55,6] | 0,439 [0,420; 0,442] |
| 2025T3–2026T2 | Médio completo | P50 | 2500 | 2036 | 22,8 [22,6; 25,0] | 0,205 [0,204; 0,223] |
| 2025T3–2026T2 | Médio completo | P90 | 5201 | 4162 | 25,0 [23,9; 25,2] | 0,223 [0,214; 0,225] |
| 2016 | Superior completo | P10 | 2040 | 1593 | 28,0 [24,3; 31,1] | 0,247 [0,217; 0,271] |
| 2016 | Superior completo | P50 | 5011 | 3956 | 26,7 [25,3; 31,9] | 0,236 [0,225; 0,277] |
| 2016 | Superior completo | P90 | 16483 | 11000 | 49,8 [43,9; 66,7] | 0,404 [0,364; 0,511] |
| 2016 | Médio completo | P10 | 1404 | 1083 | 29,7 [25,4; 39,2] | 0,260 [0,226; 0,331] |
| 2016 | Médio completo | P50 | 2437 | 1924 | 26,6 [24,8; 27,3] | 0,236 [0,222; 0,241] |
| 2016 | Médio completo | P90 | 5640 | 4295 | 31,3 [25,0; 35,7] | 0,272 [0,223; 0,305] |

Sobrequalificação de diplomados (superior completo, `VD4011`; D2.4):

| Janela | Definição | % Branca | % Negra | Negra − Branca bruta (p.p.) | Reponderada (p.p.) |
|---|---|---|---|---|---|
| 2025T3–2026T2 | principal: grupos 04–09 | 24,7 | 31,0 | 6,3 (EP 0,4) | 6,8 (EP 0,5) |
| 2025T3–2026T2 | antiga: só grupo 09 | 1,0 | 2,0 | 1,1 (EP 0,1) | 1,3 (EP 0,1) |
| 2025T3–2026T2 | estrita: grupos 03–09 | 37,5 | 44,4 | 6,9 (EP 0,5) | 7,7 (EP 0,5) |
| 2016 | principal: grupos 04–09 | 20,7 | 26,2 | 5,5 (EP 0,5) | 6,8 (EP 0,6) |
| 2016 | antiga: só grupo 09 | 0,9 | 1,6 | 0,8 (EP 0,1) | 0,7 (EP 0,1) |
| 2016 | estrita: grupos 03–09 | 33,5 | 39,2 | 5,6 (EP 0,6) | 7,6 (EP 0,7) |

**B. EF7.2 — caminhos descritivos (DFL elo a elo; IC de Rao–Wu 200, L7).** h(C0) = hiato observado; h(C4) = hiato
com a distribuição de instrução dos brancos em cada faixa de idade ("dentro do nível"); R = [h(C0) − h(C4)] ÷ h(C0).
Parcelas = Shapley ÷ [h(C0) − h(C4)], em % (τ1 EF / τ2 EM | EF / τ3 ingresso | EM / τ4 conclusão | ingresso). R′ =
sensibilidade "só transições" (L4).

| Grupo | Janela | Escala | h(C0) | h(C4) | R [IC] | Classe (§5) | Parcelas τ1/τ2/τ3/τ4 (%) | Elo de maior contribuição | H3 | R′ |
|---|---|---|---|---|---|---|---|---|---|---|
| Negra | 2025T3–2026T2 | PPML | 67,6 | 35,9 | 0,469 [0,455; 0,484] | A maior parte fica dentro do nível | 30 / 14 / 51 / 6 | τ3 | não refutada | 0,469 |
| Negra | 2025T3–2026T2 | log | 0,446 | 0,256 | 0,427 [0,418; 0,437] | A maior parte fica dentro do nível | 38 / 15 / 43 / 5 | τ3 | não refutada | 0,425 |
| Negra | 2016 | PPML | 77,3 | 36,8 | 0,524 [0,505; 0,543] | A maior parte acompanha a trilha | 42 / 14 / 38 / 6 | τ1 | refutada | 0,521 |
| Negra | 2016 | log | 0,494 | 0,269 | 0,455 [0,443; 0,466] | A maior parte fica dentro do nível | 54 / 13 / 29 / 4 | τ1 | refutada | 0,444 |
| Preta | 2025T3–2026T2 | PPML | 75,2 | 43,7 | 0,419 [0,395; 0,442] | A maior parte fica dentro do nível | 28 / 11 / 53 / 8 | τ3 | não refutada | 0,418 |
| Preta | 2025T3–2026T2 | log | 0,458 | 0,276 | 0,398 [0,381; 0,415] | A maior parte fica dentro do nível | 36 / 13 / 45 / 6 | τ3 | não refutada | 0,395 |
| Preta | 2016 | PPML | 80,8 | 43,4 | 0,463 [0,433; 0,494] | A maior parte fica dentro do nível | 39 / 14 / 41 / 6 | não identificado | refutada (pelo grupo) | 0,460 |
| Preta | 2016 | log | 0,470 | 0,269 | 0,427 [0,406; 0,448] | A maior parte fica dentro do nível | 49 / 13 / 32 / 5 | τ1 | refutada | 0,417 |
| Parda | 2025T3–2026T2 | PPML | 65,7 | 34,0 | 0,482 [0,466; 0,498] | A maior parte fica dentro do nível | 30 / 14 / 50 / 6 | τ3 | não refutada | 0,481 |
| Parda | 2025T3–2026T2 | log | 0,443 | 0,250 | 0,435 [0,424; 0,446] | A maior parte fica dentro do nível | 38 / 15 / 42 / 4 | τ3 | não refutada | 0,432 |
| Parda | 2016 | PPML | 76,6 | 35,6 | 0,536 [0,516; 0,555] | A maior parte acompanha a trilha | 43 / 14 / 38 / 5 | τ1 | refutada | 0,532 |
| Parda | 2016 | log | 0,499 | 0,270 | 0,460 [0,448; 0,472] | A maior parte fica dentro do nível | 54 / 13 / 28 / 4 | τ1 | refutada | 0,449 |

Negra, contribuições absolutas (mesma unidade de h):

| Janela | Escala | Sequencial τ1/τ2/τ3/τ4 | Shapley τ1/τ2/τ3/τ4 | Maior − segundo (Shapley) | (τ3 + τ4) − (τ1 + τ2) |
|---|---|---|---|---|---|
| 2025T3–2026T2 | PPML | 9,3 / 4,1 / 16,2 / 2,1 | 9,4 / 4,3 / 16,1 / 1,9 | 6,7 (EP 0,4) | 4,3 (EP 0,4) |
| 2025T3–2026T2 | log | 0,065 / 0,026 / 0,088 / 0,012 | 0,072 / 0,028 / 0,081 / 0,009 | 0,009 (EP 0,002) | −0,010 (EP 0,002) |
| 2016 | PPML | 16,8 / 5,4 / 15,7 / 2,6 | 17,1 / 5,6 / 15,5 / 2,2 | 1,7 (EP 0,4) | −5,1 (EP 0,5) |
| 2016 | log | 0,109 / 0,028 / 0,074 / 0,013 | 0,120 / 0,030 / 0,065 / 0,009 | 0,055 (EP 0,002) | −0,076 (EP 0,003) |

Supressão (L6): células negras que falham 0 (Preta 2,
peso contrafactual 0,8%); nenhuma janela "frágil". Nenhuma célula vazia com
brancos presentes (L5); nenhuma réplica de Rao–Wu com valor indefinido. EP de Rao–Wu ÷ EP linearizado de R:
0,89 a 1,05.

**Regras da §5 e hipóteses (§7–§8).**

- Janela principal: R = 0,469 [0,455; 0,484] (PPML) e 0,427
  [0,418; 0,437] (log) → **"A maior parte fica dentro do nível" nas duas escalas**. **H1 refutada; H2 não
  refutada.** **H4 refutada** (mesma classe nas duas escalas).
- 2016 (mesma regra, ao lado): PPML 0,524 [0,505; 0,543] → "A maior parte acompanha a trilha";
  log 0,455 → "A maior parte fica dentro do nível". Em 2016 as escalas discordam.
- Elo de maior contribuição, janela principal: **τ3** nas duas escalas → **H3
  não refutada**. Em log, porém, a soma τ3 + τ4 é menor que τ1 + τ2
  (−0,010, EP 0,002): o maior elo único é o
  ingresso, mas a educação básica junta pesa mais nessa escala. Em 2016 o maior elo é τ1 (H3 refutada nessa janela).
- [INFERIDO] De 2016 para 2025–26, a parte "dentro do nível" quase não muda (h(C4) 36,8% →
  35,9%); o que cai é a parte associada ao EF (τ1, 17,1 →
  9,4 p.p. no Shapley). Corte repetido: isso mistura coortes (§9).
- R′ ≈ R em todas as linhas: atribuir as repartições s1/s2 aos elos (L4) não muda a leitura.

**FDR (BH 5%, 18 testes, L9):** 18 de 18 rejeitam (maior q 1,3e−02);
nenhuma classe depende de teste não rejeitado. **EMD** (2,80 × EP): R 0,021 (PPML) e
0,014 (log); hiato do superior completo 5,1% (PPML).

**Verificação (regra 3):** 61 de 61 dentro da tolerância (maior diferença pontual
3,4e−13; somas 3,6e−15;
EP relativo 2,5e−09): hiato PPML por nível em DuckDB SQL e por GLM
Poisson do statsmodels; hiato log por nível em SQL; h(C4) por reponderação linha a linha; somas sequencial e Shapley;
âncora 2026T2 18+ = R8.3.1 (65,66%); EP de h(C0) log por influência linha a linha; % sobrequalificado em SQL. Sem
segundo cálculo: Shapley e sequencial por elo (só a soma), EPs de Rao–Wu, quantis, reponderados por faixa × sexo ×
região, Preta e Parda.
<!-- r8f5:ef7:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef7:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF7 aprovada"; ver seção 14). Texto público só na Fase 8.

- Trilha × dentro do nível (PPML): "Entre ocupados de 25 a 64 anos com renda (2025T3–2026T2), a renda média dos
  brancos é 68% maior que a dos negros. Numa conta descritiva que dá aos negros, em cada idade, a
  distribuição de instrução dos brancos, a diferença cai para 36%: cerca de
  47% do hiato acompanha a diferença de instrução e cerca de 53%
  fica entre pessoas do mesmo nível." Não é "o que aconteceria se". [VERIFICADO]
- Mesma leitura em log, em frase separada: "Na média do logaritmo da renda, a parte que acompanha a instrução é cerca de
  43%." [VERIFICADO]
- Elo: "Na trilha, o ingresso no superior (entre quem terminou o médio) é o elo com a maior parcela associada ao hiato de
  renda (cerca de 51% da parte associada à instrução, PPML), seguido
  da conclusão do fundamental." Em log, dizer junto que a educação básica (τ1 + τ2) soma mais que o superior (τ3 + τ4).
  [VERIFICADO]
- Mesmo diploma: "Entre diplomados, a renda média dos brancos é 43% maior; nos níveis
  intermediários, de 24% a 32%.
  No topo dos diplomados, o percentil 90 da renda dos brancos é 50% maior que o dos negros." E: "31% dos diplomados negros trabalham em
  ocupações abaixo do nível do diploma, contra 25% dos brancos." [VERIFICADO]
- Tempo: "Em 2016 a conta dava cerca de metade (escala de médias); a parte entre pessoas do mesmo nível ficou parecida,
  e o que encolheu foi a parte associada ao fundamental." [INFERIDO; corte repetido]
- Proibido (§12): "explicado por"/"devido à escolaridade"; "se tivessem a escolaridade dos brancos ganhariam X"; chamar
  a parte dentro do nível de discriminação ou de ausência dela.
- Ponto de parada: dentro do nível, a PNADC não vê qualidade da escola, curso, instituição, rede de contatos nem o
  tratamento no mercado de trabalho; "dentro do nível" não é "mesma educação". Seria preciso ligar, por pessoa, a
  trajetória escolar (Censo Escolar/Censo Superior: escola, curso, IES) ao vínculo e salário (RAIS) — acesso restrito
  [a confirmar].
<!-- r8f5:ef7:s11:fim -->

## 12. Afirmações proibidas

- "Se negros tivessem a escolaridade dos brancos, ganhariam X" (contrafactual causal).
- "O hiato é explicado pela escolaridade" / "devido à escolaridade" (C6).
- "O hiato dentro do nível é discriminação" ou "não é".
- Misturar PPML e log na mesma frase.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum hiato, contrafactual, quantil ou % do EF7 calculado; já vistos: D2 publicado, R8.3.1 — inclusive o fechamento `r8_f3_d1_fechamento.csv`, 2026T2, 18+ —, EF1–EF6 aprovados). Ver L1–L11 abaixo. |

**Leituras fixadas em 20/11/2026 (antes de rodar):**

- **L1 · Universo.** PNADC trimestral v2 (`agregacoes_pnadc.PARQUET_GLOB`), janela principal 2025T3–2026T2 e janela
  2016 (2016T1–T4), 4 trimestres empilhados com `V1028` (a divisão por 4 não muda razões). P1 **da manchete**
  (`em_p1` e renda > 0, sem excluir horas; `r8_f3_ppml.micro_f3` + `p1_manchete`), renda = `VD4016` × deflator
  habitual (como na R8.3.1), 25–64 anos (`V2009`). Branca = `V2010` 1; Negra = 2 + 4; Preta e Parda secundárias
  (C0, C4, razão e Shapley ao lado; fora da regra e do FDR). `VD3004` ausente: fora, com contagem relatada.
- **L2 · Escalas.** PPML: h = M_B ÷ M_N − 1 (%), M = média aritmética ponderada da renda. Log: h = L̄_B − L̄_N (média
  ponderada de ln renda, lp). Razão da trilha, contribuições e Shapley calculados em cada escala separadamente; na PPML
  as contribuições são diferenças de h em p.p. do hiato percentual.
- **L3 · Faixas de idade.** 8 faixas de 5 anos (25–29 … 60–64); toda reponderação é dentro da faixa; a distribuição
  etária dos negros não muda.
- **L4 · Elos (árvore de VD3004).** Por raça e faixa: q1 = P(≥ 3), s1 = P(= 1 \| ≤ 2); q2 = P(≥ 5 \| ≥ 3),
  s2 = P(= 3 \| 3–4); q3 = P(≥ 6 \| ≥ 5); q4 = P(= 7 \| ≥ 6). p1 = (1−q1)s1, p2 = (1−q1)(1−s1), p3 = q1(1−q2)s2,
  p4 = q1(1−q2)(1−s2), p5 = q1q2(1−q3), p6 = q1q2q3(1−q4), p7 = q1q2q3q4. **Elo τ1 = (q1, s1); τ2 = (q2, s2); τ3 = q3;
  τ4 = q4.** Leitura necessária para que C4 seja a distribuição completa dos brancos, como diz a §3: a repartição
  "sem instrução × fundamental incompleto" vai com τ1 e "fundamental completo × médio incompleto" com τ2. Sensibilidade
  fora da regra: s1 e s2 sempre dos negros ("só transições"; C4′ ≠ distribuição dos brancos), C4′ e razão relatados.
  C_k (sequencial) = parâmetros dos brancos nos elos 1..k; Shapley = média das 24 ordens (16 subconjuntos).
- **L5 · DFL.** M_N(C) = Σ_a π_N(a) Σ_l p_C(l\|a) ȳ_N(a,l), π_N(a) = parcela do peso negro na faixa,
  ȳ_N(a,l) = média da renda (ou de ln) dos negros na célula; equivale a pesos w·p_C(l\|a) ÷ p_N(l\|a). Célula
  raça × nível × faixa com peso negro zero e p_C > 0: **paro e registro desvio** (não improviso).
- **L6 · Supressão.** EF7.1: hiato por nível só se as duas raças têm n_kish ≥ 30 e CV da média ≤ 30% no nível (o mesmo
  para quantis e sobrequalificação). EF7.2: as células raça × nível × faixa da reponderação não são publicadas; conto
  as que falham (n_kish < 30 ou CV > 30%) e a parcela do peso negro **contrafactual de C4** nelas; se > 5%, a razão da
  janela é marcada "frágil" (a classe não muda).
- **L7 · Incerteza.** Tudo é função de totais por UPA (W, Σw·y, Σw·ln y por raça × faixa × nível). EP linearizado
  pelo método delta (gradiente numérico por diferenças centrais, passo relativo 1e-6) com
  `variancia.variancia_linearizada` (Estrato/UPA; UPAs empilhadas nos 4 trimestres, como na R8.3.1). **Rao–Wu**: 200
  réplicas sobre os totais por UPA (n_h − 1 UPAs com reposição; estratos de UPA única num pseudoestrato, como no EF1),
  semente 20261120, mesmas réplicas para tudo; EP = raiz da média dos desvios quadráticos em torno da estimativa da
  amostra inteira; IC = ± 1,96 × EP. **A regra da §5 usa o IC de Rao–Wu**; o linearizado vai ao lado.
- **L8 · Regra.** R = [h(C0) − h(C4)] ÷ h(C0), por escala. Classe **principal na janela 2025T3–2026T2**; 2016 com a
  mesma regra, ao lado. H4: classes da janela principal diferentes entre PPML e log. **Elo de maior contribuição:**
  φ_k ÷ Σφ; o maior e o segundo fixados pelo ponto; "identificado" se o IC de φ_(1) − φ_(2) excluir 0, senão "não
  identificado". **H3:** "não refutada" se o elo identificado for τ3 ou τ4; "refutada" se for τ1 ou τ2; se não
  identificado, IC de (φ3 + φ4) − (φ1 + φ2): exclui 0 a favor do superior → "não refutada (pelo grupo)"; a favor da
  básica → "refutada (pelo grupo)"; senão "indeterminada". Decomposição sequencial (ordem do funil) ao lado.
- **L9 · FDR (18 testes, BH 5%).** 4 razões (2 escalas × 2 janelas), p bilateral contra 0,5 com EP de Rao–Wu; 14
  hiatos por nível (7 × 2 escalas, janela principal), p contra 0 com EP linearizado (PPML: ln(M_B/M_N); log: L̄_B −
  L̄_N). q publicado ao lado; classe que dependa de teste não rejeitado pelo BH é marcada.
- **L10 · EF7.1 (D2 revisto, sem controle).** (i) Hiato bruto por nível, duas escalas, duas janelas (2016 fora do
  FDR); ao lado, descritivo, os negros reponderados (DFL por células) à distribuição dos brancos em faixa (8) × sexo
  (2) × grande região (5) **dentro do nível**; célula com brancos e sem negros: massa branca fora, % relatado. (ii)
  Quantis P10/P50/P90 da renda no superior completo (7) e no **médio completo (só 5)**: Q_B ÷ Q_N − 1 (%) e ln Q_B −
  ln Q_N (mesma informação, as duas escritas); quantil ponderado `bloco_a._quantis`, Rao–Wu 200
  (`bloco_a.multiplicadores_rao_wu`, semente 20261120), EP e IC percentil; heaping dito. (iii) Sobrequalificação
  (D2.4): superior completo em P1 25–64, `VD4011` 04–09 (principal; 09 e 03–09 ao lado), % Branca, % Negra, diferença
  em p.p. bruta (linearizada) e reponderada como em (i). Só os 14 hiatos de (i) da janela principal entram no FDR.
- **L11 · Verificação (regra 3).** (i) Hiato PPML por nível (7 × 2 janelas): `statsmodels` GLM Poisson com
  `var_weights`, exp(β_Branca) − 1, contra razão de médias em DuckDB SQL direto do parquet (1e-9); (ii) hiato log por
  nível em SQL (1e-9); (iii) M_N(C4) e h(C4) nas duas escalas contra reponderação linha a linha w·p_B/p_N em numpy
  (1e-9); (iv) soma das contribuições sequenciais e do Shapley = h(C0) − h(C4) (1e-12); (v) **âncora:** o mesmo código
  com 18+ em 2026T2 reproduz `hiato_pct` = 65,66342923434101 de `r8_f3_d1_fechamento.csv` (1e-9); (vi) EP linearizado
  de h(C0) log contra a influência do WLS de `bloco_d` (outra implementação; 1e-6 relativa); (vii) % sobrequalificado
  (principal) por raça em SQL (1e-9).

## 14. Decisões do Felipe

- 20/11/2026: "seção 11 do EF7 aprovada" — §11 aprovada como redigida (f728ec8), incluindo a leitura L4
  (repartições s1/s2 com τ1/τ2) tal como fixada na §13.
