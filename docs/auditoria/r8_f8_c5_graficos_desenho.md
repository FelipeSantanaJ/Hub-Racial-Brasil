# Fase 8 · 8.2 (ii) — C5 nos gráficos: sem renda indígena da PNADC (Desvio 72 a)

Escrito em 25/11/2026, **antes de qualquer código**. Base: Anexo C, C5 ("se a discrepância 117% × 40% não for
explicada na Fase 2, a PNADC não é usada para renda indígena em nenhuma peça; o Censo é a referência, com a limitação
(UF) dita"); C5 disparou na Fase 2 (R8.2.9); Desvio 72 (a) manda corrigir os scripts e regenerar. Mudança depois de ver
imagem entra como desvio.

## Regra operacional

"Renda indígena da PNADC" = **qualquer estimativa para o grupo Indígena (sozinho ou numa comparação "Branca ×
Indígena") cujo estimando é função da renda medida na PNADC**: média e mediana de renda (habitual, efetiva, por hora,
domiciliar per capita), hiato de renda (absoluto, %, log, quantis, RIF), décimos e quartis de renda, razão de chances
de estar num décimo, pobreza (FGT), Gini/Theil, faixas de salário mínimo, decomposições de renda (margens intensiva e
extensiva, seleção, hiato condicional). [INFERIDO: leitura literal do C5; pobreza e décimos entram porque são definidos
pela renda.]

Fica **fora** da regra (Indígena continua): indicadores que não usam renda (escolaridade, ocupação, desocupação,
informalidade, horas, desalento, alfabetização, sobrequalificação, trabalho doméstico) e fontes que não são a PNADC
(Censo 2022 no I1 — que passa a ser a única barra Indígena do gráfico I1 —, SAEB, POF, Censo Escolar).

## Tabelas atingidas (lidas pelos scripts de gráfico)

| Tabela | Coluna de grupo | Tratamento |
|---|---|---|
| `renda`, `renda_completa`, `renda_completa_geracao`, `renda_por_escolaridade`, `renda_por_geracao`, `renda_multidimensional_faixa`, `renda_multidimensional_geracao` | `raca_cor` | linhas Indígena removidas |
| `horas_trabalhadas` | `raca_cor` | Indígena: só as colunas de renda por hora viram NaN (horas ficam) |
| `hiato_arvore`, `a2_metricas_hiato`, `sensibilidade_hiato_populacao`, `s14_margens_intensiva_extensiva`, `s15_selecao_no_tempo` | `comparacao` | linhas "Branca × Indígena"/"Indígena" removidas |
| `a3_hiato_quantis`, `a5_representacao_decimos`, `t4_decimos_renda_domiciliar`, `d1_aninhada` | `raca` | linhas cujo grupo contém "Indígena" removidas |
| `t1_renda_domiciliar_per_capita`, `t2_pobreza` | `grupo` | idem |
| `gini_por_raca`, `faixas_salario_minimo` | `raca_cor` | idem |
| `extremos_distribuicao_racial` | `raca_cor` | idem (os outros 3 de `graficos_extremos` não têm Indígena [VERIFICADO]) |
| `i1_censo_pnadc` | `fonte` × `medida` | só a barra PNADC de "Branca × Indígena" sai; a do Censo fica |

As tabelas de hiato multidimensional (`hiato_<dims>_{todas,pretaparda}`), `hiato_racial`, `hiato_regional`, `perfil_*`,
`funcao_quantil_racial`, `percentil_de_valor_racial`, `theil_racial` e `segregacao_*` não têm Indígena [VERIFICADO:
busca de "Indígena" em todas as colunas de texto, 25/11/2026].

## Mecanismo

1. Um único ponto de entrada: `src/processing/c5_graficos.py` com o registro das tabelas acima e
   `sem_indigena(df, tabela)`. Os scripts de gráfico leem essas tabelas só por ele (o `_ler` do `graficos_fase1`
   passa a chamá-lo; os demais `read_parquet` dessas tabelas são trocados).
2. As listas de raça dos gráficos de renda deixam de incluir Indígena (legenda, cor, painel, rótulo "média móvel",
   slides "vs. Indígena" da árvore). Slide sem dado é suprimido pelo `_placeholder` e sai do manifesto.
3. Nenhum parquet muda; nenhum valor de Branca/Negra muda.

## Testes que podem falhar (aceite do sub-passo)

- **C5-T1 (unitário):** para cada tabela do registro, `sem_indigena` não deixa nenhuma estimativa de renda Indígena
  e não altera nenhuma linha que não é Indígena (comparação célula a célula com o parquet).
- **C5-T2 (estático):** nenhum script `graficos_*`/`apresentacao_*` lê uma tabela do registro sem passar por
  `c5_graficos` (busca no código; falha se achar `read_parquet` direto de tabela registrada).
- **C5-T3 (registro):** no modo registro dos scripts com média de células, zero domínios de tabela de renda com
  `raca_cor` Indígena; os domínios Branca/Negra são os mesmos do registro anterior (o `precisao_graficos.parquet` não
  precisa ser recalculado; se precisar, é sinal de erro).
- **C5-T4 (saída):** depois da regeneração (sub-passo v), nenhuma folha do manifesto nem imagem de renda com
  "Indígena" no título/legenda; as de indicadores fora da regra continuam com Indígena.
