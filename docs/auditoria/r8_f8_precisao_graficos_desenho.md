# Fase 8 · 8.2 (i) — Regra de supressão no grão plotado (Desvio 73 a)

Escrito em 21/11/2026, **antes de qualquer código ou rodada**. Decisão do Felipe (Desvio 73): "siga com a
recomendada" → (a). Este arquivo fixa o método; mudança depois de ver resultado entra como desvio.

## Problema

`publicavel_<ind>` é a marca da célula do parquet (nível geográfico × trimestre × raça × sexo × faixa/instrução/geração).
Os gráficos de nível combinam células em `graficos_fase1.media_ponderada_celulas` (e `_media_ponderada_por_grupo`,
`_combinar_negra`, `_serie_por_raca`), ou somam `populacao_estimada`. O ponto plotado não tem marca própria.

## Regra aplicada (a mesma da R8.3.8, sem mudança)

Um ponto plotado é publicável só se o seu domínio tiver n efetivo de Kish ≥ 30 no denominador e CV ≤ 30% no estimando
plotado (`precisao.publicavel`). Estimativa zero ou CV indefinido não é publicável. Ponto não publicável: **não é
desenhado** (NaN na série; barra/célula de heatmap vazia, com a nota "célula suprimida: n efetivo < 30 ou CV > 30%"
no rodapé da imagem quando houver alguma).

## Método

1. **Domínio do ponto.** O conjunto de células combinadas (`g` em `media_ponderada_celulas`, depois do filtro `ok`:
   valor não nulo, peso > 0, sem 14–17 em renda/horas) é descrito pelos valores distintos de cada coluna-chave
   (`nivel_geografico`, `geografia`, `ano`, `trimestre`, `raca_cor`, `sexo`, `faixa_etaria`, `nivel_instrucao`,
   `geracao`, `grupamento_ocupacional`, conforme a tabela). Predicado SQL = conjunção de `coluna IN (...)`.
2. **Indicador.** `col_valor` → `IndicadorPrecisao` (y_sql, dominio_sql) da tabela de origem, os mesmos objetos de
   `agregacoes_pnadc` (os definidos dentro das funções `gerar_*` passam a constantes de módulo, refatoração pura, sem
   regenerar parquet).
3. **Cálculo.** DuckDB sobre a mesma `base` (`CRIAR_BASE`), somas Σw·y, Σw, Σw², n por (ponto, estrato, UPA) e
   `precisao.cv_de_totais_upa` com o ponto como domínio — a função de `_precisao_celulas`, validada a 2e-15
   (`validacao_cv.json`, R8.3.8 §10.6).
4. **Duas passadas.** (1) os geradores rodam em modo "registro": cada chamada de agregação anota (tabela, col_valor,
   predicado); (2) `src/processing/precisao_graficos.py` calcula todos os domínios anotados e grava
   `data/processed/precisao_graficos.parquet` (+ `_meta.json`) de árvore limpa; (3) os geradores rodam em modo
   "aplicar" e mascaram o ponto não publicável. Células plotadas diretamente (tabelas de hiato, `hiato_arvore`,
   T4/C123/C5/E1) usam a marca da própria linha.
5. **Somas de `populacao_estimada`** (participações, ex.: % com superior por raça × sexo): o estimando é uma
   proporção; indicador = proporção no domínio (y = pertencer à categoria do numerador, domínio = o denominador do
   gráfico).

## Testes que podem falhar (aceite do sub-passo)

- **T1 — o domínio é o certo.** Para todo ponto, a média Σw·y/Σw do DuckDB tem de bater com o valor plotado
  (diferença relativa ≤ 1e-9). Divergência = predicado errado → PARE e reporte; não se ajusta tolerância.
- **T2 — célula única.** Ponto com uma só célula: n_kish e CV iguais aos do parquet (≤ 1e-9 e ≤ 1e-6).
- **T3 — verificação independente (regra 3).** Amostra de 30 pontos agregados (sorteio com semente fixa, estratificada
  por gráfico): CV por `src/inference/variancia.variancia_linearizada` no microdado em pandas, tolerância 1e-6;
  n_kish por (Σw)²/Σw² em pandas, 1e-9. Registro em `docs/auditoria/verificacoes_fase8.md`.
- **T4 — teste unitário.** `tests/test_precisao_graficos.py`: um ponto com n_kish < 30 sintético é mascarado; ponto
  publicável não é; modo "aplicar" sem o parquet de precisão falha (não plota sem marca).

## O que não muda

Nenhum valor plotado muda; só some o que a regra marca. Valores de célula nos parquets não mudam.
