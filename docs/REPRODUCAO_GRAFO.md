# Grafo de dependências e cobertura da reprodução

*Gerado por `python -m src.auditoria.grafo_dependencias`; não editar à mão. Revisão 5, item 7.*

**Como foi feito.** Leitura estática do código de cada passo de `src/reproduzir.py`: citações literais de arquivos versionados, classificadas em gravação ou leitura pela linha onde aparecem. É uma aproximação: nomes montados em tempo de execução não são vistos, e uma citação pode ser classificada errado. As gravações exatas saem de uma rodada com `python -m src.reproduzir --executar --rastrear` (compara data e tamanho dos arquivos antes e depois de cada passo; grava `docs/proveniencia/rastro_gravacoes.csv`, que este script usa no lugar das gravações estimadas). Essa rodada ainda não foi feita. As leituras continuam estimadas: leituras de parquet em C++ (pyarrow, DuckDB) não passam pelo Python e não seriam vistas por um rastreador simples. A cobertura é a da rodada r25 (13–15/12/2026, clone limpo, mesma máquina; [r25_reproducao](auditoria/r25_reproducao.md)); arquivos posteriores a ela aparecem como não comparados.

Passos no roteiro: 209. Arquivos versionados em `data/processed` e `docs/` (sem `_meta.json`): 1496. Arestas: 1794 (arquivo de arestas: [proveniencia/grafo_dependencias.csv](proveniencia/grafo_dependencias.csv)).

## Camadas

Fluxo entre camadas: número de leituras de arquivos de uma camada por passos cuja saída principal está na outra (estático).

```mermaid
flowchart LR
  insumo -->|91| tabela
  insumo -->|309| auditoria
  insumo -->|14| documento
  tabela -->|16| tabela
  tabela -->|63| auditoria
  tabela -->|62| grafico
  tabela -->|24| documento
  auditoria -->|130| auditoria
  auditoria -->|1| grafico
  auditoria -->|1| deck
  auditoria -->|50| documento
  grafico -->|12| auditoria
  grafico -->|16| grafico
  grafico -->|1| documento
  deck -->|1| documento
  documento -->|1| auditoria
  documento -->|23| documento
  tabela -.->|citadas| README
```

## Cobertura da reprodução por camada (rodada r25)

| Camada | igual byte a byte | igual a 1e-9 | só metadado | diferente | não comparado | Total |
|---|---:|---:|---:|---:|---:|---:|
| tabela | 20 | 161 | 0 | 5 | 1 | 187 |
| auditoria | 202 | 89 | 0 | 45 | 55 | 391 |
| grafico | 620 | 0 | 0 | 1 | 62 | 683 |
| deck | 0 | 0 | 0 | 2 | 0 | 2 |
| documento | 163 | 0 | 0 | 35 | 35 | 233 |
| **total** | 1005 | 250 | 0 | 88 | 153 | 1496 |

Insumos (`data/raw`) não são versionados: o r25 conferiu-os pelo SHA-256 do MANIFEST, não por esta tabela. "Só metadado" quer dizer que o conteúdo é igual e só mudou o `_meta.json` (data, commit, hash). "Diferente" está explicado arquivo a arquivo no r25 (achados A1 e A2, corrigidos depois na main); esta tabela não diz que as diferenças continuam.

**Arquivos citados no README** (registro de proveniência e caminhos no texto): 70; no r25: igual byte a byte 45; igual a 1e-9 12; só metadado 0; diferente 9; não comparado 4.

## Pendências que o grafo mostra

- **Arquivos sem gerador identificado no código** (nome montado em tempo de execução, documento escrito à mão ou gerador fora do roteiro): 1075 de 1496; por camada: auditoria 168, deck 1, documento 205, grafico 653, tabela 48.
- **Arquivos com mais de um módulo gerador** (o último a rodar vence): 0.
- **Passos sem gravação identificada**: 64 de 209 (conferências, ingestão para `data/raw`, ou saída com nome montado).
- **Leitura antes da geração** (passo lê arquivo que, pelo código, só um passo posterior grava): 4, dos quais 0 confirmados na conferência manual. Num caso real, o passo lê a versão versionada do arquivo, não a que o roteiro vai regerar: uma rodada do zero só fica consistente se o arquivo não mudar. O r25 não teria visto isso, porque partiu de um clone com os arquivos versionados.

| Passo que lê | Arquivo | Primeiro gerador | Conferência manual |
|---|---|---|---|
| 041 processing.graficos_fase1 --modo registro | `data/processed/precisao_graficos.parquet` | 044 processing.precisao_graficos | **falso positivo**: no modo registro só anota os domínios; o parquet é lido no modo 'aplicar', que roda depois do precisao_graficos desde a reordenação de 23/12/2026 |
| 042 processing.graficos_arvore --modo registro | `data/processed/precisao_graficos.parquet` | 044 processing.precisao_graficos | **falso positivo**: mesmo caso do graficos_fase1 --modo registro |
| 089 auditoria.r8_f4_relatorio | `docs/CHANGELOG_METODOLOGICO.md` | 140 auditoria.r8_f8_changelog | **falso positivo**: nome citado numa tabela de texto do relatório, não lido |
| 133 auditoria.r8_f6_relatorio | `docs/studies/INDICE.md` | 137 auditoria.r8_f8_status | **falso positivo**: nome usado para conferir arquivos de um commit via git, não lido do disco |


Apontados com mais de um gerador e descartados na conferência manual: `data/processed/linhas_pobreza_ppc.parquet` (bloco_t lê o parquet e o cita na proveniência; o gerador é ingestion.linhas_pobreza_ppc).

