# Ficha de pesquisa — `EF5` · Hipóteses rivais e complementares da diferença de escolaridade (R1–R6)

| Campo | Valor |
|---|---|
| ID no plano | `EF5` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-19 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). SIM e SINASC lidos em venv separado (Desvio 39, "Venv
> separado"). Nada de SIM/SINASC foi baixado; só vi a listagem do FTP (DO/DN 2022–2024 existem).

## 1. Pergunta

Quais fatores rivais ou complementares acompanham a diferença Branca × Negra na trilha escolar — gravidez e cuidado (R1),
violência e território (R2), distância e infraestrutura (R3), renda familiar (R4), qualidade da escola (R5) — e o que
estes dados não deixam ver (R6)?

## 2. Tipo

`D`/`C`. Cada rival é testada por uma implicação observável com regra de "relevante / não relevante / não testável".
Nenhuma rival é testada causalmente; "relevante" quer dizer que a implicação aparece no dado e na direção prevista.

## 3. Estimando

**Passo 0 — qualidade do campo raça (antes de qualquer taxa):** % de registros com raça/cor ignorada ou em branco no SIM
(óbitos 15–29) e no SINASC (raça da mãe), por UF × ano, 2015–2024. UF-ano com > 10% ignorado sai das taxas (lista
publicada).

**R1 — gravidez, cuidado, afazeres:**
- SINASC: % de nascidos vivos de mães de 15–19 sobre mulheres de 15–19 da mesma raça (taxa de fecundidade adolescente
  aproximada), por raça da mãe e UF, 2022; denominador = população feminina 15–19 por cor/raça do Censo 2022 (SIDRA
  [tabela 9606, §13]); série 2015–2024 só em contagem (sem denominador anual por raça).
- PNADC Trimestre 2: entre mulheres de 15–29 fora da escola sem médio, % com motivo "gravidez" ou "afazeres/cuidado"
  (EF2.4), Negra − Branca.
- PNADC Visita 5 (outras formas de trabalho): horas de afazeres domésticos/cuidado de 14–17 por raça × sexo [variáveis
  fixadas na §13].

**R2 — violência e território (descritivo):** taxa de homicídio de 15–29 por 100 mil (CID-10 X85–Y09 e Y35–Y36) por
raça e UF, 2022 (denominador Censo 2022), e razão Negra ÷ Branca; correlação entre UFs (27 pontos) da razão de homicídio
com a diferença de EM completo aos 19 (EF1, por UF) e com a segregação residencial (D4.4 por UF).

**R3 — distância e infraestrutura:** diferença Negra − Branca na transição EF → EM (EF3) e no EM completo aos 19 dentro
de área urbana e rural (`V1022`); infraestrutura do E7 (exposição) ao lado.

**R4 — renda familiar:** τ1–τ3 do EF1 dentro de terços da renda domiciliar per capita (T4) aos 15–24 (domicílio
atual); diferença média dentro dos terços × bruta. G5 (transferências) segue Bloqueado (por dado).

**R5 — qualidade da escola:** reuso do E3/R8.3.3 (r_d com INSE médio da escola) e do E7; sem nova estimação.

**R6 — discriminação na escola** (disciplina, suspensão, expectativa docente, livro didático): não observada em nenhuma
base disponível. Registrada como lacuna, com o dado que seria preciso.

## 4. População

Por rival, conforme acima. SIM: óbitos de residentes por UF de residência; SINASC: nascidos vivos por UF de residência
da mãe.

## 5. Método

- **Incerteza:** PNADC por linearização; SIM/SINASC são registros (sem amostra): IC de Poisson para taxas (como
  variação aleatória da contagem); correlação entre UFs com IC por Fisher z e ponderação pela população negra 15–29.
- **Regras (pré-fixadas):**
  - **R1 relevante** se (a) a razão Negra ÷ Branca da fecundidade adolescente for ≥ 1,2 com IC excluindo 1 **e** (b) a
    diferença em motivo gravidez/cuidado entre mulheres fora da escola for > 0 com IC excluindo 0; **não relevante** se
    (b) tiver IC dentro de ±2 p.p.; **parcial** se só (a) ou só (b).
  - **R2:** descritivo; "co-variam entre UFs" se a correlação tiver IC excluindo 0; nunca "relevante" (não há regra
    capaz de ligar homicídio a escolaridade com 27 pontos ecológicos).
  - **R3 relevante** se a diferença rural (Negra − Branca) exceder a urbana em ≥ 3 p.p. com IC da diferença excluindo
    0; **não relevante** se o IC da diferença estiver dentro de ±3 p.p.; senão indeterminado.
  - **R4 relevante** se a diferença média dentro dos terços for ≤ 50% da bruta (IC); **não suficiente** se ≥ 50%
    (IC); senão indeterminado. (É redundante com EF4; aqui no domicílio atual, lá na origem.)
  - **R5:** a classificação vem da R8.3.3 (H2'/H3' aprovadas na Fase 3); nada novo.
  - **R6:** "não testável".
- **Família de testes (FDR):** R1 (a, b) + R3 + R4 × 2 desfechos = 6 testes confirmatórios, BH. R2 descritivo, fora.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** taxas com < 20 eventos na célula não publicam (Poisson instável); PNADC n_kish ≥ 30, CV ≤ 30%.
- **Verificação independente:** contagens de óbitos e nascidos por raça × UF de 2022 contra o TabNet (consulta manual
  do Felipe ou exportação CSV do TabNet; tolerância 0); taxa de homicídio Negra e Branca nacional recalculada em DuckDB
  (1e-9); R3/R4 em SQL (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM (DATASUS) | `DTOBITO`, `IDADE`, `RACACOR`, `CAUSABAS`, `CODMUNRES` | 2015–2024 | FTP `dissemin/publicos/SIM/CID10/DORES/DO<UF><ANO>.dbc` (baixar; MANIFEST; leitura em venv separado) | público |
| SINASC (DATASUS) | `IDADEMAE`, `RACACORMAE`, `ESCMAE`, `CODMUNRES` | 2015–2024 | FTP `SINASC/1996_/Dados/DNRES/DN<UF><ANO>.dbc` | público |
| Censo 2022 (SIDRA) | população por cor/raça, sexo e idade, UF | 2022 | API SIDRA (tabela 9606, §13) | público |
| PNADC trimestral, Trimestre 2, Visita 5 | ver EF1–EF3 | — | — | público |
| E3/R8.3.3, E7, D4.4 | tabelas publicadas | — | `data/processed` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| R1 | Gravidez e cuidado pesam mais para meninas negras | regra R1 "relevante" |
| R2 | Violência e território co-variam com a diferença escolar entre UFs | correlação com IC excluindo 0 (descritivo) |
| R3 | Distância e infraestrutura (rural) ampliam a diferença | regra R3 "relevante" |
| R4 | Renda do domicílio acompanha a maior parte | regra R4 "relevante" |
| R5 | Qualidade da escola | classificação da R8.3.3 |
| R6 | Discriminação na escola | não testável |

## 8. O que refutaria

Cada regra acima produz "relevante" ou "não relevante"; a refutação de cada rival é o resultado "não relevante" pela
regra. R2 e R6 não têm refutação possível com estes dados, e isso é dito. Se o Passo 0 excluir mais de 1/3 das UFs em
2022, R1(a) e R2 ficam "não avaliáveis por qualidade do campo raça".

## 9. Armadilhas

- **Numerador e denominador de fontes diferentes** (registro × Censo): raça declarada por terceiros no óbito e na
  declaração de nascido vivo; no Censo, autodeclarada ou pelo morador. A razão pode estar enviesada [HIPÓTESE: subregistro
  de "parda" no SIM em algumas UFs].
- **Fecundidade adolescente** inclui mães que já tinham saído da escola: não é causa do abandono.
- **Ecológico entre UFs** (R2) com 27 pontos.
- **R4 no domicílio atual** é renda depois da trajetória (pode ser consequência).
- **Múltiplas rivais**: um "relevante" não exclui outros; não se somam.

## 10. Resultados

<!-- r8f5:ef5:inicio -->
Leituras fixadas na seção 13 antes de rodar (0a6383b; Desvio 49 (a): família de 7 testes). Código e verificação
commitados antes de rodar (78d5dc4); depois disso só correções de leitura que não mudam o estimando (cada ano da
Visita 5 lido do seu próprio diretório, porque os esquemas diferem; `V3003` ausente tratado como vazio), feitas antes
de qualquer resultado ser lido. Script: `src/auditoria/r8_f5_ef5.py`; tabelas `docs/auditoria/r8_f5_ef5_*.csv`.

**Passo 0 (qualidade do campo raça; `docs/auditoria/r8_f5_qualidade_raca.md`):** SIM 2022, óbitos 15–29 com raça
ignorada 1,24%, nenhuma UF acima de 10%; SINASC 2022, mães 15–19 com raça ignorada 2,63%, CE e DF acima de 10% (fora
das taxas do R1(a)). A regra de 1/3 das UFs não dispara: R1(a) e R2 avaliáveis.

**R1(a) — fecundidade adolescente (SINASC 2022 ÷ Censo 2022; 25 UFs).** Nascidos vivos de mães de 15–19 por
mil mulheres de 15–19 da mesma raça: Negra 53,3, Branca 24,2;
razão Negra ÷ Branca **2,20** [2,18; 2,22] (Poisson, denominadores fixos)
→ (a) **passa** (≥ 1,2 com IC excluindo 1). Numerador (raça da mãe na
declaração de nascido vivo) e denominador (Censo) vêm de fontes diferentes (§9); o IC só cobre a variação da contagem.

| UF | Negra (‰) | Branca (‰) | Razão N÷B [IC 95%] | % raça da mãe ignorada |
|---|---|---|---|---|
| RO | 67,2 | 26,8 | 2,50 [2,27; 2,76] | 1,3 |
| AC | 89,6 | 12,3 | 7,27 [6,00; 8,82] | 1,3 |
| AM | 88,4 | 15,3 | 5,76 [5,27; 6,29] | 0,4 |
| RR | 82,7 | 35,5 | 2,33 [2,01; 2,71] | 0,0 |
| PA | 79,4 | 14,8 | 5,35 [5,03; 5,69] | 2,7 |
| AP | 81,6 | 31,5 | 2,59 [2,27; 2,97] | 0,8 |
| TO | 65,0 | 19,6 | 3,31 [2,93; 3,75] | 0,8 |
| MA | 67,3 | 18,8 | 3,58 [3,37; 3,80] | 5,4 |
| PI | 55,6 | 11,9 | 4,67 [4,19; 5,20] | 3,9 |
| CE | 48,8 | 9,5 | fora (Passo 0) | 11,2 |
| RN | 50,7 | 22,1 | 2,30 [2,14; 2,46] | 1,2 |
| PB | 61,0 | 10,4 | 5,85 [5,35; 6,39] | 9,2 |
| PE | 61,4 | 19,2 | 3,20 [3,06; 3,35] | 1,2 |
| AL | 79,2 | 8,0 | 9,91 [8,83; 11,12] | 1,1 |
| SE | 56,2 | 14,2 | 3,96 [3,53; 4,45] | 0,8 |
| BA | 47,6 | 13,5 | 3,51 [3,33; 3,71] | 5,0 |
| MG | 39,5 | 21,4 | 1,85 [1,79; 1,91] | 2,5 |
| ES | 54,4 | 19,8 | 2,75 [2,55; 2,96] | 1,8 |
| RJ | 47,6 | 23,2 | 2,06 [1,99; 2,13] | 1,4 |
| SP | 37,4 | 24,1 | 1,55 [1,52; 1,58] | 0,4 |
| PR | 34,1 | 36,6 | 0,93 [0,90; 0,97] | 2,1 |
| SC | 34,4 | 33,9 | 1,02 [0,97; 1,07] | 1,7 |
| RS | 33,6 | 29,4 | 1,14 [1,09; 1,19] | 0,2 |
| MS | 66,7 | 36,6 | 1,82 [1,71; 1,94] | 0,7 |
| MT | 66,8 | 31,7 | 2,10 [1,98; 2,24] | 1,7 |
| GO | 50,0 | 19,9 | 2,51 [2,38; 2,64] | 2,1 |
| DF | 30,1 | 13,4 | fora (Passo 0) | 10,7 |

As razões por UF variam de 0,93 a 9,91; as maiores estão onde nascem
poucos filhos de mães brancas (Norte e Nordeste), e é aí que a diferença de classificação entre registro e Censo pesa
mais [HIPÓTESE]. Série em contagem (sem denominador anual por raça; não é taxa):

| Ano | Mãe Branca | Mãe Negra | Raça ignorada |
|---|---|---|---|
| 2015 | 132.723 | 354.938 | 26.085 |
| 2016 | 118.497 | 329.199 | 22.360 |
| 2017 | 111.285 | 320.503 | 19.279 |
| 2018 | 101.678 | 309.153 | 15.745 |
| 2019 | 90.881 | 286.801 | 14.180 |
| 2020 | 80.194 | 263.532 | 12.614 |
| 2021 | 73.530 | 253.151 | 12.109 |
| 2022 | 66.462 | 219.245 | 7.923 |
| 2023 | 63.779 | 210.921 | 6.404 |
| 2024 | 57.694 | 190.616 | 5.117 |

**R1(b) — motivo de não frequentar "gravidez" ou "afazeres/cuidado", mulheres 15–29 fora da escola sem médio
(Trimestre 2).** Principal = série 2019–25 (`V3034C`):

| Série | Papel | Branca (%) | Negra (%) | N − B (p.p.) | IC 95% | EMD |
|---|---|---|---|---|---|---|
| 2016–18 (V3034) | sensibilidade | 38,8 | 46,3 | 7,5 | [6,1; 8,9] | 2,0 |
| 2019–25 (V3034C) | principal | 33,7 | 41,5 | 7,8 | [6,3; 9,2] | 2,1 |

(b) **passa** (> 0 com IC excluindo 0). **R1 = relevante**
pela regra (a e b). Motivo é o declarado por quem respondeu (pode ser outro morador).

**R1(c) — afazeres domésticos e cuidados aos 14–17 (Visita 5 2025; descritivo, fora da regra).** Horas semanais =
soma das horas declaradas (quem não fez = 0):

| Sexo | Indicador | Branca | Negra | N − B | IC 95% |
|---|---|---|---|---|---|
| Total | % fez afazeres/cuidados | 62,6 | 62,7 | 0,11 | [−1,87; 2,09] |
| Total | horas semanais (todos) | 6,0 | 6,7 | 0,70 | [0,08; 1,32] |
| Homem | % fez afazeres/cuidados | 54,4 | 52,0 | −2,40 | [−5,22; 0,41] |
| Homem | horas semanais (todos) | 4,2 | 4,2 | −0,03 | [−0,80; 0,73] |
| Mulher | % fez afazeres/cuidados | 70,5 | 74,5 | 4,06 | [1,50; 6,61] |
| Mulher | horas semanais (todos) | 7,8 | 9,5 | 1,78 | [1,01; 2,54] |

**R2 — homicídio 15–29 (SIM 2022; descritivo).** Taxa por 100 mil: Negra 68,8, Branca
22,1; razão 3,11 [3,00; 3,22]; raça
ignorada em 1,0% dos homicídios 15–29. UFs com menos de 20 homicídios de brancos (razão
não publicada, fora das correlações): AC, RR, AP, AL, SE. Dif. N2 = EM completo aos 19, Branca − Negra, PNADC 2025T3–2026T2 (ano
diferente do SIM).

| UF | Negra /100 mil | Branca /100 mil | Razão N÷B [IC 95%] | % raça ignorada (homicídios) | Dif. N2 B−N (p.p.) | D − aleat. resid. |
|---|---|---|---|---|---|---|
| RO | 63,5 | 43,8 | 1,45 [1,05; 2,01] | 0,0 | 16,0 | 0,106 |
| AC | 56,7 | 23,5 | supr. | 2,7 | 14,5 | 0,103 |
| AM | 109,1 | 34,5 | 3,16 [2,45; 4,06] | 0,5 | 8,3 | 0,141 |
| RR | 66,2 | 15,2 | supr. | 1,0 | 12,9 | 0,109 |
| PA | 78,6 | 26,4 | 2,98 [2,44; 3,64] | 1,2 | 14,5 | 0,133 |
| AP | 140,4 | 11,9 | supr. | 0,9 | 24,2 | 0,092 |
| TO | 64,2 | 25,5 | 2,52 [1,59; 4,00] | 1,5 | 22,4 | 0,121 |
| MA | 57,9 | 19,7 | 2,94 [2,28; 3,79] | 0,6 | 8,1 | 0,133 |
| PI | 57,7 | 22,0 | 2,62 [1,87; 3,68] | 2,1 | 13,0 | 0,130 |
| CE | 101,0 | 20,2 | 5,01 [4,13; 6,07] | 0,4 | 1,2 | 0,143 |
| RN | 113,9 | 17,8 | 6,40 [4,80; 8,53] | 1,2 | 20,2 | 0,107 |
| PB | 72,6 | 17,5 | 4,14 [3,11; 5,51] | 6,6 | 12,1 | 0,119 |
| PE | 101,2 | 45,2 | 2,24 [1,97; 2,54] | 1,2 | 14,1 | 0,134 |
| AL | 120,7 | 3,3 | supr. | 1,2 | 5,8 | 0,107 |
| SE | 106,1 | 12,8 | supr. | 0,2 | 2,9 | 0,119 |
| BA | 145,5 | 41,5 | 3,50 [3,07; 3,99] | 0,9 | 1,6 | 0,178 |
| MG | 35,1 | 14,4 | 2,44 [2,12; 2,82] | 1,1 | 9,4 | 0,172 |
| ES | 92,0 | 25,4 | 3,63 [2,82; 4,66] | 3,6 | 13,2 | 0,199 |
| RJ | 78,8 | 30,1 | 2,62 [2,34; 2,93] | 0,2 | 12,1 | 0,213 |
| SP | 14,5 | 9,2 | 1,58 [1,40; 1,78] | 0,8 | 12,7 | 0,215 |
| PR | 52,0 | 41,5 | 1,25 [1,11; 1,41] | 0,6 | 14,4 | 0,171 |
| SC | 12,3 | 13,3 | 0,92 [0,68; 1,24] | 0,9 | 14,4 | 0,177 |
| RS | 45,9 | 34,7 | 1,32 [1,14; 1,53] | 0,1 | 12,7 | 0,201 |
| MS | 36,7 | 19,8 | 1,85 [1,33; 2,58] | 0,0 | 22,7 | 0,150 |
| MT | 65,7 | 35,5 | 1,85 [1,47; 2,33] | 0,4 | 14,1 | 0,165 |
| GO | 57,5 | 29,2 | 1,97 [1,65; 2,35] | 0,5 | 4,8 | 0,127 |
| DF | 29,1 | 11,0 | 2,65 [1,74; 4,05] | 2,6 | 17,8 | 0,229 |

Correlações entre UFs (Pearson ponderado pela população negra 15–29; IC por Fisher z; ecológico, 27 pontos no
máximo):

| Par | UFs | r | IC 95% | Spearman | Leitura |
|---|---|---|---|---|---|
| razão homicídio N÷B × dif. N2 B−N (p.p.) | 22 | −0,41 | [−0,71; 0,02] | −0,29 | co-variação não detectada (IC inclui 0) |
| razão homicídio N÷B × segregação residencial (D − aleatório) | 22 | −0,44 | [−0,72; −0,02] | −0,22 | co-variam entre UFs |

O sinal é negativo nos dois pares: onde a razão de homicídio é maior, o hiato de EM aos 19 e a segregação residencial
tendem a ser menores. No segundo par o IC exclui 0 por pouco e o Spearman é −0,22. Não é
efeito de nada sobre nada (§12) [INFERIDO].

**R3 — rural × urbano (PNADC; hiato = Branca − Negra em p.p.; D = hiato rural − hiato urbano).**

| Janela | Papel | Desfecho | Hiato urbano | Hiato rural | D | IC 95% | EMD | Classe |
|---|---|---|---|---|---|---|---|---|
| 2025T3–2026T2 | principal | transição EF→EM (15–17) | 0,4 | 0,7 | 0,3 | [−1,4; 2,0] | 2,4 | **não relevante** |
| 2025T3–2026T2 | principal | N2 EM completo aos 19 | 12,2 | 11,4 | −0,7 | [−5,7; 4,2] | 7,1 | **indeterminado** |
| 2016 | sensibilidade | transição EF→EM (15–17) | 1,4 | 0,3 | −1,1 | [−2,5; 0,2] | 1,9 | não relevante |
| 2016 | sensibilidade | N2 EM completo aos 19 | 16,0 | 18,2 | 2,2 | [−1,9; 6,4] | 5,9 | indeterminado |

Níveis (%):

| Janela | Desfecho | Branca urbana | Negra urbana | Branca rural | Negra rural |
|---|---|---|---|---|---|
| 2025T3–2026T2 | transição EF→EM (15–17) | 96,8 | 96,4 | 95,0 | 94,2 |
| 2025T3–2026T2 | N2 EM completo aos 19 | 82,4 | 70,3 | 67,5 | 56,0 |
| 2016 | transição EF→EM (15–17) | 97,1 | 95,7 | 92,6 | 92,3 |
| 2016 | N2 EM completo aos 19 | 68,5 | 52,5 | 52,2 | 34,0 |

Infraestrutura (E7 §10, Censo Escolar, exposição; já publicada e verificada, nada novo): a diferença Branca − Negra
cai muito dentro do município (ex.: esgoto 18,0 → 2,5 p.p.; laboratório de ciências 8,5 → 4,8) e quase some dentro do
município na rede pública.

**R4 — τ1–τ3 dentro dos terços nacionais de renda domiciliar per capita (`VD5008`, domicílio atual; Visita 5).**
Limiares dos terços (R$ de 2025): 948 e 1900. W ÷ B = diferença média dentro dos
terços ÷ diferença bruta; π = peso dos terços.

| Ano | π | Elo | Bruta (p.p.) | Dentro (p.p.) | W ÷ B | IC 95% | Classe |
|---|---|---|---|---|---|---|---|
| 2025 | conjunta | τ1 EF completo aos 16 | 6,1 | 3,7 | 0,60 | [0,39; 0,81] | **indeterminado** |
| 2025 | Negra | τ1 EF completo aos 16 | 6,1 | 4,0 | 0,65 | [0,41; 0,89] | indeterminado |
| 2025 | conjunta | τ2 EM \| EF, aos 19 | 8,1 | 3,9 | 0,49 | [0,23; 0,74] | **indeterminado** |
| 2025 | Negra | τ2 EM \| EF, aos 19 | 8,1 | 4,2 | 0,51 | [0,22; 0,80] | indeterminado |
| 2025 | conjunta | τ3 ingresso \| EM, 18–24 | 18,0 | 12,0 | 0,67 | [0,62; 0,71] | **não suficiente** |
| 2025 | Negra | τ3 ingresso \| EM, 18–24 | 18,0 | 11,7 | 0,65 | [0,60; 0,70] | não suficiente |
| 2016 | conjunta | τ1 EF completo aos 16 | 13,4 | 7,4 | 0,55 | [0,43; 0,67] | indeterminado |
| 2016 | Negra | τ1 EF completo aos 16 | 13,4 | 7,4 | 0,55 | [0,40; 0,70] | indeterminado |
| 2016 | conjunta | τ2 EM \| EF, aos 19 | 12,7 | 5,9 | 0,46 | [0,30; 0,63] | indeterminado |
| 2016 | Negra | τ2 EM \| EF, aos 19 | 12,7 | 6,5 | 0,52 | [0,33; 0,70] | indeterminado |
| 2016 | conjunta | τ3 ingresso \| EM, 18–24 | 17,6 | 9,7 | 0,55 | [0,50; 0,60] | não suficiente |
| 2016 | Negra | τ3 ingresso \| EM, 18–24 | 17,6 | 9,0 | 0,51 | [0,46; 0,56] | indeterminado |

τ por terço, 2025 (%; t1 = terço mais pobre) e π da base conjunta:

| Elo | B t1 | N t1 | B t2 | N t2 | B t3 | N t3 | π t1 / t2 / t3 |
|---|---|---|---|---|---|---|---|
| τ1 EF completo aos 16 | 83,3 | 79,2 | 91,8 | 86,3 | 93,5 | 93,7 | 0,49 / 0,31 / 0,20 |
| τ2 EM \| EF, aos 19 | 70,2 | 66,1 | 81,7 | 76,2 | 88,2 | 86,8 | 0,37 / 0,37 / 0,26 |
| τ3 ingresso \| EM, 18–24 | 30,1 | 20,4 | 41,6 | 30,1 | 64,9 | 50,5 | 0,28 / 0,36 / 0,36 |

**R5 — qualidade da escola.** Sem nova estimação: R8.3.3 (Fase 3, aprovada) dá H2' em 4 das 6 combinações série ×
disciplina do SAEB (com o INSE médio da escola, a diferença restante é menos da metade da bruta) e H3' em todas (o passo
"dentro da escola" é do tamanho do contexto socioeconômico); E7 dá H2 "confirmada pelo critério" na infraestrutura.

**R6 — discriminação na escola** (disciplina, suspensão, expectativa docente, material didático): **não testável**;
nenhuma base disponível observa. Seria preciso: registro escolar de ocorrências disciplinares por cor/raça (Censo
Escolar não coleta) ou pesquisa com alunos e professores com essas perguntas.

**FDR (BH 5%, 7 testes; Desvio 49 (a)).** p de R1(a) contra razão 1, R1(b) e R3 contra 0, R4 contra 0,5:

| Teste | p | q (BH) | Rejeita |
|---|---|---|---|
| R1(a) | 0,0e+00 | 0,0e+00 | sim |
| R1(b) | 2,2e−25 | 7,5e−25 | sim |
| R3 · transição EF→EM (15–17) | 0,7193 | 0,9051 | não |
| R3 · N2 EM completo aos 19 | 0,7758 | 0,9051 | não |
| R4 · τ1 EF completo aos 16 | 0,3506 | 0,6135 | não |
| R4 · τ2 EM \| EF, aos 19 | 0,9079 | 0,9079 | não |
| R4 · τ3 ingresso \| EM, 18–24 | 1,3e−13 | 3,1e−13 | sim |

Nenhuma classe depende de teste não rejeitado: os "não relevante" e "indeterminado" do R3/R4 não exigem rejeição.

**Verificação (regra 3):** 135 de 135 dentro da tolerância (maior diferença relativa
1,8e−10): taxas e razões nacionais e por UF (R1(a), R2) em DuckDB SQL; R1(b), R1(c), R3, R4 em SQL;
EPs de R1(b), R3 e W ÷ B por linearização analítica reescrita; correlações por `statsmodels` WLS. Contagens SIM/SINASC
× TabNet: 648 células, 0 diferenças (696fd64). Sem segundo cálculo: IC de Poisson das taxas por UF, IC de Fisher z,
sensibilidades de 2016 e com π da Negra.
<!-- r8f5:ef5:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef5:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF5 aprovada"; ver seção 14). Texto público só na Fase 8.

- R1: "Em 2022, a taxa de nascimentos de mães de 15 a 19 anos foi 2,2 vezes maior entre negras do que
  entre brancas (25 UFs; registro de nascimento ÷ Censo, fontes diferentes)" e "entre mulheres de 15 a 29 anos fora da
  escola sem o médio, 42% das negras e 34% das brancas dizem não estudar por
  gravidez ou por afazeres e cuidado (2019–2025)". Gravidez e cuidado pesam mais para meninas negras pela regra
  pré-fixada; é associação, não causa do abandono (parte das mães já tinha saído da escola). Ao lado: meninas negras de
  14–17 fazem 1,8 h a mais por semana de afazeres e cuidado (2025). [VERIFICADO: números; leitura
  INFERIDO]
- R2: "A taxa de homicídio de jovens negros de 15 a 29 anos foi 3,1 vezes a de jovens brancos em 2022
  (raça ignorada em 1,0% dos casos)." Entre UFs, não se detectou co-variação com o hiato
  de médio completo; com a segregação residencial a correlação é negativa e frágil. Proibido ligar homicídio a
  escolaridade como causa. [VERIFICADO: taxas; correlações INFERIDO]
- R3: "A diferença Branca − Negra na passagem do fundamental para o médio não é maior no campo do que na cidade (D
  0,3 p.p., IC dentro de ±3)"; no médio completo aos 19 o
  dado não distingue (indeterminado). [VERIFICADO]
- R4: "Comparando jovens na mesma faixa de renda familiar (terços), a diferença de ingresso no superior entre quem
  terminou o médio continua em cerca de 67% da diferença bruta" (não suficiente: a renda
  atual da família não acompanha a maior parte); no fundamental e no médio o dado não distingue. Renda do domicílio
  atual pode ser consequência da trajetória (§9). [VERIFICADO]
- R5: só as afirmações já aprovadas da R8.3.3 e do E7. R6: "o dado não observa discriminação na escola" — nunca "não
  há discriminação na escola".
- Ponto de parada: nenhuma rival é testada causalmente; um "relevante" não exclui os outros nem se soma a eles; faltam
  registro escolar de disciplina por cor/raça, gravidez com data relativa ao abandono (painel) e homicídio no entorno
  da escola (lacuna, não fim da explicação).
<!-- r8f5:ef5:s11:fim -->

## 12. Afirmações proibidas

- "A violência causa o abandono" ou "a gravidez causa o abandono".
- "Não há discriminação na escola" (R6 é lacuna).
- "A diferença é explicada por [rival]".
- Taxa de homicídio por raça sem a % de raça ignorada da UF ao lado.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa, razão ou diferença racial do EF5 calculada; já vistos: Passo 0 em `docs/auditoria/r8_f5_qualidade_raca.md`, conferência TabNet de contagens, e os resultados aprovados de EF1–EF4). Vistos agora: colunas dos parquets SIM/SINASC; SIDRA 9606 (5 cores × 2 sexos × 15–19/20–24/25–29, sem total); input da Visita 5 de 2025 e contagem de não nulos por faixa etária, sem raça (bloco `V4117C`/`V4119A`/`V4120A`/`V4121C` só para 14–17; `S06*` para 5–13). **Desvio 49 → (a)** (Felipe, 19/11): família FDR = R1(a) + R1(b) + R3 × 2 desfechos + R4 × 3 elos = **7 testes**, BH 5%; a §5 ("6 testes") contava errado. Leituras: **Negra** = Preta + Parda em todas as fontes; ignorado/ausente fora do numerador e do denominador. **R1(a):** SINASC 2022, `IDADEMAE` 15–19, `RACACORMAE` 1/2/4, UF de residência = 2 primeiros dígitos de `CODMUNRES`; denominador = mulheres 15–19 do SIDRA 9606; CE (23) e DF (53) fora do numerador **e** do denominador (Passo 0); razão Negra ÷ Branca com IC de Wald em log, var = 1/d_N + 1/d_B (denominadores fixos); p contra razão 1. Taxa por UF descritiva (IC de Poisson exato), < 20 nascimentos na célula não publica. Série 2015–2024 só em contagem. **R1(b):** Trimestre 2, mulheres 15–29 que não frequentam e não têm médio, com motivo informado (mesma base e mesmos códigos do EF2.4); desfecho = motivo "gravidez" **ou** "afazeres/cuidado"; **principal = série 2019–25 (`V3034C`)** (contém 2022, ano do R1(a)); 2016–18 (`V3034`) como sensibilidade fora do FDR; peso e linearização como no EF2.4. **R1(c)** (descritivo, fora da regra e do FDR): Visita 5 2025, 14–17, % que fez tarefas domésticas ou cuidados e horas semanais = soma de `V4117C11/21/31`, `V4119A1`, `V4120A11…61`, `V4121C1` (ausente = 0), por raça × sexo. **R2:** SIM 2022, `CAUSABAS` X85–Y09 ou Y35–Y36 (3 primeiros caracteres), `IDADE` 415–429, UF de residência; denominador = pessoas 15–29 (dois sexos) do SIDRA 9606; taxa por 100 mil com IC de Poisson exato; razão N ÷ B com Wald em log; ao lado, % de raça ignorada entre os homicídios 15–29 da UF (frase proibida da §12); UF com < 20 homicídios em Branca ou Negra não publica a razão e sai das correlações. Correlações entre UFs (Pearson ponderado pela população Negra 15–29 do Censo; IC por Fisher z com n = UFs usadas): razão N ÷ B × (i) diferença Branca − Negra de N2 (EM completo aos 19, definição do EF1) por UF na janela **2025T3–2026T2** (a do EF1; ano diferente do SIM, dito), UF-raça com n_kish < 30 ou CV > 30% fora; × (ii) `D_res_menos_aleatorio` do EF4.3 (`r8_f5_ef43_residencial.csv`). "Co-variam" só se o IC excluir 0. **R3:** PNADC trimestral 2025T3–2026T2 (principal; 2016 sensibilidade fora do FDR), `V1022` 1 urbana / 2 rural; desfechos (i) transição EF → EM aos 15–17 (definição do EF3) e (ii) N2 aos 19 (EF1); hiato G = Branca − Negra em p.p. (positivo = desvantagem negra); estatística D = G_rural − G_urbano; **relevante** se D ≥ 3 e IC exclui 0; **não relevante** se IC ⊂ [−3; 3]; senão indeterminado; p contra 0. Infraestrutura: tabela de exposição do E7 §10 citada, sem nova estimação. **R4:** Visita 5 **2025** (principal; 2016 sensibilidade fora do FDR), peso `V1032`; terços nacionais de `VD5008` com os limiares do T4 (todas as pessoas, `V2005` ≠ 17–19, peso `V1032`), domicílio atual; τ1 (EF completo \| todos, aos 16), τ2 (EM \| EF, aos 19), τ3 (ingresso \| EM, 18–24), indicadores do EF1; bruta B = τ_B − τ_N; dentro W = Σ_t π_t (τ_B,t − τ_N,t), π_t = parcela da base do elo (Branca + Negra) no terço t (sensibilidade: π_t da Negra); razão W ÷ B com EP pelo método delta sobre os totais (Estrato/UPA); **relevante** se o IC superior ≤ 0,5; **não suficiente** se o IC inferior ≥ 0,5; senão indeterminado; p contra 0,5. **FDR:** os 7 p acima, BH; a classe é dada pela regra e o q é publicado ao lado (classe que dependa de teste não rejeitado pelo BH é marcada, como no EF2). **R5:** classificação da R8.3.3 e tabela do E7 citadas; nada novo. **R6:** "não testável". **Verificação (regra 3):** contagens SIM/SINASC × TabNet já feitas (696fd64); taxas e razões nacionais e por UF de R1(a)/R2 recalculadas em DuckDB SQL direto do parquet (1e-9); R1(b), R3, R4 pontuais em SQL (1e-9) e EPs por Taylor reescrito (1e-6); correlações por `numpy` com fórmula própria × `statsmodels` WLS (1e-9). |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): SIDRA 9606 e variáveis da Visita 5 já fixadas na §13 |

## 14. Decisões do Felipe

- 19/11/2026 (antes de rodar): Desvio 49 → (a) "Seguir a §3: 7 testes" — família BH do EF5 com os 7 testes da §3.
- 20/11/2026: "seção 11 do EF5 aprovada" — §11 aprovada como redigida (c424c27).
