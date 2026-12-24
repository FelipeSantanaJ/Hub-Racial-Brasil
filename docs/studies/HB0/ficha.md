# Ficha de pesquisa — `HB0` · Qualidade do campo raça nas fontes de habitação (PNADC Visita 1, Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `HB0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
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
  imputação de `P0210` [`MP0210`, fixado na §13]), entre todas as pessoas e entre responsáveis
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
- PNADC: um morador responde por todos (proxy) [HIPÓTESE; a proporção não é observável]; não há marca.
- 2020–2021 sem Visita 1 no disco (o IBGE não divulgou: queda da resposta na 1ª visita; Notas técnicas 03/2022 e 01/2023).

## 10. Resultados

<!-- r8f6:hb0:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_hb0.py`; leituras da §13 em f3306d5). Nenhum indicador de habitação por
raça.

**Censo 2022, amostra pública** (moradores de domicílios particulares permanentes ocupados; 21.436.255 registros):

- Cor ignorada (`P0210` = 9): 0,0156%; imputada (`MP0210` = 1): 0,0156%; ignorada **ou**
  imputada: 0,0156% (toda cor ignorada vem com a marca de imputação). Entre responsáveis:
  0,0188%. Maior UF: 0,032% → **nenhuma UF passa de 5%**. [VERIFICADO]
- No máximo 1 responsável por domicílio.
- Domicílios em que todos os moradores com cor declarada estão no grupo do responsável (Branca, Negra, Amarela,
  Indígena): **74,7%**; com as 5 categorias: 69,4%. Ou seja, em cerca de um
  quarto dos domicílios a raça do responsável não descreve todos os moradores (HB2 usa a sensibilidade por pessoa).

**Imputação nas variáveis de domicílio do HB2:**

| Marca | % imputado, Brasil (DPPO, peso D0110) | UFs > 10% | máx. UF (%) |
|---|---|---|---|
| MD0190 | 0,721 | — | 1,22 |
| MD0210 | 0,159 | — | 0,38 |
| MD0240 | 0,077 | — | 0,17 |
| MD0250 | 0,092 | — | 0,33 |
| MD0260 | 0,016 | — | 0,03 |
| MD0270 | 0,020 | — | 0,04 |
| MD0280 | 0,017 | — | 0,04 |
| MD0300 | 0,016 | — | 0,03 |
| MD0310 | 0,027 | — | 0,06 |

Nenhuma passa de 10% → os indicadores do HB2 não precisam da versão sem imputados.

**PNADC Visita 1:**

| Ano | pessoas | % ign. (todas) | % ign. (responsáveis) | máx. UF (%) | % domicílios concordantes (grupo) | idem (5 categorias) |
|---|---|---|---|---|---|---|
| 2016 | 459.718 | 0,006 | 0,007 | 0,02 | 75,5 | 71,0 |
| 2017 | 457.992 | 0,010 | 0,011 | 0,05 | 74,4 | 69,6 |
| 2018 | 452.654 | 0,016 | 0,009 | 0,07 | 73,6 | 68,6 |
| 2019 | 443.790 | 0,012 | 0,013 | 0,05 | 73,6 | 68,5 |
| 2022 | 376.821 | 0,039 | 0,038 | 0,10 | 74,6 | 69,3 |
| 2023 | 383.049 | 0,032 | 0,029 | 0,15 | 75,9 | 70,8 |
| 2024 | 381.815 | 0,021 | 0,024 | 0,17 | 75,6 | 70,3 |
| 2025 | 408.364 | 0,015 | 0,017 | 0,09 | 76,3 | 71,0 |

Nenhuma UF-ano passa de 1%; nacional muito abaixo de 5%. Domicílio = `UPA` + `V1008` (o mesmo número com `V1014`: chave
única nos 8 anos).

**Hipóteses (§7–8):** H1 (campo utilizável em todas as UFs) **não refutada**; H2 (imputação relevante em alguma UF)
**refutada**. [VERIFICADO]

Verificação independente (`r8_f6_verif_hb0.csv`): **6 de 6** dentro da tolerância (maior diferença 7.1e-14).
<!-- r8f6:hb0:fim -->

## 11. Afirmações permitidas

<!-- r8f6:hb0:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "No Censo 2022, a cor ficou sem resposta ou foi imputada pelo IBGE em menos de 0,02% dos moradores; na PNADC, em menos
   de 0,05%." (nunca "a cor imputada é autodeclarada")
2. "Em cerca de um em cada quatro domicílios há moradores de grupo de cor diferente do responsável; por isso os
   indicadores por domicílio vêm acompanhados da versão por pessoa."
<!-- r8f6:hb0:s11:fim -->

## 12. Afirmações proibidas

- Qualquer indicador de habitação por raça a partir desta ficha.
- "Cor/raça imputada é autodeclarada".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nada por raça calculado; vistos: colunas da Visita 1 2016 e 2025, contagem de `V2005` em 2016 sem raça, layout público e cabeçalhos dos CSV do Censo 2022). **PNADC Visita 1** (`parquet/ano=<ano>`, 2016–2019, 2022–2025): ignorado = `V2010` ∉ {1,…,5} ou nulo; peso `V1032`; responsável = `V2005` = '01'; domicílio = `UPA` + `V1008`; UF = `UF`. **Censo 2022** (`<UF>.zip`, CSV `;`): pessoas `Pessoas_<uf>_publico.csv` (`P0100` controle, `P0110` peso, `P0170`, `P0210` com 9 = Ignorado, `MP0210` 1 = imputado); domicílios `Domicilios_<uf>_publico.csv` (`D0100`, `D0110`, `D0130` = '01' DPPO, marcas `MD0190`, `MD0210`, `MD0240`, `MD0250`, `MD0260`, `MD0270`, `MD0280`, `MD0300`, `MD0310`; 1 = imputado, 9 = não aplicável fora do denominador); ligação pessoa–domicílio por `P0100` = `D0100`; universo = moradores de DPPO. "Ignorado + imputado" da cor = `P0210` = 9 **ou** `MP0210` = 1. **Concordância:** grupos Branca, Negra (Preta + Parda), Amarela, Indígena; domicílio concordante se todos os moradores com cor declarada (∈ 1–5) estão no grupo do responsável; peso do domicílio = `V1032` do responsável (PNADC) e `D0110` (Censo); sensibilidade com as 5 categorias. **Regras:** como na §5; UF da PNADC com ignorado > 1% e do Censo com ignorado + imputado > 5% vão para a lista de "com limites". **Verificação:** ignorado PNADC 2016 e 2025, ignorado + imputado Censo (Brasil), imputado entre responsáveis (Brasil), imputado em `D0250` (Brasil) e concordância Censo (Brasil) em DuckDB SQL escrito à parte (1e-9). |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): `MP0210` já fixado na §13; proporção de respostas por outro morador passa a [HIPÓTESE] (não observável) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2b, fonte externa): Visita 1 de 2020–21 não divulgada pelo IBGE (Notas técnicas 03/2022 e 01/2023, por busca na web) |

## 14. Decisões do Felipe

- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["HB0"]`). Texto público só na Fase 8.
