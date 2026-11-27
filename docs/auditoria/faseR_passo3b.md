# Fase R — passo 3b do roteiro: segundo cálculo do D1 (Shapley) e do G1 (bootstrap)

Gerado por `python -m src.auditoria.faseR_passo3b` a partir de `faseR_d1_shapley.csv`,
`faseR_d1_shapley_domestico_dividido.csv` e `faseR_g1_boot.csv` (scripts `faseR_d1_shapley.py` e `faseR_g1_boot.py`).

## 1. D1 / R8.3.1 — Shapley por bloco (log-OLS e PPML)

Implementação independente: as 2⁸ regressões rodam sobre células (todos os regressores são discretos); log-OLS por
QR nas médias ponderadas, PPML por Newton nas somas. Mesma amostra (n = 898.720 e 875.899) e mesma convenção do Hub
para a colinearidade ("serviços domésticos" da atividade sai em todos os subconjuntos; o doméstico fica no vínculo).

- **Totais (E0 bruto e E8 completo) contra `r8_f3_d1_escalas.csv`:** diferença máxima 4,4e-11 lp em 16 coeficientes.
- **Blocos:** 64 de 64 contribuições (2 janelas × 2 escalas × 2 raças × 8 blocos) a até 0,5 EP do publicado; maior diferença 0,00 EP (Atividade (grupamento VD4010), 2012, PPML, Negra).

| Janela | Escala | Bloco (Negra) | % do bruto (2º cálculo) | % publicado |
|---|---|---|---|---|
| 2012 | log-OLS | Idade (faixas de 5 anos) | 1,7 | 1,7 |
| 2012 | log-OLS | Sexo | −1,2 | −1,2 |
| 2012 | log-OLS | Instrução (VD3004) | 23,8 | 23,8 |
| 2012 | log-OLS | Território (UF, urbano, tipo de área) | 21,3 | 21,3 |
| 2012 | log-OLS | Horas habituais (ln) | 1,7 | 1,7 |
| 2012 | log-OLS | Vínculo (posição, previdência) | 11,9 | 11,9 |
| 2012 | log-OLS | Ocupação (grupamento VD4011) | 15,7 | 15,7 |
| 2012 | log-OLS | Atividade (grupamento VD4010) | 3,2 | 3,2 |
| 2012 | PPML | Idade (faixas de 5 anos) | 3,2 | 3,2 |
| 2012 | PPML | Sexo | −1,0 | −1,0 |
| 2012 | PPML | Instrução (VD3004) | 27,4 | 27,4 |
| 2012 | PPML | Território (UF, urbano, tipo de área) | 8,8 | 8,8 |
| 2012 | PPML | Horas habituais (ln) | 0,8 | 0,8 |
| 2012 | PPML | Vínculo (posição, previdência) | 11,4 | 11,4 |
| 2012 | PPML | Ocupação (grupamento VD4011) | 18,0 | 18,0 |
| 2012 | PPML | Atividade (grupamento VD4010) | 3,1 | 3,1 |
| 2025T3-2026T2 | log-OLS | Idade (faixas de 5 anos) | 1,2 | 1,2 |
| 2025T3-2026T2 | log-OLS | Sexo | −0,8 | −0,8 |
| 2025T3-2026T2 | log-OLS | Instrução (VD3004) | 21,0 | 21,0 |
| 2025T3-2026T2 | log-OLS | Território (UF, urbano, tipo de área) | 20,4 | 20,4 |
| 2025T3-2026T2 | log-OLS | Horas habituais (ln) | 2,5 | 2,5 |
| 2025T3-2026T2 | log-OLS | Vínculo (posição, previdência) | 12,3 | 12,3 |
| 2025T3-2026T2 | log-OLS | Ocupação (grupamento VD4011) | 17,8 | 17,8 |
| 2025T3-2026T2 | log-OLS | Atividade (grupamento VD4010) | 3,6 | 3,6 |
| 2025T3-2026T2 | PPML | Idade (faixas de 5 anos) | 2,7 | 2,7 |
| 2025T3-2026T2 | PPML | Sexo | −0,8 | −0,8 |
| 2025T3-2026T2 | PPML | Instrução (VD3004) | 21,7 | 21,7 |
| 2025T3-2026T2 | PPML | Território (UF, urbano, tipo de área) | 10,1 | 10,1 |
| 2025T3-2026T2 | PPML | Horas habituais (ln) | 1,2 | 1,2 |
| 2025T3-2026T2 | PPML | Vínculo (posição, previdência) | 12,0 | 12,0 |
| 2025T3-2026T2 | PPML | Ocupação (grupamento VD4011) | 19,6 | 19,6 |
| 2025T3-2026T2 | PPML | Atividade (grupamento VD4010) | 4,1 | 4,1 |

**Sensibilidade à convenção do doméstico** (dummy na atividade, Negra, % do bruto):

| Janela | Escala | Bloco | Doméstico dividido | Convenção do Hub |
|---|---|---|---|---|
| 2012 | log-OLS | Vínculo (posição, previdência) | 11,5 | 11,9 |
| 2012 | log-OLS | Atividade (grupamento VD4010) | 4,3 | 3,2 |
| 2012 | PPML | Vínculo (posição, previdência) | 11,1 | 11,4 |
| 2012 | PPML | Atividade (grupamento VD4010) | 3,8 | 3,1 |
| 2025T3-2026T2 | log-OLS | Vínculo (posição, previdência) | 11,9 | 12,3 |
| 2025T3-2026T2 | log-OLS | Atividade (grupamento VD4010) | 4,4 | 3,6 |
| 2025T3-2026T2 | PPML | Vínculo (posição, previdência) | 11,8 | 12,0 |
| 2025T3-2026T2 | PPML | Atividade (grupamento VD4010) | 4,6 | 4,1 |

A convenção só desloca parte entre vínculo e atividade (até 1,1 p.p. do bruto); a soma dos blocos e a ordem dos 4 maiores são as mesmas nas 8 combinações de janela, escala e raça (abaixo deles, atividade pode trocar de posição com idade e horas, que somam poucos pontos).

## 2. G1 / R8.4.1 — bootstrap, CR1, EMD e limites (base média 2009–2011)

Reimplementado: estimador por Frisch–Waugh–Lovell com projeções alternadas, CR1 no regressor residualizado e
bootstrap estratificado por instituição com outra semente (999). Entrada compartilhada: o painel `painel_g1`.

| Contraste | θ (2º) | θ publicado | EP CR1 (2º / pub.) | EP bootstrap (2º / pub.) | Razão bootstrap |
|---|---|---|---|---|---|
| θ Y1 2013–2015 | 7,29 | 7,29 | 3,28 / 3,28 | 3,19 / 3,17 | 1,01 |
| θ Y1 2016–2019 | 4,89 | 4,89 | 3,19 / 3,19 | 3,14 / 3,00 | 1,05 |
| θ Y1 2020–2023 | −2,66 | −2,66 | 2,93 / 2,93 | 2,89 / 2,83 | 1,02 |
| θ Y1b 2013–2015 | 1,37 | 1,37 | 9,56 / 9,56 | 9,25 / 8,62 | 1,07 |
| θ Y1b 2016–2019 | −3,44 | −3,44 | 7,99 / 7,99 | 7,73 / 7,28 | 1,06 |
| θ Y1b 2020–2023 | −8,80 | −8,80 | 8,41 / 8,41 | 8,18 / 7,64 | 1,07 |
| θ Y1c 2013–2015 | 7,80 | 7,80 | 5,19 / 5,19 | 5,11 / 4,94 | 1,03 |
| θ Y1c 2016–2019 | 14,63 | 14,63 | 5,22 / 5,22 | 5,10 / 5,05 | 1,01 |
| θ Y1c 2020–2023 | 3,74 | 3,74 | 6,00 / 6,00 | 5,81 / 6,06 | 0,96 |

- θ e CR1: idênticos nos 9 contrastes. Bootstrap: 9 de 9 em ±10% (razões 0,96 a 1,07); o EP adotado é max(CR1, bootstrap) e o CR1 domina em todos, então EMD e limites não mudam.
- Covariância conjunta (curva de poder): DP Y1b 7,73 × 7,28; DP Y1c 5,10 × 5,05; correlação −0,30 × −0,25. A curva de poder usa a covariância só na forma; os EPs da regra são os publicados [INFERIDO: a diferença de correlação não muda as conclusões A/B/C].
- EMD 2016–2019: Y1 8,9, Y1c 14,6, Y1b 22,4 p.p. (README: "cerca de 9 p.p." e "15 a 22") [VERIFICADO].
- "−19 a +25" do README = união dos IC95% de Y1b e Y1c: −19,1 a 24,9 [VERIFICADO]. Não é o intervalo de Imbens–Manski, que é mais estreito (−16,6 a 23,2); o README usa a forma conservadora.

## 3. O que segue com uma implementação só

- EPs do Shapley (os publicados vêm da função de influência do Hub; aqui só os pontos foram refeitos).
- Limites LI/LS da C1 por cenário (Rao–Wu da R8.2.0); o EP do ponto foi conferido no passo 3A.
- Tendência (B1/R8.1.3): validada pelo Monte Carlo da Fase 1.
