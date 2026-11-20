# Ficha de pesquisa — `EF4` · Origem e território: a diferença de escolaridade persiste com a mesma origem?

| Campo | Valor |
|---|---|
| ID no plano | `EF4` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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
- Pessoas selecionadas para o suplemento (`V0305`), 25–64 anos [faixa a confirmar com a seleção do suplemento].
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
  2014 [a confirmar]) — a diferença é o viés de restringir a corresidentes, em 2014, nas mesmas idades.

**EF4.3 — território (ecológico, reuso):** segregação residencial (D4.4, R8.3.7) e escolar (E7) por UF ao lado de Δ
condicional por UF da PNADC — descritivo, sem regra.

## 4. População

- **EF4.1:** PNAD 2014, selecionados do suplemento, 25–64, Branca × Negra (Preta, Parda secundárias; Indígena só se
  n_kish ≥ 30). Peso do suplemento [a confirmar se há peso próprio; senão `V4729`].
- **EF4.2:** PNADC trimestral, corresidentes (`V2005` 04/05/06).

## 5. Método

- **Incerteza:** PNAD 2014: linearização com estrato e UPA da PNAD (`V4617`, `V4618`) [a confirmar]; DFL com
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
  totais da PNAD 2014 (população por raça) contra o publicado pelo IBGE na SIDRA [tabela a confirmar], tolerância 0,5%.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD 2014 (pessoas) | `V0305`, `V32001`–`V32033`, `V0302`, `V8005`, `V0404`, nível/anos de estudo, relação com o responsável, peso, estrato/UPA [a confirmar] | 2014 | `data/raw/pnad_anual/2014__Dados_20170323.zip` (ingestão nova, largura fixa) | público |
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
- **Pesos da PNAD 2014** não reponderados pós-Censo 2010 como 2002–2012? [a confirmar na nota técnica]; comparação de
  níveis com a PNADC só qualitativa.
- **Suporte comum:** combinações raras de origem; DFL sensível a pesos extremos (aparar em 1%/99% como sensibilidade).
- **Corresidência** (PNADC): seleção conhecida (H1); por isso a PNAD 2014 é a principal.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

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

## 14. Decisões do Felipe

- 19/11/2026: "Desvio 46: (c) As duas, em limites" — versões A (morava com ao menos um aos 15) e B (todos, "não
  morava" como categoria) são principais; a sobra em limites cobre também essa escolha.
- 19/11/2026: "Desvio 47: (a) Visita 5 de 2025" — EF4.2 com a Visita 5 (renda sem o jovem como no EF2), janela recente
  = ano de 2025.
- 19/11/2026: "Desvio 48: a" — colunas linearmente dependentes removidas antes do ajuste (QR com pivoteamento;
  mesmo espaço de colunas), MQO de verificação por `lstsq`; rodada 1 relatada como descartada por bug, com os números ao lado.
