# Ficha de pesquisa — `EF4` · Origem e território: a diferença de escolaridade persiste com a mesma origem?

| Campo | Valor |
|---|---|
| ID no plano | `EF4` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Fonte principal de origem = Suplemento de Mobilidade
> Sócio-Ocupacional da PNAD 2014 (Desvio 40, "Usar"). Da PNAD 2014 só li o input de leitura (posições e rótulos).
> Conheço os resultados publicados do H1/H2 (corresidentes, PNADC).

## 1. Pergunta

Entre pessoas cujos pais tinham a mesma escolaridade e ocupação quando elas tinham 15 anos, que moravam na mesma UF e no
mesmo tipo de área, a diferença Branca × Negra de escolaridade persiste? Quanto sobra — em limites, não em partição — e
quanto a subamostra de corresidentes da PNADC (H1) distorce essa resposta?

## 2. Tipo

`C`. Diferenças condicionais por reponderação. Origem e território são, em parte, resultado de processos ligados à raça
(regra 4): "sobra" não é discriminação medida nem ausência dela.

## 3. Estimando

**EF4.1 — PNAD 2014, Suplemento de Mobilidade (principal):**
- Pessoas selecionadas para o suplemento (`V0305`), 25–64 anos [seleção fixada na §13: `V0305` = 2 e `V32000` = 1].
- Desfechos: médio completo; superior completo; anos de estudo [variáveis de nível e anos de estudo da PNAD 2014 a
  confirmar no dicionário].
- Origem aos 15 anos: escolaridade do pai e da mãe (`V32012`/`V32013`/`V32014`, `V32026`/`V32027`/`V32028`;
  maior dos dois, 5 grupos: sem instrução/não sabe; fundamental incompleto; fundamental completo; médio completo;
  superior completo), ocupação do pai e da mãe (`V32019`, `V32033`; grandes grupos), morava com pai/mãe (`V32010`,
  `V32024`), UF e área urbana/rural aos 15 (`V32001`/`V32002`, `V32004`).
- Diferença Branca − Negra em p.p.: bruta (Δ0) e condicional pelos conjuntos aninhados S1 = escolaridade dos pais;
  S2 = S1 + ocupação dos pais; S3 = S2 + UF e área aos 15; S4 = S3 + idade (5 anos) e sexo. Estimador principal:
  reponderação DFL (negros com a distribuição de covariáveis dos brancos); segunda especificação: MQO linear com as
  mesmas variáveis.
- **"Sobra" em limites:** [min, max] dos limites dos IC 95% de Δ_S4 entre DFL e MQO e entre as duas codificações de
  origem (pai e mãe separados × máximo dos dois): "sobra entre X e Y p.p. não associada a esses fatores".
- Por coorte (25–34, 35–44, 45–64) como descritivo.

**EF4.2 — PNADC (corresidentes, H1/H2 revistos) ao lado:**
- 18–24 e 25–29 corresidentes; desfechos do H1; condicional a escolaridade máxima de responsável/cônjuge, décimo da
  renda domiciliar per capita sem a renda do jovem (T4), UF, área (`V1022`, `V1023`). Janela 2025T3–2026T2.
- **Viés de corresidência:** com a PNAD 2014 é possível medir o que a PNADC não mede: em 2014, comparar Δ_S1 entre
  todos e entre os que moravam com os pais no momento da entrevista (variáveis de relação com o responsável da PNAD
  2014: `V0402` = 3, fixado na §13) — a diferença é o viés de restringir a corresidentes, em 2014, nas mesmas idades.

**EF4.3 — território (ecológico, reuso):** segregação residencial (D4.4, R8.3.7) e escolar (E7) por UF ao lado de Δ
condicional por UF da PNADC — descritivo, sem regra.

## 4. População

- **EF4.1:** PNAD 2014, selecionados do suplemento, 25–64, Branca × Negra (Preta, Parda secundárias; Indígena só se
  n_kish ≥ 30). Peso do suplemento [peso próprio `V32039`, fixado na §13].
- **EF4.2:** PNADC trimestral, corresidentes (`V2005` 04/05/06).

## 5. Método

- **Incerteza:** PNAD 2014: linearização com estrato e UPA da PNAD (`V4617`, `V4618`) [no arquivo de domicílios; §13]; DFL com
  bootstrap de Rao–Wu (200). PNADC: linearização Estrato/UPA.
- **Regra (pré-fixada, por desfecho, EF4.1):** com R = Δ_S4 ÷ Δ0:
  - **"some com origem e território"** se o IC de Δ_S4 incluir 0 **e** R ≤ 0,25;
  - **"persiste"** se o IC excluir 0 **e** R ≥ 0,5;
  - **"parcial"** nos demais casos.
- **Viés de corresidência (2014):** **"relevante"** se |Δ_S1(corresidentes) − Δ_S1(todos)| ≥ 2 p.p. com IC excluindo
  0; **"não detectado"** se o IC incluir 0 (com EMD).
- **Família de testes (FDR):** {Δ0, Δ_S4} × {médio, superior} (EF4.1) + viés de corresidência × 2 desfechos = 6, BH.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** n_kish ≥ 30, CV ≤ 30%; células de origem com < 30 negros ou brancos saem do suporte comum da DFL (%
  fora do suporte relatada).
- **Verificação independente:** Δ0 e Δ_S1 por DuckDB SQL direto do arquivo da PNAD 2014 (contagens ponderadas, 1e-9);
  pesos DFL por logit em `statsmodels` contra estimação por células (frequências), que coincidem com S1 saturado (1e-9);
  totais da PNAD 2014 (população por raça) contra o publicado pelo IBGE na SIDRA [tabela 262 do SIDRA, população residente por cor ou raça, situação e sexo; inclui 2014], tolerância 0,5%.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD 2014 (pessoas) | `V0305`, `V32001`–`V32033`, `V0302`, `V8005`, `V0404`, nível/anos de estudo, relação com o responsável, peso, estrato/UPA [fixados na §13] | 2014 | `data/raw/pnad_anual/2014__Dados_20170323.zip` (ingestão nova, largura fixa) | público |
| PNADC trimestral | as do H1/H2 | 2025T3–2026T2 | `pnadc_extraido_v2` | público |
| D4.4, E7 | tabelas publicadas | — | `data/processed` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Origem e território observados acompanham a maior parte da diferença** | "some com origem e território" |
| H2 | **A diferença persiste com a mesma origem e território observados** | "persiste" |
| H3 | **Restringir a corresidentes distorce** (PNADC subestima ou superestima) | viés de corresidência "relevante" |

## 8. O que refutaria

- H1 refutada se "persiste"; H2 refutada se "some com origem e território"; "parcial" não refuta nenhuma.
- H3 refutada se o viés for "não detectado" com EMD ≤ 2 p.p.; com EMD > 2, "não detectado" não refuta.
- Se o suplemento não tiver peso utilizável ou a seleção não for documentada, EF4.1 fica "Bloqueado (por dado)" e o
  desvio é registrado.

## 9. Armadilhas

- **Um único ano (2014)** e lembrança retrospectiva (escolaridade dos pais aos 15, declarada pelo filho; erro maior para
  quem não morava com os pais).
- **Origem é mediadora** do processo racial entre gerações (regra 4).
- **Reclassificação** entre 2014 e hoje; raça é a de 2014.
- **Pesos da PNAD 2014** não reponderados pós-Censo 2010 como 2002–2012? [a reponderação da nota técnica do IBGE cobre 2001–2012; a PNAD 2014 saiu depois da projeção de 2013, sem reponderação própria (INFERIDO)]; comparação de
  níveis com a PNADC só qualitativa.
- **Suporte comum:** combinações raras de origem; DFL sensível a pesos extremos (aparar em 1%/99% como sensibilidade).
- **Corresidência** (PNADC): seleção conhecida (H1); por isso a PNAD 2014 é a principal.

## 10. Resultados

<!-- r8f5:ef4:inicio -->
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef4.py`; verificação `src/auditoria/r8_f5_ef4_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef4_*.csv`; regra em `r8_f5_ef4_decisao.json`). Leituras e codificação fixadas antes de rodar
(seção 13; Desvios 46 (c) e 47 (a)); código commitado antes de rodar (51c4401); correção do Desvio 48 (a) commitada
antes da rodada 2 (04e6aa3). Δ = Branca − Negra (p.p.; anos de estudo em anos). IC 95% = ± 1,96 × EP; EP de Rao–Wu
(200 réplicas) na DFL, linearização nas brutas, cluster por PSU no MQO.

**EF4.1 — PNAD 2014, Suplemento de Mobilidade, 25–64 anos.** Versão A = morava com ao menos um dos pais aos 15; B =
todos ("não morava" como categoria). Códigos de origem: "máx." = maior escolaridade dos dois; "sep." = pai e mãe
separados (só S4 abaixo). R = Δ ÷ Δ0 na mesma amostra de estimação (suporte).

| Versão | Desfecho | Especificação | Δ | IC 95% | EP | R |
|---|---|---|---|---|---|---|
| A | médio completo | Δ0 universo | 17,33 | [16,02; 18,64] | 0,67 | — |
| A | médio completo | Δ0 suporte (máx.) | 17,33 | [16,02; 18,64] | 0,67 | — |
| A | médio completo | S1 DFL (máx.) | 8,45 | [7,25; 9,64] | 0,61 | 0,49 |
| A | médio completo | S1 MQO (máx.) | 8,40 | [7,19; 9,61] | 0,62 | 0,48 |
| A | médio completo | S2 DFL (máx.) | 7,71 | [6,51; 8,91] | 0,61 | 0,44 |
| A | médio completo | S2 MQO (máx.) | 7,65 | [6,49; 8,80] | 0,59 | 0,44 |
| A | médio completo | S3 DFL (máx.) | 9,02 | [7,57; 10,47] | 0,74 | 0,52 |
| A | médio completo | S3 MQO (máx.) | 7,45 | [6,23; 8,68] | 0,62 | 0,43 |
| A | médio completo | S4 DFL (máx.) | 9,90 | [8,51; 11,29] | 0,71 | 0,57 |
| A | médio completo | S4 MQO (máx.) | 8,10 | [6,90; 9,30] | 0,61 | 0,47 |
| A | médio completo | S4 DFL (sep.) | 9,17 | [7,70; 10,64] | 0,75 | 0,54 |
| A | médio completo | S4 MQO (sep.) | 7,57 | [6,37; 8,76] | 0,61 | 0,44 |
| A | superior completo | Δ0 universo | 12,59 | [11,62; 13,56] | 0,50 | — |
| A | superior completo | Δ0 suporte (máx.) | 12,59 | [11,62; 13,56] | 0,50 | — |
| A | superior completo | S1 DFL (máx.) | 8,17 | [7,22; 9,13] | 0,49 | 0,65 |
| A | superior completo | S1 MQO (máx.) | 7,09 | [6,25; 7,93] | 0,43 | 0,56 |
| A | superior completo | S2 DFL (máx.) | 7,48 | [6,51; 8,45] | 0,50 | 0,59 |
| A | superior completo | S2 MQO (máx.) | 6,37 | [5,55; 7,19] | 0,42 | 0,51 |
| A | superior completo | S3 DFL (máx.) | 8,10 | [6,88; 9,31] | 0,62 | 0,64 |
| A | superior completo | S3 MQO (máx.) | 5,74 | [4,87; 6,60] | 0,44 | 0,46 |
| A | superior completo | S4 DFL (máx.) | 8,04 | [6,83; 9,24] | 0,61 | 0,64 |
| A | superior completo | S4 MQO (máx.) | 5,48 | [4,62; 6,34] | 0,44 | 0,44 |
| A | superior completo | S4 DFL (sep.) | 7,13 | [5,88; 8,38] | 0,64 | 0,58 |
| A | superior completo | S4 MQO (sep.) | 5,01 | [4,15; 5,88] | 0,44 | 0,41 |
| A | anos de estudo | Δ0 universo | 1,94 | [1,82; 2,06] | 0,06 | — |
| A | anos de estudo | Δ0 suporte (máx.) | 1,94 | [1,82; 2,06] | 0,06 | — |
| A | anos de estudo | S1 DFL (máx.) | 0,98 | [0,89; 1,08] | 0,05 | 0,51 |
| A | anos de estudo | S1 MQO (máx.) | 0,99 | [0,89; 1,10] | 0,05 | 0,51 |
| A | anos de estudo | S2 DFL (máx.) | 0,90 | [0,81; 1,00] | 0,05 | 0,47 |
| A | anos de estudo | S2 MQO (máx.) | 0,91 | [0,81; 1,01] | 0,05 | 0,47 |
| A | anos de estudo | S3 DFL (máx.) | 0,93 | [0,82; 1,04] | 0,05 | 0,48 |
| A | anos de estudo | S3 MQO (máx.) | 0,79 | [0,69; 0,89] | 0,05 | 0,41 |
| A | anos de estudo | S4 DFL (máx.) | 1,03 | [0,93; 1,13] | 0,05 | 0,53 |
| A | anos de estudo | S4 MQO (máx.) | 0,86 | [0,76; 0,96] | 0,05 | 0,44 |
| A | anos de estudo | S4 DFL (sep.) | 0,95 | [0,85; 1,06] | 0,05 | 0,50 |
| A | anos de estudo | S4 MQO (sep.) | 0,82 | [0,72; 0,92] | 0,05 | 0,43 |
| B | médio completo | Δ0 universo | 17,63 | [16,39; 18,87] | 0,63 | — |
| B | médio completo | Δ0 suporte (máx.) | 17,63 | [16,39; 18,87] | 0,63 | — |
| B | médio completo | S1 DFL (máx.) | 8,93 | [7,79; 10,06] | 0,58 | 0,51 |
| B | médio completo | S1 MQO (máx.) | 9,00 | [7,85; 10,16] | 0,59 | 0,51 |
| B | médio completo | S2 DFL (máx.) | 8,24 | [7,08; 9,39] | 0,59 | 0,47 |
| B | médio completo | S2 MQO (máx.) | 8,31 | [7,21; 9,42] | 0,56 | 0,47 |
| B | médio completo | S3 DFL (máx.) | 9,64 | [8,26; 11,01] | 0,70 | 0,55 |
| B | médio completo | S3 MQO (máx.) | 8,10 | [6,93; 9,27] | 0,60 | 0,46 |
| B | médio completo | S4 DFL (máx.) | 10,48 | [9,15; 11,81] | 0,68 | 0,59 |
| B | médio completo | S4 MQO (máx.) | 8,72 | [7,57; 9,87] | 0,59 | 0,49 |
| B | médio completo | S4 DFL (sep.) | 9,79 | [8,39; 11,20] | 0,72 | 0,56 |
| B | médio completo | S4 MQO (sep.) | 8,24 | [7,09; 9,38] | 0,58 | 0,47 |
| B | superior completo | Δ0 universo | 12,44 | [11,52; 13,37] | 0,47 | — |
| B | superior completo | Δ0 suporte (máx.) | 12,44 | [11,52; 13,37] | 0,47 | — |
| B | superior completo | S1 DFL (máx.) | 8,16 | [7,24; 9,07] | 0,47 | 0,66 |
| B | superior completo | S1 MQO (máx.) | 7,15 | [6,35; 7,95] | 0,41 | 0,57 |
| B | superior completo | S2 DFL (máx.) | 7,51 | [6,57; 8,44] | 0,48 | 0,60 |
| B | superior completo | S2 MQO (máx.) | 6,49 | [5,71; 7,27] | 0,40 | 0,52 |
| B | superior completo | S3 DFL (máx.) | 8,14 | [6,98; 9,29] | 0,59 | 0,65 |
| B | superior completo | S3 MQO (máx.) | 5,90 | [5,08; 6,72] | 0,42 | 0,47 |
| B | superior completo | S4 DFL (máx.) | 8,09 | [6,94; 9,23] | 0,58 | 0,65 |
| B | superior completo | S4 MQO (máx.) | 5,67 | [4,86; 6,49] | 0,42 | 0,46 |
| B | superior completo | S4 DFL (sep.) | 7,24 | [6,06; 8,43] | 0,61 | 0,59 |
| B | superior completo | S4 MQO (sep.) | 5,24 | [4,42; 6,06] | 0,42 | 0,43 |
| B | anos de estudo | Δ0 universo | 1,96 | [1,85; 2,08] | 0,06 | — |
| B | anos de estudo | Δ0 suporte (máx.) | 1,96 | [1,85; 2,08] | 0,06 | — |
| B | anos de estudo | S1 DFL (máx.) | 1,03 | [0,94; 1,13] | 0,05 | 0,53 |
| B | anos de estudo | S1 MQO (máx.) | 1,05 | [0,95; 1,16] | 0,05 | 0,54 |
| B | anos de estudo | S2 DFL (máx.) | 0,96 | [0,87; 1,05] | 0,05 | 0,49 |
| B | anos de estudo | S2 MQO (máx.) | 0,98 | [0,88; 1,07] | 0,05 | 0,50 |
| B | anos de estudo | S3 DFL (máx.) | 0,99 | [0,89; 1,09] | 0,05 | 0,50 |
| B | anos de estudo | S3 MQO (máx.) | 0,85 | [0,75; 0,95] | 0,05 | 0,43 |
| B | anos de estudo | S4 DFL (máx.) | 1,09 | [0,99; 1,18] | 0,05 | 0,55 |
| B | anos de estudo | S4 MQO (máx.) | 0,93 | [0,83; 1,02] | 0,05 | 0,47 |
| B | anos de estudo | S4 DFL (sep.) | 1,01 | [0,92; 1,11] | 0,05 | 0,52 |
| B | anos de estudo | S4 MQO (sep.) | 0,88 | [0,79; 0,98] | 0,05 | 0,46 |

Regra §5 (Δ_S4 DFL, código "máx."):

| Desfecho | Versão | Δ_S4 | IC 95% | R | Classe |
|---|---|---|---|---|---|
| médio completo | A | 9,90 | [8,51; 11,29] | 0,57 | persiste |
| médio completo | B | 10,48 | [9,15; 11,81] | 0,59 | persiste |
| superior completo | A | 8,04 | [6,83; 9,24] | 0,64 | persiste |
| superior completo | B | 8,09 | [6,94; 9,23] | 0,65 | persiste |

| Desfecho | Classe final | Hipóteses | Sobra em limites (p.p.; 8 estimativas) |
|---|---|---|---|
| médio completo | **persiste** | H2 não refutada; H1 refutada | 6,4 a 11,8 |
| superior completo | **persiste** | H2 não refutada; H1 refutada | 4,2 a 9,2 |

Viés de corresidência atual (2014; Δ_S1 DFL "máx."; filhos = `V0402` = 3):

| Versão | Desfecho | Idades | Δ_S1 todos | Δ_S1 filhos | Filhos − todos | IC 95% | EMD | Classe |
|---|---|---|---|---|---|---|---|---|
| A | médio completo | 19–24 | 9,18 | 9,42 | 0,24 | [−1,91; 2,38] | 3,07 | não detectado (não refuta: EMD > 2) |
| A | superior completo | 25–29 | 9,69 | 10,85 | 1,15 | [−3,01; 5,32] | 5,95 | não detectado (não refuta: EMD > 2) |
| B | médio completo | 19–24 | 9,57 | 9,42 | −0,15 | [−2,37; 2,07] | 3,17 | não detectado (não refuta: EMD > 2) |
| B | superior completo | 25–29 | 9,52 | 10,85 | 1,33 | [−2,89; 5,54] | 6,02 | não detectado (não refuta: EMD > 2) |

FDR (BH, 6 testes por versão):

| Versão | Teste | p | q | Rejeita |
|---|---|---|---|---|
| A | Δ0 medio | 0,0000 | 0,0000 | sim |
| A | S4 medio | 0,0000 | 0,0000 | sim |
| A | corresidência medio | 0,8284 | 0,8284 | não |
| A | Δ0 superior | 0,0000 | 0,0000 | sim |
| A | S4 superior | 0,0000 | 0,0000 | sim |
| A | corresidência superior | 0,5875 | 0,7050 | não |
| B | Δ0 medio | 0,0000 | 0,0000 | sim |
| B | S4 medio | 0,0000 | 0,0000 | sim |
| B | corresidência medio | 0,8925 | 0,8925 | não |
| B | Δ0 superior | 0,0000 | 0,0000 | sim |
| B | S4 superior | 0,0000 | 0,0000 | sim |
| B | corresidência superior | 0,5372 | 0,6446 | não |

Suporte comum (células de S1 com ≥ 30 brancos e ≥ 30 negros):

| Versão | Código | Comparação | % peso fora (Branca) | % peso fora (Negra) | n fora | n dentro |
|---|---|---|---|---|---|---|
| A | máx. | Branca − Negra | 0,00 | 0,00 | 0 | 36959 |
| A | máx. | Branca − Preta | 0,00 | 0,00 | 0 | 20032 |
| A | máx. | Branca − Parda | 0,00 | 0,00 | 0 | 33341 |
| A | sep. | Branca − Negra | 1,29 | 0,49 | 320 | 36639 |
| A | sep. | Branca − Preta | 13,63 | 6,57 | 2600 | 17432 |
| A | sep. | Branca − Parda | 1,76 | 0,58 | 406 | 32935 |
| B | máx. | Branca − Negra | 0,00 | 0,00 | 0 | 40547 |
| B | máx. | Branca − Preta | 0,00 | 0,00 | 0 | 21750 |
| B | máx. | Branca − Parda | 0,00 | 0,00 | 0 | 36395 |
| B | sep. | Branca − Negra | 1,21 | 0,45 | 320 | 40227 |
| B | sep. | Branca − Preta | 12,81 | 5,82 | 2600 | 19150 |
| B | sep. | Branca − Parda | 1,65 | 0,53 | 406 | 35989 |

Por coorte (descritivo, "máx."):

| Versão | Coorte | Desfecho | Δ0 | Δ_S4 DFL | IC 95% | R |
|---|---|---|---|---|---|---|
| A | 25–34 | médio completo | 18,53 | 8,16 | [5,93; 10,39] | 0,44 |
| A | 25–34 | superior completo | 15,93 | 9,64 | [7,49; 11,80] | 0,61 |
| A | 25–34 | anos de estudo | 1,78 | 0,82 | [0,66; 0,98] | 0,46 |
| A | 35–44 | médio completo | 18,18 | 10,76 | [8,01; 13,51] | 0,59 |
| A | 35–44 | superior completo | 12,02 | 6,65 | [4,11; 9,19] | 0,55 |
| A | 35–44 | anos de estudo | 1,84 | 0,89 | [0,66; 1,13] | 0,49 |
| A | 45–64 | médio completo | 17,69 | 10,94 | [8,57; 13,32] | 0,62 |
| A | 45–64 | superior completo | 10,88 | 7,88 | [6,15; 9,61] | 0,72 |
| A | 45–64 | anos de estudo | 2,30 | 1,27 | [1,08; 1,47] | 0,55 |
| B | 25–34 | médio completo | 18,78 | 8,81 | [6,63; 10,99] | 0,47 |
| B | 25–34 | superior completo | 15,55 | 9,58 | [7,52; 11,65] | 0,62 |
| B | 25–34 | anos de estudo | 1,81 | 0,87 | [0,72; 1,02] | 0,48 |
| B | 35–44 | médio completo | 18,50 | 11,40 | [8,74; 14,05] | 0,62 |
| B | 35–44 | superior completo | 12,11 | 6,85 | [4,37; 9,32] | 0,57 |
| B | 35–44 | anos de estudo | 1,88 | 0,96 | [0,73; 1,19] | 0,51 |
| B | 45–64 | médio completo | 17,91 | 11,44 | [9,13; 13,75] | 0,64 |
| B | 45–64 | superior completo | 10,73 | 7,90 | [6,27; 9,54] | 0,74 |
| B | 45–64 | anos de estudo | 2,31 | 1,32 | [1,13; 1,52] | 0,57 |

Preta e Parda separadas (S4 DFL; secundárias):

| Versão | Código | Comparação | Desfecho | Δ0 | Δ_S4 | IC 95% | R |
|---|---|---|---|---|---|---|---|
| A | máx. | Branca − Preta | médio completo | 13,97 | 6,33 | [3,51; 9,15] | 0,45 |
| A | máx. | Branca − Preta | superior completo | 11,98 | 6,04 | [3,07; 9,02] | 0,50 |
| A | máx. | Branca − Preta | anos de estudo | 1,53 | 0,62 | [0,36; 0,88] | 0,40 |
| A | máx. | Branca − Parda | médio completo | 18,05 | 10,98 | [9,32; 12,64] | 0,61 |
| A | máx. | Branca − Parda | superior completo | 12,72 | 8,60 | [7,37; 9,83] | 0,68 |
| A | máx. | Branca − Parda | anos de estudo | 2,02 | 1,15 | [1,04; 1,26] | 0,57 |
| A | sep. | Branca − Preta | médio completo | 10,99 | 6,15 | [3,28; 9,02] | 0,56 |
| A | sep. | Branca − Preta | superior completo | 8,36 | 5,58 | [3,26; 7,90] | 0,67 |
| A | sep. | Branca − Preta | anos de estudo | 1,21 | 0,56 | [0,32; 0,79] | 0,46 |
| A | sep. | Branca − Parda | médio completo | 17,71 | 10,19 | [8,40; 11,99] | 0,58 |
| A | sep. | Branca − Parda | superior completo | 12,33 | 7,65 | [6,39; 8,91] | 0,62 |
| A | sep. | Branca − Parda | anos de estudo | 1,99 | 1,07 | [0,96; 1,18] | 0,54 |
| B | máx. | Branca − Preta | médio completo | 14,86 | 7,04 | [4,23; 9,86] | 0,47 |
| B | máx. | Branca − Preta | superior completo | 12,14 | 6,14 | [3,10; 9,18] | 0,51 |
| B | máx. | Branca − Preta | anos de estudo | 1,63 | 0,69 | [0,42; 0,95] | 0,42 |
| B | máx. | Branca − Parda | médio completo | 18,24 | 11,45 | [9,88; 13,03] | 0,63 |
| B | máx. | Branca − Parda | superior completo | 12,51 | 8,58 | [7,40; 9,76] | 0,69 |
| B | máx. | Branca − Parda | anos de estudo | 2,04 | 1,19 | [1,09; 1,30] | 0,59 |
| B | sep. | Branca − Preta | médio completo | 11,97 | 7,03 | [4,25; 9,81] | 0,59 |
| B | sep. | Branca − Preta | superior completo | 8,66 | 5,84 | [3,56; 8,13] | 0,67 |
| B | sep. | Branca − Preta | anos de estudo | 1,31 | 0,65 | [0,41; 0,88] | 0,49 |
| B | sep. | Branca − Parda | médio completo | 17,91 | 10,73 | [9,02; 12,43] | 0,60 |
| B | sep. | Branca − Parda | superior completo | 12,13 | 7,69 | [6,48; 8,90] | 0,63 |
| B | sep. | Branca − Parda | anos de estudo | 2,00 | 1,12 | [1,01; 1,23] | 0,56 |

Sensibilidade: pesos DFL aparados em 1%/99% (S4):

| Versão | Código | Desfecho | Δ_S4 | Δ_S4 aparado |
|---|---|---|---|---|
| A | máx. | médio completo | 9,90 | 10,21 |
| A | máx. | superior completo | 8,04 | 8,38 |
| A | máx. | anos de estudo | 1,03 | 1,08 |
| A | sep. | médio completo | 9,17 | 9,55 |
| A | sep. | superior completo | 7,13 | 7,58 |
| A | sep. | anos de estudo | 0,95 | 1,01 |
| B | máx. | médio completo | 10,48 | 10,83 |
| B | máx. | superior completo | 8,09 | 8,45 |
| B | máx. | anos de estudo | 1,09 | 1,14 |
| B | sep. | médio completo | 9,79 | 10,22 |
| B | sep. | superior completo | 7,24 | 7,71 |
| B | sep. | anos de estudo | 1,01 | 1,08 |

Indígena (25–64, só níveis; n_kish ≥ 30 e CV ≤ 30%):

| Desfecho | Nível | EP | n_kish | Publicável |
|---|---|---|---|---|
| médio completo | 32,9 | 5,2 | 106 | sim |
| superior completo | 8,0 | 2,5 | 106 | não |
| anos de estudo | 6,8 | 0,5 | 106 | sim |

**EF4.2 — PNADC Visita 5 (Desvio 47 (a)), descritivo, sem regra.** Corresidentes = filho/enteado com origem observada;
DFL e MQO com origem, décimo T4 da renda per capita sem o jovem, UF, área, idade e sexo.

| Ano | Desfecho | Idades | Universo | Especificação | Δ | IC 95% | R | MQO |
|---|---|---|---|---|---|---|---|---|
| 2016 | médio completo | 19–24 | todos | Δ0 | 16,76 | [15,39; 18,13] | — | — |
| 2016 | médio completo | 19–24 | corresidentes | Δ0 | 16,46 | [14,84; 18,09] | — | — |
| 2016 | médio completo | 19–24 | corresidentes | origem + T4 + UF + área + idade + sexo | 6,45 | [4,58; 8,31] | 0,39 | 6,36 |
| 2016 | superior completo | 25–29 | todos | Δ0 | 16,73 | [15,14; 18,32] | — | — |
| 2016 | superior completo | 25–29 | corresidentes | Δ0 | 19,21 | [16,89; 21,53] | — | — |
| 2016 | superior completo | 25–29 | corresidentes | origem + T4 + UF + área + idade + sexo | 12,60 | [9,53; 15,66] | 0,66 | 8,40 |
| 2025 | médio completo | 19–24 | todos | Δ0 | 10,83 | [9,53; 12,13] | — | — |
| 2025 | médio completo | 19–24 | corresidentes | Δ0 | 9,05 | [7,51; 10,59] | — | — |
| 2025 | médio completo | 19–24 | corresidentes | origem + T4 + UF + área + idade + sexo | 3,48 | [1,92; 5,05] | 0,38 | 3,49 |
| 2025 | superior completo | 25–29 | todos | Δ0 | 18,26 | [16,61; 19,90] | — | — |
| 2025 | superior completo | 25–29 | corresidentes | Δ0 | 19,56 | [16,82; 22,31] | — | — |
| 2025 | superior completo | 25–29 | corresidentes | origem + T4 + UF + área + idade + sexo | 11,97 | [8,48; 15,47] | 0,61 | 10,66 |

**Rodada 1 descartada por bug (Desvio 48).** Dummies exatamente colineares na DFL e no MQO; as réplicas do
Newton–Raphson ficaram instáveis e inflaram os EP. Números lado a lado (S4, Branca − Negra); maior diferença de ponto
entre as rodadas, em todas as linhas: 4,980 p.p. Nenhuma classe da regra muda com os números da rodada 1.

| Versão | Código | Desfecho | Estimador | Δ rodada 1 | EP rodada 1 | Δ rodada 2 | EP rodada 2 |
|---|---|---|---|---|---|---|---|
| A | máx. | médio completo | DFL | 9,90 | 3,32 | 9,90 | 0,71 |
| A | máx. | médio completo | MQO | 8,10 | 0,61 | 8,10 | 0,61 |
| A | máx. | superior completo | DFL | 8,04 | 1,97 | 8,04 | 0,61 |
| A | máx. | superior completo | MQO | 5,48 | 0,44 | 5,48 | 0,44 |
| A | sep. | médio completo | DFL | 9,17 | 3,42 | 9,17 | 0,75 |
| A | sep. | médio completo | MQO | 7,63 | 0,81 | 7,57 | 0,61 |
| A | sep. | superior completo | DFL | 7,13 | 2,12 | 7,13 | 0,64 |
| A | sep. | superior completo | MQO | 5,02 | 0,58 | 5,01 | 0,44 |
| B | máx. | médio completo | DFL | 10,48 | 1,27 | 10,48 | 0,68 |
| B | máx. | médio completo | MQO | 8,72 | 0,59 | 8,72 | 0,59 |
| B | máx. | superior completo | DFL | 8,09 | 0,80 | 8,09 | 0,58 |
| B | máx. | superior completo | MQO | 5,67 | 0,42 | 5,67 | 0,42 |
| B | sep. | médio completo | DFL | 9,79 | 2,32 | 9,79 | 0,72 |
| B | sep. | médio completo | MQO | 8,24 | 0,58 | 8,24 | 0,58 |
| B | sep. | superior completo | DFL | 7,24 | 1,51 | 7,24 | 0,61 |
| B | sep. | superior completo | MQO | 5,24 | 0,42 | 5,24 | 0,42 |

**EF4.3 — território (ecológico, descritivo, sem regra; leituras na seção 13, commit 39469c7; código
`src/auditoria/r8_f5_ef43.py` commitado antes de rodar, fe8c58b; tabelas `docs/auditoria/r8_f5_ef43_*.csv`).** Por UF:
segregação residencial (Censo 2022, setor, D dentro do município − aleatório; renda do responsável no setor, Branca ÷
Negra − 1 dentro do município), segregação escolar (Censo Escolar 2024, D médio dentro dos municípios, peso = matrículas
negras; % das matrículas sem cor/raça) e Δ Branca − Negra na PNADC 2025T3–2026T2, 25–64 anos (Δ0 e Δ condicional a
idade, sexo, situação e tipo de área dentro da UF; MQO, EP linearizado). Este Δ não tem origem (a PNADC não a observa
para adultos) e não se compara ao Δ_S4 da EF4.1. UFs suprimidas (n_kish < 30 ou CV > 30%): 0.

| UF | D − aleat. resid. | Renda entorno (%) | D escolar | % sem cor/raça (escola) | Δ0 médio | Δ cond. médio [IC 95%] | Δ0 superior | Δ cond. superior [IC 95%] |
|---|---|---|---|---|---|---|---|---|
| Rondônia | 0,106 | 13,0 | 0,184 | 5,9 | 6,9 | 9,0 [6,1; 11,9] | 12,6 | 13,4 [10,6; 16,2] |
| Acre | 0,103 | 17,0 | 0,226 | 28,1 | 15,0 | 11,2 [8,3; 14,1] | 15,3 | 13,1 [9,4; 16,7] |
| Amazonas | 0,141 | 29,4 | 0,300 | 12,8 | 9,2 | 4,9 [2,1; 7,7] | 15,3 | 13,4 [10,2; 16,5] |
| Roraima | 0,109 | 18,9 | 0,192 | 15,7 | 8,4 | 5,8 [2,9; 8,7] | 10,9 | 9,7 [5,7; 13,6] |
| Pará | 0,133 | 18,2 | 0,285 | 34,0 | 12,0 | 8,6 [6,1; 11,2] | 11,7 | 10,1 [7,9; 12,4] |
| Amapá | 0,092 | 14,7 | 0,229 | 13,2 | 9,9 | 8,1 [4,2; 12,1] | 12,5 | 11,5 [6,4; 16,6] |
| Tocantins | 0,121 | 17,1 | 0,196 | 9,5 | 13,2 | 11,2 [8,3; 14,0] | 12,1 | 10,0 [6,4; 13,6] |
| Maranhão | 0,133 | 17,4 | 0,264 | 22,3 | 11,7 | 9,2 [7,2; 11,2] | 10,6 | 9,4 [7,5; 11,4] |
| Piauí | 0,130 | 20,2 | 0,275 | 23,6 | 12,3 | 8,9 [5,9; 11,9] | 14,4 | 12,5 [9,2; 15,7] |
| Ceará | 0,143 | 23,5 | 0,272 | 14,4 | 13,6 | 12,3 [10,5; 14,2] | 12,7 | 11,4 [9,5; 13,3] |
| Rio Grande do Norte | 0,107 | 18,8 | 0,217 | 29,6 | 14,3 | 12,3 [10,0; 14,7] | 10,1 | 8,8 [6,7; 10,9] |
| Paraíba | 0,119 | 19,8 | 0,275 | 18,8 | 14,3 | 12,3 [9,9; 14,7] | 12,8 | 11,5 [9,4; 13,6] |
| Pernambuco | 0,134 | 27,7 | 0,244 | 26,0 | 12,1 | 11,4 [9,5; 13,3] | 13,9 | 13,0 [11,0; 15,0] |
| Alagoas | 0,107 | 20,7 | 0,244 | 16,7 | 13,9 | 11,4 [9,3; 13,5] | 12,5 | 11,1 [9,0; 13,2] |
| Sergipe | 0,119 | 19,9 | 0,255 | 15,9 | 12,6 | 10,1 [7,1; 13,1] | 13,7 | 11,5 [8,7; 14,3] |
| Bahia | 0,178 | 37,4 | 0,320 | 19,4 | 10,0 | 10,7 [8,6; 12,8] | 14,1 | 14,1 [11,7; 16,4] |
| Minas Gerais | 0,172 | 25,4 | 0,230 | 10,6 | 12,4 | 13,3 [12,0; 14,7] | 16,7 | 16,6 [15,1; 18,0] |
| Espírito Santo | 0,199 | 28,8 | 0,238 | 6,4 | 9,9 | 13,2 [11,6; 14,9] | 17,5 | 18,1 [16,1; 20,1] |
| Rio de Janeiro | 0,213 | 47,2 | 0,272 | 31,5 | 14,6 | 15,0 [13,7; 16,2] | 21,4 | 20,8 [19,1; 22,5] |
| São Paulo | 0,215 | 39,9 | 0,246 | 18,2 | 14,3 | 16,0 [14,7; 17,3] | 21,3 | 22,0 [20,4; 23,6] |
| Paraná | 0,171 | 20,4 | 0,214 | 16,6 | 16,5 | 16,4 [14,9; 18,0] | 17,6 | 16,6 [15,1; 18,1] |
| Santa Catarina | 0,177 | 15,9 | 0,248 | 14,8 | 12,5 | 16,0 [14,3; 17,7] | 16,3 | 17,7 [16,2; 19,2] |
| Rio Grande do Sul | 0,201 | 24,9 | 0,261 | 16,7 | 16,9 | 18,9 [16,8; 21,0] | 15,7 | 16,4 [14,6; 18,1] |
| Mato Grosso do Sul | 0,150 | 25,5 | 0,218 | 7,2 | 14,4 | 14,7 [12,6; 16,9] | 17,4 | 16,9 [14,8; 19,1] |
| Mato Grosso | 0,165 | 24,9 | 0,393 | 18,2 | 12,9 | 14,4 [12,1; 16,7] | 16,6 | 17,2 [14,6; 19,8] |
| Goiás | 0,127 | 18,6 | 0,258 | 15,1 | 12,0 | 11,7 [9,7; 13,7] | 15,3 | 14,2 [12,2; 16,2] |
| Distrito Federal | 0,229 | 66,0 | 0,297 | 33,9 | 13,9 | 14,3 [12,3; 16,2] | 24,7 | 24,6 [21,5; 27,6] |

Spearman entre UFs (descritivo, sem IC nem teste; 27 pontos, falácia ecológica: não é efeito do território):

| Desfecho | Índice | UFs | ρ |
|---|---|---|---|
| médio completo | D − aleatório residencial | 27 | 0,67 |
| médio completo | D escolar | 27 | 0,00 |
| superior completo | D − aleatório residencial | 27 | 0,76 |
| superior completo | D escolar | 27 | 0,20 |

Δ condicional ÷ Δ0 por UF: médio 0,53 a 1,33; superior
0,83 a 1,08 (dentro da UF, idade, sexo, situação e tipo
de área quase não mudam o Δ). Leitura [INFERIDO]: as UFs com mais segregação residencial (Sul e Sudeste, DF) são também
as de Δ maior; a ordem acompanha a região e a composição racial da UF, que este desenho não separa. A segregação escolar
dentro do município quase não ordena as UFs pelo Δ do médio. A média das UFs reproduz os nacionais publicados (D4.4
0,2126; E7 0,264) — ver verificação.

Afirmação do EF4.3: ver seção 11 (aprovada pelo Felipe em 19/11/2026).

**Verificação (regra 3):** EF4.1/4.2 64 de 64 dentro da tolerância (rodada 1: 46 de 64); EF4.3
201 de 201.
<!-- r8f5:ef4:fim -->

> **Adendo Fase R, F1 (27/11/2026), aprovado pelo Felipe em 27/11/2026 ("aprovado").** Segundo cálculo independente da EF4.2 (`src/auditoria/faseR_f1_ef42.py`: amostra por SQL próprio, logit e MQO próprios): n, Δ_DFL, R e MQO iguais a ≤ 2e-15 nos 4 casos; EP do MQO (CR1) a ≤ 4e-17; EP do DFL por linearização (com a etapa do logit) ÷ Rao–Wu publicado de 0,94 a 1,05 (4 de 4 em [0,9; 1,1]). Nenhum número da EF4.2 é citado no README. Relatório: `docs/auditoria/faseR_f1.md`.

## 11. Afirmações permitidas

<!-- r8f5:ef4:s11:inicio -->
Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF4 aprovada"; item do EF4.3 incluído com "proposta do EF4.3 aprovada, pode incluir na seção 11"; ver seção 14). Texto público só na Fase 8.

- "Entre adultos de 25 a 64 anos em 2014 com pais de mesma escolaridade e ocupação quando tinham 15 anos, criados na
  mesma UF e no mesmo tipo de área, e com mesma idade e sexo, a diferença Branca − Negra de médio completo continua
  entre 6,4 e 11,8 p.p., e a de superior completo entre
  4,2 e 9,2 p.p." Pela regra pré-fixada, "persiste" nos dois
  desfechos e nas duas versões de universo (R de 0,57
  a 0,65). Obrigatório ao lado: origem e território
  são, em parte, consequência de processos ligados à raça (regra 4); a sobra não é discriminação medida nem ausência
  dela; um só ano (2014) e origem lembrada pelo entrevistado. [VERIFICADO: brutas, S1 e MQO S4 por caminho
  independente; 64 de 64]
- "Com a mesma origem, território, idade e sexo, a diferença fica entre
  57% e
  65% da diferença bruta" só como leitura de R
  (DFL, código "máx."), nunca como partição ("X% é origem, Y% é raça"). [INFERIDO]
- "Em 2014, restringir a quem ainda morava com os pais não mudou a diferença condicional à origem de forma detectável
  (filhos − todos entre −3,0 e 5,5 p.p.)", com a ressalva obrigatória de
  que o teste não tem poder para descartar vieses de até 3,1–6,0 p.p. (EMD):
  H3 não refutada nem confirmada. [INFERIDO]
- "Na PNADC de 2025, entre jovens que moram com os pais, a diferença condicional a origem, renda da família, UF, área,
  idade e sexo é 3,5 p.p. no médio completo (19–24) e
  12,0 p.p. no superior completo (25–29)." Descritivo, corresidentes, sem regra;
  proibido comparar com 2014 como tendência. [INFERIDO: Δ0 verificado; DFL do EF4.2 sem segundo cálculo]
- "Entre as UFs, onde a segregação residencial Branca × Negra dentro dos municípios é maior, a diferença de
  escolaridade entre adultos brancos e negros também tende a ser maior (Spearman 0,76 no superior completo); é
  associação entre 27 UFs, acompanha região e composição, e não mostra efeito do território." (EF4.3; descritivo, sem
  regra) [INFERIDO; números verificados, 201 de 201]
- Ponto de parada: a PNAD 2014 não observa qualidade da escola, rede, renda dos pais aos 15 nem discriminação; o
  suplemento só existe em 2014. O que seria preciso: um suplemento de mobilidade recente ou painel longitudinal com
  origem e trajetória escolar (lacuna, não fim da explicação).
<!-- r8f5:ef4:s11:fim -->

## 12. Afirmações proibidas

- "A diferença de escolaridade é explicada pela origem" ou "é só socioeconômica".
- "A sobra é discriminação" ou "não há discriminação".
- Partição exata ("X% é origem, Y% é raça"): só limites.
- Comparar o nível de 2014 com o de 2025–26 como tendência.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | **"[a confirmar]" resolvidos só pelo input SAS e pelo dicionário de pessoas/domicílios de 2014 (nenhum valor do microdado lido).** Seleção: `V0305` = 2 (selecionada; não aplicável a < 16 anos) e `V32000` = 1 (entrevista realizada). Peso: o suplemento tem peso próprio — `V32039` (com ajuste pela projeção, "usado no cálculo de indicadores de morador selecionado") na principal; `V32038` (sem ajuste) não usado. Desenho: `V4617` (STRAT) e `V4618` (PSU) estão no arquivo de **domicílios** (`DOM2014.txt`), junção por `V0102` + `V0103`; pós-estrato do suplemento `V4627` (domicílio) só registrado. Desfechos: `V4745` (1 sem instrução … 5 médio completo, 6 superior incompleto, 7 superior completo, 8 não determinado → ausente); médio completo = `V4745` ≥ 5; superior completo = 7; anos de estudo = `V4803` − 1 (1–16; 17 não determinado → ausente). Cor: `V0404` 2 Branca, 4 Preta, 8 Parda, 0 Indígena, 9 sem declaração (sai). Corresidência atual (EF4.2): `V0402` = 3 (filho na família). Origem: `V32012`/`V32026` (curso mais elevado, 1–12; 11 não sabe, 12 nenhum), `V32013`/`V32027` (concluiu), `V32014`/`V32028` (concluiu a 1ª série); UF aos 15 = `UF` se `V32001` = 1, senão `V32002`; área aos 15 `V32004` (1 urbana, 2 rural). **Achado (Desvio 46, pendente):** o dicionário diz que escolaridade e ocupação são do pai/mãe "(ou o homem/a mulher responsável pela sua criação) **com quem morava**" aos 15 — quem não morava com nenhum dos dois não tem origem; a premissa do Desvio 40 ("sem corresidência") vale para a corresidência **atual**, não aos 15. Nada rodado. |
| 2026-11-19 | Claude Code | **Codificação fixada antes de rodar (Desvio 46 → (c); nenhum valor do microdado lido).** *Versões de universo:* (A) morava com ao menos um dos dois aos 15 (`V32010` = 1 ou `V32024` = 1); (B) todos, com "não morava" como categoria. As duas são principais; a sobra em limites é o [min, max] dos limites dos IC 95% de Δ_S4 sobre {DFL, MQO} × {máximo dos dois, pai e mãe separados} × {A, B} (8 estimativas). *Regra §5:* aplicada a cada versão A e B; classe final = a mesma se coincidirem, senão "parcial" (nenhuma hipótese refutada). *Escolaridade de um dos pais (5 grupos)* a partir do curso `c` (`V32012`/`V32026`), concluiu `k` (`V32013`/`V32027`; 3 "não sabe" = não) e 1ª série `s` (`V32014`/`V32028`): G1 sem instrução/não sabe = c ∈ {1, 2, 3, 11, 12} ou (c ∈ {4, 5, 7} e s = 2); G2 fundamental incompleto = c = 4 (resto), ou c ∈ {5, 7} e k ≠ 1; G3 fundamental completo = c ∈ {5, 7} e k = 1, ou c ∈ {6, 8} e k ≠ 1; G4 médio completo = c ∈ {6, 8} e k = 1, ou c = 9 e k ≠ 1; G5 superior completo = c = 9 e k = 1, ou c = 10. Pai/mãe com quem não morava = categoria "não morava". *Máximo dos dois:* maior grupo entre os observados; na versão B, "nenhum dos dois" é a 6ª categoria. *Ocupação (por pai e por mãe):* "não morava"; "sem trabalho" (`V32015`/`V32029` = 2); grande grupo = 1º dígito do código CBO-Domiciliar de 4 dígitos (`V32019`/`V32033`): {0, 1, 2}, 3, 4, 5, 6, {7, 8}, 9; código em branco ou fora disso com trabalho = "ocupação ignorada". *UF aos 15:* 27 UFs + "exterior" (`V32002` = 98). *Área aos 15:* `V32004`. *S4:* + idade em 8 grupos de 5 anos (25–29 … 60–64) + sexo (`V0302`). *DFL:* logit de Pr(Branca | X) só com efeitos principais (S1 com "máximo" é saturado, logo DFL = células); *suporte comum* aplicado às células de S1 (código "máximo" e o par pai × mãe): célula com < 30 brancos ou < 30 negros (n não ponderado) sai; % do peso fora relatado por raça. *Sensibilidade:* pesos DFL aparados em 1%/99%. *Δ* em p.p. = Branca − Negra (sinal oposto ao do EF2). *Rao–Wu:* 200 réplicas, semente 20261119, mesmas réplicas para todas as especificações; IC = ±1,96 × EP bootstrap. *MQO:* WLS com `V32039`, EP de cluster por PSU (`V4617`/`V4618`); coeficiente de Branca. *Viés de corresidência atual (2014):* idades e desfechos do H1 — médio completo aos 19–24 e superior completo aos 25–29; Δ_S1 (DFL, "máximo", versão A) entre todos × entre `V0402` = 3; EP da diferença pelas mesmas réplicas de Rao–Wu. *Anos de estudo:* descritivo, fora da regra e do FDR. *Verificação de totais:* população residente por cor (`V4729`) contra a SIDRA da PNAD 2014 [tabela a localizar na hora; tolerância 0,5%]. |
| 2026-11-19 | Claude Code | **Complementos fixados antes de rodar (Desvio 47 → (a)).** *Regra §5:* Δ_S4 = DFL com o código "máximo dos dois" (o principal da §3), por versão A e B; Δ0 do R = bruta na **mesma amostra** de estimação (dentro do suporte); a bruta no universo inteiro da versão vai ao lado. *FDR:* BH dentro de cada versão (A, B), 6 testes cada, como na §5. *EF4.2 (Desvio 47 (a)):* Visita 5 de 2025 (e 2016 ao lado, como no EF2), peso `V1032`, corresidentes `V2005` 04/05/06 com origem observada; desfechos do H1 (médio completo `VD3004` ≥ 5 aos 19–24; superior completo `VD3004` = 7 aos 25–29); covariáveis = escolaridade máxima de responsável/cônjuge (`VD3004`, 4 grupos do EF2), décimo T4 da renda per capita sem a renda do jovem (construção do EF2), UF, `V1022`, `V1023`, idade e sexo; DFL e MQO; Rao–Wu 200; descritivo, sem regra. *EF4.3:* sem regra (como na §3). |
| 2026-11-19 | Claude Code | **Correção antes de rodar** (vista só a estrutura: frequências dos códigos do suplemento sem raça nem desfecho; 57.896 entrevistas realizadas, 41.006 com 25–64; 728 estratos, 6.318 PSU, 1 estrato com PSU única). (i) Erro meu na codificação acima: ginasial (c = 5) sem a 1ª série concluída é **G2** (o primário estava completo), não G1; G1 com s = 2 fica só para c ∈ {4, 7}. (ii) Área aos 15 ausente (`V32004` em branco, 189 casos) = categoria "ignorada". (iii) `V4745` = 8 (não determinado, 158 casos) sai da população. (iv) `V32015`/`V32029` = 2 prevalece sobre um código de ocupação preenchido. |
| 2026-11-19 | Claude Code | **EF4.3 — leituras fixadas antes de rodar (nenhum valor por UF lido; D4.4, R8.3.7 e E7 só publicaram totais nacionais).** Descritivo, ecológico, **sem regra e fora do FDR** (como na §3). Unidade: as 27 UFs. *(i) Segregação residencial (D4.4/R8.3.7, escala setor):* Censo 2022, agregados por setor (`censo2022_setores.parquet`), Branca × Negra (preta + parda), setores com contagem suprimida fora (contados por UF); por UF: D de Duncan dentro do município = média dos D municipais da UF ponderada pela população Branca + Negra; D aleatório (200 réplicas binomiais com a composição do município, semente 20261020, como no D4.4) e **D − aleatório** (principal); renda do responsável no setor, Branca ÷ Negra − 1 dentro do município (%). Funções do D4.4 (`bloco_integracao.duncan_dentro`, `linha_base`, `renda_bairro`) reaproveitadas. *(ii) Segregação escolar (E7):* Censo Escolar 2024, escolas em atividade com matrícula na educação básica, `QT_MAT_BAS_BRANCA` × `QT_MAT_BAS_PRETA` + `QT_MAT_BAS_PARDA`; por UF: D médio dentro dos municípios ponderado pelas matrículas negras (definição do E7) e % das matrículas sem cor/raça; sensibilidade: escolas com ≤ 50% sem cor/raça. *(iii) Δ por UF (PNADC):* janela 2025T3–2026T2 do EF1 (4 trimestres empilhados, peso `V1028` ÷ 4, EP linearizado Estrato/UPA), 25–64 anos, Branca × Negra, desfechos da EF4.1 (médio completo `VD3004` ≥ 5; superior completo `VD3004` = 7; NaN fora). Por UF: Δ0 = diferença de proporções Branca − Negra; **Δ condicional** = coeficiente de Branca no MQO (WLS) com dummies de idade (8 grupos de 5 anos), sexo (`V2007`), situação (`V1022`) e tipo de área (`V1023`), só efeitos principais. A PNADC não tem origem para adultos: este Δ é "no mesmo território fino, idade e sexo", **não** o Δ_S4 da EF4.1, e não se compara a ele. Supressão: Δ da UF sai se n_kish < 30 em alguma das raças ou CV do nível > 30%. *(iv) Leitura lado a lado:* tabela das 27 UFs e correlação de Spearman entre Δ condicional e cada índice (D − aleatório residencial; D escolar), só descritiva, sem IC nem teste; proibido ler como efeito do território (falácia ecológica; 27 pontos). *Verificação (regra 3):* D residencial e renda por UF recalculados em DuckDB SQL direto do parquet (1e-9; o aleatório não, por ser simulação); média das UFs ponderada reproduz o D dentro do município nacional publicado no D4.4, 0,2126 (1e-9); D escolar por UF em DuckDB (1e-9) e média ponderada = 0,264 do E7 (contra a tabela publicada, 1e-9); Δ0 por UF em SQL (1e-9); coeficiente do MQO por `numpy.linalg.lstsq` contra a solução QR do código (1e-9); EP do Δ0 por Taylor reescrito (1e-6). |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): seleção, peso próprio, estrato/UPA e `V0402` já fixados na §13 (19/11/2026) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2b, fonte externa): pesos da PNAD 2014: reponderação do IBGE cobre 2001–2012 (projeção de 2013); 2014 sem reponderação própria, marcado INFERIDO |
| 2026-12-19 | Claude Code | Marca "a confirmar" retirada (F2b das marcas restantes): tabela 262 do SIDRA (PNAD, população residente por cor ou raça, situação e sexo, com 2014), lida na API de metadados do SIDRA |

## 14. Decisões do Felipe

- 19/11/2026: "Desvio 46: (c) As duas, em limites" — versões A (morava com ao menos um aos 15) e B (todos, "não
  morava" como categoria) são principais; a sobra em limites cobre também essa escolha.
- 19/11/2026: "Desvio 47: (a) Visita 5 de 2025" — EF4.2 com a Visita 5 (renda sem o jovem como no EF2), janela recente
  = ano de 2025.
- 19/11/2026: "Desvio 48: a" — colunas linearmente dependentes removidas antes do ajuste (QR com pivoteamento;
  mesmo espaço de colunas), MQO de verificação por `lstsq`; rodada 1 relatada como descartada por bug, com os números ao lado.
- 19/11/2026: "seção 11 do EF4 aprovada" — §11 aprovada como redigida (rodada 2, 7ee949b). EF4.3 ainda não rodado.
- 19/11/2026: "proposta do EF4.3 aprovada, pode incluir na seção 11" — a frase proposta na §10 (EF4.3, 0568fb7) entra
  na §11 como redigida.
