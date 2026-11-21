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

## 14. Decisões do Felipe

- 20/11/2026, antes de rodar: "tudo aprovado" (resposta ao pedido de decisão sobre os Desvios 67 e 68, com as recomendações) → **Desvio 67 (a):** níveis por anos de estudo, 0–7 / 8–11 / 12+ (`ESC` do SIM × `P0790` do Censo 2022); **Desvio 68 (a):** `ESC` ignorado repartido na proporção dos conhecidos dentro de raça × UF × faixa quinquenal, mais dois limites (todos no nível mais baixo; todos no mais alto); "acima de 1 dentro de cada nível" só se passar no principal e nos dois limites.
