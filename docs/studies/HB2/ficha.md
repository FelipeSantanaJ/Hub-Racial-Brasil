# Ficha de pesquisa — `HB2` · Condições do domicílio por raça do responsável (Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `HB2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Habitação) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Desenho de "entre × dentro" conforme Desvio 57 (b):
> decomposição individual na amostra pública + leitura por setor censitário com os agregados por setor, marcada
> ecológica. Só o layout do Censo foi lido. Depende de HB0.

## 1. Pergunta

Domicílios chefiados por pessoas negras têm piores condições de água, esgoto, banheiro, lixo, paredes, densidade e
posse, e a diferença de saneamento é entre regiões (UF, situação, tipo de setor; município e setor no ecológico) ou
dentro delas?

## 2. Tipo

`D`/`C`. Decomposição contábil; território é em parte consequência de processos ligados à raça (regra 4).

## 3. Estimando

Unidade principal: **domicílio** particular permanente ocupado, pela cor/raça do responsável (`P0170` = 01, `P0210`);
sensibilidade: **pessoas**, pela própria raça. Grupos: Branca, Preta, Parda, Negra, Indígena.

Indicadores (proporção de domicílios; códigos conferidos no layout e fixados na §13 antes de rodar):
- **I1 água:** rede geral de distribuição (`D0260` = 1); à parte, canalizada dentro de casa (`D0300`).
- **I2 esgoto adequado:** rede geral/pluvial ou fossa séptica ligada à rede (`D0250`; códigos a fixar).
- **I3 banheiro exclusivo** com chuveiro e vaso (`D0280` ≥ 1).
- **I4 lixo coletado** (`D0310`; coletado no domicílio ou em caçamba).
- **I5 paredes** de alvenaria com revestimento (`D0210` = 1).
- **I6 adensamento excessivo:** > 2 moradores por dormitório (`D0240`), como no HB1.
- **I7 posse:** próprio (já pago ou pagando) × alugado × cedido/outro (`D0190`).

Para cada indicador: diferença Negra − Branca (p.p.), Brasil e UF.

**Entre × dentro (I1, I2, I3, I4; principal = I2):** com células c = UF × situação (`D0140`) × tipo de setor (`D0120`),
Δ = Σ_c (s_N,c − s_B,c)·p̄_c + Σ_c s̄_c·(p_N,c − p_B,c), s = distribuição dos domicílios do grupo entre células, p =
proporção do indicador, barras = média dos dois grupos (decomposição simétrica). Parcela "dentro" W = segundo termo ÷ Δ.

**Ecológico por setor (Desvio 57 b):** para I1, I2, I4 (os que existirem nos agregados por setor): exposição média ao
indicador do setor, ponderada pela população negra e pela branca de cada setor (agregados `cor_ou_raca`); diferença de
exposição decomposta em entre municípios e entre setores dentro do município (mesma fórmula, células = município).

## 4. População

Domicílios particulares permanentes ocupados (`D0130` = 01) da amostra pública do Censo 2022, peso `D0110`; Brasil e
27 UFs. Ecológico: todos os setores com população residente e indicador disponível (universo).

## 5. Método

- **Incerteza:** a versão pública não traz estrato nem conglomerado [VERIFICADO: layout DOMI só com `D0010`, `D0020`,
  `D0100`, `D0110`, `D0120`, `D0140`]. EP por bootstrap de domicílios dentro de UF × situação (500 réplicas), tratado
  como **piso** (sem efeito de conglomerado). Ecológico: universo, sem EP de amostragem.
- **Regra entre × dentro (pré-fixada, I2 principal; I1, I3, I4 com a mesma regra):** "**a maior parte é dentro**" se o
  IC 95% de W ficar acima de 0,5; "**a maior parte é entre**" se abaixo de 0,5; senão "indeterminado". O mesmo para o
  ecológico (dentro do município × entre municípios), sem IC (universo): "dentro" se W > 0,5.
- **Família de testes (FDR):** 7 diferenças Negra − Branca nacionais (I1–I7; para I7, "próprio") + 4 regras W = 11,
  BH a 5%. UF: descritivo.
- **EMD:** 2,80 × EP (piso) da diferença.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30% por célula UF × raça; Indígena só nacional e onde passar.
- **Verificação independente:** ≥ 5 números (I1, I2 e I7 por raça do responsável, Brasil) contra a tabela do universo do
  Censo 2022 no SIDRA por cor/raça do responsável [tabela a confirmar] — fontes diferentes (amostra × universo),
  tolerância = 1 p.p., e a divergência é relatada; e reescrita em DuckDB SQL dos mesmos números da amostra (1e-9).
  W de I2 recalculado por segunda implementação (regressão com efeitos de célula; 1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Censo 2022, amostra pública | DOMI `D0110 D0120 D0130 D0140 D0190 D0210 D0240 D0250 D0260 D0280 D0300 D0310` + marcas; PESS `P0170 P0210` | 2022 | `censo_2022/microdados/<UF>.zip` | público |
| Censo 2022, agregados por setor | população por cor/raça; características do domicílio [arquivo a baixar] | 2022 | `censo_2022/Agregados_por_setores_*` | público |
| SIDRA, Censo 2022 | domicílios por cor/raça do responsável × características [tabela a confirmar] | 2022 | API SIDRA | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | A diferença de saneamento é sobretudo **entre** lugares (onde se mora) | W < 0,5 |
| H2 | A diferença é sobretudo **dentro** de lugares parecidos | W > 0,5 |
| H3 | No ecológico, a diferença é sobretudo entre setores do mesmo município (segregação local) | W_ecol > 0,5 |
| H4 | Posse não difere, condição física sim (como H3 da H3.4 na POF) | I7 próprio sem diferença detectada; I1–I6 com diferença |

## 8. O que refutaria

H1 por W com IC acima de 0,5; H2 por W com IC abaixo de 0,5. As duas saídas são possíveis.

## 9. Armadilhas

- **Raça do responsável** não é a raça de todos os moradores (HB0 mede a concordância).
- **Amostra pública** é subamostra; EP sem conglomerado é piso.
- **Ecológico** (setor) não é diferença individual; falácia ecológica.
- **Célula UF × situação × tipo de setor** é grossa: "dentro" pode esconder segregação fina (por isso o ecológico).
- **Território é mediadora** (regra 4): "entre" não quer dizer "não racial".
- Códigos de esgoto mudam entre fontes (lição do HB1): fixar pelo layout do Censo, não pelo da PNADC.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "A diferença de saneamento é regional, não racial" (ou o contrário).
- "Explicado pela região".
- Percentual sem dizer se é de domicílios (raça do responsável) ou de pessoas.
- Resultado ecológico por setor como se fosse individual.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |

## 14. Decisões do Felipe

- 20/11/2026, Desvio 58: "siga com as recomendações" → (a): a conferência amostra × universo (tolerância 1 p.p.) é feita na sensibilidade por pessoas (pela própria cor), com as tabelas SIDRA 6894 (I1), 7555 (I2) e 9938 (I7); a reescrita em DuckDB SQL (1e-9) segue na versão por responsável.
