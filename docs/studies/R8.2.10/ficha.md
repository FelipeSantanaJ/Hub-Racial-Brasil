# Ficha de pesquisa — `R8.2.10` · Preta × Parda: o agrupamento "Negra" esconde algo?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.10` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.10) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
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

**O agrupamento esconde algo: a regra (a) passa.** De 2012T1 a 2026T2, H Preta 73,8 → 74,0; H Parda 74,3 → 63,6. D_Preta − D_Parda q = 0,004. [VERIFICADO: H por SQL] H1 passa; H2 falha (efeito de composição interna < 1 p.p.); H3 refutada.

| Janela | D Preta | D Parda | Diferença | Composição interna em D_Negra |
|---|---|---|---|---|
| trimestres da manchete | −0,2 | 10,7 | −10,9 (IC −17,9 a −4,0) | −0,37 |
| janela da queda | 14,1 | 13,9 | 0,3 (IC −7,8 a 8,3) | −0,07 |
| janelas anuais | 2,7 | 9,6 | −7,0 (IC −12,3 a −1,6) | −0,43 |

Na queda de 2021, as duas caem igual; a diferença se forma fora dessa janela. % Preta em Negra sobe de 16,7 a 20,5: quem entra e sai de cada grupo mudou, então H Preta e H Parda não seguem as mesmas pessoas. A fronteira Branca–Parda é a de maior troca (R8.2.4). [INFERIDO]

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- A queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2). Entre pessoas pretas não foi detectada (−0,2 p.p.; IC −8,0 a 7,5). Os grupos mudaram de composição no período. <!-- lint-ok: frase aprovada em 13/11/2026 (registro); complemento da Fase R no adendo abaixo -->

> **Adendo Fase R (25/11/2026), aprovado pelo Felipe em 26/11/2026 ("aprovados").** No texto público, a frase vem com a janela da queda:
> "Na queda de 2021 (2020T3 a 2021T4), pessoas pretas e pardas caem quase igual (14,1 e 13,9 p.p.). De ponta a ponta
> (2012T1 a 2026T2), a queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2) e não foi detectada entre pessoas
> pretas (−0,2 p.p.; IC −8,0 a 7,5): a diferença se forma fora de 2021, e a composição dos dois grupos mudou no
> período." Motivo: publicar só a janela de maior contraste é seleção de janela (relatório da Fase R, problema 2).

## 12. Afirmações proibidas

- "Pretos e pardos têm o mesmo hiato" a partir de uma diferença não detectada.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
- 13/11/2026: "restante está aprovado" — frase pública passa a separar Preta e Parda (texto em `pendencias_textuais.md`).
