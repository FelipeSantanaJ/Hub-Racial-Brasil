# Ficha de pesquisa — `R8.2.6` · Nivelamento por baixo na janela 2020T3→2021T4

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.6` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.6) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Conheço −16% (brancos) e −9% (negros) da Passada A.

## 1. Pergunta

Quem perdeu renda na janela? Em que parte da distribuição o hiato cai, e os fluxos de ocupação por raça diferem?

## 2. Tipo

`C`. A reconstrução de "quem perdeu" é entre distribuições, sem acompanhar a mesma pessoa, salvo nos fluxos.

## 3. Estimando

- Variação real % da média, por raça; **Shapley** da queda de H: parcela de Δ M_B e de Δ M_N (média das duas ordens).
- q_B/q_N − 1 e diferença de ln em P10, P25, P50, P75, P90, P99, em 2020T3 e 2021T4.
- Fluxos por raça em pares consecutivos: P1→fora, fora→P1, ocupado→desocupado, formal→informal.

## 4. População

P1; fluxos em 18+. Branca × Negra.

## 5. Método

- **Incerteza:** Rao-Wu, 500 réplicas (quantis com `pnadc_core.quantil_ponderado`); fluxos com `variancia`.
- **Família FDR:** quantis (6) na mudança do hiato; fluxos (4) na diferença Negra − Branca.
- **Decisão:** "nivelamento por baixo" se Δ M_B < 0 com IC sem zero, |Δ% M_B| > |Δ% M_N| com IC da diferença sem zero e parcela de M_B ≥ 50%. "Concentrado no topo" se só P90/P99 tiverem q < 0,05 entre os 6.
- **EMD:** EP de H nos quantis altos ≈ 3–5 p.p. Mudanças no topo abaixo disso não são detectáveis.
- **Supressão:** n_kish < 30.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UPA, Estrato, V1028, V2009, V2010, VD4002, VD4009, VD4016, chaves de painel, deflator | 2020T3–2021T4 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Nivelamento por baixo** | a regra acima passa |
| H2 | **Melhora relativa dos negros** | M_N sobe ou parcela de M_N > 50% |
| H3 | **Concentrado no topo** | só P90/P99 mudam |
| H4 | **Fluxos diferentes** | diferença Negra − Branca com q < 0,05 |

## 8. O que refutaria

H1, se a regra falhar. H2, se M_N cair com IC sem zero e parcela de M_N ≤ 50%. H3, se os quantis baixos mudarem. H4, se nenhum fluxo passar.

## 9. Armadilhas

- A janela é escolhida depois de ver a queda; 2020T3 tem renda inflada por composição (saída de baixos salários), e parte da "perda" é reversão (ver R8.2.3).
- Heaping em quantis.
- O deflator usa o IPCA por área; é o mesmo para os grupos, salvo a diferença regional.

## 10. Resultados

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar)*

## 12. Afirmações proibidas

- "Os brancos perderam renda e os negros ganharam" sem o estimando.
- Falar em "melhora" quando a renda dos dois grupos caiu.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
