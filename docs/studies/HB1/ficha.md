# Ficha de pesquisa — `HB1` · Revisão de `agregacoes_habitacao.py` (PNADC Visita 1) pelas regras 5 e 6

| Campo | Valor |
|---|---|
| ID no plano | `HB1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Habitação) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de reabrir as tabelas (20/11/2026). Só li o código (`src/processing/
> agregacoes_habitacao.py`) e a docstring de `tabela_hiatos_significancia`; nenhum valor das tabelas `habitacao_*` foi
> lido nesta fase. A tarefa diz "PNAD anual"; o código usa a **PNADC anual, Visita 1** (2016–2019, 2022–2025).

## 1. Pergunta

As tabelas `habitacao_hiato_racial`, `_genero` e `_regional` declaram estimando e universo (regra 5) e têm EP validado
(regra 6), e os números mudam quando as falhas encontradas são corrigidas?

## 2. Tipo

`D` (auditoria de código e de tabela publicada).

## 3. Estimando

Checklist pré-fixado, um item por linha, com "passa / falha / não se aplica":

1. **Unidade e universo declarados:** o indicador é atribuído a **pessoas** (cada morador herda o atributo do domicílio,
   pela própria raça) ou a **domicílios** (raça do responsável)? A tabela e o `_meta.json` dizem qual? (Leitura do
   código: hoje é pessoa, pela própria raça [INFERIDO; a confirmar na revisão].)
2. **Estimando do hiato:** diferença de proporções em p.p. (Negra − Branca)? razão? dito no `_meta.json`?
3. **EP design-based:** `upa`/`estrato` passados a `tabela_hiatos_significancia` com o peso `V1032`; a docstring do
   módulo ainda diz "Welch" — conferir se o cálculo é o design-based (E1) ou t de Welch.
4. **Validação do EP (regra 6):** EP da Visita 1 conferido por segundo caminho (pesos replicados da Visita 1, se o IBGE
   publicar [a confirmar]; senão reimplementação independente da linearização, 1e-6).
5. **Harmonização:** esgoto (`S01012` × `S01012A`), banheiro (`S01011` × `S01011A`), demais constantes — teste unitário
   com um caso de cada código de cada período.
6. **Quebras de série:** 2016–2019 × 2022–2025 (sem 2020–21); degrau na fronteira de cada troca de variável relatado.
7. **Adensamento:** `S01006` = 0 vira NaN — quantos domicílios e por raça (só contagem de exclusão).
8. **Supressão** (R8.3.8): `publicavel` presente e usado.
9. **Árvore limpa:** `_meta.json` sem "-modificado".

Para cada falha: o número publicado antes e depois da correção (tabela).

## 4. População

A das tabelas existentes (PNADC anual Visita 1, todas as pessoas, `V1032`). A versão corrigida declara as duas
unidades: pessoas pela própria raça (como está) e domicílios pela raça do responsável (para casar com HB2).

## 5. Método

- **Regra de decisão:** "mantém" se todos os itens passarem e nenhum valor mudar além de 1e-9 (pontual) ou 1e-6 (EP);
  "corrige" se algum item falhar — a correção é feita no código, as tabelas são regeneradas com árvore limpa e a
  diferença vai para a §10 e para `pendencias_textuais.md` se algum texto público usar o número.
- **Família de testes (FDR):** a das tabelas existentes (`ano+indicador`), inalterada; nenhum teste confirmatório novo.
- **Verificação independente:** ≥ 5 números das tabelas regeneradas (esgoto adequado e água de rede, Negra e Branca,
  2025; hiato de adensamento 2025) por reescrita em DuckDB SQL (1e-9) e EP por segunda implementação (1e-6).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC anual, Visita 1 | `S01002`, `S01006`, `S01007`, `S01011(A)`, `S01012(A)`, `S01017`, `V2001`, `V2005`, `V2010`, `V1032`, `UPA`, `Estrato` | 2016–2019, 2022–2025 | `data/raw/pnadc_anual_visita1/parquet` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | As tabelas atendem às regras 5 e 6 | "mantém" |
| H2 | Faltam declaração de unidade/estimando ou validação do EP, sem mudar números | "corrige" só em metadados |
| H3 | Há erro que muda números | "corrige" com valores diferentes |

## 8. O que refutaria

H1 é refutada por qualquer item "falha". As três saídas são possíveis.

## 9. Armadilhas

- Corrigir código rastreado durante a regeneração marca "-modificado" (lição da Fase 3): commitar o código antes de
  regenerar.
- Comparar 2016–2019 com 2022–2025 atravessa a pandemia e trocas de questionário.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- Percentual de habitação por raça sem dizer se é de pessoas ou de domicílios (raça do responsável).
- Série atravessando a troca `S01012` → `S01012A` sem a harmonização.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |

## 14. Decisões do Felipe

_(só com o que ele disser)_
