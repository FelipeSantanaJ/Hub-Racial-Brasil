# Grafo de dependências e cobertura da reprodução

*Gerado por `python -m src.auditoria.grafo_dependencias`; não editar à mão. Revisão 5, item 7.*

**Como foi feito.** Leitura estática do código de cada passo de `src/reproduzir.py`: citações literais de arquivos versionados, classificadas em gravação ou leitura pela linha onde aparecem. É uma aproximação: nomes montados em tempo de execução não são vistos, e uma citação pode ser classificada errado. As gravações exatas saem de uma rodada com `python -m src.reproduzir --executar --rastrear` (compara data e tamanho dos arquivos antes e depois de cada passo; grava `docs/proveniencia/rastro_gravacoes.csv`, que este script usa no lugar das gravações estimadas). Essa rodada ainda não foi feita. As leituras continuam estimadas: leituras de parquet em C++ (pyarrow, DuckDB) não passam pelo Python e não seriam vistas por um rastreador simples. A cobertura é a da rodada r25 (13–15/12/2026, clone limpo, mesma máquina; [r25_reproducao](auditoria/r25_reproducao.md)); arquivos posteriores a ela aparecem como não comparados.

Passos no roteiro: 185. Arquivos versionados em `data/processed` e `docs/` (sem `_meta.json`): 1444. Arestas: 1521 (arquivo de arestas: [proveniencia/grafo_dependencias.csv](proveniencia/grafo_dependencias.csv)).

## Camadas

Fluxo entre camadas: número de leituras de arquivos de uma camada por passos cuja saída principal está na outra (estático).

```mermaid
flowchart LR
  insumo -->|91| tabela
  insumo -->|283| auditoria
  insumo -->|7| documento
  tabela -->|16| tabela
  tabela -->|52| auditoria
  tabela -->|35| grafico
  tabela -->|16| documento
  auditoria -->|129| auditoria
  auditoria -->|1| grafico
  auditoria -->|1| deck
  auditoria -->|47| documento
  grafico -->|9| auditoria
  grafico -->|8| grafico
  grafico -->|1| documento
  deck -->|1| documento
  documento -->|1| auditoria
  documento -->|17| documento
  tabela -.->|citadas| README
```

## Cobertura da reprodução por camada (rodada r25)

| Camada | igual byte a byte | igual a 1e-9 | só metadado | diferente | não comparado | Total |
|---|---:|---:|---:|---:|---:|---:|
| tabela | 20 | 161 | 0 | 5 | 1 | 187 |
| auditoria | 202 | 89 | 0 | 45 | 22 | 358 |
| grafico | 620 | 0 | 0 | 1 | 62 | 683 |
| deck | 0 | 0 | 0 | 2 | 0 | 2 |
| documento | 163 | 0 | 0 | 35 | 16 | 214 |
| **total** | 1005 | 250 | 0 | 88 | 101 | 1444 |

Insumos (`data/raw`) não são versionados: o r25 conferiu-os pelo SHA-256 do MANIFEST, não por esta tabela. "Só metadado" quer dizer que o conteúdo é igual e só mudou o `_meta.json` (data, commit, hash). "Diferente" está explicado arquivo a arquivo no r25 (achados A1 e A2, corrigidos depois na main); esta tabela não diz que as diferenças continuam.

**Arquivos citados no README** (registro de proveniência e caminhos no texto): 30; no r25: igual byte a byte 22; igual a 1e-9 2; só metadado 0; diferente 6; não comparado 0.

## Pendências que o grafo mostra

- **Arquivos sem gerador identificado no código** (nome montado em tempo de execução, documento escrito à mão ou gerador fora do roteiro): 1040 de 1444; por camada: auditoria 150, deck 1, documento 188, grafico 653, tabela 48.
- **Arquivos com mais de um módulo gerador** (o último a rodar vence): 0.
- **Passos sem gravação identificada**: 59 de 185 (conferências, ingestão para `data/raw`, ou saída com nome montado).
- **Leitura antes da geração** (passo lê arquivo que, pelo código, só um passo posterior grava): 6, dos quais 4 confirmados na conferência manual. Num caso real, o passo lê a versão versionada do arquivo, não a que o roteiro vai regerar: uma rodada do zero só fica consistente se o arquivo não mudar. O r25 não teria visto isso, porque partiu de um clone com os arquivos versionados.

| Passo que lê | Arquivo | Primeiro gerador | Conferência manual |
|---|---|---|---|
| 039 processing.graficos_fase1 | `data/processed/precisao_graficos.parquet` | 050 processing.precisao_graficos | **real**: modo padrão 'aplicar' lê o parquet (precisao_graficos.definir_modo); o roteiro não tem o passo '--modo registro' nem reroda os gráficos depois do precisao_graficos, fluxo descrito no docstring dele |
| 040 processing.graficos_arvore | `data/processed/precisao_graficos.parquet` | 050 processing.precisao_graficos | **real**: mesmo caso do graficos_fase1 |
| 045 processing.graficos_onda2 | `docs/auditoria/r8_quebra_formas.csv` | 053 auditoria.r8_quebra | **real**: read_csv em graficos_onda2 (ajuste joinpoint da B1); o CSV é gravado por r8_quebra |
| 048 processing.graficos_onda5 | `docs/auditoria/r8_f4_g1_contrastes.csv` | 080 auditoria.r8_f4_g1 | **real**: read_csv em graficos_onda5 (figura do G1); o CSV é gravado por r8_f4_g1 |
| 085 auditoria.r8_f4_relatorio | `docs/CHANGELOG_METODOLOGICO.md` | 135 auditoria.r8_f8_changelog | **falso positivo**: nome citado numa tabela de texto do relatório, não lido |
| 129 auditoria.r8_f6_relatorio | `docs/studies/INDICE.md` | 133 auditoria.r8_f8_status | **falso positivo**: nome usado para conferir arquivos de um commit via git, não lido do disco |


Apontados com mais de um gerador e descartados na conferência manual: `data/processed/linhas_pobreza_ppc.parquet` (bloco_t lê o parquet e o cita na proveniência; o gerador é ingestion.linhas_pobreza_ppc).

