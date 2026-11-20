# Ficha de pesquisa — `HB0` · Qualidade do campo raça nas fontes de habitação (PNADC Visita 1, Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `HB0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Nenhum indicador de habitação por raça é calculado aqui.

## 1. Pergunta

O campo cor/raça é completo e estável o bastante na PNADC anual (Visita 1, 2016–2025) e na amostra pública do Censo
2022 para HB1–HB3, e quanto da cor/raça do responsável no Censo foi imputada?

## 2. Tipo

`D` (qualidade de dado).

## 3. Estimando

- **PNADC Visita 1:** % ponderada (`V1032`) de pessoas e de responsáveis (`V2005` = 01) com `V2010` = 9 ou ausente, por
  ano × UF.
- **Censo 2022 (amostra pública):** % ponderada (`P0110`) com `P0210` ignorada; % com cor/raça **imputada** (marca de
  imputação de `P0210` [nome a confirmar, provavelmente `MP0210`]), entre todas as pessoas e entre responsáveis
  (`P0170` = 01), por UF; idem para as variáveis de domicílio usadas em HB2 (`MD0190`, `MD0210`, `MD0240`, `MD0250`,
  `MD0260`, `MD0270`, `MD0310`).
- **Concordância de raça dentro do domicílio** (Censo e PNADC): % de domicílios em que todos os moradores têm a mesma
  raça do responsável. Serve para dizer quanto a escolha "raça do responsável" × "raça da pessoa" pode mudar HB2; não é
  resultado de desigualdade.

## 4. População

PNADC Visita 1, todas as pessoas, 2016–2019 e 2022–2025 (anos no disco). Censo 2022, amostra pública, domicílios
particulares permanentes ocupados (`D0130` = 01) e seus moradores.

## 5. Método

- **Regras (pré-fixadas):**
  - Ignorado > 1% (PNADC) ou > 5% (Censo, ignorado + imputado da cor) numa UF → HB1/HB2 daquela UF com limites
    (ignorados/imputados alocados aos dois extremos).
  - Imputação > 10% numa variável de domicílio do HB2 → o indicador é relatado com e sem os imputados.
  - Ignorado nacional > 5% → indicador nacional "Bloqueado (por dado)".
- **Família de testes:** nenhuma.
- **Verificação independente:** ≥ 5 números (ignorado PNADC 2016 e 2025; ignorado + imputado Censo; imputado entre
  responsáveis; imputado em `D0250`) em DuckDB SQL (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC anual, Visita 1 | `V2010`, `V2005`, `UF`, `V1032` | 2016–2019, 2022–2025 | `data/raw/pnadc_anual_visita1/parquet` | público |
| Censo 2022, amostra pública | `P0210`, `P0170`, `P0110`, `D0110`, marcas `M*` | 2022 | `data/raw/externos/censo_2022/microdados/<UF>.zip` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Campo utilizável em todas as UFs | nenhuma regra dispara |
| H2 | Imputação da cor relevante em alguma UF | regra de 5% dispara |

## 8. O que refutaria

H1 é refutada por qualquer regra disparada; H2 se nenhuma UF passar de 5%.

## 9. Armadilhas

- Cor/raça imputada pelo IBGE não é autodeclaração; a marca só existe no Censo.
- PNADC: um morador responde por todos (proxy) [a confirmar proporção]; não há marca.
- 2020–2021 sem Visita 1 no disco (não coletada ou não baixada [a confirmar]).

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- Qualquer indicador de habitação por raça a partir desta ficha.
- "Cor/raça imputada é autodeclarada".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |

## 14. Decisões do Felipe

_(só com o que ele disser)_
