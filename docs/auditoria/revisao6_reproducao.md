# Reprodução em clone limpo da manchete, T, E1, C, D e D1 (revisão 6, M4)

Clone novo da branch `revisao6/correcoes` em `03c1353`, venv com `requirements.lock`, mesma máquina. Insumos (extratos da PNADC, pesos replicados, anuais, SIDRA e Banco Mundial) copiados do repositório com conferência de SHA-256 (`copiar_insumos.py` → `insumos_copiados.csv`). Rodaram só os geradores das tabelas da manchete, de T, E1, C, D e D1, que a reprodução r25 não cobria ou que mudaram depois dela. Gerado por `revisao6_reproducao/gerar_relatorio.py`.

## Passos

| Comando | Saída | Tempo (min) |
|---|---|---|
| `python -m src.processing.agregacoes_pnadc --apenas hiato_racial` | 0 | 4 |
| `python -m src.auditoria.r8_f2_c1` | 0 | 22 |
| `python -m src.processing.bloco_t` | 0 | 879 |
| `python -m src.processing.bloco_eh` | 0 | 60 |
| `python -m src.processing.bloco_c` | 0 | 18 |
| `python -m src.processing.bloco_d_estrutura` | 0 | 16 |
| `python -m src.auditoria.faseR_d1_shapley` | 0 | 12 |
| `python -m src.auditoria.faseR_d1_shapley --domestico-dividido` | 0 | 12 |
| `python -m src.auditoria.revisao6_f2_mudancas` | 0 | menos de 1 |

Total: 17 h de máquina. O passo de T levou 879 min, contra 16 min na r25 (`r25_reproducao/repro_tempos.csv`), na mesma máquina e sem falta de memória; o motivo não foi apurado e as tabelas saíram iguais.

## Insumos copiados

| Situação | Arquivos |
|---|---|
| DIFERENTE | 4 |
| ok | 92 |

Os 4 marcados como diferentes são as partições de pesos replicados cujo hash no MANIFEST foi calculado incluindo `_fonte.json`; os parquets são os mesmos (ver ESTADO.md, revisão 6, M5).

## Comparação com os arquivos versionados

Só os arquivos que esses passos regravaram (data de modificação depois da cópia dos insumos; `filtrar_regravados.py`). Tolerância relativa de 1e-9.

| Classe | Arquivos |
|---|---|
| Idênticos byte a byte | 21 |
| Iguais dentro de 1e-9 | 14 |
| Só metadado (`_meta.json`: data, commit, hash de insumos) | 31 |
| Diferentes | 1 |

Diferentes:

- `docs/auditoria/faseR_d1_shapley_domestico_dividido.csv`: pior dif rel 1.90e-09. O CSV grava 10 algarismos significativos e a diferença está no último deles; nenhum número do README sai deste arquivo, e ele não conta como reproduzido.

Lista completa em `revisao6_reproducao/comparacao.csv`. `proveniencia_readme` usa esse CSV: uma tabela igual aqui e sem mudança no git desde `03c1353` conta como reproduzida.

## O que esta rodada não mostra

- Mesma máquina e mesmo sistema: não prova que roda em outra máquina.
- Não refaz a extração dos zips (ver `revisao6_f3_zips.csv`) nem os passos fora destes geradores.
