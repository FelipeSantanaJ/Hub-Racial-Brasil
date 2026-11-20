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
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum valor das tabelas `habitacao_*` nem do microdado lido; lidos só `agregacoes_habitacao.py`, `pnadc_core.tabela_hiatos_significancia`, os `_meta.json`, os `input_PNADC_<ano>_visita1_*.txt` e os dicionários oficiais `dicionario_PNADC_microdados_<ano>_visita1_*.xls` 2016–2025, baixados em 20/11/2026 para `data/raw/pnadc_anual_visita1/_doc/`). **Variáveis por ano:** `S01011` só em 2016 ("banheiros, sanitários **ou buracos para dejeções** de uso exclusivo", 00–15); `S01011A` 2017+ ("banheiros com chuveiro e vaso", exclusivo, 00–15), com `S01011C` (sanitário/buraco, sem "exclusivo"); `S01012` 2016–2018 (1 = rede geral, pluvial ou fossa ligada à rede; 2 fossa não ligada; 3 vala; 4 rio/lago/mar; 5 outra; não aplicável); `S01012A` 2019+ (1 rede geral/pluvial; 2 fossa séptica ligada à rede; 3 fossa séptica não ligada; 4 fossa rudimentar; 5 vala; 6 rio/lago/mar; 7 outra; não aplicável) → a regra do código (1 no antigo; 1 ou 2 no novo) **confere com o dicionário**; `S01007` 1 = rede geral, igual em todos os anos; `S01017` 1–2 = próprio, igual; `S01002` 1 = "Alvenaria com revestimento / **taipa com revestimento**", 2 = alvenaria sem revestimento → o indicador `parede_alvenaria` inclui taipa revestida (não separável); `S01006` 01–15 (o dicionário não prevê 0); `V2001` = pessoas no domicílio, inclui pensionista, empregado doméstico e parente dele (`V2005` 17–19). **Avaliação do checklist pela leitura (a confirmar com os dados ao rodar):** item 1 — `_meta.json` diz "Moradores (pessoas)", não diz "pela própria raça" nem o universo do esgoto (quem tem "não aplicável" = sem banheiro/sanitário/buraco sai do denominador) → **falha** (Desvio 62); item 2 — `hiato_media` = diferença de proporções Negra − Branca em fração (×100 = p.p.), não declarado no `_meta.json` → falha (metadado); `parede_alvenaria` com rótulo que omite a taipa revestida → falha (metadado); item 3 — cálculo design-based (`diferenca_medias_design`, linearização estrato/UPA; gl de Welch–Satterthwaite com n efetivo só no IC); docstring do módulo ainda diz "Welch" → falha só de texto; item 4 — o IBGE publica 200 pesos replicados `V1032001–V1032200` na Visita 1 (presentes nos inputs 2016, 2019, 2025) e a extração v1 não os tem → validação por replicados em **2019 e 2024** (zips `PNADC_2019_visita1_20250822` e `PNADC_2024_visita1_20251119`, mesma versão usada na extração v1 de 13/09/2026), ligados por `UPA, V1008, V1014, V2003`; critério da Fase 1: razão EP_linearização ÷ EP_replicados em [0,90; 1,10] para esgoto e água, Negra e Branca, e o hiato, nos dois anos (`variancia.erro_padrao_media_replicados`, fator de escala igual ao da Fase 1); item 5 — esgoto harmonizado corretamente; banheiro **não harmonizável** em 2016 (conceito mais largo) → falha (Desvio 63); item 6 — degraus 2018→2019 (esgoto), 2016→2017 (banheiro) e 2019→2022 relatados na §10 como diferença de pontos, sem teste; item 7 — contar `S01006` = 0 e nulos por raça; item 8 — `publicavel` presente; uso em gráficos fica no Desvio 31 (Fase 8); item 9 — commit 9a20f2b sem "-modificado". **Vintage:** a extração v1 de 2025 usou o input `20260508`; o FTP hoje tem `20260923` (extração v2 de 12/10/2026, mesmo n de linhas) → comparar 2025 v1 × v2 (S01xxx, `V1032`, `V2010`) linha a linha por chave ao rodar; diferença vira desvio. **Pooled regional:** soma de `V1032` dos 8 anos (média dos anos ponderada pela população), UPA repetida entre anos tratada como o mesmo conglomerado; `periodo` nulo no `_meta.json` → declarar. **Versão por domicílio (§4):** um registro por domicílio (`V2005` = 01), raça do responsável (`V2010`), peso `V1032` do responsável; Negra = Preta + Parda. **Verificação (§5):** esgoto e água Negra/Branca 2025 e hiato de adensamento excessivo 2025 em DuckDB SQL escrito à parte (1e-9); EP desses cinco por totais por UPA em pandas `groupby`, fórmula reescrita (1e-6). **Antes × depois:** "antes" = parquets atuais (9a20f2b); "depois" = regenerados com o código corrigido commitado antes. |

## 14. Decisões do Felipe

- 20/11/2026, antes de rodar: Desvio 62 → "(b) Todos, sem banheiro = 0": `esgoto_adequado` passa a ter como universo todas as pessoas (e domicílios); "não aplicável" em `S01012`/`S01012A` com ausência de banheiro e sanitário/buraco no ano (2016: `S01011` = 0; 2017+: `S01011A` = 0, `S01011B` = 0 ou vazio e `S01011C` ≠ 1) = 0; vazio com banheiro ou sanitário declarado segue vazio (contado); o universo antigo vira `esgoto_adequado_com_banheiro` (sensibilidade).
- 20/11/2026, antes de rodar: Desvio 63 → "(a) 2016 em indicador próprio": `tem_banheiro_exclusivo` = `S01011A` ≥ 1 só 2017+; 2016 em `tem_banheiro_ou_sanitario_2016` (`S01011` ≥ 1), fora da série.
