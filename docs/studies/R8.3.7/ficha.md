# Ficha de pesquisa — `R8.3.7` · D4.4 em três escalas: setor, subdistrito, distrito

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.7` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.7; Passada B, recálculos; refaz a tabela principal do `D4.4`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o D4.4 (D dentro do
> município 0,21; aleatório 0,04; renda do setor +30% dentro do município) e o recálculo da Passada B em "grandes
> municípios", D − aleatório: setor 0,24; subdistrito 0,18; distrito 0,08 [VERIFICADO pela Passada B]; blocos de 10
> setores consecutivos 0,21. A Passada B não diz qual foi o corte de "grandes municípios".

## 1. Pergunta

Quanto da separação residencial Branca × Negra dentro dos municípios e da diferença de renda do entorno depende da
escala da unidade (setor, subdistrito, distrito)?

## 2. Tipo

`D`. Contagens do universo; sem inferência amostral. MAUP: nenhuma escala é "o bairro".

## 3. Estimando

Para cada escala u ∈ {setor, subdistrito (`CD_SUBDIST`), distrito (`CD_DIST`)} do Agregado Básico:

- D de Duncan dentro do município (média ponderada pela população Branca + Negra), o D aleatório (200 réplicas
  binomiais com a composição do município e o tamanho de cada unidade, como no D4.4) e **D − aleatório**;
- razão de renda do entorno dentro do município: R_B/R_N − 1, com a renda média do responsável agregada na unidade
  (média ponderada pelos domicílios dos setores);
- pessoas por unidade (média e mediana).

**Amostras:** (i) **comum** = municípios com ≥ 2 distritos, ≥ 2 subdistritos e ≥ 2 setores (as três escalas
comparáveis nos mesmos municípios; é a tabela principal); (ii) todos os municípios com ≥ 2 unidades em cada escala
(cada escala na sua amostra); (iii) municípios com ≥ 1 milhão de brancos + negros. **Exploratória:** bairro
(`CD_BAIRRO`), onde houver.

## 4. População

Pessoas recenseadas em domicílios, Branca e Negra (preta + parda); setores com cor/raça suprimida ficam fora e são
contados (como no D4.4).

## 5. Método

- Código do D4.4 (`bloco_integracao.py`, `--so d44`), com a agregação por escala.
- **Verificação independente:** D por escala recalculado em DuckDB direto dos CSV, sem o código do Hub (1e-9); a
  escala "setor" na amostra de todos os municípios tem de reproduzir o 0,2126 e o aleatório 0,0390 publicados (1e-9 no
  observado; aleatório com a mesma semente).
- FDR: não se aplica (universo).

## 6. Dados

IBGE, Censo 2022, agregados por setores: Básico (`CD_DIST`, `CD_SUBDIST`, `CD_BAIRRO`, `CD_MUN`), Cor ou raça,
Rendimento do responsável (arquivos do D4.4).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A separação é local (escala fina)** | D − aleatório cai ≥ 50% do setor ao distrito na amostra comum |
| H2 | **A separação é de grandes áreas** | D − aleatório no distrito ≥ 50% do do setor |
| H3 | **A diferença de renda do entorno sobrevive a unidades maiores** | razão de renda no distrito ≥ metade da do setor |

## 8. O que refutaria

H1 e H2 se excluem pela regra de 50%. H3 refutada se a razão de renda no distrito for < metade da do setor. **Regra de
texto (fixada na tarefa):** a frase permitida sempre cita o setor (com o tamanho médio em pessoas) e a queda com
unidades maiores.

## 9. Armadilhas

- Municípios com um só distrito ou subdistrito têm D = 0 por construção: por isso a amostra comum.
- Subdistrito e distrito são divisões administrativas, não bairros; existem sobretudo em municípios grandes.
- A renda do responsável não é a renda da pessoa (D4.4).
- O aleatório com unidades grandes fica perto de zero: D − aleatório ≈ D.

## 10. Resultados

Rodado em 14/11/2026 (código em 0a6efbc, antes de rodar). Saídas: `docs/auditoria/r8_f3_d44_escalas.csv`,
`r8_f3_d44_decisao.json`. Contagens do universo (sem EP). D de Duncan dentro do município, média ponderada pela
população Branca + Negra; renda = renda média do responsável na unidade, razão Branca ÷ Negra − 1 dentro do município.

| Amostra | Escala | Municípios | Unidades | Pessoas/unidade (média; mediana) | D | D aleat. | **D − aleat.** | Renda dentro do mun. |
|---|---|---|---|---|---|---|---|---|
| **(i) comum** | setor | 2.216 | 239.147 | 458; 436 | 0,218 | 0,039 | **0,179** | +28,5% |
| (i) comum | subdistrito | 2.216 | 7.692 | 14.238; 2.678 | 0,080 | 0,004 | **0,076** | +8,0% |
| (i) comum | distrito | 2.216 | 7.278 | 15.048; 2.508 | 0,068 | 0,003 | **0,065** | +6,3% |
| (iii) ≥ 1 mi B + N | setor | 15 | 80.187 | 500; 477 | 0,296 | 0,037 | 0,259 | +73,3% |
| (iii) ≥ 1 mi B + N | subdistrito | 15 | 319 | 125.568; 90.149 | 0,188 | 0,002 | 0,186 | +30,9% |
| (iii) ≥ 1 mi B + N | distrito | 15 | 127 | 315.403; 112.505 | 0,090 | 0,001 | 0,090 | +14,3% |
| todos os municípios | setor | 5.570 | 426.811 | 466; 443 | 0,2126 | 0,0390 | 0,174 | +29,8% |
| (ii) cada escala | subdistrito | 2.237 | 7.895 | 16.900; 2.787 | 0,096 | 0,003 | 0,093 | +11,4% |
| exploratória | setor | 42 | 53.908 | 501; 481 | 0,287 | 0,037 | 0,250 | +67,1% |
| exploratória | bairro | 42 | 2.227 | 12.139; 6.197 | 0,228 | 0,006 | 0,221 | +45,2% |

Na (ii), setor e distrito coincidem com "todos os municípios" e com a (i), respectivamente.

- **H1 × H2 (amostra comum):** distrito ÷ setor em D − aleatório = 0,065 ÷ 0,179 = **0,36 < 0,5 → H1** (a separação
  é sobretudo local) [VERIFICADO].
- **H3:** renda dentro do município no distrito ÷ setor = 6,3 ÷ 28,5 = **0,22 < 0,5 → H3 refutada** [VERIFICADO].
- A amostra (iii) reproduz a ordem de grandeza da Passada B (0,26 / 0,19 / 0,09 contra 0,24 / 0,18 / 0,08); o corte
  dela não era conhecido, então a diferença não é avaliada.
- Na amostra comum, o subdistrito quase coincide com o distrito (municípios com subdistrito único por distrito); a
  queda está no salto do setor (~460 pessoas) para unidades de milhares.
- Bairro (exploratória, 42 municípios grandes onde todo setor tem bairro): D − aleatório 0,22 contra 0,25 no setor;
  entre bairros a separação se mantém em boa parte. Não entra na regra.
- **Verificação:** D e renda por escala em DuckDB direto dos CSV do Censo (amostras i, iii e todos), 14/14 a 1e-9; o
  setor em todos os municípios reproduz o `d44_segregacao_residencial` publicado (D 0,2126, aleatório 0,0390 com a
  mesma semente, renda +29,8%), 3/3.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Dentro dos municípios, a separação residencial entre pessoas brancas e negras é maior na escala do setor censitário
  (cerca de 458 pessoas): índice de dissimilaridade acima do aleatório de
  0,179. Em unidades de milhares de pessoas (distrito) cai para
  0,065: a separação é sobretudo de vizinhança." [VERIFICADO]
- "A renda média do entorno de pessoas brancas é 28% maior que a de
  pessoas negras no setor e 6% maior no distrito, dentro do mesmo
  município."
- Sempre com a escala; "bairro" só para a exploratória dos 42 municípios.

## 12. Afirmações proibidas

- Citar um D sem a escala.
- "Bairro" para setor, subdistrito ou distrito sem ressalva.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-14 | Claude Code | §10 depois de rodar; §11 (propostas) gerada por `r8_f3_relatorio.py` |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
