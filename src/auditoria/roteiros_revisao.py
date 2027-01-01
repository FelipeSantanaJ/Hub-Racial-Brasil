"""Revisão 5, item 15 (24/12/2026): roteiros para um revisor humano independente e para reprodução em outra máquina.

Gera `docs/ROTEIRO_REVISOR.md` (manchetes do README → número, ficha, tabela, chave, teste e como conferir, lidos do
registro de proveniência) e `docs/ROTEIRO_OUTRA_MAQUINA.md` (passos, requisitos e critério de comparação, com as
contagens lidas de `src/reproduzir.py`, do MANIFEST e de `data/raw/insumos_externos.csv`). Nenhum número de resultado é
digitado aqui: os do roteiro do revisor vêm do registro, que o teste do README confere contra as tabelas.

Uso: python -m src.auditoria.roteiros_revisao [--checar]
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

from src import reproduzir as R
from src.auditoria import proveniencia_readme as P

RAIZ = Path(__file__).resolve().parents[2]
REVISOR = RAIZ / "docs" / "ROTEIRO_REVISOR.md"
OUTRA = RAIZ / "docs" / "ROTEIRO_OUTRA_MAQUINA.md"
CAB = "<!-- Gerado por `python -m src.auditoria.roteiros_revisao`; não editar à mão. -->"


def _cel(t: str) -> str:
    return t.replace("|", "\\|").replace("\n", " ").strip()


def _testes(r: dict) -> str:
    fns = sorted({t.split("::")[1] for t in r["teste"].split(";") if "::" in t})
    return ", ".join(f"`{f}`" for f in fns) or "—"


def revisor() -> str:
    reg = P.ler_registro()
    k = P.indicadores(reg)
    linha = {t: i for i, (t, _) in P.numeros_por_linha().items()}
    ident = [r for r in reg if r["situacao"] == "identificada"]
    por_ficha: dict[str, list[dict]] = defaultdict(list)
    for r in ident:
        por_ficha[r["ficha"]].append(r)
    L = ["# Roteiro para um revisor independente", "", CAB, "",
         "Para quem não participou do projeto e quer conferir, sozinho, se os números das manchetes do README saem das "
         "tabelas e se as frases respeitam o que cada ficha permite. Não é preciso rodar o microdado: as tabelas estão "
         "versionadas. Partes 1 e 2 pedem só leitura; a parte 3 pede Python 3.12 e o `requirements.lock`.", "",
         "O que este roteiro **não** cobre: refazer as tabelas a partir do microdado (isso é o "
         "[roteiro de outra máquina](ROTEIRO_OUTRA_MAQUINA.md)), julgar o desenho de cada estudo (leia a ficha inteira) "
         "e os resultados que dependem de dado de acesso restrito, que não foram feitos.", "",
         "## 1. O que conferir em cada manchete", "",
         "1. **O número.** Abra a tabela indicada, aplique a chave (linha, coluna, filtro) e arredonde como o README. "
         "O número tem de ser o mesmo.",
         "2. **A frase.** Abra a ficha, §11 (afirmações permitidas) e §12 (proibidas). A frase do README tem de caber "
         "na §11 e não pode cair na §12. Notas datadas abaixo da §11 e a §14 (decisões) valem como ressalva.",
         "3. **A ressalva.** Se a ficha exige uma ressalva \"ao lado\", ela tem de estar na mesma frase ou na seguinte.",
         "4. **A causa.** Nenhuma frase pode dizer que algo causa a diferença, salvo onde a ficha é causal (só G1, e "
         "ela diz que não identifica o efeito).",
         "5. **O teste.** O teste indicado compara o README com a tabela; rode-o (parte 3). Se o número não tem teste, "
         "anote.", "",
         f"## 2. Manchetes com origem identificada ({len(ident)} linhas do README, "
         f"{k['identificados']} de {k['numeros']} números)", "",
         "Lidas de [`proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv). \"Linha\" é a linha do README "
         "na versão deste arquivo; o registro guarda o texto exato. As demais linhas com número estão como "
         "\"pendente\" no [relatório de proveniência](PROVENIENCIA_README.md): sem origem reconstruída, o que não "
         "quer dizer número errado. Os números aparecem sem sinal (o registro guarda o valor; o sinal está no trecho), "
         "e rótulos como o \"5\" de \"Onda 5\" contam como número.", ""]
    for ficha in sorted(por_ficha, key=lambda f: min(linha.get(r["trecho"], 0) for r in por_ficha[f])):
        nome = Path(ficha).parent.name
        L += [f"### {nome} ([ficha](studies/{nome}/ficha.md))", "",
              "| Linha | Trecho do README | Números | Tabela | Chave | Teste |", "|---|---|---|---|---|---|"]
        for r in sorted(por_ficha[ficha], key=lambda r: linha.get(r["trecho"], 0)):
            tabs = "; ".join(f"`{t.strip()}`" for t in r["tabela"].split(";"))
            L.append(f"| {linha.get(r['trecho'], '?')} | {_cel(r['trecho'])} | {r['numeros'].replace(' | ', '; ')} | {tabs} | "
                     f"{_cel(r['chave'])} | {_testes(r)} |")
        L.append("")
    L += ["## 3. Como rodar a conferência automática", "",
          "```bash",
          "python -m venv .venv && .venv/bin/pip install -r requirements.lock   # Windows: .venv\\Scripts\\pip",
          "python -m pytest -q tests/test_readme_faseR.py tests/test_proveniencia_readme.py",
          "python -m src.auditoria.faseR_numeros_readme      # imprime cada número no formato do README",
          "python -m src.auditoria.proveniencia_readme       # refaz o relatório de proveniência",
          "python -X utf8 -m src.auditoria.r8_f8_lint        # frases proibidas (tests/frases_proibidas.toml)",
          "```", "",
          "Os testes conferem o README contra as tabelas versionadas; não recalculam as tabelas do microdado. Para saber "
          "se um teste de fato pega o número, troque um dígito no README e rode de novo: tem de reprovar "
          "(`python -m src.auditoria.proveniencia_readme --mutacao` faz isso para todos, ~4 min).", "",
          "## 4. Como devolver", "",
          "Uma linha por item conferido, num arquivo novo (`docs/auditoria/revisor_<nome>_<data>.md`) ou numa issue:", "",
          "| Linha do README | Número confere? | Frase cabe na §11? | Ressalva presente? | Observação |",
          "|---|---|---|---|---|", "| | sim / não | sim / não | sim / não / não se aplica | |", "",
          "Diga também o que não conferiu. Não corrija o README nem a ficha: anote; a correção passa pelo autor e fica "
          "registrada (nota datada na ficha ou desvio em [DESVIOS.md](DESVIOS.md)).", ""]
    return "\n".join(L)


def _n_passos() -> tuple[int, int, dict[str, int]]:
    req: dict[str, int] = defaultdict(int)
    n = 0
    for e in R.ETAPAS:
        for p in e.passos:
            n += 1
            for x in p.requer:
                req[x] += 1
    return len(R.ETAPAS), n, dict(req)


def outra_maquina() -> str:
    n_etapas, n_passos, req = _n_passos()
    with open(RAIZ / "data" / "raw" / "insumos_externos.csv", encoding="utf-8", newline="") as f:
        n_ext = sum(1 for _ in csv.DictReader(f, delimiter=";"))
    with open(RAIZ / "data" / "raw" / "pnadc_zips.csv", encoding="utf-8", newline="") as f:
        zips = list(csv.DictReader(f))
    n_zips, n_sha = len(zips), sum(bool(z["sha256"]) for z in zips)
    etapas = "\n".join(f"| {e.numero} | {e.nome} | {len(e.passos)} |" for e in R.ETAPAS)
    L = ["# Roteiro de reprodução em outra máquina", "", CAB, "",
         "O roteiro só rodou na máquina do autor: inteiro no clone limpo r25 (13–15/12/2026, "
         "[r25_reproducao](auditoria/r25_reproducao.md)) e, em parte (geradores da manchete, de T, E1, C, D e D1), no "
         "clone da revisão 6 (29–30/12/2026, [revisao6_reproducao](auditoria/revisao6_reproducao.md)). Este roteiro é para outra pessoa, ou outra máquina, refazer "
         "tudo a partir do microdado público e dizer o que saiu igual. Não corrija nada no clone: anote.", "",
         "## 0. Antes de começar", "",
         "- Python 3.12, git, ~15 GB de download e ~2 GB livres depois da extração (README, \"Como reproduzir\").",
         f"- Fora do `requirements.lock`: 7-Zip ({req.get('7z', 0)} passo(s)), `curl` ({req.get('curl', 0)}) e um venv "
         f"separado com `pyreaddbc` para o DATASUS ({req.get('venv_datasus', 0)}; Desvio 39).",
         "- **Caminhos fora do lock (revisão 6, M6):** o venv do DATASUS vem de `HUB_VENV_DATASUS` ou, sem ela, de "
         "`~/.venvs/r8_datasus`, com `Scripts/python.exe` no Windows e `bin/python` nos outros sistemas; o `--executar` "
         "pula esses passos e mostra o comando para rodar à mão. O 7-Zip vem de `HUB_7Z`, do PATH (`7z`/`7za`) ou da "
         "pasta de programas do Windows. Esses caminhos ainda não rodaram fora do Windows: anote se falharem.",
         "- Anote: sistema operacional, CPU, memória, `python --version`, `git rev-parse HEAD` e a saída de "
         "`pip freeze` (compare com o `requirements.lock`).", "",
         "## 1. Clone e ambiente", "",
         "```bash",
         "git clone <url do repositório> hub && cd hub",
         "git checkout <commit a reproduzir>        # fixe o commit: não use um branch que anda",
         "python -m venv .venv && source .venv/bin/activate   # Windows: .venv\\Scripts\\activate",
         "pip install --no-cache-dir -r requirements.lock",
         "python -m pytest -q                       # tem de passar antes de baixar qualquer dado",
         "```", "",
         "## 2. Plano e dados", "",
         f"O plano tem {n_etapas} etapas e {n_passos} passos (`python -m src.reproduzir` lista tudo, sem rodar):", "",
         "| Etapa | O quê | Passos |", "|---|---|---|", etapas, "",
         f"- Microdados da PNAD Contínua: {n_zips} trimestres em `data/raw/pnadc_zips.csv`. O extrator confere o nome "
         f"de cada zip e, quando registrado, o SHA-256 ({n_sha} de {n_zips} registrados). Se o IBGE republicou um zip, o extrator falha: **não use** "
         "`--aceitar-nova-versao` sem anotar; um zip novo é uma fonte diferente da que gerou os números.",
         f"- Outros insumos públicos: {n_ext} arquivos em `data/raw/insumos_externos.csv` (URL, tamanho, SHA-256).",
         "- O deflator versionado (base 2026T2) é o padrão; `baixar_deflator --atualizar` rebaseia os preços e muda "
         "todos os hiatos (Desvio 79). Não atualize.",
         "- Depois de baixar: `python -m src.ingestion.manifest verificar` (confere `data/raw` contra o MANIFEST).", "",
         "## 3. Rodar", "",
         "```bash",
         "python -m src.reproduzir --executar --rastrear   # para no primeiro erro; --etapas N ... para retomar",
         "```", "",
         "Anote o tempo de cada etapa (a r25 gravou os seus em `auditoria/r25_reproducao/repro_tempos.csv`). Um passo "
         "que falha: anote o erro e o passo, corrija só o ambiente (nunca o código) e retome com `--etapas`.", "",
         "**Sem tempo para o roteiro inteiro:** rode a etapa 1 (microdados) e, depois, só os passos da revisão 6, na "
         "ordem de `auditoria/revisao6_reproducao/tempos.csv`, e compare com `auditoria/revisao6_reproducao/comparar.py` "
         "e `filtrar_regravados.py`. Isso cobre a manchete, T, E1, C, D e D1, não o resto do README.", "",
         "## 4. Comparar", "",
         "```bash",
         "python docs/auditoria/r25_reproducao/comparar.py   # → comparacao.csv na pasta do script",
         "git status --short data/processed docs            # o que mudou em relação ao commit",
         "python -m pytest -q                                # os testes de README e fichas contra as tabelas novas",
         "```", "",
         "Classes do `comparar.py`: `igual_bytes`, `igual_1e9` (tolerância 1e-9) e `so_metadado` (só data, commit e hash "
         "de insumos no `_meta.json`) contam como reproduzido; `DIFERENTE`, `novo` e `ilegivel` vão para a lista de "
         "achados, cada um com o arquivo, a maior diferença e o passo que o gera "
         "([grafo de dependências](REPRODUCAO_GRAFO.md)). Diferença em sorteio (bootstrap, permutação, hot-deck) "
         "depois da correção A1 da r25 é achado, não ruído aceitável.", "",
         "## 5. Devolver", "",
         "Um arquivo `docs/auditoria/r26_outra_maquina.md` (ou uma issue) com: ambiente (seção 0), commit, tempos, "
         "`comparacao.csv`, a lista de achados e os passos rodados à mão. Diga quem rodou. A reprodução só passa a "
         "contar como \"outra máquina\" no relatório de proveniência depois de o autor registrar o resultado.", ""]
    return "\n".join(L)


def main(argv: list[str]) -> int:
    saidas = {REVISOR: revisor(), OUTRA: outra_maquina()}
    if "--checar" in argv:
        ruins = [p.name for p, t in saidas.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        print("roteiros em dia" if not ruins else f"desatualizados: {', '.join(ruins)}")
        return 1 if ruins else 0
    # uma escrita por arquivo, com o caminho na mesma linha: é o que o grafo de dependências reconhece como gravação
    REVISOR.write_text(saidas[REVISOR], encoding="utf-8")
    OUTRA.write_text(saidas[OUTRA], encoding="utf-8")
    print(REVISOR.relative_to(RAIZ), OUTRA.relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
