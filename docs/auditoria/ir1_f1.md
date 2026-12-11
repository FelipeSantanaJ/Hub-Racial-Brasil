# IR1 — F1: dados da Receita e validação (i)

*11/12/2026 · branch `ir1/f0` · sem commit · aguarda decisão do Felipe sobre os Desvios IR1-1 e IR1-2.*

## O que foi feito

- `src/ingestion/receita_irpf.py`: baixa, das páginas da Receita, a planilha Brasil de "Distribuição da Renda por
  Centis (estudo ampliado)" e os metadados de cada AC 2017–2024, e as tabelas dos "Grandes Números do IRPF" de cada
  exercício (24 arquivos, ~250 MB). URL, bytes, SHA-256 e data de acesso em `_fonte.json`; seção nova no
  `data/raw/MANIFEST.md` (`python -m src.ingestion.manifest receita`). `--parquet` lê as planilhas para
  `data/raw/externos/parquet/irpf_centis.parquet` (formato longo: AC, tabela, nível, ordem, coluna, valor em R$) e
  `irpf_gn_totais.parquet`.
- Os layouts mudam: até o AC 2021, somas em R$ milhões e os rótulos do topo em três colunas; de 2022 em diante, tudo
  em R$ e rótulos 1–120. Tabelas I–X até 2021; I–XI a partir de 2022. O AC 2018 tem dois cabeçalhos iguais na
  Tabela V (numerados "(1)" e "(2)").
- `src/auditoria/ir1_f1_validacao.py` → `docs/auditoria/ir1_f1_validacao.csv`. Etapa 9 nova em `src/reproduzir.py`.
- Nenhuma conta com raça nem com a PNADC.

## Resultado

| Teste | Passou |
|---|---|
| C1–C6: décimos somam o centil 100; décimos do décimo somam o último décimo; limites não decrescentes; média = soma ÷ quantidade; acumulada = soma; centis do mesmo tamanho | **83 de 83** tabelas × AC, cada teste |
| V1, validação (i) da ficha: quantidade e renda tributável da Tabela I × Tabela 1 dos Grandes Números, tolerância 0,5% | **AC 2021–2024: sim** (diferença ≤ 0,0001%). **AC 2017–2020: não** |

| AC | Contribuintes, centis ÷ GN − 1 | Renda tributável, centis ÷ GN − 1 |
|---|---|---|
| 2017 | +4,7% | +2,1% |
| 2018 | +5,1% | **+43,2%** |
| 2019 | +8,9% | +4,3% |
| 2020 | +9,0% | +4,1% |
| 2021–2024 | 0,0% | 0,0% |

**Por que 2017–2020 não batem [VERIFICADO nos metadados]:** as tabelas de centis de 2017–2022 foram "extraídas da
base de dados das declarações … no período de 01 a 25 de setembro de 2023" (metadados 2017–2022, p. final); a
base "é dinâmica e sofre alterações diariamente devido às retificações". Os Grandes Números de cada exercício são
uma fotografia anterior. A diferença ser sempre positiva e crescer quanto mais perto de 2023 está de acordo com
declarações em atraso e retificações entrando depois [INFERIDO: não há contagem de atrasadas por AC]. De 2021 em
diante as duas publicações saem da mesma extração.

**Por que 2018 não bate [VERIFICADO na planilha]:** a célula do último 0,001% (décimo do décimo do centil 100) tem
limite superior de R$ 320 bilhões em nove das onze ordenações (a exceção é a de só lucros e dividendos), contra
R$ 0,3 a 1,3 bilhão nos outros anos na Tabela I. A soma da célula vai de R$ 22–27 bi (2017, 2019) a R$ 778 bi: não é uma
única declaração, e o filtro de "valores distorcidos" da Receita falhou nesse ano. Os demais centis de 2018 estão
na linha de 2017 e 2019 (razão 2018/2017 de 1,05–1,12).

## Decisões pedidas

**Desvio IR1-1 (validação i em 2017–2020).** A regra da ficha diz que, se a validação falhar, o estudo para.
A falha tem causa conhecida (datas de extração diferentes) e não indica erro de leitura: a leitura bate com
precisão de centavos onde as fontes são da mesma extração.
- (a) **[recomendo]** Aceitar as tabelas de centis como fonte em todos os anos, com a validação (i) valendo só
  para 2021–2024, e declarar a diferença de extração na ficha. A variação principal (2017 → 2024) continua.
- (b) Trocar a variação principal por 2021 → 2024 (só anos validados). Período curto e 2021 ainda na pandemia.
- (c) Parar o estudo.

**Desvio IR1-2 (AC 2018).** O topo de 2018 está corrompido na fonte.
- (a) **[recomendo]** Tirar 2018 do estudo (não é ano da comparação principal) e dizer por quê.
- (b) Usar 2018 sem o último 0,001% (perde justamente o topo que o estudo quer corrigir).

## Próximo

Com as decisões: registrar na §14 da ficha, ajustar o `ir1_f1_validacao` para a regra decidida (código 0) e
seguir para a F2 (renda anual da PNADC 5ª visita, validação iii e EMD).
