# IR1 — F2: renda anual da PNADC, validação (iii) e EMD

*11/12/2026 · branch `ir1/f0` · sem commit · nenhuma correção pelo IRPF aplicada ainda.*

## O que foi feito

- Desvios IR1-1 e IR1-2 aprovados e aplicados: `ir1_f1_validacao` aplica a validação (i) só a AC ≥ 2021 e marca
  2017–2020 como informativos; AC 2018 fora. Saída 0.
- `src/auditoria/ir1_f2_pnadc.py` (etapa 9 do `reproduzir`): renda anual por pessoa na 5ª visita, como na ficha §3
  e no relatório da SPE (trabalho × 13⅓ se formal, × 12 se não; aposentadoria × 13; seguro-desemprego × 5; demais
  fontes × 12). Valores nominais do AC: cada entrevista vai ao preço médio do ano pelo deflator trimestral do hub
  (o extrato anual não traz os deflatores do IBGE). 2020 e 2021 sem esse ajuste (sem trimestre no extrato).
- Conferência do extrato: `VD4052` (todas as fontes, do IBGE) = `VD4019` + fontes `V500xA2` em 88–90% das pessoas
  com `VD4052` preenchido (`ir1_f2_consistencia.csv`); o resto inclui benefícios em produto/tíquete que a soma não tem
  [INFERIDO pela definição do dicionário]. A F2 usa os componentes, porque cada fonte tem um fator anual diferente.

## Validação (iii): passa

M1 de 2023, adultos 18+, sem correção × Tabela 1 do relatório da SPE (linha PNADC). Tolerância de 1 p.p. (a mesma
que a ficha fixa para a validação ii; a ficha não dava número para a iii).

| Estrato | IR1 | SPE | Diferença (p.p.) |
|---|---|---|---|
| 50% mais pobres | 13,9 | 13,6 | +0,3 |
| 25% mais ricos | 66,0 | 65,9 | +0,1 |
| 10% mais ricos | 44,1 | 43,8 | +0,3 |
| 5% mais ricos | 31,6 | 31,2 | +0,4 |
| **1% mais rico** | **12,8** | **12,6** | **+0,2** |
| 0,5% mais rico | 8,4 | 8,2 | +0,2 |
| 0,1% mais rico | 3,0 | 2,9 | +0,1 |

## Hiato sem correção (base para a F3)

Hiato % = média Branca ÷ média Negra − 1. EP por Rao–Wu (500 réplicas). **Não é o estimando da decisão** (que é o Δ
entre corrigido e sem correção) e não se compara com o indicador do hub (outro conceito: renda anual, todas as fontes,
inclui quem não tem renda).

| AC | M1 (adultos, todas as fontes) | EP | M2 (ocupados, trabalho) | EP |
|---|---|---|---|---|
| 2017 | 93,8 | 4,3 | 81,1 | 4,3 |
| 2019 | 87,0 | 3,1 | 73,4 | 3,3 |
| 2022 | 72,2 | 2,2 | 64,1 | 2,5 |
| 2023 | 71,0 | 2,4 | 64,2 | 2,4 |
| 2024 | 70,9 | 2,5 | 65,6 | 2,8 |
| 2020 (sens.) | 81,2 | 3,5 | 74,3 | 4,0 |
| 2021 (sens.) | 82,3 | 3,0 | 72,0 | 3,3 |

## EMD (registrado na ficha, §5)

Com o hiato sem correção: EP da variação 2017→2024 de 4,9 p.p. (M1) e 5,1 p.p. (M2) → **EMD de 14 p.p. na
variação** e **12 p.p. no nível** (5%, poder 80%). Os limiares de decisão são 2 p.p. (nível) e 1 p.p. (variação).
O Δ da decisão é **pareado** (mesmas pessoas, com e sem correção), então o EP dele deve ser bem menor; ele só pode ser
calculado na F3, junto com o Δ.

## Decisão pedida

**Desvio IR1-3 (proposta).** Como o poder pode ser baixo, a ficha não diz o que fazer se o Δ for pequeno mas
impreciso. Proposta, fixada antes da F3: "a correção **não mexe**" só se o IC95% do Δ ficar inteiro dentro de
±2 p.p. (nível) ou ±1 p.p. (variação); se o Δ não passar no critério de "mexe" e o IC sair dessa faixa, o
resultado é **inconclusivo**. Hoje a regra trataria "não mexe" e "inconclusivo" igual.
- (a) **[recomendo]** aprovar;
- (b) manter a regra como está.

## Próximo

F3: correção de Blanchet, Flores e Morgan (implementação própria), validação (ii) contra a SPE (distribuição
corrigida de 2023), hiato corrigido em S0, S1, S2 e sensibilidades, com o Δ e o seu EP.
