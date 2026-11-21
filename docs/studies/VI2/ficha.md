# Ficha de pesquisa — `VI2` · Homicídio de jovens 15–29 e a trilha educacional (ligação descritiva com EF5 R2)

| Campo | Valor |
|---|---|
| ID no plano | `VI2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Violência) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). A tarefa pede ligação com o EF5 R2 "com ressalva de que a
> ligação é descritiva". Nada aqui é causal nem de mecanismo. Depende de VI0 (`ESC`) e VI1.

## 1. Pergunta

Entre jovens de 15 a 29 anos, a razão Negra ÷ Branca da taxa de homicídio continua acima de 1 dentro do mesmo nível de
escolaridade, e como ela se alinha, por UF, ao mapa do funil escolar (EF5 R2, EF8)?

## 2. Tipo

`D`. Ligação descritiva; escolaridade é mediadora e também pode ser consequência da exposição à violência.

## 3. Estimando

- **Âncora:** taxa de homicídio 15–29 por raça, Brasil e UF, 2022 = EF5 R2 (reprodução, sem estimar de novo).
- **Por escolaridade:** taxa de homicídio 15–29 por 100 mil por raça × nível (até fundamental incompleto; fundamental
  completo/médio incompleto; médio completo ou mais), Brasil, 2022–2024 agregados. Numerador: SIM (`ESC`, `ESC2010` [a
  confirmar qual está preenchida]). Denominador: população 15–29 por raça × nível do Censo 2022 (amostra pública,
  `P0760`/`P0770`, peso `P0110`), Brasil.
- **Razão Negra ÷ Branca** dentro de cada nível e bruta (15–29).
- **Descritivo por UF:** nenhuma correlação nova; a tabela por UF do EF5 R2 é repetida ao lado da VI1 (R_asu da UF).

## 4. População

Óbitos por homicídio (definição VI1) de residentes de 15–29 anos; população 15–29 do Censo 2022.

## 5. Método

- **Incerteza:** Poisson no numerador; EP do denominador amostral (bootstrap como HB2, piso) combinado pelo delta.
- **Regra (descritiva, pré-fixada):** "**acima de 1 dentro de cada nível**" se a razão tiver IC 95% acima de 1 nos três
  níveis; "**não acima de 1 em algum nível**" se algum IC incluir 1 ou ficar abaixo; sem FDR (descritivo).
  Se a VI0 bloquear `ESC`, a parte por escolaridade fica "Bloqueado (por dado)".
- **Família de testes (FDR):** nenhuma (descritivo).
- **Supressão:** < 20 óbitos por célula.
- **Verificação independente:** ≥ 5 números (as três razões por nível; taxa Negra e Branca no nível "médio completo ou
  mais") em DuckDB SQL (1e-9); âncora do EF5 R2 (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `CAUSABAS`, `IDADE`, `RACACOR`, `ESC`/`ESC2010` (reextrair se preciso) | 2022–2024 | `datasus/sim` | público |
| Censo 2022, amostra pública | `P0210`, idade (`P0180` categoria), nível de instrução, `P0110` | 2022 | `censo_2022/microdados` | público |
| EF5 R2, EF8 | tabelas da Fase 5 | — | `docs/auditoria/r8_f5_*` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | A diferença de homicídio entre jovens não se resume à escolaridade | razão acima de 1 em todos os níveis |
| H2 | Entre jovens de mesma escolaridade a diferença some em algum nível | algum nível sem razão acima de 1 |

## 8. O que refutaria

H1 por algum nível com IC incluindo 1. As duas saídas são possíveis; nenhuma é causal.

## 9. Armadilhas

- **Escolaridade no óbito** informada por terceiros, com ignorados altos [a medir na VI0].
- **Censo (2022) × SIM (2022–24)**; amostra pública no denominador.
- **Causalidade reversa e seleção:** quem é exposto à violência pode sair da escola; quem sai pode ficar mais exposto.
- **Escolaridade é mediadora** (regra 4).

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "A evasão escolar causa homicídio" ou "o homicídio causa evasão".
- "Com a mesma escolaridade, a diferença é explicada" (ou "é discriminação").
- Qualquer ligação UF a UF apresentada como mecanismo.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (Desvios 67, 68 e 69 (a); nenhuma taxa por raça calculada; vistos só formatos sem raça). **SIM** (`parquet_f6`, 2022–2024): ano, UF de residência, raça, sexo e idade como a §13 da SA1/VI1 (UF fora das 27, sexo ∉ {1, 2} e idade ignorada → excluídos); homicídio = X85–X99, Y00–Y09, Y35, Y36 (função `hom` da VI1); 15–29 = grupos quinquenais 3–5 (`IDADE` 415–429); Negra = `RACACOR` 2 ou 4, Branca = 1; cor ignorada fica fora (como a R_as da VI1). **Níveis (Desvio 69 (a))**: L1 até fundamental incompleto = `ESC` 1–3 × `P0760` 1–2; L2 fundamental completo a médio completo = `ESC` 4 × `P0760` 3–5; L3 superior incompleto ou completo = `ESC` 5 × `P0760` 6–7. `ESC` 9, vazio, nulo ou outro código = ignorado. **Ignorados (Desvio 68 (a))**: principal = repartidos na proporção dos conhecidos dentro de raça × UF × grupo quinquenal (2022–2024 somados); célula sem nenhum conhecido → reparte dentro de raça × grupo quinquenal no Brasil (contado); limite baixo = todos em L1; limite alto = todos em L3. **Exclusão (VI0)**: UF com `uf_acima_10` no recorte `homicidio 15-29` em qualquer de 2022–2024 sai do numerador e do denominador (como a sensibilidade de triênio da VI1); a regra de `ESC` da VI0 é nacional (> 30% bloqueia) e é conferida no agregado 2022–2024; UF-anos com `ESC` > 30% ficam (cobertos pelos limites). **Denominador**: Censo 2022 amostra pública (`Pessoas_*` dos 27 zips), `P0180` ∈ {04, 05, 06}, `P0210` 1 / 2 ou 4, peso `P0110`; `P0760` fora de 1–7 → excluído e contado. **Taxa** = 10⁵ × (óbitos 2022–2024 ÷ 3) ÷ população. **Bruta 15–29** = todos os óbitos com cor conhecida (qualquer `ESC`) ÷ população 15–29 da amostra. **Incerteza**: var ln taxa = 1/D (Poisson; D repartido, não inteiro) + var bootstrap de ln P; var ln R = 1/D_N + 1/D_B + var bootstrap de (ln P_N − ln P_B); bootstrap = 500 réplicas de domicílios (`P0100`) com reposição dentro de UF × `D0140` (situação, lida do arquivo de domicílios), semente 20261120, piso (sem conglomerado), como a HB2; IC de Wald no log. **Regra** (§5): "acima de 1 dentro de cada nível" se IC inf > 1 nos três níveis no principal **e** nos dois limites; senão "não acima de 1 em algum nível". Célula raça × nível com < 20 óbitos no principal → nível "não avaliável" e regra "indeterminado (célula suprimida)". H1 ↔ "acima"; H2 ↔ "não acima". **Descritivo fora da regra**: razão padronizada pelos 3 grupos quinquenais dentro do nível (pesos = população Negra + Branca do nível); tabela por UF = `r8_f5_ef5_r2_uf.csv` (taxas e razão do EF5 R2) ao lado de `r8_f6_vi1_por_uf.csv` (R_as da VI1), sem correlação. **Âncora EF5 R2**: lida de `r8_f6_vi1_ancora_ef5.json` (já igual ao EF5 em 1e-9) e refeita em SQL na verificação. **Verificação** (DuckDB SQL, script à parte): 3 razões por nível (principal), taxas Negra e Branca em L3, razões dos dois limites em L1 e L3, razão bruta, taxa 15–29 do EF5 R2 (1e-9); EP de ln R dos 3 níveis recalculado das réplicas salvas (1e-6). |

## 14. Decisões do Felipe

- 20/11/2026, antes de rodar: "tudo aprovado" (resposta ao pedido de decisão sobre os Desvios 67 e 68, com as recomendações) → **Desvio 67 (a):** níveis por anos de estudo, 0–7 / 8–11 / 12+ (`ESC` do SIM × `P0790` do Censo 2022); **Desvio 68 (a):** `ESC` ignorado repartido na proporção dos conhecidos dentro de raça × UF × faixa quinquenal, mais dois limites (todos no nível mais baixo; todos no mais alto); "acima de 1 dentro de cada nível" só se passar no principal e nos dois limites.
- 20/11/2026, antes de rodar: "aprovado" (resposta ao pedido de decisão sobre o Desvio 69, com a recomendação (a)) → **Desvio 69 (a)**, que substitui o corte do Desvio 67 (a): níveis por etapa concluída, L1 `ESC` 1–3 × `P0760` 1–2; L2 `ESC` 4 × `P0760` 3–5; L3 `ESC` 5 × `P0760` 6–7. O Desvio 68 (a) continua valendo.
