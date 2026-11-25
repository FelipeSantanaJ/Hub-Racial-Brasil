# Ficha de pesquisa — `R8.2.6` · Nivelamento por baixo na janela 2020T3→2021T4

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.6` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.6) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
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

**Nivelamento por baixo: a regra passa.** Média real: Branca −16,3% (IC −20,3 a −12,2), Negra −9,2% (IC −11,2 a −7,2); diferença −7,1 (IC −11,4 a −2,9). Shapley: M_B 30,2 p.p.; M_N −16,4 p.p. [VERIFICADO: SQL; reproduz a Passada A]

| Quantil | H 2020T3 | H 2021T4 | Queda | Δ% Branca | Δ% Negra |
|---|---|---|---|---|---|
| P10 | 98,4 | 66,1 | 32,3 (IC 5,1 a 59,6) | −12,5 | 4,5 |
| P25 | 18,0 | 10,0 | 8,0 (IC 5,5 a 10,4) | −16,2 | −10,1 |
| P50 | 55,2 | 42,4 | 12,8 (IC 3,6 a 21,9) | −14,1 | −6,4 |
| P75 | 51,9 | 52,4 | −0,4 (IC −5,6 a 4,7) | −11,1 | −11,4 |
| P90 | 97,8 | 82,0 | 15,7 (IC −4,4 a 35,8) | −12,9 | −5,4 |
| P99 | 141,3 | 95,7 | 45,7 (IC 5,9 a 85,5) | −26,6 | −9,4 |

H3 refutada: a queda não fica só no topo. Quantis têm heaping em valores redondos.

Fluxos (% da origem, 2020T3–2021T3); H4 passa pela regra, **mas estão contaminados pelo regime de respostas repetidas (Desvio 23): não usar como fluxo real**:

| Fluxo | Branca | Negra | N − B |
|---|---|---|---|
| P1 → fora de P1 | 4,02 | 6,00 | 1,98 |
| fora de P1 → P1 | 6,16 | 8,01 | 1,85 |
| ocupado → desocupado | 1,68 | 2,61 | 0,93 |
| sem carteira → com carteira | 4,65 | 4,48 | −0,17 |
| com carteira → sem carteira/conta própria/desocupado | 2,87 | 3,68 | 0,81 |

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- De 2020T3 a 2021T4, a renda média real caiu 16,3% entre pessoas brancas e 9,2% entre pessoas negras: o hiato diminuiu com queda de renda dos dois grupos. 2020T3 tem renda inflada por composição.

## 12. Afirmações proibidas

- "Os brancos perderam renda e os negros ganharam" sem o estimando.
- Falar em "melhora" quando a renda dos dois grupos caiu.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
