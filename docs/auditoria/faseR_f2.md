# Fase R, roteiro F2 — reprodução limpa de 1 trimestre (problema 9)

Gerado por `python -m src.auditoria.faseR_f2_reproducao --relatorio` a partir dos CSVs `faseR_f2_*.csv`. Critérios
fixados antes de rodar em `faseR_f2_desenho.md`. Ambiente: clone novo, venv novo, `pip install --no-cache-dir -r
requirements.lock` (Python 3.12.10; `pip freeze` = lock nos 43 pacotes), 27/11/2026.

## Comando exato

```powershell
git clone --no-local --branch faseR/f1 <repo> f2_limpo        # commit 253409a; data/raw vazio
cd f2_limpo
python -m venv .venv_limpo                                    # Python 3.12.10
.venv_limpo\Scripts\python.exe -m pip install --no-cache-dir -r requirements.lock
$env:PYTHONUTF8 = "1"
.venv_limpo\Scripts\python.exe -m src.ingestion.extrator_pnadc --ano-inicial 2026 --ano-final 2026   # 16 min 43 s
.venv_limpo\Scripts\python.exe -m src.ingestion.baixar_deflator
# comparação no mesmo pé (B): 2026T3 movido para _fora\; deflator versionado restaurado do git
git checkout -- data/processed/deflator_ibge.parquet
.venv_limpo\Scripts\python.exe -m src.processing.agregacoes_pnadc          # para em gerar_quebra_estrutural (6 min)
.venv_limpo\Scripts\python.exe -m src.processing.agregacoes_pnadc --apenas <34 geradores seguintes>   # 17 min 51 s
# no projeto:
python -m src.auditoria.faseR_f2_reproducao comparar <pasta do clone>
python -m src.auditoria.faseR_f2_reproducao --relatorio
```

## R1 — extrato (aceite literal: hash dos parquets)

| Trimestre | Arquivo | igual? |
|---|---|---|
| 2026T1 | _SUCCESS | sim |
| 2026T1 | _fonte.json | NÃO |
| 2026T1 | parte_0000.parquet | sim |
| 2026T1 | parte_0001.parquet | sim |
| 2026T1 | parte_0002.parquet | sim |
| 2026T1 | (partição, fórmula do MANIFEST) | sim |
| 2026T2 | _SUCCESS | sim |
| 2026T2 | _fonte.json | NÃO |
| 2026T2 | parte_0000.parquet | sim |
| 2026T2 | parte_0001.parquet | sim |
| 2026T2 | parte_0002.parquet | sim |
| 2026T2 | (partição, fórmula do MANIFEST) | sim |

**8 de 8 arquivos byte a byte iguais; 2 de 2 partições com o hash do MANIFEST.** Única diferença: o `_fonte.json` (URL, Last-Modified e tamanho do zip), que o extrator atual grava e a extração de 13/10/2026 não gravou; fica fora do hash pela regra fixada.

## R2 — deflator (divergência)

O deflator baixado hoje tem 1593 linhas (versionado: 1566): o IBGE já publicou **2026T3**, e o arquivo vem **rebaseado** nesse trimestre (diferença relativa até 0,87%, variando por UF). O microdado de 2026T3 também já está no FTP (533.366 linhas). Quem regenerar hoje recebe outra base de preços e um trimestre a mais. Efeito sobre o hiato (microdado em uso, P1):

| Item | deflator versionado | deflator de hoje | diferença (p.p.) |
|---|---|---|---|
| H 2012T1 | 74,25 | 74,42 | 0,170 |
| H 2020T3 | 76,68 | 76,86 | 0,177 |
| H 2021T4 | 62,83 | 62,98 | 0,152 |
| H 2026T2 | 65,66 | 65,80 | 0,135 |
| D 2012T1→2026T2 | 8,58 | 8,62 | 0,036 |
| queda 2020T3→2021T4 | 13,86 | 13,88 | 0,025 |

A manchete do README (74,2% → 65,7%) sairia 74,4% → 65,8%; a queda muda 0,04 p.p.

## R3 — tabelas regeneradas (deflator versionado, 2026T1–T2)

- 122 comparações tabela × trimestre (72 tabelas): todas com as mesmas chaves e contagens; maior diferença relativa **2.1e-13** (critério 1e-9); 0 divergências. Hash do conteúdo idêntico em 7 de 122 (o resto difere abaixo de 1e-12 pela ordem das somas no DuckDB, como no Desvio 77).
- Fora de R3: 12 tabelas sem `ano`/`trimestre` (Oaxaca, perfis, transições: dependem da série ou do painel) e 100 arquivos que `agregacoes_pnadc` não gera (blocos A–H, Fases 1–8, fichas).
- `gerar_quebra_estrutural` falha com menos de 3 trimestres (matriz singular): o pipeline padrão não roda com 1 trimestre; os 34 geradores seguintes rodaram com `--apenas`.

## Divergências e o que não foi verificado

1. Deflator e trimestre novo (R2): a reprodução só é idêntica com o deflator versionado; o README manda baixar o deflator, o que hoje rebaseia tudo em 2026T3.
2. `extrator_pnadc` não aceita trimestre isolado nem teto de trimestre: com `--ano-final 2026` baixa 2026T3.
3. Pipeline de 1 trimestre não termina sem `--apenas` (quebra estrutural).
4. Não verificado: os outros 56 trimestres, os scripts dos blocos/fichas, gráficos e decks; outra máquina ou sistema operacional (o clone limpo rodou na mesma máquina, com o mesmo Python instalado).

