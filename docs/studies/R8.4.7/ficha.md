# Ficha de pesquisa — `R8.4.7` · G1: sensibilidade (leave-one-out, limiar, pesos)

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.7` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.7) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego:** o G1 publicou, na base 2012, Y1
> sem pesos +5,8 e limiar de 10% +7,5, com Y1b com IC contendo 0 em todas. Leave-one-out nunca foi feito.

## 1. Pergunta

A saída C3 da R8.4.1 muda ao tirar uma das 5 maiores instituições de cada grupo, ao trocar o limiar de "sem reserva"
ou ao tirar os pesos?

## 2. Tipo

Sensibilidade (exploratória, fora do FDR confirmatório).

## 3. Estimando

θ_pre(y, 2016–2019) da R8.4.1 para y ∈ {Y1, Y1b, Y1c}, com EP e IC pela regra da R8.4.1 (maior entre CR1 e
bootstrap), e a saída C3 (A/B/C) de cada rodada.

## 4. População

A da R8.4.1, com as variações:
- **(a) leave-one-out:** as 5 maiores tratadas e os 5 maiores controles por `QT_ING` de 2012, retiradas uma por vez
  (10 rodadas);
- **(b) limiar** de "sem reserva" em 5% (principal) e 10% (o grupo muda: refaz `painel_g1`);
- **(c) pesos:** com (principal) e sem;
- (b) × (c) cruzados: 4 combinações (uma é a principal).

## 5. Método

- Código da R8.4.1 com os filtros acima.
- **Regra:** a saída é **robusta** se for a da principal em todas as 13 rodadas (10 leave-one-out + 3 combinações
  não principais de limiar × pesos); senão a ficha lista quais rodadas a mudam e
  em que direção. A manchete não muda por sensibilidade (é a da R8.4.1); a fragilidade vai junto.
- Ao lado: amplitude de θ_pre(Y1) entre as rodadas.
- **Família de testes (FDR):** não se aplica (exploratória).
- **Verificação independente (regra 3):** pontos de cada rodada pela implementação `statsmodels` da R8.4.1 (1e-9).

## 6. Dados

Os do G1.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Saída estável** | mesma saída nas 13 rodadas |
| H2 | **Uma instituição grande decide** | saída muda em algum leave-one-out |

## 8. O que refutaria

H1 refutada se qualquer rodada mudar a saída.

## 9. Armadilhas

- O bootstrap em cada rodada usa a mesma semente; diferenças pequenas no EP são Monte Carlo.
- Tirar instituições grandes muda o peso relativo das demais (o estimando ponderado muda junto).

## 10. Resultados

Rodado em 14/11/2026 (código c478409; `src/auditoria/r8_f4_g1.py --so 47`; `docs/auditoria/r8_f4_g1_sensibilidade.csv`).
Base média 2009–2011, janela 2016–2019; EP = maior entre CR1 e bootstrap.

| Rodada | Instit. (tratadas) | Y1 | Y1b (LI95) | Y1c (LS95) | Saída |
|---|---|---|---|---|---|
| principal | 113 (73) | 4,89 | −3,44 (−19,10) | 14,63 (24,86) | C |
| sem tratada 572 | 112 (72) | 4,82 | −4,79 (−20,44) | 15,76 (26,04) | C |
| sem tratada 586 | 112 (72) | 4,20 | −4,66 (−20,34) | 15,04 (25,52) | C |
| sem tratada 569 | 112 (72) | 5,30 | −4,56 (−20,26) | 15,36 (25,80) | C |
| sem tratada 570 | 112 (72) | 4,63 | −3,18 (−18,99) | 14,10 (24,46) | C |
| sem tratada 588 | 112 (72) | 4,76 | −4,00 (−19,78) | 15,37 (25,70) | C |
| sem controle 55 | 112 (73) | 2,95 | −2,42 (−19,81) | 11,63 (20,80) | C |
| sem controle 56 | 112 (73) | 5,70 | −9,76 (−20,08) | 15,27 (25,97) | C |
| sem controle 3172 | 112 (73) | 4,42 | −2,48 (−19,01) | 14,08 (24,80) | C |
| sem controle 1036 | 112 (73) | 4,54 | −4,27 (−20,82) | 14,94 (25,55) | C |
| sem controle 550 | 112 (73) | 4,83 | −2,66 (−18,89) | 14,50 (25,07) | C |
| limiar 5%, sem pesos | 113 (73) | 3,43 | 3,93 (−7,20) | 12,38 (19,01) | C |
| limiar 10%, com pesos | 125 (80) | 3,21 | 0,88 (−14,00) | 9,48 (19,39) | C |
| limiar 10%, sem pesos | 125 (80) | 2,54 | 6,28 (−4,47) | 10,30 (16,55) | C |

- **H1 (saída estável): não refutada.** C nas 13 rodadas [VERIFICADO]. θ(Y1) vai de 2,54 a 5,70.
- O que mais move Y1 é tirar o controle 55 (−1,9 p.p.); sem pesos e com limiar de 10%, Y1 cai e Y1b sobe (o conjunto
  se estreita: sem pesos com limiar 10%, [6,3; 10,3] em ponto, LI95 de Y1b −4,5) — ainda C.

**Verificação:** pontos de cada rodada (Y1, Y1b, Y1c) pelo `statsmodels` (ver `verificacoes_fase4.md`).

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "A conclusão 'não identificado' não depende de nenhuma instituição grande, do limiar de 5% ou 10% nem dos pesos."

## 12. Afirmações proibidas

- Escolher a rodada com o resultado preferido como principal.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
