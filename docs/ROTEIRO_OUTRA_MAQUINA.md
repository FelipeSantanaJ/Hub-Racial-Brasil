# Roteiro de reprodução em outra máquina

<!-- Gerado por `python -m src.auditoria.roteiros_revisao`; não editar à mão. -->

O roteiro só rodou na máquina do autor: inteiro no clone limpo r25 (13–15/12/2026, [r25_reproducao](auditoria/r25_reproducao.md)) e, em parte (geradores da manchete, de T, E1, C, D e D1), no clone da revisão 6 (29–30/12/2026, [revisao6_reproducao](auditoria/revisao6_reproducao.md)). Este roteiro é para outra pessoa, ou outra máquina, refazer tudo a partir do microdado público e dizer o que saiu igual. Não corrija nada no clone: anote.

## 0. Antes de começar

- Python 3.12, git, ~15 GB de download e ~2 GB livres depois da extração (README, "Como reproduzir").
- Fora do `requirements.lock`: 7-Zip (1 passo(s)), `curl` (6) e um venv separado com `pyreaddbc` para o DATASUS (4; Desvio 39).
- **Caminhos fora do lock (revisão 6, M6):** o venv do DATASUS vem de `HUB_VENV_DATASUS` ou, sem ela, de `~/.venvs/r8_datasus`, com `Scripts/python.exe` no Windows e `bin/python` nos outros sistemas; o `--executar` pula esses passos e mostra o comando para rodar à mão. O 7-Zip vem de `HUB_7Z`, do PATH (`7z`/`7za`) ou da pasta de programas do Windows. Esses caminhos ainda não rodaram fora do Windows: anote se falharem.
- Anote: sistema operacional, CPU, memória, `python --version`, `git rev-parse HEAD` e a saída de `pip freeze` (compare com o `requirements.lock`).

## 1. Clone e ambiente

```bash
git clone <url do repositório> hub && cd hub
git checkout <commit a reproduzir>        # fixe o commit: não use um branch que anda
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install --no-cache-dir -r requirements.lock
python -m pytest -q                       # tem de passar antes de baixar qualquer dado
```

## 2. Plano e dados

O plano tem 9 etapas e 209 passos (`python -m src.reproduzir` lista tudo, sem rodar):

| Etapa | O quê | Passos |
|---|---|---|
| 1 | Microdados PNAD Contínua (FTP do IBGE) | 12 |
| 2 | Fontes externas (Censo 2022, INEP, SAEB, DATASUS) | 7 |
| 3 | Tabelas PNAD Contínua (data/processed) | 5 |
| 4 | Blocos das Ondas 1–6 | 14 |
| 5 | Gráficos e decks | 20 |
| 6 | Auditoria do Rumo ao 8 (Fases 1–6) | 75 |
| 7 | Fase 8 (publicação) e registros | 9 |
| 8 | Fase R e Roteiro 2 | 54 |
| 9 | IR1 — PNADC × IRPF (topo corrigido) | 13 |

- Microdados da PNAD Contínua: 58 trimestres em `data/raw/pnadc_zips.csv`. O extrator confere o nome de cada zip e, quando registrado, o SHA-256 (58 de 58 registrados). Se o IBGE republicou um zip, o extrator falha: **não use** `--aceitar-nova-versao` sem anotar; um zip novo é uma fonte diferente da que gerou os números.
- Outros insumos públicos: 67 arquivos em `data/raw/insumos_externos.csv` (URL, tamanho, SHA-256).
- O deflator versionado (base 2026T2) é o padrão; `baixar_deflator --atualizar` rebaseia os preços e muda todos os hiatos (Desvio 79). Não atualize.
- Depois de baixar: `python -m src.ingestion.manifest verificar` (confere `data/raw` contra o MANIFEST).

## 3. Rodar

```bash
python -m src.reproduzir --executar --rastrear   # para no primeiro erro; --etapas N ... para retomar
```

Anote o tempo de cada etapa (a r25 gravou os seus em `auditoria/r25_reproducao/repro_tempos.csv`). Um passo que falha: anote o erro e o passo, corrija só o ambiente (nunca o código) e retome com `--etapas`.

**Sem tempo para o roteiro inteiro:** rode a etapa 1 (microdados) e, depois, só os passos da revisão 6, na ordem de `auditoria/revisao6_reproducao/tempos.csv`, e compare com `auditoria/revisao6_reproducao/comparar.py` e `filtrar_regravados.py`. Isso cobre a manchete, T, E1, C, D e D1, não o resto do README.

## 4. Comparar

```bash
python docs/auditoria/r25_reproducao/comparar.py   # → comparacao.csv na pasta do script
git status --short data/processed docs            # o que mudou em relação ao commit
python -m pytest -q                                # os testes de README e fichas contra as tabelas novas
```

Classes do `comparar.py`: `igual_bytes`, `igual_1e9` (tolerância 1e-9) e `so_metadado` (só data, commit e hash de insumos no `_meta.json`) contam como reproduzido; `DIFERENTE`, `novo` e `ilegivel` vão para a lista de achados, cada um com o arquivo, a maior diferença e o passo que o gera ([grafo de dependências](REPRODUCAO_GRAFO.md)). Diferença em sorteio (bootstrap, permutação, hot-deck) depois da correção A1 da r25 é achado, não ruído aceitável.

## 5. Devolver

Um arquivo `docs/auditoria/r26_outra_maquina.md` (ou uma issue) com: ambiente (seção 0), commit, tempos, `comparacao.csv`, a lista de achados e os passos rodados à mão. Diga quem rodou. A reprodução só passa a contar como "outra máquina" no relatório de proveniência depois de o autor registrar o resultado.
