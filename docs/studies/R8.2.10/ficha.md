# Ficha de pesquisa — `R8.2.10` · Preta × Parda: o agrupamento "Negra" esconde algo?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.10` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.10) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Existe `a2_metricas_hiato_preta_parda`; não olhei a queda por grupo para escrever esta regra, mas conheço o deslocamento Branca→Preta nas coortes (Passada A).

## 1. Pergunta

A queda do hiato Branca × Negra é igual para Preta e Parda, e a mudança interna de composição de "Negra" (mais Preta) altera a leitura?

## 2. Tipo

`C`.

## 3. Estimando

H_Pr e H_Pa (Branca × Preta, Branca × Parda; razão de médias, P1); queda D_Pr, D_Pa de 2012T1 a 2026T2 e de 2020T3 a 2021T4; D_Pr − D_Pa. H_N contrafactual em 2026T2 com a participação de Preta dentro de Negra de 2012T1. Deriva líquida Preta↔Parda de R8.2.4.

## 4. População

P1; sensibilidade janelas anuais.

## 5. Método

- **Incerteza:** Rao-Wu 500 réplicas, com trimestres independentes.
- **Família FDR:** D_Pr, D_Pa, D_Pr − D_Pa, nas 2 janelas (6).
- **Decisão:** "o agrupamento esconde" se (a) D_Pr − D_Pa com q < 0,05 e |diferença| ≥ 2 p.p., **ou** (b) o contrafactual de composição interna mudar D_N em ≥ 1 p.p. Pode dar os dois resultados.
- **EMD:** [suposição antes de estimar] EP(H_Pr) ≈ 3–4 p.p. por trimestre; EP de D_Pr − D_Pa ≈ 4–5 p.p.; EMD ≈ 11–14 p.p. **Diferenças menores não são detectáveis nas janelas trimestrais;** as anuais reduzem o EP em ≈ 2×.
- **Supressão:** n_kish < 30.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | V1028, V2009, V2010, VD4002, VD4016, UPA, Estrato, deflator | 2012T1–2026T2 | `pnadc_extraido_v2` | público |
| R8.2.4 | deriva Preta↔Parda | | saída | |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Quedas diferentes** | D_Pr ≠ D_Pa |
| H2 | **Composição interna importa** | contrafactual ≥ 1 p.p. |
| H3 | **Agrupamento neutro** | nem (a) nem (b) |

## 8. O que refutaria

H1, se (a) falhar. H2, se (b) falhar. H3, se (a) ou (b) passar. Sem poder para (a), o resultado diz "não detectado".

## 9. Armadilhas

- Deriva Preta↔Parda pode ser mudança de identificação, ruído ou seleção.
- H_Pr tem mais ruído por n menor.
- Contrafactual fixa participações, não pessoas.

## 10. Resultados

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar)*

## 12. Afirmações proibidas

- "Pretos e pardos têm o mesmo hiato" a partir de uma diferença não detectada.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
