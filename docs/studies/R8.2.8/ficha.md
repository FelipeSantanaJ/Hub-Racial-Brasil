# Ficha de pesquisa — `R8.2.8` · Universo VD4016 > 0: grade de sensibilidade, Manski e imputação

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.8` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.8; reabre `S1.3`) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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
- **Hot-deck:** doador sorteado na célula raça × sexo × idade × instrução × UF (colapso como em R8.2.0), 20 imputações (seed fixa); regra de Rubin *(a confirmar: Rubin 1987)*. Em (B), renda 0 é uma variante.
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

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar)*

## 12. Afirmações proibidas

- "Se todos trabalhassem, o hiato seria X" (imputação é suposição).
- "A exclusão não importa" a partir de um único ponto da grade.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
