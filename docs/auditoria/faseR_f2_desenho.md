# Fase R, roteiro F2 — reprodução limpa de 1 trimestre: desenho e critérios fixados ANTES de rodar

Escrito em 27/11/2026, antes da rodada limpa. Pedido do Felipe (F2, problema 9 da Fase R): venv novo, sem cache, a
partir do requirements/lock; rodar 1 trimestre de ponta a ponta; aceite: hash dos parquets igual ao versionado;
documentar o comando exato e as divergências.

## Ambiente

- Clone novo do repositório (`git clone --no-local`, commit `253409a`, branch `faseR/f1`) numa pasta temporária fora do
  projeto. `data/raw` vem vazio (fora do git); `data/processed` vem do git.
- `python -m venv` novo; `pip install --no-cache-dir -r requirements.lock`. Registro: versão do Python e `pip freeze`
  comparado com o lock.
- Trimestre: **2026T2** (zip `PNADC_022026.zip` do FTP do IBGE, SHA-256 registrado no MANIFEST de 01/11/2026).

## Pipeline rodado (comandos exatos no relatório)

1. `python -m src.ingestion.extrator_pnadc --ano-inicial 2026 --ano-final 2026` (baixa 2026T1 e T2; o extrator não
   aceita trimestre isolado — 2026T1 entra junto e também é comparado).
2. `python -m src.ingestion.baixar_deflator`.
3. `python -m src.processing.agregacoes_pnadc` (lê só os trimestres extraídos).

## Critérios

| # | O quê | Critério | Leitura |
|---|---|---|---|
| R1 | Partições 2026T1 e 2026T2 do extrato | SHA-256 de cada `parte_*.parquet` e do `_SUCCESS` igual ao do extrato em uso; hash da partição (fórmula do MANIFEST: SHA-256 das linhas `caminho relativo a data/raw<TAB>sha256` terminadas em `\n`, arquivos em ordem; o `_fonte.json` que o extrator atual grava e o de 13/10 não gravou fica fora e é declarado) igual ao do MANIFEST | **aceite literal do Felipe** |
| R2 | Deflator | linhas de `deflator_ibge.parquet` baixado × versionado (mesmos trimestres, diferença ≤ 1e-12); trimestres a mais ou revisão do IBGE são divergência documentada | se diferir, R3 roda também com o deflator versionado |
| R3 | Tabelas de `data/processed` regeneradas | para cada parquet com `ano` e `trimestre`: linhas de 2026T2 (e 2026T1) com as mesmas chaves e contagem do versionado; maior diferença relativa nas colunas numéricas ≤ 1e-9 (tolerância do T1; o gerador não é determinístico abaixo disso, Desvio 77). Hash do conteúdo das linhas do trimestre reportado à parte | tabelas sem trimestre ou que dependem da série inteira (tendência, quebra, painel, Oaxaca temporal) ficam fora e são listadas |

O aceite "hash dos parquets igual ao versionado" vale literalmente para R1. Para `data/processed` não pode valer: os
arquivos versionados têm 58 trimestres e a rodada de 1 trimestre gera arquivos com 2 — por isso R3 compara as linhas do
trimestre. Isto é uma interpretação do aceite, registrada aqui antes de rodar.
