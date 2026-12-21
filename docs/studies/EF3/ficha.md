# Ficha de pesquisa — `EF3` · Fluxo escolar: em que série o atraso aparece e onde ele se concentra

| Campo | Valor |
|---|---|
| ID no plano | `EF3` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); fluxo individual por raça **Bloqueado (por dado)** (Desvio 38) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Desenho fixado pela decisão do Felipe no Desvio 38
> ("PNADC + ecológico"). Nenhum indicador de rendimento escolar do INEP foi baixado nem visto; do Censo Escolar 2024 só
> li o dicionário.

## 1. Pergunta

Em que série e etapa o atraso escolar (distorção idade-série) de estudantes negros passa a ser maior que o de brancos,
em que rede e localização ele se concentra, e as escolas com mais estudantes negros têm, dentro do mesmo município,
taxas maiores de reprovação, abandono e distorção?

## 2. Tipo

`D`. Duas partes: (A) PNADC, por pessoa, sem identificação da escola; (B) **ecológica**, por escola (Censo Escolar +
indicadores do INEP), sem raça no nível do aluno. A parte B não diz que o estudante negro reprova mais: diz que escolas
com mais estudantes negros têm taxas maiores (falácia ecológica). O fluxo individual por raça (reprovação, abandono,
transição série a série) não é observável no dado público.

## 3. Estimando

**Parte A (PNADC, por pessoa):**
- **Distorção idade-série:** entre quem frequenta o ensino regular (fundamental ou médio; `V3003A`), com série `V3006`,
  atraso de 2+ anos = idade em 31/03 do ano de referência ≥ idade esperada + 2, com idade esperada = 6 + (série − 1) no
  fundamental de 9 anos e 15 + (série − 1) no médio ["2 anos ou mais": VERIFICADO; o INEP usa a idade completada no ano do censo (= 31/12), Dicionário de Indicadores Educacionais, D.2; 31/03 é convenção do projeto; a idade em 31/03 vem da data de
  nascimento `V2008`/`V20081`/`V20082`]. % em distorção por raça × série (1º ano do EF ao 3º do EM), por etapa (anos
  iniciais, finais, médio), rede (`V3002A`) e área (`V1022`).
- **Série em que a diferença aparece:** a primeira série em que a diferença Negra − Branca passa de 3 p.p. com IC
  excluindo 0, e permanece acima de 3 p.p. em pelo menos mais uma série seguinte (limiar fixado aqui).
- **Transição EF → EM:** Pr(frequenta EM ou tem EM completo | EF completo), 15–17 anos.
- **Dentro de rede × área × UF:** diferença Negra − Branca na distorção por etapa, média das diferenças dentro das
  células rede × área × UF ponderada pelos estudantes negros.
- Janelas 2016 e 2025T3–2026T2 (`V3003A` e `V3006` com o mesmo questionário).

**Parte B (ecológica, escola a escola, 2024):**
- Para cada escola com matrícula de anos finais ou médio: % negra entre matrículas com cor/raça declarada
  (`QT_MAT_BAS_PRETA + _PARDA` ÷ declaradas) e % não declarada; taxas de aprovação, reprovação e abandono e taxa de
  distorção idade-série (TDI) da escola por etapa, dos indicadores educacionais do INEP 2024 [nome dos arquivos a
  confirmar].
- β = associação da taxa da escola com a % negra (por 10 p.p.), ponderada pelas matrículas da etapa: (b1) bruta
  nacional, (b2) com efeito fixo de município, (b3) com efeito fixo de município × rede × localização.
- **Qualidade do campo cor/raça (antes de qualquer β):** % de matrículas sem cor/raça por UF × rede, em 2024 e, se os
  arquivos por escola de 2019–2023 tiverem as mesmas variáveis, por ano (baixar; MANIFEST).

## 4. População

- **A:** pessoas que frequentam fundamental ou médio regular, 6–19 anos, PNADC trimestral; pesos `V1028`.
- **B:** escolas em atividade em 2024 com ≥ 30 matrículas na etapa e ≥ 50% das matrículas com cor/raça declarada;
  sensibilidade: sem o filtro de declaração, e só escolas com ≥ 80% declaradas.

## 5. Método

- **A — incerteza:** linearização Estrato/UPA; diferenças dentro de célula com as influências.
- **B — incerteza:** EP com cluster no município. Não há amostra: o EP mede a incerteza da associação como
  superpopulação, dito assim.
- **Regra A (pré-fixada):** **"atraso se forma nos anos iniciais"** se a série de aparecimento for 1º–5º ano;
  **"nos anos finais"** se 6º–9º; **"no médio"** se 1ª–3ª série; **"não aparece"** se nenhuma série passar o limiar.
  **"Concentrado em rede/área"**: a diferença dentro de rede × área × UF é ≤ 50% da bruta (IC da razão excluindo 0,5
  por cima) → a maior parte acompanha onde se estuda; ≥ 50% → persiste dentro da rede/área.
- **Regra B:** **"escolas com mais estudantes negros têm mais [desfecho] dentro do município"** se β(b2) > 0 com IC
  excluindo 0; **"entre municípios"** se β(b1) > 0 (IC) e β(b2) com IC incluindo 0; caso contrário "sem associação
  detectada". O teste da fase ("a diferença some dentro da mesma escola e série") **não é executável** (Desvio 38):
  registrado como ponto de parada.
- **Família de testes (FDR):** A: diferenças por série (12 séries) × 2 janelas = 24; B: {reprovação, abandono, TDI} ×
  {anos finais, médio} × {b1, b2, b3} = 18; famílias separadas, BH.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** A: n_kish ≥ 30, CV ≤ 30%; B: filtros de escola acima.
- **Verificação independente:** A: % distorção de 3 séries × 2 raças em DuckDB SQL (1e-9); B: β de b2 por
  `statsmodels` WLS com dummies de município contra o estimador within em numpy (1e-9 ponto; 1e-6 EP); % não declarada
  por UF recalculada direto do CSV em DuckDB.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC trimestral | `V2009`, `V2010`, `V2008`, `V20081`, `V20082`, `V3002`, `V3002A`, `V3003A`, `V3006`, `VD3004`, `V1022`, `UF` | 2016–2026 | `pnadc_extraido_v2` | público |
| Censo Escolar (por escola) | `CO_ENTIDADE`, `CO_MUNICIPIO`, `TP_DEPENDENCIA`, `TP_LOCALIZACAO`, `QT_MAT_BAS_*` | 2024 (2019–2023 a baixar só para a qualidade do campo) | `data/raw/externos/inep/microdados_censo_escolar_2024.zip` | público |
| INEP — indicadores educacionais por escola | taxas de rendimento (aprovação, reprovação, abandono) e TDI por etapa | 2024 | baixar (INEP; MANIFEST) [2024 no disco: `TDI_2024_ESCOLAS.zip` e `tx_rend_escolas_2024.zip`, `data/raw/MANIFEST.md`] | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Atraso cedo:** a diferença de distorção aparece nos anos iniciais e se acumula | série de aparecimento entre 1º e 5º ano |
| H2 | **Atraso tardio:** aparece nos anos finais (6º–9º), coerente com o E1 (etapa adequada só diverge aos 15) | série de aparecimento entre 6º e 9º |
| H3 | **Onde se estuda:** a diferença acompanha rede, área e UF | regra A "concentrado em rede/área" |
| H4 | **Entre escolas (ecológico):** escolas mais negras têm mais reprovação/abandono/TDI no mesmo município | β(b2) > 0 com IC excluindo 0 |

## 8. O que refutaria

- H1 refutada se a série de aparecimento for 6º ou depois, ou se não houver; H2 refutada se for antes do 6º ou depois do
  9º.
- H3 refutada se a diferença dentro de rede × área × UF for ≥ 50% da bruta (IC).
- H4 refutada se β(b2) tiver IC incluindo 0 (ou sinal negativo) nas três taxas e duas etapas.
- Se os indicadores por escola de 2024 não estiverem disponíveis, a parte B usa o último ano disponível (com o Censo
  Escolar do mesmo ano, a baixar) e o desvio é registrado; não se combina ano de taxa com ano de matrícula diferentes.

## 9. Armadilhas

- **Falácia ecológica** (parte B): associação entre escolas não é diferença entre alunos.
- **Não declaração de cor/raça** no Censo Escolar varia por rede e UF e pode ser seletiva (declaração mais baixa onde há
  mais negros [HIPÓTESE]); por isso a qualidade vem antes e o filtro tem sensibilidade.
- **Idade da PNADC na data de referência**, não em 31/03: recalculada pela data de nascimento; ignorada quando a data
  não existir (registrar %).
- **Série declarada por proxy** (responsável) pode errar; EJA fica fora (não tem série regular).
- **Corte repetido:** "série de aparecimento" compara alunos diferentes em cada série (coorte e seleção: quem já saiu
  não está na série seguinte — a distorção dos que ficam subestima o atraso total).
- **2020–21** fora das janelas.

## 10. Resultados

<!-- r8f5:ef3:inicio -->
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef3.py`; verificação `src/auditoria/r8_f5_ef3_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef3_*.csv`; regras em `r8_f5_ef3_decisao.json`). Leituras fixadas antes de rodar: seção 13
(79cae22); código commitado antes de rodar (84102f9). Desvio 45 (método da verificação do b2) registrado antes de rodar.

**Parte A — distorção idade-série (2+ anos; idade em 31/03), PNADC trimestral, frequenta EF/EM regular, 6–19 anos.**
Percentuais de quem está em cada série (corte repetido: quem já saiu da escola não entra).

| Janela | Série | Branca % | Negra % | N − B (p.p.) | IC 95% | q BH (24) | Publicável |
|---|---|---|---|---|---|---|---|
| 2016 | 1º EF | 4,0 | 6,5 | 2,5 | [1,5; 3,4] | 0,000 | sim |
| 2016 | 2º EF | 3,5 | 6,4 | 3,0 | [2,2; 3,7] | 0,000 | sim |
| 2016 | 3º EF | 4,9 | 9,9 | 4,9 | [4,0; 5,9] | 0,000 | sim |
| 2016 | 4º EF | 6,7 | 13,7 | 7,0 | [5,8; 8,1] | 0,000 | sim |
| 2016 | 5º EF | 8,4 | 18,7 | 10,3 | [9,0; 11,5] | 0,000 | sim |
| 2016 | 6º EF | 11,9 | 21,8 | 9,9 | [8,5; 11,3] | 0,000 | sim |
| 2016 | 7º EF | 12,7 | 22,9 | 10,2 | [8,8; 11,6] | 0,000 | sim |
| 2016 | 8º EF | 12,1 | 21,1 | 9,1 | [7,5; 10,6] | 0,000 | sim |
| 2016 | 9º EF | 10,5 | 16,2 | 5,6 | [4,2; 7,0] | 0,000 | sim |
| 2016 | 1ª EM | 10,4 | 18,6 | 8,2 | [6,9; 9,5] | 0,000 | sim |
| 2016 | 2ª EM | 7,6 | 14,0 | 6,4 | [4,9; 7,9] | 0,000 | sim |
| 2016 | 3ª EM | 4,4 | 8,6 | 4,3 | [3,1; 5,4] | 0,000 | sim |
| 2025T3–2026T2 | 1º EF | 3,4 | 4,9 | 1,4 | [0,4; 2,4] | 0,006 | sim |
| 2025T3–2026T2 | 2º EF | 3,1 | 3,8 | 0,6 | [−0,3; 1,6] | 0,189 | sim |
| 2025T3–2026T2 | 3º EF | 2,9 | 4,6 | 1,7 | [1,0; 2,4] | 0,000 | sim |
| 2025T3–2026T2 | 4º EF | 2,7 | 5,5 | 2,9 | [2,2; 3,6] | 0,000 | sim |
| 2025T3–2026T2 | 5º EF | 3,5 | 6,4 | 2,9 | [2,1; 3,6] | 0,000 | sim |
| 2025T3–2026T2 | 6º EF | 5,0 | 8,7 | 3,8 | [2,7; 4,8] | 0,000 | sim |
| 2025T3–2026T2 | 7º EF | 5,0 | 8,9 | 3,9 | [2,9; 4,8] | 0,000 | sim |
| 2025T3–2026T2 | 8º EF | 4,7 | 8,3 | 3,6 | [2,6; 4,5] | 0,000 | sim |
| 2025T3–2026T2 | 9º EF | 4,5 | 7,6 | 3,1 | [2,2; 4,0] | 0,000 | sim |
| 2025T3–2026T2 | 1ª EM | 4,4 | 9,0 | 4,6 | [3,6; 5,5] | 0,000 | sim |
| 2025T3–2026T2 | 2ª EM | 3,5 | 6,3 | 2,8 | [1,9; 3,7] | 0,000 | sim |
| 2025T3–2026T2 | 3ª EM | 2,7 | 4,0 | 1,3 | [0,6; 2,1] | 0,001 | sim |

Regra A (§5; leitura 4 da §13):

| Janela | Série de aparecimento | Classe |
|---|---|---|
| 2016 | 3º EF | **atraso se forma nos anos iniciais** |
| 2025T3–2026T2 | 6º EF | **nos anos finais** |

Exclusões (% de quem frequenta EF/EM regular): sem data de nascimento e sem série válida (EM 4ª série, não seriado,
EF de 8 anos em 2016).

| Janela | Raça | Sem data de nascimento % | Sem série válida % |
|---|---|---|---|
| 2016 | Branca | 6,57 | 0,64 |
| 2016 | Negra | 9,16 | 0,62 |
| 2025T3–2026T2 | Branca | 5,72 | 0,33 |
| 2025T3–2026T2 | Negra | 6,49 | 0,19 |

Sensibilidade exploratória (fora do FDR): idade `V2009` para todos, inclusive quem não tem data de nascimento.

| Janela | Série de aparecimento | Classe |
|---|---|---|
| 2016 | 1º EF | atraso se forma nos anos iniciais |
| 2025T3–2026T2 | 4º EF | atraso se forma nos anos iniciais |

**Dentro de rede × área × UF (108 células), por etapa.** D_dentro = média das diferenças nas células ponderada pelos
estudantes negros; R = D_dentro ÷ bruta.

| Janela | Etapa | Bruta (p.p.) | Dentro (p.p.) | R | IC 95% de R | % negros fora | Classe |
|---|---|---|---|---|---|---|---|
| 2016 | anos iniciais | 5,8 | 2,3 | 0,40 | [0,31; 0,48] | 0,00 | **concentrado em rede/área** |
| 2016 | anos finais | 8,9 | 3,4 | 0,38 | [0,29; 0,48] | 0,00 | **concentrado em rede/área** |
| 2016 | médio | 6,8 | 3,5 | 0,51 | [0,42; 0,60] | 0,00 | **indeterminado** |
| 2025T3–2026T2 | anos iniciais | 1,9 | 0,9 | 0,45 | [0,28; 0,63] | 0,01 | **indeterminado** |
| 2025T3–2026T2 | anos finais | 3,6 | 1,3 | 0,37 | [0,19; 0,55] | 0,00 | **indeterminado** |
| 2025T3–2026T2 | médio | 3,0 | 1,7 | 0,57 | [0,41; 0,74] | 0,00 | **indeterminado** |

Por rede e área (descritivo):

| Janela | Recorte | Branca % | Negra % | N − B (p.p.) | IC 95% |
|---|---|---|---|---|---|
| 2016 | anos iniciais | 5,6 | 11,4 | 5,8 | [5,3; 6,3] |
| 2016 | anos iniciais · rede privada | 2,5 | 4,0 | 1,5 | [0,5; 2,5] |
| 2016 | anos iniciais · rede pública | 6,6 | 12,4 | 5,8 | [5,2; 6,4] |
| 2016 | anos iniciais · urbana | 4,9 | 9,9 | 4,9 | [4,3; 5,5] |
| 2016 | anos iniciais · rural | 9,5 | 16,4 | 6,9 | [5,8; 8,0] |
| 2016 | anos finais | 11,8 | 20,7 | 8,9 | [8,0; 9,7] |
| 2016 | anos finais · rede privada | 3,0 | 5,6 | 2,6 | [1,6; 3,6] |
| 2016 | anos finais · rede pública | 14,6 | 22,2 | 7,6 | [6,7; 8,6] |
| 2016 | anos finais · urbana | 11,0 | 18,9 | 7,9 | [6,9; 8,8] |
| 2016 | anos finais · rural | 16,9 | 27,4 | 10,4 | [8,9; 11,9] |
| 2016 | médio | 7,6 | 14,4 | 6,8 | [6,0; 7,5] |
| 2016 | médio · rede privada | 2,3 | 5,7 | 3,4 | [1,7; 5,1] |
| 2016 | médio · rede pública | 9,2 | 15,1 | 5,9 | [5,1; 6,8] |
| 2016 | médio · urbana | 7,4 | 13,6 | 6,2 | [5,4; 7,1] |
| 2016 | médio · rural | 9,3 | 18,0 | 8,8 | [7,2; 10,3] |
| 2025T3–2026T2 | anos iniciais | 3,1 | 5,1 | 1,9 | [1,5; 2,4] |
| 2025T3–2026T2 | anos iniciais · rede privada | 1,5 | 2,6 | 1,1 | [0,5; 1,7] |
| 2025T3–2026T2 | anos iniciais · rede pública | 3,7 | 5,4 | 1,7 | [1,2; 2,3] |
| 2025T3–2026T2 | anos iniciais · urbana | 3,0 | 4,7 | 1,7 | [1,2; 2,2] |
| 2025T3–2026T2 | anos iniciais · rural | 4,2 | 6,7 | 2,5 | [1,6; 3,4] |
| 2025T3–2026T2 | anos finais | 4,8 | 8,4 | 3,6 | [3,0; 4,1] |
| 2025T3–2026T2 | anos finais · rede privada | 1,2 | 3,3 | 2,1 | [1,3; 2,9] |
| 2025T3–2026T2 | anos finais · rede pública | 6,2 | 9,1 | 2,8 | [2,2; 3,5] |
| 2025T3–2026T2 | anos finais · urbana | 4,5 | 7,7 | 3,2 | [2,6; 3,8] |
| 2025T3–2026T2 | anos finais · rural | 7,9 | 12,1 | 4,2 | [2,8; 5,7] |
| 2025T3–2026T2 | médio | 3,6 | 6,6 | 3,0 | [2,5; 3,6] |
| 2025T3–2026T2 | médio · rede privada | 1,3 | 2,3 | 1,1 | [0,1; 2,1] |
| 2025T3–2026T2 | médio · rede pública | 4,4 | 7,0 | 2,7 | [2,0; 3,3] |
| 2025T3–2026T2 | médio · urbana | 3,5 | 6,2 | 2,7 | [2,1; 3,3] |
| 2025T3–2026T2 | médio · rural | 4,6 | 9,2 | 4,6 | [3,2; 6,0] |

**Transição EF → EM (15–17; frequenta EM ou tem EM completo | EF completo):**

| Janela | Branca % | Negra % | N − B (p.p.) | IC 95% |
|---|---|---|---|---|
| 2016 | 96,6 | 95,2 | −1,5 | [−1,9; −1,1] |
| 2025T3–2026T2 | 96,6 | 96,1 | −0,6 | [−1,6; 0,4] |

**Parte B — ecológica, escola a escola, 2024 (Censo Escolar + indicadores do INEP).** β = p.p. da taxa da escola por
10 p.p. a mais de matrículas negras (entre as declaradas, Educação Básica inteira); ponderado pelas matrículas da etapa;
EP CR1 por município. Não há amostra: o EP trata as escolas como realização de uma superpopulação. **Associação entre
escolas, não diferença entre alunos.**

| Etapa | Desfecho | Esp. | β | IC 95% | q BH (18) | EMD | Média da taxa % | Escolas |
|---|---|---|---|---|---|---|---|---|
| anos finais | reprovação | b1 | 0,44 | [0,36; 0,52] | 0,000 | 0,11 | 4,7 | 47.035 |
| anos finais | reprovação | b2 | 0,81 | [0,60; 1,02] | 0,000 | 0,30 | 4,7 | 47.035 |
| anos finais | reprovação | b3 | 0,47 | [0,35; 0,59] | 0,000 | 0,18 | 4,7 | 47.035 |
| anos finais | abandono | b1 | 0,16 | [0,14; 0,19] | 0,000 | 0,04 | 1,0 | 47.035 |
| anos finais | abandono | b2 | 0,23 | [0,19; 0,26] | 0,000 | 0,05 | 1,0 | 47.035 |
| anos finais | abandono | b3 | 0,18 | [0,13; 0,22] | 0,000 | 0,06 | 1,0 | 47.035 |
| anos finais | TDI | b1 | 1,83 | [1,63; 2,02] | 0,000 | 0,28 | 15,1 | 47.378 |
| anos finais | TDI | b2 | 2,54 | [2,13; 2,95] | 0,000 | 0,58 | 15,1 | 47.378 |
| anos finais | TDI | b3 | 1,62 | [1,34; 1,90] | 0,000 | 0,40 | 15,1 | 47.378 |
| anos finais | aprovação | b1 | −0,60 | [−0,70; −0,51] | — | 0,14 | 94,3 | 47.035 |
| anos finais | aprovação | b2 | −1,04 | [−1,26; −0,82] | — | 0,32 | 94,3 | 47.035 |
| anos finais | aprovação | b3 | −0,65 | [−0,79; −0,51] | — | 0,20 | 94,3 | 47.035 |
| médio | reprovação | b1 | 0,07 | [−0,05; 0,19] | 0,239 | 0,17 | 5,1 | 25.312 |
| médio | reprovação | b2 | 1,08 | [0,75; 1,41] | 0,000 | 0,47 | 5,1 | 25.312 |
| médio | reprovação | b3 | 0,52 | [0,34; 0,70] | 0,000 | 0,25 | 5,1 | 25.312 |
| médio | abandono | b1 | 0,31 | [0,23; 0,38] | 0,000 | 0,11 | 3,2 | 25.312 |
| médio | abandono | b2 | 1,02 | [0,85; 1,19] | 0,000 | 0,24 | 3,2 | 25.312 |
| médio | abandono | b3 | 0,95 | [0,69; 1,20] | 0,000 | 0,36 | 3,2 | 25.312 |
| médio | TDI | b1 | 1,94 | [1,77; 2,11] | 0,000 | 0,24 | 17,3 | 25.273 |
| médio | TDI | b2 | 3,40 | [2,95; 3,86] | 0,000 | 0,65 | 17,3 | 25.273 |
| médio | TDI | b3 | 2,50 | [2,00; 3,00] | 0,000 | 0,72 | 17,3 | 25.273 |
| médio | aprovação | b1 | −0,38 | [−0,56; −0,19] | — | 0,26 | 91,7 | 25.312 |
| médio | aprovação | b2 | −2,10 | [−2,57; −1,63] | — | 0,67 | 91,7 | 25.312 |
| médio | aprovação | b3 | −1,47 | [−1,81; −1,13] | — | 0,49 | 91,7 | 25.312 |

Regra B (§5):

| Etapa | Desfecho | Classe |
|---|---|---|
| anos finais | reprovação | **dentro do município** |
| anos finais | abandono | **dentro do município** |
| anos finais | TDI | **dentro do município** |
| médio | reprovação | **dentro do município** |
| médio | abandono | **dentro do município** |
| médio | TDI | **dentro do município** |

Sensibilidades de filtro (b2; exploratórias):

| Amostra | Etapa | Desfecho | β | IC 95% |
|---|---|---|---|---|
| sem filtro de declaração | anos finais | reprovação | 0,88 | [0,66; 1,10] |
| sem filtro de declaração | anos finais | abandono | 0,24 | [0,20; 0,28] |
| sem filtro de declaração | anos finais | TDI | 2,73 | [2,31; 3,15] |
| sem filtro de declaração | médio | reprovação | 1,09 | [0,77; 1,41] |
| sem filtro de declaração | médio | abandono | 1,00 | [0,83; 1,18] |
| sem filtro de declaração | médio | TDI | 3,50 | [3,07; 3,94] |
| ≥ 80% declaradas | anos finais | reprovação | 0,74 | [0,57; 0,91] |
| ≥ 80% declaradas | anos finais | abandono | 0,19 | [0,15; 0,23] |
| ≥ 80% declaradas | anos finais | TDI | 2,15 | [1,79; 2,50] |
| ≥ 80% declaradas | médio | reprovação | 0,96 | [0,70; 1,22] |
| ≥ 80% declaradas | médio | abandono | 1,04 | [0,90; 1,18] |
| ≥ 80% declaradas | médio | TDI | 2,98 | [2,50; 3,46] |

Qualidade do campo cor/raça na amostra analítica (escolas em atividade com ≥ 30 matrículas na etapa):

| Etapa | Escolas | % com ≥ 50% declaradas | % matrículas sem cor (todas) | % sem cor (filtro 50%) | Correlação % sem cor × % negra |
|---|---|---|---|---|---|
| anos finais | 53.507 | 88,7 | 18,7 | 13,4 | 0,037 |
| médio | 27.918 | 91,1 | 18,6 | 14,0 | −0,012 |

**Hipóteses:** H1 (atraso cedo) não refutada em 2016 e refutada em 2025T3–2026T2; H2
(atraso tardio) refutada em 2016 e não refutada em 2025T3–2026T2; H3 (onde se estuda):
"concentrado" em 2 de 6 combinações etapa × janela, "persiste
dentro" em 0, indeterminado nas demais; H4 (ecológica): não refutada (6 de 6 'dentro do município').
O teste da fase "a diferença some dentro da mesma escola e série" não é executável (Desvio 38): **ponto de parada**.

**Verificação (regra 3):** 61 de 61; absolutas 45/45
(máx. 3,6e−15); relativas 16/16 (máx.
2,0e−14).
<!-- r8f5:ef3:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef3:s11:inicio -->
Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF3 aprovada"; ver seção 14). Texto público só na Fase 8.

- "Entre estudantes de 6 a 19 anos do ensino regular (PNAD Contínua), a parcela com 2 anos ou mais de atraso em relação
  à série é maior entre negros em quase todas as séries; em 2025T3–2026T2 a diferença fica entre
  0,6 e 4,6
  p.p. (em 2016, entre 2,5 e
  10,3 p.p.)." Por etapa, a diferença caiu de
  5,8–8,9 p.p. (2016) para
  1,9–3,6 p.p. Corte repetido: cada série tem
  alunos diferentes, e quem saiu da escola não entra. [VERIFICADO: SQL independente em 3 séries]
- "Pela regra pré-fixada (3 p.p.), a diferença aparece no 3º EF em 2016 (anos
  iniciais) e no 6º EF em 2025T3–2026T2 (anos finais)." Obrigatório ao lado: no 4º e
  no 5º ano de 2025T3–2026T2 a diferença é 2,9 e
  2,9 p.p., logo abaixo do limiar, e com a idade `V2009` (sensibilidade
  exploratória) a série de aparecimento recente passa a 4º EF (anos iniciais). Leitura permitida:
  "em 2016 o atraso já se formava nos anos iniciais; na janela recente ele é menor e cruza 3 p.p. por volta da passagem
  para os anos finais, com o limiar sensível à definição de idade". Proibido "o problema começa nos anos finais".
  [INFERIDO: depende do limiar]
- "Dentro da mesma rede, área e UF, a diferença de distorção nos anos iniciais e finais de 2016 é cerca de
  40% e 38% da diferença bruta
  (a maior parte acompanha onde se estuda); no médio de 2016 e em todas as etapas da janela recente, a parcela que fica
  dentro (37% a
  57% em 2025T3–2026T2) não se
  distingue de metade." Rede, área e UF são mediadoras ligadas à raça (regra 4): "acompanha", nunca "explicado por".
  [INFERIDO]
- "A passagem do fundamental para o médio aos 15–17 quase não difere: entre quem concluiu o fundamental,
  96,1% dos negros e 96,6% dos brancos estão no médio ou já o concluíram
  (2025T3–2026T2; diferença −0,6 p.p., IC [−1,6; 0,4];
  em 2016, −1,5 p.p., IC [−1,9; −1,1])."
  [INFERIDO: descritivo sem segundo cálculo; fica fora de publicação até ser verificado]
- "Dentro do mesmo município, escolas com mais estudantes negros têm taxas maiores de reprovação, abandono e distorção:
  10 p.p. a mais de matrículas negras acompanham 2,5 p.p. a mais de distorção nos
  anos finais e 3,4 p.p. no médio (2024; associação entre escolas)." Obrigatório: "não
  mostra que o aluno negro reprova ou abandona mais (falácia ecológica); a cor/raça é da Educação Básica inteira da
  escola, e 19–19% das matrículas
  dessas escolas não têm cor declarada". [VERIFICADO: β e EP por caminho independente (Desvio 45)]
- Ponto de parada: o fluxo individual por raça (reprovação, abandono, transição série a série do mesmo aluno) e a
  comparação dentro da mesma escola e série não existem no dado público (Desvio 38). O que seria preciso: microdado de
  matrícula com cor/raça e identificador de aluno (INEP, acesso restrito/SEDAP [a confirmar]). Disciplina, expectativa de
  professores e discriminação na escola não são observadas: lacuna, não ausência (EF5-R6).
<!-- r8f5:ef3:s11:fim -->

## 12. Afirmações proibidas

- "Alunos negros reprovam/abandonam mais" a partir da parte B (ecológica).
- "A diferença some dentro da escola" ou "não some": não observável (Desvio 38).
- "Explicado pela rede/pelo território".
- Qualquer menção a discriminação na escola (disciplina, expectativa de professores): não observada; lacuna, não ausência
  (EF5-R6).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma distorção, diferença racial ou β calculado). Visto até aqui: dicionário trimestral (`V3006` 01–12 = série, 13 = não seriado; `V3002A` 1 privada / 2 pública; `V1022` 1 urbana / 2 rural; `V2008`/`V20081` 99 e `V20082` 9999 = não informado), contagens de `V3003A` × `V3006` em 2026T2 sem raça, nº de pessoas de 6–19 sem data de nascimento em 2026T2 (5.634 de 100.915, sem raça), e os cabeçalhos + 3 primeiras linhas (escolas de RO, sem raça) de `tx_rend_escolas_2024.xlsx` e `TDI_ESCOLAS_2024.xlsx` (INEP, já no MANIFEST). **Parte A:** (1) idade em 31/03 do `ano` da entrevista, pela data de nascimento; pessoa sem data sai (regra §9), % por raça registrada; sensibilidade exploratória com `V2009` para todos, fora do FDR. (2) Série válida: `V3003A` 04 com `V3006` 01–09 e `V3003A` 06 com `V3006` 01–03; EM 4ª série e "não seriado" (13) saem da distorção (% registrada); em 2016, EF de 8 anos (`V3004` = 1) sai (a fórmula da ficha é a de 9 anos; % registrada). (3) Distorção = idade ≥ esperada + 2, esperada = 6 + (s − 1) no EF e 15 + (s − 1) no EM. (4) Série de aparecimento, por janela: primeira série (ordem 1º–9º EF, 1ª–3ª EM) com Negra − Branca > 3 p.p. e IC 95% **não ajustado** com limite inferior > 0, e ponto > 3 p.p. em **pelo menos uma** série posterior (sem exigir IC); q de BH na família de 24 ao lado. Janelas com classes diferentes são relatadas as duas, sem combinar. (5) Supressão marca publicação (n_kish ≥ 30 nas duas raças e CV ≤ 30% de cada proporção) mas não muda a regra; se a série decisiva não for publicável, isso é dito. (6) Dentro de rede × área × UF (108 células), por etapa e janela: D_dentro = Σ_c (N_c/N)(p_Nc − p_Bc) só nas células com as duas raças presentes (% de negros fora registrada); bruta = p_N − p_B de toda a etapa; R = D_dentro ÷ bruta, EP delta sobre os totais por UPA. Classes: "concentrado em rede/área" se IC sup de R < 0,5; "persiste dentro" se IC inf > 0,5; "indeterminado" caso contrário; "sem diferença bruta detectada" se o IC da bruta incluir 0 (R não lido). (7) Transição EF→EM, 15–17: denominador `VD3004` ≥ 3; numerador `VD3004` ≥ 5 ou `V3003A` ∈ {06, 07, 08–11}; descritiva, sem regra. **Parte B:** (8) escolas com `TP_SITUACAO_FUNCIONAMENTO` = 1 no Censo Escolar 2024, ligadas aos dois arquivos do INEP por `CO_ENTIDADE`; etapa = anos finais (`QT_MAT_FUND_AF`, colunas `_FUN_AF`) e médio (`QT_MAT_MED`, colunas `_MED`); taxa "--" sai. (9) % negra = (preta + parda) ÷ (branca + preta + parda + amarela + indígena), da Educação Básica inteira (não por etapa; limitação). x em unidades de 10 p.p.; taxas em %; β em p.p. por 10 p.p. (10) b1 sem efeito fixo; b2 com EF de `CO_MUNICIPIO`; b3 com EF de município × `TP_DEPENDENCIA` (4) × `TP_LOCALIZACAO` (2). EP CR1 por município com k contando as dummies (convenção da Fase 1, Desvio 8). (11) Regra B lida com IC 95% não ajustado; β(b2) < 0 com IC excluindo 0 cai em "sem associação detectada" com o sinal relatado; b3 só relatado. Aprovação só descritiva. Sensibilidades de filtro (sem filtro de declaração; ≥ 80%) exploratórias, fora do FDR. (12) % não declarada da amostra analítica e a correlação escola a escola entre % não declarada e % negra relatadas (armadilha §9). |
| 2026-12-19 | Claude Code | Marca "a confirmar" de dado retirada (F2a das marcas restantes): indicadores de 2024 por escola (TDI e taxas de rendimento) estão no disco, `data/raw/MANIFEST.md` linhas 500–501 |
| 2026-12-21 | Claude Code | Marca "a confirmar" em parte retirada (nova busca): o critério de 2 anos ou mais está no vocabulário do Cibec/Inep (fonte secundária); a data de referência 31/03 segue sem nota do INEP |
| 2026-12-21 | Claude Code | Marca "a confirmar" da data de 31/03 retirada (nova busca): o Dicionário de Indicadores Educacionais do INEP (D.2, p. 18 do PDF) usa o ano de nascimento (completa i + 2 anos ou mais no ano t, isto é, idade em 31/12); 31/03 é convenção do projeto e classifica menos alunos em distorção. Nenhum número mudou |

## 14. Decisões do Felipe

- 19/11/2026: "Desvio 45: a" — verificação do b2 por LSQR esparso + `statsmodels` (EP de cluster com k das dummies)
  aceita no lugar das dummies densas.
- 19/11/2026: "seção 11 do EF3 aprovada" — as afirmações da seção 11 aprovadas como redigidas, incluindo a fragilidade
  da regra A em 2025T3–2026T2 ao lado da série de aparecimento.
