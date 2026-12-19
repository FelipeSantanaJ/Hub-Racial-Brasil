# Ficha de pesquisa — `R8.2.8` · Universo VD4016 > 0: grade de sensibilidade, Manski e imputação

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.8` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.8; reabre `S1.3`) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. **Não é cego:** conheço a S1.3 (seleção positiva com teto = média e piso = P10) e os limites já publicados.

## 1. Pergunta

Os limites da S1.3 sobrevivem quando se varrem os dois parâmetros arbitrários (teto, piso), com Manski e com uma imputação declarada como suposição?

## 2. Tipo

`C`. Identificação parcial; a imputação é **suposição**, não estimativa da renda de quem não trabalha.

## 3. Estimando

θ_g e hiato conforme a S1.3 (seção 3), nas janelas de 2012 e 2025T3–2026T2, Branca × Negra (total, homens, mulheres) e Branca × Indígena.

## 4. População

Duas: **(A)** ocupados sem renda em P1 (excluídos só por R8.2.1); **(B)** todos os 18+ (como a S1.3).

## 5. Método

- **Grade:** teto ∈ {P50, média, P75, P90 do grupo}; piso ∈ {0, P5, P10, P25 do grupo}, com piso ≤ teto.
- **Manski:** suporte [0, y_max], y_max ∈ {P95, P99, P99,9 nacional em P1}.
- **Hot-deck:** doador sorteado na célula raça × sexo × idade × instrução × UF (colapso como em R8.2.0), 20 imputações (seed fixa); regra de Rubin (Rubin 1987, *Multiple Imputation for Nonresponse in Surveys*, Wiley). Em (B), renda 0 é uma variante.
- **Decisão:** a afirmação "o hiato existe para além do recorte" **falha** em um ponto da grade se o limite inferior do hiato for ≤ 0 em uma comparação Branca × Negra. Reporta-se o **ponto de ruptura** (o par menos extremo em que falha) e a fração da grade em que falha. "Robusta" só se falhar em 0 pontos da grade com teto ≥ média.
- **Incerteza:** Rao-Wu, 200 réplicas; IC de Imbens–Manski como na S1.3 (`bloco_s`).
- **Família FDR:** não se aplica (limites).
- **EMD:** não se aplica.
- **Supressão:** Indígena com n < 30 em janela.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | V2007, V2009, V2010, VD3004, VD4002, VD4009, VD4016, UF, UPA, Estrato, V1028, deflator | 2012; 2025T3–2026T2 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Robusta** | limite inferior > 0 em todos os pontos com teto ≥ média |
| H2 | **Depende dos parâmetros** | falha em algum ponto com teto ≥ média |
| H3 | **Sem suposição, nada se sabe** | Manski com zero no limite (já esperado pela S1.3) |
| H4 | **Imputação perto de P1** | hot-deck (A) com |Δ H| < 1 p.p. contra P1 |

## 8. O que refutaria

H1, por H2 e vice-versa. H3, se Manski tiver limite inferior > 0. H4, se |Δ H| ≥ 1 p.p.

## 9. Armadilhas

- Em (B), não ocupados incluem estudantes e aposentados; renda potencial não é conceito observado.
- Hot-deck supõe seleção ignorável dentro da célula (forte) e não diz quem não trabalharia.
- Limites são sobre a renda potencial; não medem discriminação nem sua ausência.

## 10. Resultados

**H1 refutada na população B: a afirmação depende dos parâmetros.** Em A (só ocupados elegíveis), 0 falhas em 128 pontos. Em B (todos os 18+), há 24 falhas Branca × Negra com teto ≥ média: mulheres, inclusive com teto na média e piso 0 ou P5; total, com teto no P90. Homens: nenhuma. Suposição, não medida. [limites não verificados por segundo caminho]

| Janela | Pop. | Comparação | Falhas/pontos | Faixa do limite |
|---|---|---|---|---|
| 2012 | A | Branca × Indígena | 0/16 | 61,6 a 64,5 |
| 2012 | A | Branca × Negra (homens) | 0/16 | 80,0 a 83,6 |
| 2012 | A | Branca × Negra (mulheres) | 0/16 | 67,4 a 69,1 |
| 2012 | A | Branca × Negra (total) | 0/16 | 73,6 a 76,4 |
| 2012 | B | Branca × Indígena | 5/16 | −31,4 a 306,3 |
| 2012 | B | Branca × Negra (homens) | 0/16 | 12,5 a 215,1 |
| 2012 | B | Branca × Negra (mulheres) | 9/16 | −40,5 a 461,4 |
| 2012 | B | Branca × Negra (total) | 4/16 | −20,5 a 319,9 |
| 2025T3–2026T2 | A | Branca × Indígena | 0/16 | 61,2 a 62,3 |
| 2025T3–2026T2 | A | Branca × Negra (homens) | 0/16 | 71,2 a 71,6 |
| 2025T3–2026T2 | A | Branca × Negra (mulheres) | 0/16 | 62,8 a 63,5 |
| 2025T3–2026T2 | A | Branca × Negra (total) | 0/16 | 66,5 a 67,0 |
| 2025T3–2026T2 | B | Branca × Indígena | 5/16 | −23,7 a 293,1 |
| 2025T3–2026T2 | B | Branca × Negra (homens) | 0/16 | 4,9 a 199,0 |
| 2025T3–2026T2 | B | Branca × Negra (mulheres) | 8/16 | −40,1 a 392,7 |
| 2025T3–2026T2 | B | Branca × Negra (total) | 4/16 | −21,3 a 292,9 |

Manski em B contém zero (H3 passa). Em A, limite inferior > 0 em todos os y_max. Hot-deck, Branca × Negra total (H4 passa em A e falha em B em 2025T3–2026T2):

| Janela | Pop. | H P1 | H hot-deck | Δ | Excluídos em zero |
|---|---|---|---|---|---|
| 2012 | A | 74,91 | 75,13 | 0,22 | 75,50 |
| 2012 | B | 74,91 | 75,87 | 0,96 | 82,20 |
| 2025T3–2026T2 | A | 66,75 | 66,73 | −0,03 | 66,72 |
| 2025T3–2026T2 | B | 66,75 | 69,11 | 2,36 | 72,50 |

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- Entre ocupados, o hiato quase não muda com a suposição sobre quem não tem `VD4016`. Na população adulta inteira, o sinal depende da suposição: com tetos altos para quem está fora do trabalho, o limite inferior fica negativo, sobretudo para mulheres. Imputação é suposição.

## 12. Afirmações proibidas

- "Se todos trabalhassem, o hiato seria X" (imputação é suposição).
- "A exclusão não importa" a partir de um único ponto da grade.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
