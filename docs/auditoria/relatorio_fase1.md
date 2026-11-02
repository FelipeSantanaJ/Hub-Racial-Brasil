# Relatório — Fase 1 do Rumo ao 8 (Inferência e engenharia)

Data: 01–02/11/2026. Branch `rumo8/fase1` (a partir de `main` @ 9bb0a7c). Commits: 4e66f81 (pré-registro), a70baa7,
c5b49f4, 5d572de, 57b94d0, 9399cd0, 2dba076, 2040a37, bb5ba54 e o de fechamento.
Detalhes: [verificacoes_fase1.md](verificacoes_fase1.md) · [antes_depois_fase1.json](antes_depois_fase1.json) ·
[registro_especificacoes.csv](registro_especificacoes.csv) · fichas R8.1.1, R8.1.3, R8.1.6 · `docs/rumo8/ESTADO.md`.

## O que foi feito

| Tarefa | Resultado |
|---|---|
| 1.1 | Pesos replicados de 2012T1, 2019T4 e 2026T2 extraídos. Razão EP-replicados / EP-Taylor nas 18 células principais: **0,913 a 1,049**, dentro de ±10%. Pela regra pré-registrada, **o EP de Taylor segue**. |
| 1.2 | CR1 completo G/(G−1)×(n−1)/(n−k) no G1/G4 e (n−1)/(n−k) no H4.2. G1 Y1 2016–19: EP **3,10 → 3,25** (= Passada B). Parquets regenerados; teste contra o `statsmodels`. |
| 1.3 | Tamanho do teste publicado a 5% nominal: **21,5% / 23,6% / 28,0%** (ρ = 0; 0,5; 0,8), fora de 4–7%, então foi adotado o crítico simulado. Data estimada **2021T2** (sup-Wald e Bai-Perron; IC 2020T4–2021T4). Forma: **rampa** de 2020T4 a 2021T4 (joinpoint, ΔAIC 12,8 sobre o melhor degrau). Antes: estável. Depois: sem tendência detectada. |
| 1.4 | `registro_especificacoes.csv` + `registro_testes.csv.gz`: **22.381 testes, 80 tabelas, 26 fichas**. BH em três níveis: família declarada (reproduz o publicado em 67/67 tabelas), ficha e global. D4 "+ território" marcada exploratória (14 testes, fora do FDR confirmatório). Adendos com o n de especificações em B1, C2, C4, D4 e S1.3. |
| 1.5a | B1 com crítico simulado (`degraus_ewc_simulado`). **Regeneração completa** de `data/processed` com árvore limpa (Desvio 9). |
| 1.5b | **0** `_meta.json` com "-modificado"; `test_proveniencia` falha se aparecer algum. |
| 1.5c | Golden com o microdado real de 2026T2: hiato, Theil, Gini e renda batem a 1e-9. Roda só localmente, pela licença (Desvio 11). |
| 1.5d | Testes para `_censo_i1`, `base_h34` (via `_montar_h34`) e o pareamento de `gerar_pares` (via `_parear`). A refatoração não muda resultados: base H3.4 e pares de 2026T1 idênticos. |
| 1.5e | Theil: o atual (P1, `VD4016`, 4 grupos) é **6,96%**; o histórico (14+, `VD4019`, 3 grupos) é **6,67%**. Vale o atual. A ponderação é por parcela de renda. Documentação corrigida. |
| 1.6 | Reimplementação em Polars, do bruto e sem ler o SQL, de 15 estatísticas × 58 trimestres: **todas as células batem** (≤ 4,3e-14). A única divergência, o IC do hiato P1, é explicada por 3 convenções do Hub (Desvio 12). Checklist do SQL (peso, deflator, filtros, V2010, UPA única, junções, missing) sem defeito. |

Suíte: **186 passed** (eram 175 na Fase 0).

## Respostas às perguntas da fase

- **O EP de Taylor bate com o de replicados?** Sim. A razão fica entre 0,913 e 1,049 nas 18 células principais.
- **O teste de quebra tem o tamanho nominal?** Não. Rejeita 21–28% a 5%. Com o crítico simulado (3,4 a 5,6, contra
  2,571), os degraus significativos do B1 caem de 18 para 2 (nominal) e de 14 para 0 (FDR).
- **Data e forma da queda?** 2021T2 (IC 2020T4–2021T4), em rampa ao longo de 2021. Não é degrau em 2022T1.
- **Quantas especificações o projeto testou?** 22.381 testes em 80 tabelas. Nas fichas, de 1 a 10 especificações
  cada (C2 tem 10). No BH global, 16.346 dos 22.367 confirmatórios seguem significativos. Com BH por ficha, os que
  mudam de leitura estão nos adendos.
- **Todo número publicado reproduz de árvore limpa?** Sim. São 183 parquets gerados no commit 57b94d0, sem
  "-modificado". As estimativas pontuais são idênticas às anteriores, exceto por ruído ≤ 1e-7 em `cv_*`.

## Números antes e depois

| Tabela | Antes | Depois | Por quê |
|---|---|---|---|
| `b1_degraus_hiato`, P1 B×N degrau 2022T1 | −5,0 (IC −6,8 a −3,1; q 0,003) | −5,0 (IC **−9,0 a −0,9**; q **0,064**) | crítico simulado |
| `b1_degraus_hiato`, P4 B×N degrau 2022T1 | −10,3 (−16,9 a −3,6) | −10,3 (**−24,8 a 4,3**) | idem |
| `b1_degraus_hiato`, significativos (54 degraus) | 18 nominal / 14 FDR | 2 / 0 | idem |
| G1 Y1 2016–19, EP | 3,10 | 3,25 | CR1 completo (1.2) |
| `c4_penalidade_maternidade`, EP na faixa 35–44 | — | razão novo/antigo de 0,52 a 1,05 (Indígena); 0,98 a 1,06 nos demais grupos | o parquet antigo saiu de código não commitado, 2 min antes de d9fe2ad; a ficha C4 não muda no arredondamento |
| todas as demais | — | iguais (≤ 1e-9) | regeneração com árvore limpa |

## Testes de aceitação

| Critério | Situação |
|---|---|
| Razão EP-replicados / EP-Taylor em ±10%, ou EP substituído | **passou** (0,913–1,049) |
| Monte Carlo no modelo publicado: 4–7% a 5% nominal; data estimada reportada | o teste publicado **falhou** (21–28%); como prevê a tarefa, o crítico simulado foi adotado e o B1 reestimado; data reportada (2021T2) |
| CR1 completo e testes passando | **passou** (186 passed) |
| `registro_especificacoes.csv` completo; fichas atualizadas | **passou**; as fichas têm adendos, e as seções 11 não foram alteradas (decisões abaixo) |
| Nenhum `_meta.json` "-modificado"; CI falhando se houver | **passou** |
| Reimplementação bate em todas as células, ou divergência explicada | **passou**; o IC do hiato P1 foi explicado e reproduzido a 1,7e-15 |

## O que ficou sem verificação

- O golden com microdado real não roda no CI, porque o microdado não é versionado. Só roda na máquina com `data/raw`.
- O `gerar_pares` completo (todos os trimestres) não foi rodado de novo depois da refatoração. Foi conferido um par
  (2026T1→T2), idêntico ao gravado.
- A sensibilidade da S1.3 aos dois parâmetros (teto = média, piso = P10) não foi rodada. Seria análise nova e exige
  ficha pré-registrada.
- A validação em R (tarefa 1.1, "se o ambiente permitir") não foi feita: R não está instalado (Desvio 3).

## O que exige decisão do Felipe

1. **B1, seção 11**: o degrau de 2022T1 não sobrevive ao FDR com o crítico simulado. Aplicar a redação da R8.1.3
   (queda gradual em 2021) em vez de "degrau de −5 p.p. em 2022"? (adendo 10B; `pendencias_textuais.md`, problema 1)
2. **C2, seção 11**: "a diferença entre os sexos vem diminuindo" sobrevive ao BH da ficha só em log-pontos
   (q = 0,021); em R$ fica em q = 0,12. Restringir a afirmação à escala em log-pontos?
3. **D4, seção 11**: "dentro da mesma UF, capital > interior" depende só da especificação exploratória. Na
   pré-registrada, a diferença é −0,008 (−0,027 a 0,011). Marcar como exploratória ou retirar?
4. **S1.3**: registrar a sensibilidade aos dois parâmetros como item de fase futura?
5. **R8.1.6 / Desvio 12**: convenção do IC do hiato. Proposta: documentar, não alterar.
6. **R8.1.3**: aprovar a ficha (forma de rampa, data 2021T2) e o crítico simulado como inferência oficial do B1.
7. **Desvios 9–16** no `ESTADO.md` (regeneração completa, venv separado do Polars, golden só local e por valor,
   convenção do IC, família de FDR imprecisa em 2 metas, 46 tabelas sem ficha, risco latente no H3.4, ambiente da
   regeneração).

Fichas alteradas nesta fase: **B1, C2, C4, D4, S1.3** (adendos) e **R8.1.1, R8.1.3, R8.1.6** (seção 10).
