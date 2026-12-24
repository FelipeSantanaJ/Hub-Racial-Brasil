# Ficha de pesquisa — `VI1` · Homicídio por raça, idade e UF (SIM × Censo 2022); óbitos por intervenção legal

| Campo | Valor |
|---|---|
| ID no plano | `VI1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Violência) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Mesma regra de denominador da SA1 (Desvio 53 b). Intervenção
> legal pelo SIM (Y35), com o rótulo do registro (Desvio 56 a). Definição de homicídio igual à do EF5 R2. Depende de VI0.

## 1. Pergunta

A taxa de homicídio de pessoas negras é maior que a de brancas depois de padronizar por idade, sexo e UF, e quanto pesam
a idade, a UF e a reclassificação de causa nessa diferença?

## 2. Tipo

`D`/`C`. Nenhuma afirmação causal.

## 3. Estimando

- **Homicídio** = `CAUSABAS` X85–Y09, Y35–Y36 (EF5 R2). Taxa por 100 mil, por raça g ∈ {Branca, Preta, Parda, Negra,
  Indígena}, idade (0–14, 15–29, 30–49, 50+; quinquenal na padronização), sexo, UF, 2022 (denominador Censo 2022).
- **Razões Negra ÷ Branca, 2022, Brasil:** bruta (R_b), padronizada por idade × sexo (R_as), padronizada por idade ×
  sexo × UF (R_asu), como na SA1.
- **Reclassificação:** R_asu com 100% dos Y10–Y34 (intenção indeterminada) somados aos homicídios (limite).
- **Óbitos registrados no SIM como intervenção legal (Y35)**: contagem e taxa por 100 mil por raça, Brasil e grande
  região, 2022–2024 agregados; série 2015–2024 em contagem.
- **Sensibilidades:** óbitos médios 2022–2024 ÷ Censo 2022; série 2015–2024 da R_as nacional com denominador PNADC
  (Desvio 53 b).

## 4. População

Óbitos de residentes (SIM), UF de residência; idade e sexo conhecidos. Denominador: Censo 2022 (SIDRA 9606, mesma
seleção da SA1). Exclusões: Amarela; UF-ano fora pela VI0.

## 5. Método

- **Incerteza:** Poisson com denominador fixo; TP por gama; razões pelo delta do log (como SA1).
- **Regra (pré-fixada):** "**persiste**" se o IC 95% de R_asu excluir 1 **e** o limite de reclassificação (100% dos
  Y10–Y34) também tiver IC excluindo 1 do mesmo lado; "**acompanha a composição**" se o IC de R_asu estiver dentro de
  [0,95; 1,05]; senão "indeterminado".
- **Intervenção legal (Y35):** descritivo, sem regra; sempre com o rótulo "registrado no SIM como intervenção legal" e a
  ressalva de subnotificação.
- **Família de testes (FDR):** 2 regras (homicídio todas as idades; homicídio 15–29), BH a 5%.
- **EMD:** 2,80 × EP realizado da ln R_asu.
- **Supressão:** < 20 óbitos por célula não publica taxa; Indígena só nacional.
- **Verificação independente:** ≥ 5 números (taxa Negra e Branca 2022 todas as idades; R_as; R_asu; taxa Y35 Negra
  2022–24) em DuckDB SQL (1e-9); taxa 15–29 Negra e Branca 2022 tem de reproduzir o EF5 R2 (Negra 68,8 e a Branca do mesmo
  CSV do EF5; 1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `CAUSABAS`, `IDADE`, `SEXO`, `RACACOR`, `CODMUNRES`, `DTOBITO` | 2015–2024 | `datasus/sim/parquet` | público |
| Censo 2022 (SIDRA 9606) | população por cor/raça × sexo × idade × UF | 2022 | API SIDRA (seleção da SA1) | público |
| PNADC trimestral | população por raça (sensibilidade) | 2015–2024 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Homicídio maior entre negros além de idade, sexo e UF | "persiste" com R_asu > 1 |
| H2 | A diferença é de composição (jovem, homem, UF violenta) | "acompanha a composição" |
| H3 | A diferença depende de como a causa é classificada | R_asu e o limite de reclassificação em lados diferentes de 1 → "indeterminado" |

## 8. O que refutaria

H1 por "acompanha a composição" ou R_asu < 1; H2 por "persiste". As saídas são possíveis.

## 9. Armadilhas

- **Numerador × denominador** de fontes diferentes (como SA1).
- **Intenção indeterminada** pode esconder homicídios de forma desigual entre UFs e raças.
- **Y35** subnotificado; não é "letalidade policial" completa.
- **UF como padronização** não é controle; território é mediadora.
- **Homicídio por UF de residência**, não de ocorrência.

## 10. Resultados

<!-- r8f6:vi1:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_vi1.py`; leituras da §13 em 6c9b426; código e verificação em
f4985ca, antes de rodar). Homicídios de residentes em 2022 (X85–Y09, Y35–Y36): 46.409; fora por idade
ignorada 563 e por sexo ignorado 76; UF inválida 0.
Nenhuma UF fora pela VI0 em 2022 (homicídio e homicídio 15–29). Denominador: Censo 2022 (SIDRA 9606). Nenhum estrato
da R_asu saiu por população zero. Números [VERIFICADO] (script + verificação abaixo); leituras marcadas.

**Principal (2022, Negra ÷ Branca; TP por 100 mil com estrutura idade × sexo do Brasil; R_b bruta, R_as idade × sexo,
R_asu idade × sexo × UF; limite = mesmo cálculo somando 100% das mortes de intenção indeterminada, Y10–Y34):**

| Regra | % cor ign. | % indeterminada | óbitos Negra | óbitos Branca | TP Negra | TP Branca | R_b | R_as | R_asu | IC 95% R_asu | limite R_asu (+100% Y10–Y34) | IC 95% limite | q (BH) | EMD ln R_asu | regra | hipótese |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| homicídio, todas as idades | 1,1 | 24,9 | 35.194 | 9.855 | 29,6 | 11,8 | 2,796 | 2,504 | 2,180 | [2,127; 2,234] | 1,886 | [1,849; 1,924] | 0.0e+00 | 0,035 | **persiste** | H1 |
| homicídio, 15–29 | 1,0 | 11,1 | 18.550 | 3.954 | 68,1 | 22,4 | 3,109 | 3,035 | 2,563 | [2,468; 2,661] | 2,450 | [2,367; 2,536] | 0.0e+00 | 0,054 | **persiste** | H1 |

- **Todas as idades:** TP Negra 29,6 [29,3; 29,9] × Branca
  11,8 [11,6; 12,1] por 100 mil. Padronizar por idade e sexo leva a razão
  de 2,80 para 2,50; por UF também, para 2,18. Em escala log, 89% da razão
  bruta fica depois de idade × sexo e 76% depois de idade × sexo × UF. O limite com todos os Y10–Y34
  (1,89 [1,85; 1,92]) também exclui 1 do mesmo lado. **Regra:
  "persiste" com R_asu > 1 → H1 não refutada; H2 refutada (IC longe de [0,95; 1,05]); H3 refutada (R_asu e limite do
  mesmo lado de 1).**
- **15–29:** R_b 3,11 → R_as 3,04 → R_asu 2,56 [2,47; 2,66];
  limite 2,45 [2,37; 2,54] → **"persiste" → H1**. A indeterminada pesa
  menos nessa faixa (11,1% contra 24,9% em todas as idades).
- O EMD (2,80 × EP) é pequeno perto das razões observadas: poder não é questão aqui.
- **Âncora EF5 R2:** taxa bruta 15–29 no universo do EF5 Negra 68,8 × Branca
  22,1 = publicado no EF5 (diferença 0). Com sexo conhecido, as contagens são as mesmas: nenhum homicídio 15–29 de negro ou branco com sexo ignorado em 2022. A TP 15–29 da tabela acima (68,1) difere da bruta
  (68,8) porque é padronizada por idade quinquenal × sexo dentro da faixa — estimandos diferentes.

**Por raça (2022, padronizada por idade × sexo; Indígena só nacional):**

| Recorte | Raça | óbitos | TP (por 100 mil) | IC 95% | R_b ÷ Branca | R_as ÷ Branca | IC 95% R_as |
|---|---|---|---|---|---|---|---|
| homicídio, todas as idades | Preta | 4.002 | 17,0 | [16,4; 17,5] | 1,73 | 1,44 | [1,38; 1,49] |
| homicídio, todas as idades | Parda | 31.192 | 32,8 | [32,4; 33,1] | 3,03 | 2,77 | [2,71; 2,84] |
| homicídio, todas as idades | Negra | 35.194 | 29,6 | [29,3; 29,9] | 2,80 | 2,50 | [2,45; 2,56] |
| homicídio, todas as idades | Indígena | 202 | 17,1 | [14,7; 19,8] | 1,47 | 1,45 | [1,25; 1,67] |
| homicídio, 15–29 | Preta | 2.128 | 41,0 | [39,2; 42,7] | 1,96 | 1,83 | [1,73; 1,92] |
| homicídio, 15–29 | Parda | 16.422 | 74,5 | [73,4; 75,7] | 3,37 | 3,32 | [3,21; 3,44] |
| homicídio, 15–29 | Negra | 18.550 | 68,1 | [67,1; 69,1] | 3,11 | 3,04 | [2,93; 3,14] |
| homicídio, 15–29 | Indígena | 91 | 27,4 | [22,1; 33,8] | 1,24 | 1,22 | [0,99; 1,51] |

[VERIFICADO] A razão vem sobretudo dos pardos: R_as Parda 2,77 × Preta
1,44 (todas as idades). [INFERIDO] O padrão é o mesmo das causas externas na SA1 (pretos
abaixo de pardos); a ficha não separa composição regional, classificação de cor no óbito e risco de fato.

**Faixa etária × sexo (2022, padronizada por idade quinquenal × sexo dentro da faixa; descritivo, fora do FDR):**

| Faixa | Sexo | óbitos Negra | óbitos Branca | TP Negra | TP Branca | R_as | IC 95% |
|---|---|---|---|---|---|---|---|
| 0-14 | ambos | 344 | 119 | 1,5 | 0,7 | 2,12 | [1,72; 2,61] |
| 0-14 | homens | 239 | 63 | 2,0 | 0,7 | 2,73 | [2,07; 3,60] |
| 0-14 | mulheres | 105 | 56 | 0,9 | 0,7 | 1,42 | [1,02; 1,96] |
| 15-29 | ambos | 18.550 | 3.954 | 68,1 | 22,4 | 3,04 | [2,93; 3,14] |
| 15-29 | homens | 17.565 | 3.592 | 128,4 | 40,8 | 3,15 | [3,04; 3,26] |
| 15-29 | mulheres | 985 | 362 | 7,4 | 4,0 | 1,86 | [1,65; 2,10] |
| 30-49 | ambos | 13.152 | 4.178 | 36,9 | 16,6 | 2,23 | [2,15; 2,31] |
| 30-49 | homens | 12.060 | 3.670 | 69,7 | 30,2 | 2,30 | [2,22; 2,39] |
| 30-49 | mulheres | 1.092 | 508 | 6,1 | 3,7 | 1,64 | [1,48; 1,83] |
| 50+ | ambos | 3.148 | 1.604 | 10,7 | 6,0 | 1,78 | [1,67; 1,89] |
| 50+ | homens | 2.818 | 1.363 | 20,9 | 11,3 | 1,84 | [1,73; 1,97] |
| 50+ | mulheres | 330 | 241 | 2,2 | 1,6 | 1,37 | [1,16; 1,62] |

A razão é maior em 15-29 (3,04) e menor em 50+ (1,78); entre mulheres é menor que entre homens em 4 de 4 faixas.

**Sensibilidade (i): óbitos 2022–2024 ÷ 3 com o Censo 2022:**

| Recorte | Numerador | R_b | R_as | R_asu | IC 95% R_asu |
|---|---|---|---|---|---|
| homicídio, todas as idades | homicídio | 2,843 | 2,555 | 2,217 | [2,162; 2,274] |
| homicídio, todas as idades | + 100% dos Y10–Y34 | 2,143 | 2,070 | 1,905 | [1,867; 1,943] |
| homicídio, 15–29 | homicídio | 3,187 | 3,113 | 2,624 | [2,523; 2,729] |
| homicídio, 15–29 | + 100% dos Y10–Y34 | 2,917 | 2,852 | 2,505 | [2,417; 2,596] |

Mesma leitura nas duas regras (R_asu e limite com IC acima de 1).

**Por UF (2022, homicídio, R_as Negra ÷ Branca com pesos do Brasil; ≥ 20 óbitos por raça; % de cor ignorada e peso da
intenção indeterminada ao lado):**

| UF | % cor ign. | % indeterminada | óbitos N | óbitos B | TP N | TP B | R_as | IC 95% | limite (+100% Y10–Y34) | IC 95% limite | leitura |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RO | 0,7 | 10,0 | 457 | 137 | 40,7 | 29,2 | 1,39 | [1,15; 1,69] | 1,40 | [1,16; 1,67] | — |
| AC | 2,6 | 2,1 | 200 | 22 | 30,2 | 12,8 | 2,36 | [1,50; 3,71] | 2,31 | [1,49; 3,60] | — |
| AM | 0,7 | 4,9 | 1.540 | 128 | 49,2 | 18,2 | 2,70 | [2,25; 3,24] | 2,73 | [2,28; 3,27] | — |
| PA | 1,3 | 5,9 | 2.576 | 207 | 37,6 | 13,7 | 2,73 | [2,37; 3,15] | 2,58 | [2,25; 2,95] | — |
| TO | 2,4 | 11,0 | 375 | 62 | 31,7 | 18,5 | 1,72 | [1,31; 2,24] | 1,69 | [1,32; 2,18] | — |
| MA | 0,7 | 5,9 | 1.731 | 172 | 31,7 | 13,4 | 2,37 | [2,02; 2,77] | 2,37 | [2,03; 2,76] | — |
| PI | 1,8 | 12,0 | 681 | 83 | 26,4 | 11,8 | 2,24 | [1,78; 2,82] | 2,08 | [1,69; 2,56] | — |
| CE | 0,4 | 26,2 | 2.778 | 231 | 42,2 | 9,9 | 4,25 | [3,72; 4,86] | 4,29 | [3,83; 4,81] | só com os dois limites (indeterminada > 20%) |
| RN | 1,2 | 15,7 | 1.025 | 118 | 49,3 | 9,5 | 5,16 | [4,26; 6,24] | 4,45 | [3,78; 5,24] | — |
| PB | 5,5 | 7,9 | 903 | 134 | 35,1 | 10,2 | 3,45 | [2,88; 4,14] | 3,54 | [2,97; 4,22] | — |
| PE | 0,9 | 25,7 | 2.748 | 522 | 45,3 | 18,6 | 2,43 | [2,22; 2,67] | 2,07 | [1,92; 2,24] | só com os dois limites (indeterminada > 20%) |
| SE | 0,1 | 17,0 | 728 | 40 | 43,1 | 7,8 | 5,51 | [4,01; 7,58] | 4,10 | [3,20; 5,25] | — |
| BA | 1,0 | 12,4 | 6.225 | 408 | 55,0 | 16,0 | 3,44 | [3,11; 3,80] | 2,83 | [2,60; 3,08] | — |
| MG | 1,2 | 41,9 | 1.962 | 687 | 15,6 | 8,6 | 1,82 | [1,67; 1,99] | 1,57 | [1,47; 1,67] | só com os dois limites (indeterminada > 20%) |
| ES | 4,4 | 28,6 | 903 | 170 | 37,4 | 12,6 | 2,97 | [2,52; 3,51] | 2,54 | [2,23; 2,89] | só com os dois limites (indeterminada > 20%) |
| RJ | 0,3 | 37,0 | 2.781 | 891 | 29,9 | 14,8 | 2,01 | [1,87; 2,17] | 1,72 | [1,62; 1,82] | só com os dois limites (indeterminada > 20%) |
| SP | 1,1 | 59,8 | 1.551 | 1.553 | 7,9 | 6,3 | 1,25 | [1,16; 1,34] | 1,19 | [1,13; 1,24] | só com os dois limites (indeterminada > 20%) |
| PR | 0,8 | 15,7 | 1.041 | 1.510 | 24,5 | 21,4 | 1,14 | [1,06; 1,24] | 1,08 | [1,00; 1,16] | — |
| SC | 2,3 | 25,9 | 152 | 493 | 7,2 | 8,4 | 0,86 | [0,71; 1,03] | 0,85 | [0,72; 1,00] | só com os dois limites (indeterminada > 20%) |
| RS | 0,1 | 13,7 | 487 | 1.449 | 19,7 | 18,1 | 1,09 | [0,98; 1,21] | 1,06 | [0,96; 1,16] | — |
| MS | 0,2 | 23,7 | 342 | 166 | 22,3 | 15,0 | 1,49 | [1,24; 1,80] | 1,44 | [1,23; 1,70] | só com os dois limites (indeterminada > 20%) |
| MT | 0,7 | 10,5 | 818 | 235 | 31,8 | 20,1 | 1,58 | [1,36; 1,82] | 1,57 | [1,37; 1,80] | — |
| GO | 0,4 | 16,7 | 1.310 | 340 | 27,0 | 14,0 | 1,93 | [1,71; 2,17] | 1,69 | [1,52; 1,88] | — |
| DF | 4,0 | 6,3 | 269 | 68 | 14,7 | 6,4 | 2,29 | [1,75; 2,99] | 2,15 | [1,67; 2,76] | — |

Fora por < 20 óbitos em alguma raça: RR, AP, AL. Entre as publicáveis, IC acima de 1 em
22 UFs; incluindo 1 em 2 (SC, RS); abaixo de 1 em 0
(—). Maiores razões: SE 5,51, RN 5,16, CE 4,25;
menores: SC 0,86, RS 1,09, PR 1,14. Onde a indeterminada passa
de 20% (CE, PE, MG, ES, RJ, SP, SC, MS), a taxa só sai com os dois limites; em SP a indeterminada é
59,8% do total de homicídios + indeterminadas. [INFERIDO]
Padronizar por UF é descrição, não controle; território é em parte mediador (regra 4).

**Série (iii), homicídio, todas as idades, denominador PNADC (sensibilidade; Desvio 53 b; descritiva, sem teste de
tendência pré-registrado):**

| Ano | R_as (PNADC) | IC 95% | TP Negra | TP Branca | UFs fora (VI0) |
|---|---|---|---|---|---|
| 2015 | 2,183 | [2,127; 2,241] | 34,5 | 15,8 | CE |
| 2016 | 2,271 | [2,210; 2,333] | 37,1 | 16,3 | CE |
| 2017 | 2,405 | [2,344; 2,468] | 39,4 | 16,4 | — |
| 2018 | 2,384 | [2,322; 2,448] | 34,4 | 14,4 | AL |
| 2019 | 2,336 | [2,271; 2,402] | 27,1 | 11,6 | — |
| 2020 | 2,554 | [2,478; 2,632] | 30,3 | 11,9 | ES |
| 2021 | 2,637 | [2,558; 2,719] | 29,5 | 11,2 | ES |
| 2022 | 2,505 | [2,434; 2,578] | 28,3 | 11,3 | — |
| 2023 | 2,556 | [2,483; 2,631] | 28,0 | 11,0 | — |
| 2024 | 2,528 | [2,454; 2,605] | 26,0 | 10,3 | — |

Em 2022 a R_as com a PNADC (2,505) praticamente coincide com a do Censo (2,504). A série
fica acima de 2 em todos os anos; nenhuma afirmação de alta ou queda (não pré-registrada). [VERIFICADO os valores]

**Óbitos registrados no SIM como intervenção legal (Y35)** — descritivo, sem regra; subnotificados; **não é "letalidade
policial"**. Taxa bruta anual média 2022–2024 por 100 mil (óbitos no triênio entre parênteses); fora MA,PI
(VI0, cor ignorada > 10% em algum ano do triênio); Indígena só nacional (4
óbitos, sem taxa):

| Região | Branca | Preta | Parda | Negra | N ÷ B (bruta) |
|---|---|---|---|---|---|
| Brasil | 0,53 (1.378) | 1,66 (964) | 1,77 (4.532) | 1,75 (5.496) | 3,28 [3,09; 3,48] |
| Norte | 0,29 (31) | — (19; < 20) | 1,57 (548) | 1,43 (567) | 4,99 [3,48; 7,17] |
| Nordeste | 0,45 (168) | 3,20 (564) | 2,76 (2.146) | 2,84 (2.710) | 6,32 [5,41; 7,39] |
| Sudeste | 0,31 (395) | 1,03 (277) | 0,90 (884) | 0,93 (1.161) | 2,97 [2,65; 3,33] |
| Sul | 0,94 (613) | 0,89 (40) | 2,01 (391) | 1,79 (431) | 1,91 [1,69; 2,16] |
| Centro-Oeste | 0,94 (171) | 1,43 (64) | 2,20 (563) | 2,08 (627) | 2,21 [1,86; 2,61] |

Série em contagem (todos os registros com UF válida):

| Ano | Branca | Preta | Parda | Negra | Indígena | Amarela | ignorada | total |
|---|---|---|---|---|---|---|---|---|
| 2015 | 273 | 127 | 530 | 657 | 0 | 0 | 12 | 942 |
| 2016 | 331 | 213 | 803 | 1.016 | 2 | 1 | 24 | 1.374 |
| 2017 | 397 | 258 | 1.176 | 1.434 | 0 | 3 | 20 | 1.854 |
| 2018 | 461 | 327 | 1.206 | 1.533 | 0 | 8 | 40 | 2.042 |
| 2019 | 378 | 180 | 887 | 1.067 | 0 | 1 | 24 | 1.470 |
| 2020 | 440 | 335 | 1.379 | 1.714 | 1 | 4 | 29 | 2.188 |
| 2021 | 464 | 335 | 1.459 | 1.794 | 0 | 4 | 23 | 2.285 |
| 2022 | 439 | 278 | 1.299 | 1.577 | 1 | 4 | 20 | 2.041 |
| 2023 | 419 | 308 | 1.551 | 1.859 | 0 | 4 | 22 | 2.304 |
| 2024 | 525 | 385 | 1.709 | 2.094 | 3 | 3 | 19 | 2.644 |

[VERIFICADO] De 2015 para 2024, o total de registros Y35 vai de 942 para 2.644
(×2,8); negros ×3,2, brancos ×1,9. [INFERIDO]
Parte disso pode ser mudança de registro (mais óbitos classificados como intervenção legal), não só de ocorrência — o
SIM não separa as duas; sem teste de tendência pré-registrado.

**Cadeia de porquês (regra 10), homicídio:**
1. Por que a taxa bruta negra é maior? Hipótese: composição (jovem, homem). Dado: SIDRA 9606. Refutaria: R_as ≈ 1.
   Refutada como explicação suficiente (R_b 2,80 → R_as 2,50).
2. Por que persiste com idade × sexo? Hipótese: negros vivem mais nas UFs mais violentas. Dado: UF de residência.
   Refutaria: R_asu ≈ 1. Parte acompanha a UF (R_as 2,50 → R_asu 2,18), a maior parte não.
3. Por que persiste dentro da UF? Hipótese: classificação da causa (homicídios escondidos na intenção indeterminada,
   de forma desigual). Dado: Y10–Y34. Refutaria: limite em torno de 1. Refutada (limite 1,89).
4. Por que persiste com UF e causa reclassificada? [HIPÓTESE] Território dentro da UF (município, bairro), renda e
   escolaridade (mediadoras), exposição a conflito armado e a ação policial, cor registrada no óbito diferente da
   autodeclarada. Dado: o SIM tem município e escolaridade, mas o denominador por raça × município × escolaridade não
   entrou nesta ficha; a VI2 faz a ligação descritiva com o EF5. **Ponto de parada: limite do dado desta ficha**, não
   "fim da explicação". Nada aqui diz por que a diferença existe.

Verificação independente (`r8_f6_verif_vi1.csv`): **18 de 18** dentro da tolerância (maior diferença 1.8e-15). Inclui a reprodução exata da taxa 15–29 do EF5 R2 por dois caminhos (VI1 e SQL) e a
R_as 2022 da série PNADC.
<!-- r8f6:vi1:fim -->

## 11. Afirmações permitidas

<!-- r8f6:vi1:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("tudo aprovado"; ver seção 14). Texto público só na Fase 8.

1. "Em 2022, a taxa de homicídio de pessoas negras foi 2,5 vezes a de pessoas brancas, comparando pessoas de
   mesma idade e sexo; comparando também dentro da mesma UF, 2,18 vezes (IC 95% [2,13; 2,23]).
   Mesmo se todas as mortes de intenção indeterminada fossem homicídios, a razão seria 1,9.
   1,1% dos homicídios não têm cor registrada e as mortes de intenção indeterminada são
   25% de homicídios + indeterminadas no Brasil." (as quatro frases juntas; sem causa)
2. "Entre 15 e 29 anos, a razão foi 3,0 (idade e sexo) e 2,6 (também por UF); com todas as mortes
   de intenção indeterminada, 2,5." (com a % de cor ignorada, 1,0%)
3. "A diferença é maior entre pardos (razão 2,8) que entre pretos
   (1,4)." (descritivo; nunca como efeito da cor)
4. "Óbitos registrados no SIM como intervenção legal: 1,75 por 100 mil pessoas negras
   por ano em 2022–2024, contra 0,53 entre brancas (razão bruta
   3,3). O registro pode ser incompleto (subnotificação) e não equivale a letalidade policial." (nunca "letalidade policial";
   sem padronização, dizer "bruta")
5. Por UF: só com a % de cor ignorada, o peso da indeterminada e, acima de 20%, os dois limites; nunca ranking de UFs
   como efeito do lugar.
<!-- r8f6:vi1:s11:fim -->

## 12. Afirmações proibidas

- "Letalidade policial" a partir do SIM (o rótulo é "registrado no SIM como intervenção legal").
- "Negros são mortos **porque** são negros" ou "a diferença é só regional" (nenhuma causa identificada).
- Taxa por raça sem a % de raça ignorada e o peso da intenção indeterminada da UF ao lado.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa por raça calculada; vistos só o código da SA1/EF5 e as saídas da VI0). **SIM** (`parquet_f6`): ano, UF de residência, raça, sexo e idade exatamente como a §13 da SA1 (UF fora das 27, sexo ∉ {1, 2} e idade ignorada → excluídos e contados por ano). **Causa** = 3 primeiros caracteres de `CAUSABAS`: homicídio = X85–X99, Y00–Y09, Y35, Y36 (a mesma expressão do EF5 R2; X85–X99 cobre X85–Y09 da CID-10); intenção indeterminada = Y10–Y34; intervenção legal = Y35 sozinho. **Faixas:** padronização em 17 grupos quinquenais (0–4 … 80+), como a SA1; 15–29 = grupos 3–5; faixas descritivas 0–14 (0–2), 15–29 (3–5), 30–49 (6–9), 50+ (10–16). **Denominador:** `sidra_9606_censo2022_uf_cor_sexo_quinquenal.json`, função `censo()` da SA1; peso da R_as = estrutura idade × sexo do Brasil (todas as cores); peso da R_asu = população total da UF × idade × sexo. **Exclusão (VI0):** UF-ano com `uf_acima_10` no recorte `homicidio` (2022: nenhuma; recorte `homicidio 15-29` para a regra 15–29); limite de reclassificação usa as mesmas UFs do homicídio (a exclusão do recorte Y10–Y34 não se aplica, porque o limite soma os dois numeradores; listada ao lado); Y35 usa o recorte `intervencao legal Y35` e, no agregado 2022–2024, sai a UF excluída em **qualquer** dos três anos (MA, PI). **Âncora EF5 R2:** o EF5 conta `IDADE` 415–429 sem filtrar sexo; a comparação de 1e-9 é feita no mesmo universo (taxa bruta 15–29 sem filtro de sexo, denominador 15–29 da SIDRA); a diferença para o universo com sexo conhecido é publicada à parte. **Y35:** taxa bruta anual média (Σ 2022–2024 ÷ 3 ÷ pop Censo × 10⁵), IC de Poisson exato; grandes regiões pelo 1º dígito da UF (1 N, 2 NE, 3 SE, 4 S, 5 CO); célula < 20 óbitos no triênio não publica taxa. **Por UF:** R_as Negra ÷ Branca de homicídio com % de cor ignorada e o peso da indeterminada (`r8_f6_q_vi0_peso_indeterminada.csv`) ao lado e o limite com 100% dos Y10–Y34; UF com peso > 20% só com os dois limites. **Regra:** q de BH sobre os p de ln R_asu das 2 regras; "persiste" exige também q < 0,05. Série (iii) PNADC = função `serie_pnadc` da SA1 com o filtro de homicídio. |

## 14. Decisões do Felipe

- 20/11/2026, depois de rodar: "tudo aprovado" (resposta ao pedido de decisão sobre a §11 do VI1 e os Desvios 67 e 68) → §11 aprovada como redigida (88943e7).
