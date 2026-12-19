# Ficha de pesquisa — `EF6` · Superior: a diferença é de acesso, de tipo de curso/IES ou de evasão?

| Campo | Valor |
|---|---|
| ID no plano | `EF6` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço os resultados publicados do E6 (2014 e 2023) e do
> G1/R8.4.1 (C3 = C). Nenhuma pseudo-coorte nem índice de segmentação foi calculado.

## 1. Pergunta

Entre quem concluiu o médio, a diferença Branca × Negra no superior completo é sobretudo de **acesso** (ingressar), de
**tipo** (rede, modalidade, área e curso em que se ingressa) ou de **evasão** (ingressar e não concluir)?

## 2. Tipo

`D`. Duas fontes: PNADC (pessoas; acesso e conclusão em corte repetido, via τ3 e τ4 do EF1) e Censo da Educação Superior
(contagens administrativas por curso; tipo e pseudo-coorte). Sem desenho causal; as cotas só entram com os limites da
Fase 4.

## 3. Estimando

- **Acesso × evasão (PNADC):** do EF1, parcelas de ln(τ3_B/τ3_N) e ln(τ4_B/τ4_N) na soma das duas (aos 25–29).
- **Tipo (Censo Superior):** entre ingressantes de 2014 e de 2023 com cor/raça declarada, índice de dissimilaridade de
  Duncan D entre Negros e Brancos na distribuição por célula rede (federal, estadual/municipal, privada) × modalidade
  (presencial, EaD) × área CINE geral; e % em três cursos de alto retorno (Medicina, Direito, Engenharias; definição do
  E6). D também só entre presenciais.
- **Evasão por pseudo-coorte (Censo Superior):** razão R_r = concluintes da raça r no curso em t+k ÷ ingressantes da
  raça r no mesmo curso em t, com k = duração padrão do curso [a variável não existe nos arquivos 2014–2023; k pelo grau, Desvio 50 (a), L6] arredondada, t = 2014–2017;
  agregada por rede × modalidade; razão R_N ÷ R_B. **Não é taxa de conclusão:** mistura transferências, retenção e a
  mudança de declaração de cor entre ingresso e conclusão; dito em toda tabela.
- **Declaração:** % não declarada entre ingressantes e entre concluintes por ano e rede; a pseudo-coorte é calculada
  também com Y1b/Y1c-like (não declarados todos como negros / todos como não negros) para dar limites.
- **Ligação com G1:** frase do C3 com os dois limites, sem efeito.

## 4. População

- PNADC: como EF1 (25–29; base = EM completo).
- Censo Superior: cursos de graduação, todas as IES; ingressantes e concluintes por cor/raça [`QT_ING_*`, `QT_CONC_*` a
  confirmar no dicionário de cada ano].

## 5. Método

- **Incerteza:** PNADC por linearização (do EF1). Censo Superior é censo: sem EP amostral; D com bootstrap de cursos
  (1.000 réplicas) só como estabilidade, dito assim.
- **Regra (pré-fixada):**
  - **"Acesso domina"** se a parcela de τ3 ≥ 0,6 com IC excluindo 0,5; **"evasão domina"** se a de τ4 ≥ 0,6 com IC
    excluindo 0,5; senão **"acesso e evasão comparáveis"**.
  - **"Segmentação relevante"** se D ≥ 0,20 em 2023; **"baixa"** se D < 0,10; senão "moderada" (limiares fixados
    aqui, sem referência externa).
  - **"Evasão maior entre negros no registro"** se R_N ÷ R_B < 0,9 **nos dois limites** de declaração; **"menor"** se >
    1,1 nos dois; senão **"não identificado pela declaração"**.
- **Família de testes (FDR):** só os testes da PNADC (já na família do EF1); o resto é censo.
- **EMD:** da PNADC, herdado do EF1.
- **Supressão:** cursos com < 30 ingressantes declarados de cada raça fora da pseudo-coorte.
- **Verificação independente:** D de 2023 recalculado em DuckDB direto do CSV do INEP (1e-9); R_N e R_B de 2014→ em
  SQL (1e-9); totais de ingressantes por raça de 2014 e 2023 iguais aos do E6 publicado (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Censo da Educação Superior | curso, IES, rede, modalidade, área CINE, ingressantes e concluintes por cor/raça, duração (não existe nos arquivos públicos; L6) | 2014–2023 | `data/raw/externos/inep/microdados_censo_da_educacao_superior_*.zip` | público |
| PNADC | do EF1 | — | — | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Acesso** | "acesso domina" |
| H2 | **Evasão** | "evasão domina" e R_N ÷ R_B < 0,9 nos dois limites |
| H3 | **Tipo de curso/IES** | D ≥ 0,20 em 2023 |

## 8. O que refutaria

H1 refutada se "evasão domina"; H2 refutada se "acesso domina" ou se R_N ÷ R_B ≥ 0,9 em algum limite; H3 refutada se
D < 0,10. As três podem coexistir (acesso + segmentação).

## 9. Armadilhas

- **Mudança de declaração** entre ingresso e conclusão e entre anos (R8.4.1: Y3 caiu de 55% para 15% nas federais).
- **Transferência e reingresso** contam como evasão na pseudo-coorte.
- **EaD** cresceu muito no período; a composição muda o D.
- **PNADC × Censo Superior** medem populações diferentes (residentes × matrículas).
- **Cotas:** nenhuma frase de efeito (C3 = C).

## 10. Resultados

<!-- r8f5:ef6:inicio -->
Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `docs/auditoria/r8_f5_ef6_*.csv` (código e verificação
commitados antes de rodar: 4a2eb57; leituras L1–L12 na §13: a262391). Censo Superior = contagens administrativas, sem
erro amostral; as faixas de "estabilidade" do D não são IC.

**A. Acesso × evasão (PNADC, 25–29, Branca × Negra; L10).** s3 = L3 ÷ (L3 + L4), L_k = ln(τk_B/τk_N); EP delta com a
covariância dos totais do EF1.

| Janela | L3 (ingresso \| EM) | L4 (conclusão \| ingresso) | L3 + L4 | s3 | EP | IC 95% | Classe (§5) |
|---|---|---|---|---|---|---|---|
| 2016 | 0,483 | 0,201 | 0,684 | 0,706 | 0,016 | [0,673; 0,738] | acesso domina |
| 2025T3–2026T2 | 0,425 | 0,180 | 0,605 | 0,702 | 0,020 | [0,663; 0,742] | acesso domina |

**B. Tipo de curso/IES (Censo Superior, ingressantes declarados; L4).** D de Duncan entre Negros e Brancos nas células
rede × modalidade × área geral CINE (células sem ingressante declarado não aparecem).

| Ano | Recorte | Células | D | Estabilidade (1.000 réplicas de cursos) |
|---|---|---|---|---|
| 2014 | todas as modalidades | 55 | 0,096 | [0,087; 0,120] |
| 2014 | só presencial | 33 | 0,095 | [0,086; 0,104] |
| 2023 | todas as modalidades | 62 | 0,051 | [0,047; 0,074] |
| 2023 | só presencial | 33 | 0,088 | [0,081; 0,096] |

Cursos de alto retorno (% dos ingressantes declarados de cada raça; Direito e Engenharias por nome; Medicina pela
CINE 0912 ou por nome, L5):

| Ano | Grupo | % dos negros | % dos brancos | Negros ÷ brancos |
|---|---|---|---|---|
| 2014 | Medicina (E6: nome) | 1,3 | 2,0 | 0,66 |
| 2014 | Medicina (CINE 0912, sensibilidade) | 0,6 | 1,3 | 0,48 |
| 2014 | Direito (E6: nome) | 8,2 | 9,1 | 0,91 |
| 2014 | Engenharias (E6: nome) | 11,9 | 14,3 | 0,84 |
| 2014 | Três cursos (E6) | 21,4 | 25,3 | 0,85 |
| 2014 | Três cursos (Medicina pela CINE) | 20,7 | 24,6 | 0,84 |
| 2023 | Medicina (E6: nome) | 2,7 | 4,0 | 0,68 |
| 2023 | Medicina (CINE 0912, sensibilidade) | 0,8 | 1,6 | 0,50 |
| 2023 | Direito (E6: nome) | 5,0 | 4,5 | 1,11 |
| 2023 | Engenharias (E6: nome) | 6,4 | 6,6 | 0,97 |
| 2023 | Três cursos (E6) | 14,1 | 15,1 | 0,93 |
| 2023 | Três cursos (Medicina pela CINE) | 12,2 | 12,7 | 0,96 |

Medicina = CINE 0912 é a definição principal desde o Desvio 86 (L5): a razão de 2023 é
0,50. Pela definição do E6 por nome, que pega também Biomedicina, é
0,68 (sensibilidade). O rótulo "sensibilidade" da CINE no CSV é o fixado antes de rodar.
Três cursos com Medicina pela CINE (Desvio 86 (a), 19/12/2026): razão 0,84 em 2014 e
0,96 em 2023. Com Medicina por nome (rótulo "Três cursos (E6)", fixado antes de rodar):
0,85 e 0,93.

**C. Declaração de cor (L9).** % sem cor declarada:

| Ano | Ing. total | Ing. federal | Ing. est./mun. | Ing. privada | Conc. total | Conc. federal | Conc. est./mun. | Conc. privada |
|---|---|---|---|---|---|---|---|---|
| 2014 | 43,1 | 34,1 | 36,8 | 44,7 | 49,9 | 35,8 | 46,7 | 52,5 |
| 2015 | 34,4 | 24,1 | 30,3 | 36,2 | 38,5 | 30,9 | 42,2 | 39,3 |
| 2016 | 30,1 | 17,8 | 24,4 | 32,2 | 33,4 | 24,2 | 36,1 | 34,6 |
| 2017 | 26,5 | 13,8 | 18,7 | 28,9 | 29,5 | 21,8 | 31,4 | 30,5 |
| 2018 | 21,5 | 13,1 | 25,7 | 22,2 | 23,4 | 18,4 | 22,3 | 24,2 |
| 2019 | 19,5 | 10,9 | 18,0 | 20,6 | 17,9 | 13,2 | 20,2 | 18,3 |
| 2020 | 24,6 | 10,3 | 14,6 | 26,6 | 15,4 | 11,7 | 16,4 | 15,7 |
| 2021 | 25,9 | 11,7 | 12,5 | 27,8 | 13,6 | 9,0 | 13,2 | 14,1 |
| 2022 | 28,0 | 9,3 | 11,2 | 30,1 | 13,7 | 8,4 | 12,7 | 14,6 |
| 2023 | 20,5 | 7,9 | 12,5 | 21,9 | 14,9 | 6,9 | 11,7 | 16,3 |

**D. Pseudo-coorte (L6–L8; k pelo grau, Desvio 50 (a)).** R_r = Σ concluintes_r(t + k) ÷ Σ ingressantes_r(t) nos
mesmos cursos. **Não é taxa de conclusão:** mistura evasão, transferência, retenção, ingressantes de outros anos e
mudança de declaração. Limites: N+ = sem cor somados a Negra (ingresso e conclusão); B+ = somados a Branca; cruzados =
sem cor do ingresso para uma raça e o da conclusão para a outra (fora da regra). No agregado principal, 31,4%
dos ingressantes e 14,2% dos concluintes dos pares estão sem cor.

| Variante | Recorte | Grupo | Cursos-ano | % ing. com curso presente em t + k | R_N | R_B | R_N ÷ R_B | N+ | B+ | cruzado mín. | cruzado máx. | Classe (§5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| principal (k da §13) | agregado | Total (t 2014–2017) | 16723 | 99,1 | 0,45 | 0,48 | 0,94 | 0,65 | 1,35 | 0,37 | 2,40 | não identificado pela declaração |
| ausente = 0 concluintes | agregado | Total (t 2014–2017) | 16978 | 100,0 | 0,45 | 0,47 | 0,94 | 0,65 | 1,35 | 0,37 | 2,40 | não identificado pela declaração |
| principal (k da §13) | por t | 2014 | 3784 | 99,0 | 0,41 | 0,44 | 0,92 | 0,65 | 1,31 | 0,28 | 2,99 | não identificado pela declaração |
| principal (k da §13) | por t | 2015 | 4001 | 99,0 | 0,49 | 0,52 | 0,95 | 0,65 | 1,36 | 0,35 | 2,54 | não identificado pela declaração |
| principal (k da §13) | por t | 2016 | 4262 | 99,3 | 0,46 | 0,48 | 0,95 | 0,63 | 1,41 | 0,39 | 2,26 | não identificado pela declaração |
| principal (k da §13) | por t | 2017 | 4676 | 99,1 | 0,45 | 0,47 | 0,95 | 0,68 | 1,33 | 0,44 | 2,07 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | estadual/municipal · EaD | 67 | 100,0 | 0,21 | 0,20 | 1,05 | 1,18 | 0,93 | 0,41 | 2,68 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | estadual/municipal · presencial | 744 | 99,2 | 0,44 | 0,46 | 0,95 | 0,88 | 1,01 | 0,66 | 1,35 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | federal · EaD | 221 | 99,4 | 0,22 | 0,24 | 0,93 | 0,83 | 1,11 | 0,28 | 3,27 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | federal · presencial | 2016 | 99,3 | 0,43 | 0,47 | 0,90 | 0,86 | 0,96 | 0,61 | 1,36 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | privada · EaD | 2260 | 99,8 | 0,52 | 0,56 | 0,94 | 0,54 | 1,62 | 0,26 | 3,32 | não identificado pela declaração |
| principal (k da §13) | rede × modalidade | privada · presencial | 11415 | 98,5 | 0,41 | 0,43 | 0,96 | 0,75 | 1,21 | 0,48 | 1,88 | não identificado pela declaração |
| principal (k da §13) | por k | 3 | 2849 | 99,6 | 0,43 | 0,47 | 0,92 | 0,69 | 1,24 | 0,28 | 3,01 | não identificado pela declaração |
| principal (k da §13) | por k | 4 | 2054 | 99,0 | 0,58 | 0,58 | 1,01 | 0,59 | 1,65 | 0,33 | 2,95 | não identificado pela declaração |
| principal (k da §13) | por k | 5 | 11524 | 98,9 | 0,41 | 0,44 | 0,93 | 0,66 | 1,30 | 0,42 | 2,07 | não identificado pela declaração |
| principal (k da §13) | por k | 6 | 296 | 99,3 | 0,85 | 0,85 | 1,00 | 0,89 | 1,09 | 0,71 | 1,36 | não identificado pela declaração |
| k − 1 | agregado | Total (t 2014–2017) | 16809 | 99,4 | 0,42 | 0,46 | 0,91 | 0,69 | 1,22 | 0,33 | 2,55 | não identificado pela declaração |
| k + 1 | agregado | Total (t 2014–2017) | 16508 | 98,7 | 0,47 | 0,49 | 0,96 | 0,63 | 1,44 | 0,39 | 2,34 | não identificado pela declaração |

**Regras da §5 e hipóteses (§7–§8).**

- Acesso × evasão: **acesso domina** (s3 0,70, IC
  [0,66; 0,74]); em 2016 também "acesso domina".
- Segmentação: D 2023 = 0,051 → **baixa** (só presencial 0,088; 2014
  0,096). A queda de 2014 para 2023 vem quase toda do recorte com EaD (só presencial:
  0,095 → 0,088); por quê,
  não foi testado. [INFERIDO]
- Evasão no registro: R_N ÷ R_B 0,94 entre declarados, mas 0,65 (N+) e
  1,35 (B+) → **não identificado pela declaração**, em todas as variantes, todos os t, todas as redes e
  todos os k.
- **H1 (acesso): não refutada. H2 (evasão): refutada** (s3 dá "acesso domina"; e R_N ÷ R_B ≥ 0,9 no limite B+).
  **H3 (tipo): refutada** (D 0,051 < 0,10).
- Ao lado da regra, descritivo: a diferença de presença em cursos de alto retorno existe e diminuiu (três cursos,
  com Medicina pela CINE: negros ÷ brancos de 0,84 em 2014 para
  0,96 em 2023); Medicina (CINE) segue com a metade da proporção.

**FDR:** nenhum teste novo (§5); a regra de s3 usa IC, não p-valor. **EMD:** herdado do EF1.

**Verificação (regra 3):** 48 de 48 dentro da tolerância (maior diferença pontual
7,2e−15; EP relativo
4,7e−15): D 2014/2023 e % de alto retorno em DuckDB SQL direto do
CSV do INEP; R_N, R_B e razões (central, N+, B+) de t = 2014 e do agregado em SQL; ingressantes Brancos e Negros = E6
publicado; L3, L4 e s3 por totais SQL e EP por linearização reescrita. Sem segundo cálculo: faixas de estabilidade do
D, limites cruzados, variantes k ± 1 e "ausente = 0", recortes por rede, t e k.
<!-- r8f5:ef6:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef6:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF6 aprovada"; Desvio 51 (a); ver seção 14). Texto público só na Fase 8.

- Acesso × evasão: "Entre jovens de 25 a 29 anos que terminaram o médio, cerca de 70%
  da diferença Branca × Negra no superior completo (em log) está no ingresso e cerca de
  30% na conclusão de quem ingressou (2025T3–2026T2; em 2016, o mesmo)." A
  diferença no superior é sobretudo de **acesso** pela regra pré-fixada; a conclusão também difere. [VERIFICADO]
- Tipo: "Ingressantes negros e brancos se distribuem de forma parecida entre redes, modalidades e áreas (D
  0,05 em 2023; segmentação baixa pelo limiar pré-fixado)." Ao lado: em cursos de alto retorno,
  negros ainda estão menos presentes (Medicina com cerca da metade da proporção dos brancos). [VERIFICADO]
- Evasão: "Pelo registro do INEP não é possível dizer se estudantes negros concluem menos do que os brancos: entre os
  declarados, a razão é 0,94, mas, conforme se contem os sem cor, vai de
  0,65 a 1,35." Nunca "taxa de conclusão". [VERIFICADO]
- Cotas: só a saída C do C3 (anexo C): "não identificado: o conjunto identificado inclui 0 e +24,9 p.p.", com os dois
  limites; nenhuma frase de efeito das cotas sobre ingresso ou conclusão (Desvio 51 (a): até o Felipe decidir a §11
  nova do G1).
- Ponto de parada: o Censo Superior não acompanha o aluno (sem trajetória individual nem cor estável entre ingresso
  e conclusão); a PNADC não separa abandono de transferência nem diz o curso. Seria preciso o painel de alunos do
  INEP (trajetória por aluno, acesso restrito [a confirmar]) com a cor do ingresso fixada.
<!-- r8f5:ef6:s11:fim -->

## 12. Afirmações proibidas

- "Estudantes negros evadem mais" a partir da pseudo-coorte sem os dois limites de declaração.
- "As cotas aumentaram (ou não) a conclusão" (G2 Bloqueado por dado).
- "Taxa de conclusão" para R_r.
- "Explicado pelo tipo de curso".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum D, R_r, % por raça ou parcela do EF6 calculado; já vistos: E6 publicado 2014/2023, R8.4.1, EF1–EF5 aprovados). Vistos agora, só estrutura: cabeçalhos de `MICRODADOS_CADASTRO_CURSOS` 2014–2023, dicionário xlsx de 2023, códigos distintos, unicidade de linhas, persistência de `CO_CURSO` e totais gerais de ingressantes/concluintes (sem raça). Ver itens L1–L12 abaixo. |
| 2026-12-19 | Claude Code | Desvio 86 (achado 7 da revisão de 17/12): Medicina = CINE 0912 vira a definição principal (L5, §10); nome do curso fica como sensibilidade; nenhuma conta refeita |
| 2026-12-19 | Claude Code | Desvio 86 (a) executado: grupo "Três cursos (Medicina pela CINE)" no `alto_retorno` (rodado só ele, `--alto-retorno`; 10 linhas antigas idênticas), verificação (iv) estendida (48 de 48), §10/§11 pelo gerador; "Três cursos (E6)" fica com o rótulo fixado |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): duração do curso: não existe nos arquivos públicos (dicionário do INEP 2014 e 2023), resolvido no L6 (Desvio 50 (a)) |

**Leituras fixadas em 20/11/2026 (antes de rodar):**

- **L1 · Estrutura do arquivo.** Uma linha = curso (presencial) ou curso × município de oferta (EaD: 30 a 60 linhas por
  curso; `(CO_CURSO, CO_MUNICIPIO)` quase único). As contagens do EaD são **repartidas** entre os municípios (só 10–20%
  dos cursos EaD multi-linha têm `QT_ING` igual em todas as linhas; uma linha com `QT_CURSO` = 1 por curso). Regra:
  **somar as linhas por `CO_CURSO`** antes de qualquer razão. Rede, grau, modalidade e CINE detalhada são constantes
  dentro de `CO_CURSO` nos 10 anos (0 exceções). [VERIFICADO: leitura estrutural de 20/11/2026]
- **L2 · Universo.** `TP_NIVEL_ACADEMICO` = 1 (graduação), como o E6. Cor: Negra = `PRETA` + `PARDA`; Branca = `BRANCA`;
  "declarada" = total − `CORND`; `AMARELA` e `INDIGENA` fora do D e das razões (entram só no total declarado).
- **L3 · Rede.** `TP_CATEGORIA_ADMINISTRATIVA`: 1 = federal; 2, 3 = estadual/municipal; 4, 5, 6, 7, 8, 9 = privada
  (7 "Especial" vai para privada, como no E6; nos dados 2014–2023 aparecem só 1, 2, 3, 4, 5, 7).
- **L4 · D (tipo).** Células = rede (3) × modalidade (`TP_MODALIDADE_ENSINO` 1 presencial, 2 EaD) × área geral CINE
  (`CO_CINE_AREA_GERAL` 00–10, 11 áreas) = 66; D = ½ Σ_c |N_c/N − B_c/B| com ingressantes declarados. Regra da §5
  aplicada ao **D de 2023, todas as modalidades**; 2014 e "só presencial" (33 células) ao lado, fora da regra.
  Estabilidade: 1.000 réplicas reamostrando `CO_CURSO` com reposição dentro do ano (semente 20261120), percentis 2,5–97,5,
  dito "estabilidade", não IC.
- **L5 · Cursos de alto retorno.** Definição do E6 (`NO_CURSO` em maiúsculas contém MEDICINA e não VETERIN; DIREITO;
  ENGENHARIA). **Observação antes de rodar:** a cadeia "MEDICINA" também pega "BIOMEDICINA" (rótulo CINE 0914B01);
  sensibilidade com Medicina = `CO_CINE_AREA_DETALHADA` 0912 ao lado; nenhuma regra usa esse número. Registrado em
  `pendencias_textuais.md` como possível defeito do E6.
  - **Adendo de 19/12/2026 (Desvio 86, depois de rodar):** Medicina = `CO_CINE_AREA_DETALHADA` 0912 passa a ser a
    definição principal; a palavra-chave fica como sensibilidade. Motivo: a cadeia "MEDICINA" pega Biomedicina e
    infla o curso (2023: 2,7% dos ingressantes negros pelo nome contra 0,8% pela CINE). A troca foi decidida depois
    de ver os resultados (decisão 71 de 21/11/2026; achado 7 da revisão de 17/12/2026); nenhuma conta foi refeita.
    "Três cursos (E6)" segue somando Medicina por nome (rótulo fixado); ao lado, "Três cursos (Medicina pela CINE)",
    calculado em 19/12/2026 (Desvio 86 (a)) e conferido em SQL na verificação (iv).
- **L6 · k da pseudo-coorte (Desvio 50 (a)).** Os arquivos 2014–2023 não têm duração do curso. k por
  `TP_GRAU_ACADEMICO`: 1 bacharelado = 5 (Medicina, CINE detalhada 0912 = 6); 2 licenciatura = 4; 3 tecnológico = 3;
  4 bacharelado e licenciatura = 5; grau ausente/0 (área básica de ingresso) **fora** da pseudo-coorte. Sensibilidades
  k − 1 e k + 1, só com pares t + k ≤ 2023.
- **L7 · Pseudo-coorte.** t = 2014–2017 (principal; para k + 1 com Medicina, t ≤ 2016). Para cada `CO_CURSO`, par
  (ingressantes em t, concluintes em t + k). Supressão: fora o curso-ano com < 30 ingressantes Brancos **ou** < 30
  Negros declarados em t. Curso ausente em t + k (persistência de `CO_CURSO` de 2014 em 2019: 82%): **fora** na
  principal; sensibilidade com ausente = 0 concluintes. R_r = Σ concluintes_r(t + k) ÷ Σ ingressantes_r(t) sobre os
  pares mantidos. A **regra da §5 é aplicada ao agregado** (t = 2014–2017 somados, todas as redes e modalidades, k
  principal); por rede × modalidade e por t, descritivo.
- **L8 · Limites de declaração.** Central: só declarados. Limite N+: `CORND` (ingresso e conclusão) somado a Negra.
  Limite B+: `CORND` somado a Branca. A regra "nos dois limites" usa N+ e B+. Sensibilidade (fora da regra, fixada agora):
  limites cruzados (`CORND` do ingresso para uma raça e o da conclusão para a outra), o pior caso para R_N ÷ R_B.
  A supressão usa sempre a contagem declarada (central).
- **L9 · Declaração.** % `CORND` entre ingressantes e entre concluintes, 2014–2023, por rede.
- **L10 · PNADC (acesso × evasão).** s3 = L3 ÷ (L3 + L4), L_k = ln(τk_B/τk_N) aos 25–29 (c3 principal do EF1), EP
  delta com a matriz de covariância dos totais do EF1 (`r8_f5_ef1.totais_janela`). Janela principal 2025T3–2026T2;
  2016 ao lado, com a regra aplicada também. "Acesso domina": s3 ≥ 0,6 e IC inferior > 0,5. "Evasão domina":
  s3 ≤ 0,4 e IC superior < 0,5. Se o IC de L3 + L4 incluir 0, a parcela não é definida: "acesso e evasão comparáveis".
  Sem teste novo na família FDR (§5).
- **L11 · Ligação com o G1.** Só a frase da §11 aprovada de R8.4.1 (C3 = C, os dois limites juntos), copiada sem
  mudança.
- **L12 · Verificação (regra 3).** (i) D 2014 e 2023 (todas e presencial) em DuckDB SQL direto do CSV extraído do zip,
  1e-9; (ii) R_N, R_B e R_N ÷ R_B de t = 2014 e do agregado (central, N+, B+) em SQL, 1e-9; (iii) ingressantes
  Brancos e Negros 2014 e 2023 (Total, federal, privada) iguais ao `e6_superior_composicao` publicado, 1e-9; (iv) %
  em alto retorno 2023 em SQL, 1e-9; (v) s3 por totais SQL (`r8_f5_ef1_verif.soma_sql`), 1e-9, e EP por linearização
  reescrita linha a linha, 1e-6 relativa, nas duas janelas.

## 14. Decisões do Felipe

- 20/11/2026 (antes de rodar): Desvio 50 → (a) "Desvio 50: a" — k da pseudo-coorte pelo grau acadêmico (tecnológico 3,
  licenciatura 4, bacharelado 5, Medicina 6), com k ± 1 como sensibilidade.
- 20/11/2026: "seção 11 do EF6 aprovada" — §11 aprovada como redigida (fd2a8c5).
- 20/11/2026: "Desvio 51: a" — no EF6, as cotas ficam só com a saída C do C3 do anexo C até o Felipe decidir a §11 do G1.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — a §11 do G1 foi aprovada (Desvio 70 (a)); o Desvio 51 (a) deixa de ser necessário, mas a frase do EF6 (saída C do C3) não muda: ela já é compatível com a §11 aprovada.
- 19/12/2026: "aprovado o Desvio 86, faz o (b) e registra o (a)" — Medicina = CINE 0912 vira a definição principal (L5, §10); nome do curso como sensibilidade; "Três cursos (E6)" com Medicina por nome só registrado.
- 19/12/2026: "pode seguir com o Três cursos (E6) com CINE" e "aprovado, pode aplicar a F2" — Desvio 86 (a) executado: três cursos com Medicina pela CINE (números na §10); o grupo por nome fica ao lado com o rótulo fixado.
