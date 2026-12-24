# Ficha de pesquisa — `HB1` · Revisão de `agregacoes_habitacao.py` (PNADC Visita 1) pelas regras 5 e 6

| Campo | Valor |
|---|---|
| ID no plano | `HB1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Habitação) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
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
   código: hoje é pessoa, pela própria raça [VERIFICADO na §13: o `_meta.json` diz "Moradores (pessoas)"].)
2. **Estimando do hiato:** diferença de proporções em p.p. (Negra − Branca)? razão? dito no `_meta.json`?
3. **EP design-based:** `upa`/`estrato` passados a `tabela_hiatos_significancia` com o peso `V1032`; a docstring do
   módulo ainda diz "Welch" — conferir se o cálculo é o design-based (E1) ou t de Welch.
4. **Validação do EP (regra 6):** EP da Visita 1 conferido por segundo caminho (pesos replicados da Visita 1, se o IBGE
   publicar [publica: `V1032001–V1032200`, §13]; senão reimplementação independente da linearização, 1e-6).
5. **Harmonização:** esgoto (`S01012` × `S01012A`), banheiro (`S01011` × `S01011A`), demais constantes — teste unitário
   com um caso de cada código de cada período.
6. **Quebras de série:** 2016–2019 × 2022–2025 (sem 2020–21); degrau na fronteira de cada troca de variável relatado. <!-- lint-ok: quebra de série da habitação, não a queda do hiato -->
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

<!-- r8f6:hb1:inicio -->
**Rodada em 20/11/2026** (leituras da §13 em 92b62a3; Desvios 62 b e 63 a em d70fb16; correção do código, teste
de harmonização, auditoria e verificação em 978fff0, commitados **antes** de regenerar; tabelas regeneradas com árvore
limpa, `_meta.json` em 978fff0). Gerador: `src/auditoria/r8_f6_hb1.py`.

**Checklist da §3** [VERIFICADO]:

| item | o quê | resultado | evidência |
|---|---|---|---|
| 1 | Unidade e universo declarados | **falha (corrigido)** | antes: _meta 'Moradores (pessoas)' sem 'própria raça' e esgoto só entre quem tem banheiro sem dizer; depois: populacao declara pessoa/própria raça e domicílio/responsável; esgoto sobre todos (Desvio 62 b) |
| 2 | Estimando do hiato declarado | **falha (corrigido)** | antes: _meta sem estimando; parede_alvenaria omitia taipa revestida; depois: 'estimando' e 'indicadores' |
| 3 | EP design-based | **passa (docstring corrigida)** | diferenca_medias_design (Taylor estrato/UPA, covariância); docstring dizia 'Welch' |
| 4 | Validação do EP (replicados 2019 e 2024) | **falha** | 8 de 12 razões em [0,90; 1,10] |
| 5 | Harmonização | **falha (corrigido)** | esgoto conferia com o dicionário; banheiro 2016 tinha conceito mais largo (Desvio 63 a); tests/test_habitacao_harmonizacao.py |
| 6 | Quebras de série | **passa (relatadas)** | r8_f6_hb1_degraus.csv; _meta 'quebras_de_serie' |
| 7 | Adensamento S01006 = 0 | **passa** | S01006 = 0 em 0 pessoas (Branca/Negra, 8 anos) |
| 8 | Supressão (publicavel) | **passa** | coluna publicavel presente; uso em gráficos: Desvio 31 (Fase 8) |
| 9 | Árvore limpa | **passa** | commits: ['978fff098e2dabea7d0cce923395728b0b5c8af5'] |

**Regra da §5: "corrige"** — itens 1, 2, 4 e 5 falham. Pelas hipóteses da §7: **H3** (há erro que muda números: o universo
do esgoto) e H1 refutada. A falha do item 4 não muda número (Desvio 64).

**O que muda nos números.** Só `esgoto_adequado` (universo novo: todos; sem banheiro nem sanitário = 0) e, no pooled
regional, `tem_banheiro_exclusivo` (sai 2016). Nenhum outro indicador muda além de 1e-9 (pontual) / 1e-6 (EP). Saem
9 células (banheiro de 2016 nas tabelas racial e de gênero) e entram os dois indicadores novos
(`esgoto_adequado_com_banheiro`, `tem_banheiro_ou_sanitario_2016`) e a tabela por domicílio (raça do responsável):

| tabela | indicador | células que mudam |
|---|---|---|
| genero | esgoto_adequado | 48 |
| racial | esgoto_adequado | 24 |
| regional | esgoto_adequado | 15 |
| regional | tem_banheiro_exclusivo | 15 |

**Esgoto adequado, pessoas pela própria raça, Negra × Branca, antes e depois** [VERIFICADO]:

| ano | Negra antes | Negra depois | Branca antes | Branca depois | hiato antes (p.p.) | hiato depois (p.p.) | Δ hiato (p.p.) |
|---|---|---|---|---|---|---|---|
| 2016 | 57,3 | 55,8 | 73,4 | 73,0 | −16,1 | −17,1 | −1,03 |
| 2017 | 57,3 | 56,5 | 73,5 | 73,3 | −16,3 | −16,8 | −0,52 |
| 2018 | 57,8 | 57,0 | 73,5 | 73,3 | −15,7 | −16,2 | −0,53 |
| 2019 | 59,6 | 58,9 | 74,5 | 74,3 | −14,9 | −15,4 | −0,46 |
| 2022 | 61,3 | 60,8 | 75,7 | 75,6 | −14,4 | −14,7 | −0,33 |
| 2023 | 62,4 | 62,0 | 75,5 | 75,3 | −13,0 | −13,4 | −0,34 |
| 2024 | 63,0 | 62,5 | 76,6 | 76,4 | −13,6 | −13,9 | −0,35 |
| 2025 | 63,8 | 63,4 | 77,5 | 77,4 | −13,7 | −14,0 | −0,27 |

A correção **amplia** o hiato em todos os anos (−1,03 a
−0,27 p.p.), porque quem não tem banheiro nem sanitário (antes fora do
denominador) é proporcionalmente mais negro [VERIFICADO: contagens abaixo]:

| ano | % Negra sem banheiro nem sanitário | % Branca |
|---|---|---|
| 2016 | 2,60 | 0,62 |
| 2017 | 1,38 | 0,37 |
| 2018 | 1,32 | 0,32 |
| 2019 | 1,06 | 0,23 |
| 2022 | 0,73 | 0,15 |
| 2023 | 0,76 | 0,18 |
| 2024 | 0,73 | 0,14 |
| 2025 | 0,61 | 0,15 |

Esgoto vazio com banheiro ou sanitário declarado: 0 pessoas (nenhuma falta de resposta escondida). `S01006` zero ou
vazio: 0 — a troca de 0 por vazio no adensamento não exclui ninguém.

**Validação do EP por pesos replicados (item 4)** — Var = Σ(θ_r − θ̂)² ÷ (R − 1), R = 200, como na Fase 1; mesmas
linhas (todas ligadas; V1032 do arquivo de replicados idêntico ao da extração v1) [VERIFICADO]:

| ano | indicador | estatística | EP Taylor | EP replicados | Taylor ÷ replicados | em [0,90; 1,10] |
|---|---|---|---|---|---|---|
| 2019 | esgoto_adequado | Negra | 0,00419 | 0,00326 | 1,285 | **não** |
| 2019 | esgoto_adequado | Branca | 0,00360 | 0,00317 | 1,138 | **não** |
| 2019 | esgoto_adequado | hiato Negra-Branca | 0,00417 | 0,00369 | 1,132 | **não** |
| 2019 | agua_rede_geral | Negra | 0,00304 | 0,00313 | 0,972 | sim |
| 2019 | agua_rede_geral | Branca | 0,00223 | 0,00208 | 1,075 | sim |
| 2019 | agua_rede_geral | hiato Negra-Branca | 0,00287 | 0,00276 | 1,039 | sim |
| 2024 | esgoto_adequado | Negra | 0,00418 | 0,00393 | 1,065 | sim |
| 2024 | esgoto_adequado | Branca | 0,00334 | 0,00343 | 0,975 | sim |
| 2024 | esgoto_adequado | hiato Negra-Branca | 0,00407 | 0,00376 | 1,081 | sim |
| 2024 | agua_rede_geral | Negra | 0,00284 | 0,00244 | 1,167 | **não** |
| 2024 | agua_rede_geral | Branca | 0,00210 | 0,00211 | 0,993 | sim |
| 2024 | agua_rede_geral | hiato Negra-Branca | 0,00281 | 0,00267 | 1,049 | sim |

**8 de 12** dentro do critério pré-fixado → item 4 **falha**. Nas 4 que falham, o EP de Taylor é
**maior** que o dos replicados (Taylor conservador); o esgoto de 2019 concentra 3 das 4. Explicação candidata: os
replicados do IBGE refazem a calibração dos pesos e a linearização não [INFERIDO: a NT 04/2021 do IBGE refaz a calibração em cada réplica (pesos trimestrais); a
Visita 1 não tem nota própria lida]. Na Fase 1 (trimestral), 18/18 passaram. Desvio 64 → (a), decidido pelo Felipe em
20/11/2026: o EP de Taylor fica nas tabelas; item 4 registrado como falha no sentido conservador, sem ajuste do critério.

**Vintage de 2025:** a extração v1 (input 20260508) e a v2 (20260923) têm as mesmas 408.364 linhas e
0 diferenças em 12 variáveis (`V1032`, `V2010`, `V2005`, `V2001`, S01xxx) → mesma versão dos dados
[VERIFICADO].

**Quebras de série (item 6), diferença de pontos nas fronteiras, descritivo, sem teste** [VERIFICADO]:

| indicador | de → para | raça | diferença de pontos (p.p.) |
|---|---|---|---|
| esgoto_adequado | 2018 → 2019 | Branca | 1,05 |
| esgoto_adequado | 2018 → 2019 | Negra | 1,91 |
| esgoto_adequado_com_banheiro | 2018 → 2019 | Branca | 0,98 |
| esgoto_adequado_com_banheiro | 2018 → 2019 | Negra | 1,78 |
| esgoto_adequado | 2019 → 2022 | Branca | 1,24 |
| esgoto_adequado | 2019 → 2022 | Negra | 1,90 |
| agua_rede_geral | 2019 → 2022 | Branca | −0,28 |
| agua_rede_geral | 2019 → 2022 | Negra | 0,26 |
| parede_alvenaria | 2019 → 2022 | Branca | 0,44 |
| parede_alvenaria | 2019 → 2022 | Negra | 0,73 |
| imovel_proprio | 2019 → 2022 | Branca | −1,23 |
| imovel_proprio | 2019 → 2022 | Negra | −1,66 |
| tem_banheiro_exclusivo | 2019 → 2022 | Branca | 0,20 |
| tem_banheiro_exclusivo | 2019 → 2022 | Negra | 0,88 |
| adensamento_excessivo | 2019 → 2022 | Branca | −1,77 |
| adensamento_excessivo | 2019 → 2022 | Negra | −2,28 |
| esgoto_adequado_com_banheiro | 2019 → 2022 | Branca | 1,18 |
| esgoto_adequado_com_banheiro | 2019 → 2022 | Negra | 1,71 |

O banheiro não tem ponto de 2016 na série (Desvio 63 a). 2019 → 2022 atravessa a pandemia (sem Visita 1 em 2020–21).

**Por domicílio (raça do responsável), 2025:** esgoto adequado Negra
65,4%
× 78,7%
(pessoas: 63,4% × 77,4%).

**Texto público:** nenhum (README, `conteudo/`, PPTX e gráficos não usam `habitacao_*`) → nada em
`pendencias_textuais.md`. A nota do código que dizia "documentada em LIMITACOES_E_METODOLOGIA.md" não tinha
correspondente lá; a limitação agora está no `_meta.json` (`indicadores`, `quebras_de_serie`).

Verificação independente (`r8_f6_verif_hb1.csv`): **11 de 11** dentro da tolerância (maior diferença 6.2e-15).
<!-- r8f6:hb1:fim -->

## 11. Afirmações permitidas

<!-- r8f6:hb1:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("§11 do HB1 aprovada"; ver seção 14). Texto público só na Fase 8.

1. "Em 2025, 63% das pessoas negras e 77% das brancas viviam em domicílio
   com esgoto ligado à rede geral ou a fossa ligada à rede (PNAD Contínua, Visita 1; cada morador pela própria cor)."
   Sempre dizer "pessoas" ou "domicílios (cor do responsável)".
2. Esgoto sempre sobre todos; a versão "entre quem tem banheiro" só como sensibilidade, nomeada.
3. "Parede de alvenaria" só com "ou taipa com revestimento".
4. Banheiro: série só de 2017 em diante; 2016 só com o próprio rótulo ("banheiro, sanitário ou buraco").
5. EP de Taylor conservador frente aos replicados no esgoto de 2019 (Desvio 64): nenhuma frase depende disso hoje.
<!-- r8f6:hb1:s11:fim -->

## 12. Afirmações proibidas

- Percentual de habitação por raça sem dizer se é de pessoas ou de domicílios (raça do responsável).
- Série atravessando a troca `S01012` → `S01012A` sem a harmonização.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum valor das tabelas `habitacao_*` nem do microdado lido; lidos só `agregacoes_habitacao.py`, `pnadc_core.tabela_hiatos_significancia`, os `_meta.json`, os `input_PNADC_<ano>_visita1_*.txt` e os dicionários oficiais `dicionario_PNADC_microdados_<ano>_visita1_*.xls` 2016–2025, baixados em 20/11/2026 para `data/raw/pnadc_anual_visita1/_doc/`). **Variáveis por ano:** `S01011` só em 2016 ("banheiros, sanitários **ou buracos para dejeções** de uso exclusivo", 00–15); `S01011A` 2017+ ("banheiros com chuveiro e vaso", exclusivo, 00–15), com `S01011C` (sanitário/buraco, sem "exclusivo"); `S01012` 2016–2018 (1 = rede geral, pluvial ou fossa ligada à rede; 2 fossa não ligada; 3 vala; 4 rio/lago/mar; 5 outra; não aplicável); `S01012A` 2019+ (1 rede geral/pluvial; 2 fossa séptica ligada à rede; 3 fossa séptica não ligada; 4 fossa rudimentar; 5 vala; 6 rio/lago/mar; 7 outra; não aplicável) → a regra do código (1 no antigo; 1 ou 2 no novo) **confere com o dicionário**; `S01007` 1 = rede geral, igual em todos os anos; `S01017` 1–2 = próprio, igual; `S01002` 1 = "Alvenaria com revestimento / **taipa com revestimento**", 2 = alvenaria sem revestimento → o indicador `parede_alvenaria` inclui taipa revestida (não separável); `S01006` 01–15 (o dicionário não prevê 0); `V2001` = pessoas no domicílio, inclui pensionista, empregado doméstico e parente dele (`V2005` 17–19). **Avaliação do checklist pela leitura (a confirmar com os dados ao rodar):** item 1 — `_meta.json` diz "Moradores (pessoas)", não diz "pela própria raça" nem o universo do esgoto (quem tem "não aplicável" = sem banheiro/sanitário/buraco sai do denominador) → **falha** (Desvio 62); item 2 — `hiato_media` = diferença de proporções Negra − Branca em fração (×100 = p.p.), não declarado no `_meta.json` → falha (metadado); `parede_alvenaria` com rótulo que omite a taipa revestida → falha (metadado); item 3 — cálculo design-based (`diferenca_medias_design`, linearização estrato/UPA; gl de Welch–Satterthwaite com n efetivo só no IC); docstring do módulo ainda diz "Welch" → falha só de texto; item 4 — o IBGE publica 200 pesos replicados `V1032001–V1032200` na Visita 1 (presentes nos inputs 2016, 2019, 2025) e a extração v1 não os tem → validação por replicados em **2019 e 2024** (zips `PNADC_2019_visita1_20250822` e `PNADC_2024_visita1_20251119`, mesma versão usada na extração v1 de 13/09/2026), ligados por `UPA, V1008, V1014, V2003`; critério da Fase 1: razão EP_linearização ÷ EP_replicados em [0,90; 1,10] para esgoto e água, Negra e Branca, e o hiato, nos dois anos (`variancia.erro_padrao_media_replicados`, fator de escala igual ao da Fase 1); item 5 — esgoto harmonizado corretamente; banheiro **não harmonizável** em 2016 (conceito mais largo) → falha (Desvio 63); item 6 — degraus 2018→2019 (esgoto), 2016→2017 (banheiro) e 2019→2022 relatados na §10 como diferença de pontos, sem teste; item 7 — contar `S01006` = 0 e nulos por raça; item 8 — `publicavel` presente; uso em gráficos fica no Desvio 31 (Fase 8); item 9 — commit 9a20f2b sem "-modificado". **Vintage:** a extração v1 de 2025 usou o input `20260508`; o FTP hoje tem `20260923` (extração v2 de 12/10/2026, mesmo n de linhas) → comparar 2025 v1 × v2 (S01xxx, `V1032`, `V2010`) linha a linha por chave ao rodar; diferença vira desvio. **Pooled regional:** soma de `V1032` dos 8 anos (média dos anos ponderada pela população), UPA repetida entre anos tratada como o mesmo conglomerado; `periodo` nulo no `_meta.json` → declarar. **Versão por domicílio (§4):** um registro por domicílio (`V2005` = 01), raça do responsável (`V2010`), peso `V1032` do responsável; Negra = Preta + Parda. **Verificação (§5):** esgoto e água Negra/Branca 2025 e hiato de adensamento excessivo 2025 em DuckDB SQL escrito à parte (1e-9); EP desses cinco por totais por UPA em pandas `groupby`, fórmula reescrita (1e-6). **Antes × depois:** "antes" = parquets atuais (9a20f2b); "depois" = regenerados com o código corrigido commitado antes. |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): itens 1 e 4 da revisão já respondidos na §13 (`_meta.json` por pessoas; 200 pesos replicados da Visita 1) |
| 2026-12-19 | Claude Code | Marca "a confirmar" retirada (F2b das marcas restantes): Nota técnica 04/2021 do IBGE: "para cada réplica, realizou-se o processo de calibração" (pesos trimestrais); para a Visita 1, [INFERIDO] |

## 14. Decisões do Felipe

- 20/11/2026, antes de rodar: Desvio 62 → "(b) Todos, sem banheiro = 0": `esgoto_adequado` passa a ter como universo todas as pessoas (e domicílios); "não aplicável" em `S01012`/`S01012A` com ausência de banheiro e sanitário/buraco no ano (2016: `S01011` = 0; 2017+: `S01011A` = 0, `S01011B` = 0 ou vazio e `S01011C` ≠ 1) = 0; vazio com banheiro ou sanitário declarado segue vazio (contado); o universo antigo vira `esgoto_adequado_com_banheiro` (sensibilidade).
- 20/11/2026, antes de rodar: Desvio 63 → "(a) 2016 em indicador próprio": `tem_banheiro_exclusivo` = `S01011A` ≥ 1 só 2017+; 2016 em `tem_banheiro_ou_sanitario_2016` (`S01011` ≥ 1), fora da série.
- 20/11/2026, depois de rodar: "Desvio 64: a; §11 do HB1 aprovada" → Desvio 64 (a): EP de Taylor mantido nas tabelas, item 4 = falha no sentido conservador (Taylor maior que replicados em 4 de 12), critério sem ajuste; §11 aprovada como redigida (a7440fb).
