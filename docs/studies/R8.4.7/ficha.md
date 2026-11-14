# Ficha de pesquisa — `R8.4.7` · G1: sensibilidade (leave-one-out, limiar, pesos)

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.7` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.7) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Escolher a rodada com o resultado preferido como principal.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
