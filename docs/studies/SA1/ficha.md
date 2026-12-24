# Ficha de pesquisa — `SA1` · Mortalidade por raça, padronizada por idade e sexo (SIM × Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `SA1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Denominador conforme Desvio 53 (b): principal em 2022 com o
> Censo; série 2015–2024 com denominador da PNADC só como sensibilidade. Depende de SA0 (qualidade do campo raça).

## 1. Pergunta

A mortalidade de pessoas negras é maior que a de pessoas brancas depois de padronizar por idade e sexo, e essa diferença
persiste dentro das UFs ou acompanha a composição etária e regional?

## 2. Tipo

`D`/`C`. Padronização é contabilidade de composição; não identifica causa da diferença.

## 3. Estimando

- **Taxa padronizada (método direto)** de mortalidade por 100 mil, por raça g ∈ {Branca, Preta, Parda, Negra = Preta +
  Parda, Indígena}: TP_g = Σ_a,s w_a,s · (D_g,a,s ÷ P_g,a,s), com a = 17 grupos quinquenais (0–4 … 75–79, 80+), s = sexo,
  w = estrutura da população total do Brasil no Censo 2022.
- **Três razões Negra ÷ Branca, 2022, Brasil:** bruta (R_b), padronizada por idade × sexo (R_as), padronizada por idade ×
  sexo × UF (R_asu: estrato = UF × a × s, peso = população total do Brasil por estrato).
- **Por grupo de causa** (capítulo da `CAUSABAS`): todas as causas; circulatórias (I00–I99); neoplasias (C00–D48);
  externas (V01–Y98); infecciosas e parasitárias (A00–B99, inclui covid B34.2 [no SIM 2022 o código é `B342`, §13 da
  SA0]); respiratórias (J00–J99); endócrinas e metabólicas (E00–E90). Mal definidas (R00–R99): só % por raça, ao lado.
- **Por UF:** TP_g por UF (Negra e Branca), 2022, com supressão.
- **Sensibilidades:** (i) óbitos médios 2022–2024 ÷ Censo 2022; (ii) ignorados redistribuídos proporcionalmente por UF ×
  idade × sexo; (iii) série 2015–2024 da R_as nacional com denominador da PNADC (população média anual de `V1028` por
  raça × idade × sexo; Desvio 53 b), marcada sensibilidade.

## 4. População

- **Numerador:** óbitos de residentes no Brasil (SIM), por UF de residência; idade conhecida (`IDADE` válida) e sexo
  conhecido; ignorados de idade/sexo relatados.
- **Denominador:** população residente do Censo 2022 por cor/raça × sexo × grupo de idade × UF (SIDRA 9606, nova seleção;
  universo, não amostra).
- **Exclusões:** Amarela (fora do recorte do projeto); cor/raça ignorada (sensibilidade (ii)); UF-ano fora pela SA0.

## 5. Método

- **Incerteza:** contagem de óbitos como Poisson com denominador fixo (Censo, universo); IC da TP pela aproximação gama
  (Fay & Feuer 1997, *Statistics in Medicine* 16(7), 791–801); IC da razão pelo delta do log. Na série (iii), EP = Poisson + EP da população
  PNADC por linearização (`linearizacao_taylor_estrato_upa`), combinados pelo delta.
- **Regra de composição × persistência (pré-fixada; todas as causas e cada grupo):** com L_b = ln R_b e L_asu = ln R_asu,
  - **"persiste"** se o IC 95% de R_asu excluir 1 **e** R_asu estiver do mesmo lado de 1 que R_as;
  - **"acompanha a composição"** se o IC 95% de R_asu estiver dentro de [0,95; 1,05];
  - **"indeterminado"** nos outros casos.
  - Relatado ao lado (sem regra): |L_asu| ÷ |L_b| e a troca de sinal entre R_b e R_as, se houver (a população negra é
    mais jovem; a bruta pode ficar abaixo de 1 com a padronizada acima [HIPÓTESE]).
- **Pergunta de tendência espúria:** responde a SA0 (troca de sinal entre alocações extremas) aplicada à série (iii); se
  a SA0 der "tendência espúria possível", a série (iii) não sustenta frase de tendência.
- **Família de testes (FDR):** 7 regras (todas as causas + 6 grupos), BH a 5%.
- **EMD:** 2,80 × EP realizado da ln R_asu (registrado ao lado).
- **Supressão:** célula raça × UF com < 20 óbitos não publica taxa; Indígena só nacional.
- **Verificação independente:** ≥ 5 números (TP Negra e Branca 2022 todas as causas; R_b, R_as, R_asu; R_asu
  circulatórias) recalculados em DuckDB SQL direto dos parquets e do JSON do SIDRA (1e-9); contagens nacionais de óbitos
  por raça 2022 conferidas com o TabNet/DATASUS quando acessível [a confirmar acesso] (tolerância 0).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `DTOBITO`, `IDADE`, `SEXO`, `RACACOR`, `CAUSABAS`, `CODMUNRES` | 2015–2024 | `data/raw/externos/datasus/sim/parquet` | público |
| Censo 2022 (SIDRA 9606) | população por cor/raça × sexo × idade × UF | 2022 | API SIDRA (nova seleção; MANIFEST) | público |
| PNADC trimestral | `V2010`, `V2009`, `V2007`, `UF`, `V1028`, `Estrato`, `UPA` | 2015–2024 | `data/raw/pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Mortalidade negra maior que a branca, além da composição | "persiste" com R_asu > 1 |
| H2 | A diferença é de composição etária/regional | "acompanha a composição" |
| H3 | Mortalidade negra menor depois de padronizar (sub-registro de raça no óbito ou composição) | "persiste" com R_asu < 1 |
| H4 | A tendência da série é artefato do preenchimento | SA0 "tendência espúria possível" |

## 8. O que refutaria

H1 é refutada por "acompanha a composição" ou por R_asu < 1 com IC excluindo 1; H2 por "persiste". As duas saídas são
possíveis pela regra do §5.

## 9. Armadilhas

- **Numerador × denominador de fontes diferentes:** raça no óbito declarada por terceiros (família, médico); no Censo,
  pelo morador. Se pardos forem registrados como brancos no óbito, a razão Negra ÷ Branca é subestimada [HIPÓTESE].
- **Ignorados** não aleatórios (podem se concentrar em grupos e UFs).
- **2022 é ano pós-covid**; 2020–2021 fora do principal por excesso de mortalidade.
- **Idade do SIM** em código composto (unidade + valor); conversão em anos testada.
- **Padronização com UF** não é controle de "região como causa"; território é mediadora em parte (regra 4 do mestre).
- **PNADC como denominador** (iii): a calibração dos pesos é por idade e sexo, não por raça; a população por raça é
  estimativa.

## 10. Resultados

<!-- r8f6:sa1:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa1.py`; leituras da §13 em 8a97535). Óbitos de 2022: 1.544.266;
fora por idade ignorada 2.337 e por sexo ignorado 626; UF de
residência inválida: 0. Denominador: Censo 2022 (universo, SIDRA 9606). Nenhum estrato da R_asu
saiu por população zero. Todos os números desta seção são [VERIFICADO] (script + verificação abaixo); leituras marcadas.

**Principal (2022, Negra ÷ Branca; R_b bruta, R_as padronizada por idade × sexo, R_asu por idade × sexo × UF):**

| Grupo | % cor ign. | óbitos Negra | óbitos Branca | R_b | R_as | R_asu | IC 95% R_asu | q (BH) | EMD ln R_asu | UF fora (SA0) | regra | hipótese |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| todas as causas | 1,9 | 698.842 | 775.575 | 0,708 | 0,953 | 0,947 | [0,944; 0,950] | 6.5e-197 | 0,005 | ES | **persiste** | H3 |
| circulatórias | 1,7 | 180.864 | 202.257 | 0,703 | 0,996 | 0,992 | [0,986; 0,999] | 3.9e-02 | 0,010 | ES | **persiste, dentro da margem de ±5%** | nenhuma (Desvio 59) |
| neoplasias | 1,8 | 98.980 | 134.667 | 0,578 | 0,764 | 0,803 | [0,795; 0,810] | 0.0e+00 | 0,013 | ES | **persiste** | H3 |
| externas | 1,4 | 91.318 | 57.143 | 1,251 | 1,305 | 1,268 | [1,254; 1,282] | 0.0e+00 | 0,016 | — | **persiste** | H1 |
| infecciosas (inclui covid) | 2,1 | 57.267 | 68.512 | 0,657 | 0,897 | 0,905 | [0,894; 0,916] | 3.6e-57 | 0,017 | ES | **persiste** | H3 |
| respiratórias | 1,8 | 72.279 | 96.526 | 0,589 | 0,864 | 0,853 | [0,844; 0,862] | 1.2e-188 | 0,015 | ES | **persiste** | H3 |
| endócrinas e metabólicas | 1,9 | 43.931 | 45.613 | 0,757 | 1,074 | 1,003 | [0,988; 1,018] | 6.9e-01 | 0,021 | ES | **acompanha a composição** | H2 |

- **Todas as causas:** TP Negra 723,5 [721,8; 725,2] × Branca 759,4
  [757,7; 761,1] por 100 mil (estrutura do Brasil 2022). A bruta (0,708) fica muito
  abaixo de 1 porque a população negra é mais jovem; padronizar leva a razão para 0,953, e a UF quase não muda
  (0,947). **A taxa padronizada negra fica abaixo da branca, e a regra dá "persiste" com R_asu < 1 → H3; H1
  refutada para todas as causas.** A ficha não separa as duas leituras de H3 (sub-registro de raça no óbito × mortalidade
  de fato menor) — ver a cadeia abaixo.
- **Externas:** única causa com H1 (R_asu 1,268); a diferença vem dos pardos (R_as
  1,437); entre pretos a R_as é
  0,781.
- **Endócrinas:** "acompanha a composição" (H2): a bruta 0,757 vira 1,074
  com idade × sexo (troca de sinal) e 1,003 com UF.
- **Circulatórias — sobreposição na regra (Desvio 59):** IC da R_asu [0,9855; 0,9994] exclui 1
  **e** cabe em [0,95; 1,05]. O §5 não diz qual saída prevalece. Desvio 59 decidido pelo Felipe
  (20/11/2026, "siga com suas recomendações") → (c): rótulo próprio "persiste, dentro da margem de ±5%", **sem
  H1/H2/H3** e sem frase pública. **Ajuste da regra feito depois de ver o resultado** (marcado); vale para principal e
  sensibilidades, e não muda a saída de nenhuma outra causa no principal. A sensibilidade (i) troca o lado de 1 (R_asu
  1,015).
- **Neoplasias, respiratórias, infecciosas:** "persiste" com R_asu < 1 (H3); nas sensibilidades,
  sempre abaixo de 1 (infecciosas (i) e todas as causas (i), 2022–2024, caem na margem de ±5%).

**Outras raças ÷ Branca (nacional; Indígena só nacional):**

| Grupo | Raça | óbitos | TP (100 mil) | R_b ÷ Branca | R_as ÷ Branca | IC 95% R_as |
|---|---|---|---|---|---|---|
| todas as causas | Preta | 128.031 | 642,8 | 0,708 | 0,846 | [0,841; 0,851] |
| todas as causas | Parda | 570.811 | 743,7 | 0,708 | 0,979 | [0,976; 0,983] |
| todas as causas | Negra | 698.842 | 723,5 | 0,708 | 0,953 | [0,950; 0,956] |
| todas as causas | Indígena | 5.287 | 559,4 | 0,486 | 0,737 | [0,716; 0,758] |
| externas | Preta | 10.900 | 48,4 | 0,815 | 0,781 | [0,765; 0,797] |
| externas | Parda | 80.418 | 89,0 | 1,349 | 1,437 | [1,422; 1,453] |
| externas | Negra | 91.318 | 80,8 | 1,251 | 1,305 | [1,291; 1,319] |
| externas | Indígena | 777 | 67,3 | 0,977 | 1,086 | [1,008; 1,171] |

Pretos ficam mais abaixo de 1 que pardos em todas as causas e nas externas. [INFERIDO] É o padrão esperado se parte dos
óbitos de pessoas que se declaram pretas no Censo for registrada como parda ou branca no atestado (cor informada por
terceiros); o dado não tem linkage para medir isso.

**Mal definidas (R00–R99), % dos óbitos de cada raça, 2022:** Branca 4,52%,
Negra 6,16%, Preta 6,94%, Parda
5,98%, Indígena 8,61%. Causa mal definida
é mais comum nos óbitos de pessoas negras, o que subestima as taxas por causa específica delas frente às de brancos
[INFERIDO].

**Sensibilidades (sem FDR):**

| Grupo | Sensibilidade | R_as | R_asu | IC 95% R_asu | regra (sem FDR) |
|---|---|---|---|---|---|
| todas as causas | (i) óbitos 2022–2024 ÷ 3 × Censo | 0,972 | 0,967 | [0,963; 0,970] | persiste, dentro da margem de ±5% |
| todas as causas | (ii) ignorados repartidos | 0,958 | 0,948 | [0,945; 0,952] | persiste |
| todas as causas | com UFs fora pela SA0 | 0,954 | 0,949 | [0,945; 0,952] | persiste |
| todas as causas | só 5 anos ou mais | 0,948 | 0,943 | [0,940; 0,946] | persiste |
| circulatórias | (i) óbitos 2022–2024 ÷ 3 × Censo | 1,021 | 1,015 | [1,008; 1,023] | persiste, dentro da margem de ±5% |
| circulatórias | (ii) ignorados repartidos | 1,002 | 0,994 | [0,987; 1,001] | acompanha a composição |
| circulatórias | com UFs fora pela SA0 | 0,997 | 0,994 | [0,987; 1,001] | acompanha a composição |
| circulatórias | só 5 anos ou mais | 0,996 | 0,993 | [0,986; 0,999] | persiste, dentro da margem de ±5% |
| neoplasias | (i) óbitos 2022–2024 ÷ 3 × Censo | 0,795 | 0,832 | [0,825; 0,840] | persiste |
| neoplasias | (ii) ignorados repartidos | 0,768 | 0,804 | [0,796; 0,811] | persiste |
| neoplasias | com UFs fora pela SA0 | 0,765 | 0,804 | [0,797; 0,811] | persiste |
| neoplasias | só 5 anos ou mais | 0,764 | 0,803 | [0,795; 0,810] | persiste |
| externas | (i) óbitos 2022–2024 ÷ 3 × Censo | 1,319 | 1,280 | [1,266; 1,295] | persiste |
| externas | (ii) ignorados repartidos | 1,308 | 1,269 | [1,255; 1,284] | persiste |
| externas | com UFs fora pela SA0 | 1,305 | 1,268 | [1,254; 1,282] | persiste |
| externas | só 5 anos ou mais | 1,308 | 1,270 | [1,256; 1,285] | persiste |
| infecciosas (inclui covid) | (i) óbitos 2022–2024 ÷ 3 × Censo | 0,985 | 0,982 | [0,968; 0,996] | persiste, dentro da margem de ±5% |
| infecciosas (inclui covid) | (ii) ignorados repartidos | 0,902 | 0,906 | [0,895; 0,917] | persiste |
| infecciosas (inclui covid) | com UFs fora pela SA0 | 0,897 | 0,906 | [0,896; 0,918] | persiste |
| infecciosas (inclui covid) | só 5 anos ou mais | 0,891 | 0,902 | [0,891; 0,913] | persiste |
| respiratórias | (i) óbitos 2022–2024 ÷ 3 × Censo | 0,869 | 0,865 | [0,856; 0,874] | persiste |
| respiratórias | (ii) ignorados repartidos | 0,869 | 0,854 | [0,845; 0,863] | persiste |
| respiratórias | com UFs fora pela SA0 | 0,863 | 0,853 | [0,844; 0,862] | persiste |
| respiratórias | só 5 anos ou mais | 0,859 | 0,850 | [0,841; 0,859] | persiste |
| endócrinas e metabólicas | (i) óbitos 2022–2024 ÷ 3 × Censo | 1,080 | 1,013 | [0,998; 1,028] | acompanha a composição |
| endócrinas e metabólicas | (ii) ignorados repartidos | 1,081 | 1,004 | [0,990; 1,019] | acompanha a composição |
| endócrinas e metabólicas | com UFs fora pela SA0 | 1,074 | 1,004 | [0,990; 1,019] | acompanha a composição |
| endócrinas e metabólicas | só 5 anos ou mais | 1,073 | 1,003 | [0,988; 1,017] | acompanha a composição |

**Por UF, todas as causas (R_as Negra ÷ Branca, pesos do Brasil; ≥ 20 óbitos por raça):**

| UF | % cor ign. | TP Negra | TP Branca | R_as | IC 95% | publica |
|---|---|---|---|---|---|---|
| SC | 1,5 | 406 | 755 | 0,54 | [0,52; 0,56] | sim |
| PR | 1,5 | 568 | 842 | 0,67 | [0,66; 0,69] | sim |
| RS | 0,5 | 586 | 828 | 0,71 | [0,69; 0,72] | sim |
| SP | 1,1 | 636 | 797 | 0,80 | [0,79; 0,80] | sim |
| MG | 1,8 | 662 | 725 | 0,91 | [0,90; 0,92] | sim |
| RO | 1,5 | 763 | 815 | 0,94 | [0,90; 0,98] | sim |
| RJ | 0,6 | 798 | 827 | 0,97 | [0,96; 0,98] | sim |
| GO | 2,2 | 721 | 744 | 0,97 | [0,95; 0,99] | sim |
| MT | 0,7 | 727 | 743 | 0,98 | [0,95; 1,01] | sim |
| DF | 3,5 | 565 | 572 | 0,99 | [0,95; 1,02] | sim |
| MS | 0,5 | 804 | 801 | 1,00 | [0,98; 1,03] | sim |
| AP | 4,0 | 765 | 761 | 1,01 | [0,92; 1,10] | sim |
| ES | 11,6 | 634 | 606 | 1,05 | [1,02; 1,07] | não (fora pela SA0) |
| RN | 3,9 | 706 | 666 | 1,06 | [1,03; 1,09] | sim |
| RR | 2,5 | 785 | 720 | 1,09 | [0,99; 1,20] | sim |
| AC | 3,4 | 717 | 648 | 1,11 | [1,02; 1,20] | sim |
| TO | 2,4 | 709 | 636 | 1,11 | [1,06; 1,17] | sim |
| SE | 2,1 | 754 | 661 | 1,14 | [1,10; 1,18] | sim |
| PI | 4,4 | 733 | 616 | 1,19 | [1,15; 1,23] | sim |
| PA | 1,1 | 754 | 631 | 1,19 | [1,17; 1,22] | sim |
| BA | 3,7 | 755 | 611 | 1,24 | [1,22; 1,26] | sim |
| MA | 1,7 | 713 | 573 | 1,24 | [1,21; 1,28] | sim |
| PE | 1,2 | 883 | 707 | 1,25 | [1,23; 1,27] | sim |
| AM | 1,7 | 804 | 628 | 1,28 | [1,23; 1,33] | sim |
| CE | 0,9 | 799 | 575 | 1,39 | [1,36; 1,41] | sim |
| PB | 5,2 | 875 | 534 | 1,64 | [1,60; 1,68] | sim |
| AL | 5,2 | 931 | 562 | 1,66 | [1,60; 1,71] | sim |

R_as com IC acima de 1 em 13 UFs (RN, AC, TO, SE, PI, PA, BA, MA, PE, AM, CE, PB, AL) e abaixo de 1 em 8
(SC, PR, RS, SP, MG, RO, RJ, GO). Todas as UFs publicáveis do Sul e do Sudeste ficam abaixo de 1; todas as do Nordeste, acima;
no Norte, a maioria acima (RO abaixo); no Centro-Oeste, perto de 1.
[INFERIDO] Isso é compatível tanto com mortalidade de fato diferente entre regiões quanto com classificação de cor no
óbito que varia por região (pardos registrados como brancos onde a população branca é maioria); a ficha não separa as duas.
Padronizar por UF é descrição, não "controle de confusão regional"; território é em parte mediador (regra 4).

**Série (iii), todas as causas, denominador PNADC (sensibilidade; Desvio 53 b):**

| Ano | R_as (den. PNADC) | IC 95% | EP ln (Poisson) | EP ln (população) | UF fora |  |
|---|---|---|---|---|---|---|
| 2015 | 0,901 | [0,880; 0,922] | 0,0019 | 0,0117 | AL,ES |  |
| 2016 | 0,906 | [0,885; 0,926] | 0,0019 | 0,0114 | AL,ES |  |
| 2017 | 0,905 | [0,885; 0,925] | 0,0018 | 0,0111 | AL,ES |  |
| 2018 | 0,880 | [0,860; 0,900] | 0,0018 | 0,0114 | AL,ES |  |
| 2019 | 0,872 | [0,853; 0,892] | 0,0018 | 0,0113 | AL,ES |  |
| 2020 | 1,003 | [0,975; 1,031] | 0,0017 | 0,0139 | AL,ES | covid |
| 2021 | 0,912 | [0,889; 0,935] | 0,0015 | 0,0127 | AL,ES | covid |
| 2022 | 0,935 | [0,913; 0,958] | 0,0017 | 0,0120 | ES |  |
| 2023 | 0,950 | [0,929; 0,973] | 0,0017 | 0,0117 | ES |  |
| 2024 | 0,929 | [0,907; 0,951] | 0,0016 | 0,0119 | — |  |

O EP vem quase todo da população estimada pela PNADC. Em 2022 a R_as com a PNADC (0,935) fica
abaixo da com o Censo (0,953): as duas fontes classificam a cor de forma diferente. A SA0 deu "robusta à
completude" para todas as causas, mas a ficha não pré-registrou teste de tendência: a série é **descritiva** (sem
afirmação de queda ou alta). [VERIFICADO os valores; INFERIDO a leitura]

**Cadeia de porquês (regra 10), todas as causas:**
1. Por que a taxa bruta negra é menor? Composição etária (população mais jovem). Dado: SIDRA 9606. Refutaria: R_as ≈ R_b.
   Não refutada (R_b 0,708 → R_as 0,953).
2. Por que, padronizada, ainda fica abaixo de 1? Hipóteses: (a) mortalidade negra de fato menor; (b) cor registrada no
   óbito (por terceiros) mais "branca" que a autodeclarada no Censo; (c) mais causa mal definida e mais cor ignorada nos
   óbitos de negros. Dado: SIM + Censo, sem linkage. Refutaria (b): R_as igual em pretos e pardos e sem gradiente
   regional — os dois aparecem, o que não confirma (b) mas a mantém de pé.
3. **Ponto de parada: limite do dado** — sem linkage óbito × autodeclaração (ou estudo de concordância), (a) e (b) não se
   separam. Não é "fim da explicação".

Verificação independente (`r8_f6_verif_sa1.csv`): **18 de 18** dentro da tolerância (maior diferença 1.3e-15). Inclui as contagens nacionais de óbitos por raça de 2022 conferidas com o
TabNet/DATASUS (tolerância 0; cópia em `docs/auditoria/r8_f6_sa1_tabnet_2022.txt`).
<!-- r8f6:sa1:fim -->

## 11. Afirmações permitidas

<!-- r8f6:sa1:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "Em 2022, a taxa de mortalidade (todas as causas) registrada para pessoas negras foi 5% menor que a
   de pessoas brancas depois de padronizar por idade e sexo (razão 0,95); sem padronizar, 29%
   menor, porque a população negra é mais jovem. A cor no óbito é informada por terceiros e a do Censo pelo morador;
   essa diferença pode puxar a razão para baixo. 1,9% dos óbitos não têm cor." (sempre com as três
   frases juntas; nunca "negros morrem menos")
2. "Por causas externas, a taxa padronizada de pessoas negras foi 30% maior que a de brancas em 2022
   (27% padronizando também por UF); entre pardos, 44% maior." (com a % de cor ignorada ao lado; sem causa)
3. "A razão padronizada Negra ÷ Branca varia entre UFs, de 0,54 a 1,66: abaixo de 1 em todas
   as UFs do Sul e do Sudeste e acima em todas as do Nordeste." (descritivo; nunca como efeito da região)
4. Circulatórias: nenhuma frase pública (Desvio 59 → (c)).
<!-- r8f6:sa1:s11:fim -->

## 12. Afirmações proibidas

- "A mortalidade negra é maior **por causa** do racismo" ou "não tem relação com racismo" (padronização não identifica).
- Taxa por raça sem a % de cor/raça ignorada ao lado.
- "A mortalidade negra caiu/subiu" a partir da série (iii) se a SA0 der "tendência espúria possível".
- Misturar taxa bruta e padronizada na mesma frase sem dizer qual é qual.
- "Controlando por UF" como "eliminando a confusão regional" (é padronização descritiva).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa por raça calculada; vistos só a estrutura do JSON do SIDRA 9606 quinquenal — 21 grupos 0–4 … 100+, `D4N` Total/Branca/Preta/Amarela/Parda/Indígena, `D5N` Homens/Mulheres, Brasil `NC`=1 e UF `NC`=3 — e as saídas da SA0 `r8_f6_q_completude.csv`/`r8_f6_q_regras.csv`/`r8_f6_q_tendencia.csv`). **SIM** (`parquet_f6`, como a SA0): ano = `substr(DTOBITO,5,4)`; UF = 2 primeiros dígitos de `CODMUNRES` (fora das 27 → excluído e contado); raça = `RACACOR` aparado: 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2,4}, 3 Amarela fora, ignorada = ∉ {1,…,5}; sexo = `SEXO` ∈ {'1' M, '2' F}, outro → excluído e contado; idade em anos = 0 se `IDADE` 1º dígito 0–3 (< 1 ano), `IDADE` − 400 se 400–499, 100 + (`IDADE` − 500) se 500–599, outro → excluído e contado. Grupos de causa pelos 3 primeiros caracteres de `CAUSABAS`, iguais aos da SA0 (covid = `B342`, dentro de infecciosas). **Idade:** 17 grupos, 80+ = soma de 80–84 … 100+ do SIDRA. **Pesos:** w_a,s = pop. Total (`D4N`=Total, inclui Amarela e sem declaração) Brasil 2022 ÷ soma; na R_asu, w_u,a,s = pop. Total da UF × a × s ÷ Brasil; estrato com P_g = 0 para alguma das raças comparadas sai das duas, pesos renormalizados, contagem relatada. **UF fora pela SA0:** UF-ano-recorte com `uf_acima_10` em `r8_f6_q_completude.csv` sai do numerador e do denominador do nacional e da R_asu (em 2022: ES em todas, circulatórias, endócrinas, infecciosas, neoplasias, respiratórias e mal definidas; externas sem exclusão); com ES como sensibilidade relatada. Óbitos < 1 ano (SA0: nacional não avaliável em 2015–2022) ficam no grupo 0–4 no principal; ao lado, sem regra, R_as e R_asu só com 5 anos ou mais. **Incerteza:** Var(TP) = Σ w² D ÷ P²; IC da TP por Fay–Feuer (gama com y²/v e, no superior, (y + w_max)²/(v + w_max²)); Var(ln R) = Var(TP_N)/TP_N² + Var(TP_B)/TP_B²; IC Wald no log; p de z = ln R_asu ÷ EP. **FDR:** BH nas 7 R_asu; "persiste" exige também q_BH < 0,05 (se o IC excluir 1 e q ≥ 0,05 → "indeterminado (FDR)"). **Preta, Parda, Indígena ÷ Branca:** R_b e R_as nacionais (Indígena sem R_asu e sem UF). **Sensibilidade (i):** soma dos óbitos 2022–2024 ÷ (3 × Censo 2022), UF fora se fora em qualquer dos três anos naquele recorte. **(ii):** ignorados repartidos pela distribuição das raças conhecidas (1–5) dentro de UF × a × s (UF × a × s sem conhecidos: ficam fora, contados). **(iii):** PNADC `pnadc_extraido_v2` (`V2010` mesmos códigos, `V2009` idade, `V2007` sexo 1/2, `UF`, `V1028`, `Estrato`, `UPA`): P̂ do ano = Σ dos 4 trimestres de `V1028` ÷ 4 por raça × a × s (Brasil, sem as UFs fora no ano para "todas"); pesos w do Censo 2022; Var(P̂) por linearização Estrato/UPA (z = `V1028`/4 empilhando os 4 trimestres, UPA como conglomerado) e Var(ln R_as) = Poisson + delta dos 68 totais (34 células × N, B); 2020–2021 marcadas covid; frase de tendência só se a SA0 "todas" = "robusta à completude" (é). **Verificação:** TP Negra e Branca 2022 (todas), R_b, R_as, R_asu (todas), R_asu circulatórias e EP de ln R_asu (todas) recalculados em DuckDB SQL escrito à parte, direto dos parquets e do JSON (1e-9; EP 1e-6); na (iii), R_as de 2019 por SQL (1e-9) e EP por implementação separada da linearização (somas por UPA em pandas, 1e-6). TabNet: tentado; se inacessível, registrado como não verificado. |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): covid = `B342` no SIM 2022, fixado na §13 da SA0 |

## 14. Decisões do Felipe

- 20/11/2026 — Desvio 59 (sobreposição de "persiste" e "acompanha a composição" no §5): "siga com suas recomendações" →
  (c) rótulo próprio "persiste, dentro da margem de ±5%", sem H1/H2/H3 e sem frase pública (circulatórias). Decisão tomada
  depois de ver o resultado; marcada como tal. §11 segue como proposta (sem aprovação explícita).
- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["SA1"]`). Texto público só na Fase 8.
