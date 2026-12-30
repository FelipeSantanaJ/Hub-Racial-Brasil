"""Rastreabilidade dos números do README (revisão 5, 22/12/2026, achado A5 / Correção 8).

Registro: `docs/proveniencia/numeros_readme.csv`, uma linha por LINHA do README que traz número (fora anos soltos,
blocos de código, alvos de link e comentários). A chave é o texto exato da linha (`trecho`): editar a linha do README
sem atualizar o registro quebra `tests/test_proveniencia_readme.py` — é assim que uma alteração não refletida aparece.

Campos: id, trecho, numeros (os números da linha, na ordem), ficha, tabela, chave (linha/coluna/filtro na tabela),
gerador (módulo em src/), metodo, populacao, periodo, unidade, arredondamento, testados (números da linha que algum
teste pega, pela mutação), teste (funções de teste), situacao, nota.

`situacao`:
- "identificada": ficha, tabela, chave e gerador preenchidos e existentes (conferido pelo teste);
- "pendente": origem não reconstruída nesta revisão. Não se inventa proveniência para número antigo.

Dois indicadores, nunca somados: (1) % dos números com proveniência identificada; (2) % dos números que algum teste
automático pega (mutação: trocar um dígito do número no README faz algum teste do README reprovar). Um terceiro,
"reproduzido de ponta a ponta" (identificado, testado e com as tabelas iguais na r25), é relatado à parte.

A mutação é lenta (~4 min) e não roda no pytest: `python -m src.auditoria.proveniencia_readme --mutacao` recalcula
`testados` e `teste`; `python -m src.auditoria.proveniencia_readme` regrava o relatório `docs/PROVENIENCIA_README.md`.
"""
from __future__ import annotations

import csv
import inspect
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
README = RAIZ / "README.md"
REGISTRO = RAIZ / "docs" / "proveniencia" / "numeros_readme.csv"
RELATORIO = RAIZ / "docs" / "PROVENIENCIA_README.md"
CAMPOS = ["id", "trecho", "numeros", "ficha", "tabela", "chave", "gerador", "metodo", "populacao", "periodo",
          "unidade", "arredondamento", "testados", "teste", "situacao", "nota"]
SITUACOES = {"identificada", "pendente"}
UNIDADES = {"", "p.p.", "%", "R$", "razão", "contagem", "log-pontos", "desvio-padrão", "z", "anos", "p.p./ano",
            "trimestre", "coeficiente"}
_NUM = re.compile(r"(?<![\w.,])\d[\d.]*(?:,\d+)?")
_MASCARAS = [r"```.*?```", r"\]\([^)]*\)", r"<!--.*?-->", r"`[^`\n]*`", r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"]  # + datas
_ANO = re.compile(r"(19|20)\d\d")
# Reprodução em clone limpo: a r25 (13–15/12/2026) rodou o roteiro inteiro a partir do microdado num clone da main
# 9ed97de (mesma máquina) e comparou cada arquivo versionado (docs/auditoria/r25_reproducao/comparacao.csv).
# Até 23/12 este relatório citava só a faseR_f2 (2026T1–T2) e dizia "nada além disso": estava desatualizado desde a
# r25; corrigido na revisão 5 (relatório final).
R25_BASE = "9ed97de"
R25_COMPARACAO = RAIZ / "docs" / "auditoria" / "r25_reproducao" / "comparacao.csv"
R25_IGUAL = {"igual_bytes", "igual_1e9", "so_metadado"}
# Revisão 6, M4 (29–30/12/2026): segundo clone limpo, da branch revisao6/correcoes em 03c1353, que rodou só os passos
# da manchete, de T, E1, C, D e D1 (docs/auditoria/revisao6_reproducao.md). O CSV traz só os arquivos que esses passos
# regravaram: um arquivo não regravado não conta como reproduzido.
R6_BASE = "03c1353"
R6_COMPARACAO = RAIZ / "docs" / "auditoria" / "revisao6_reproducao" / "comparacao.csv"


def _mascara(texto: str) -> list[bool]:
    m = [False] * len(texto)
    for pat in _MASCARAS:
        for x in re.finditer(pat, texto, flags=re.S):
            for i in range(x.start(), x.end()):
                m[i] = True
    return m


def numeros_por_linha(texto: str | None = None) -> dict[int, tuple[str, list[str]]]:
    """Linha (1-based) → (texto da linha, números nela). Anos soltos (2012, 2026) não contam; '2012T1' também não
    (o número antes de T casa com o ano). Marcadores de lista ("1.") também não."""
    texto = README.read_text(encoding="utf-8") if texto is None else texto
    m = _mascara(texto)
    linhas = texto.split("\n")
    inicio, out = 0, {}
    for i, ln in enumerate(linhas, 1):
        nums = []
        for x in _NUM.finditer(ln):
            if m[inicio + x.start()]:
                continue
            s = x.group()
            if _ANO.fullmatch(s.rstrip(".")) or (x.start() == 0 and s.endswith(".")) or re.fullmatch(r"\d+\.", s):
                continue
            nums.append(s.rstrip("."))
        if nums:
            out[i] = (ln.strip(), nums)
        inicio += len(ln) + 1
    return out


def ler_registro() -> list[dict]:
    with open(REGISTRO, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def gravar_registro(linhas: list[dict]) -> None:
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with open(REGISTRO, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def problemas(reg: list[dict] | None = None, texto: str | None = None) -> list[str]:
    """Tudo o que o teste reprova: linha do README sem entrada, entrada sem linha (README mudou), números divergentes,
    arquivo inexistente, situação ou unidade inválida, 'identificada' sem os campos."""
    reg = ler_registro() if reg is None else reg
    por_linha = numeros_por_linha(texto)
    trechos = {t: nums for t, nums in por_linha.values()}
    erros = []
    no_reg = {r["trecho"] for r in reg}
    for t, nums in trechos.items():
        if t not in no_reg:
            erros.append(f"linha do README sem entrada no registro: {t[:90]}")
    for r in reg:
        rid = r["id"]
        if r["trecho"] not in trechos:
            erros.append(f"{rid}: trecho não está mais no README (atualizar o registro): {r['trecho'][:90]}")
            continue
        if r["numeros"].split(" | ") != trechos[r["trecho"]]:
            erros.append(f"{rid}: números divergem do README ({r['numeros']} × {' | '.join(trechos[r['trecho']])})")
        if r["situacao"] not in SITUACOES:
            erros.append(f"{rid}: situação inválida {r['situacao']!r}")
        if not all(u.strip() in UNIDADES for u in r["unidade"].split(";")):
            erros.append(f"{rid}: unidade fora da lista {r['unidade']!r}")
        if r["ficha"] and not (RAIZ / r["ficha"]).exists():
            erros.append(f"{rid}: ficha inexistente {r['ficha']}")
        if r["tabela"] and not all((RAIZ / t.strip()).exists() for t in r["tabela"].split(";")):
            erros.append(f"{rid}: tabela inexistente {r['tabela']}")
        if r["gerador"] and not all((RAIZ / g.strip()).exists() for g in r["gerador"].split(";")):
            erros.append(f"{rid}: gerador inexistente {r['gerador']}")
        if r["situacao"] == "identificada" and not all(r[c] for c in ("ficha", "tabela", "chave", "gerador", "periodo")):
            erros.append(f"{rid}: 'identificada' sem ficha, tabela, chave, gerador ou período")
        for tst in filter(None, r["teste"].split(";")):
            arq, _, func = tst.strip().partition("::")
            p = RAIZ / arq
            if not p.exists() or f"def {func}(" not in p.read_text(encoding="utf-8"):
                erros.append(f"{rid}: teste inexistente {tst}")
        if r["testados"] and not set(r["testados"].split(" | ")) <= set(trechos[r["trecho"]]):
            erros.append(f"{rid}: 'testados' traz número que não está na linha")
    return erros


def indicadores(reg: list[dict] | None = None) -> dict[str, int]:
    reg = ler_registro() if reg is None else reg
    n = sum(len(r["numeros"].split(" | ")) for r in reg)
    ident = sum(len(r["numeros"].split(" | ")) for r in reg if r["situacao"] == "identificada")
    test = sum(len(r["testados"].split(" | ")) for r in reg if r["testados"])
    return {"linhas": len(reg), "numeros": n, "identificados": ident, "testados": test,
            "linhas_identificadas": sum(r["situacao"] == "identificada" for r in reg)}


def tem_historico() -> bool:
    """O clone tem a base da r25 (histórico completo). No CI, com checkout raso, não tem."""
    import subprocess
    return subprocess.run(["git", "cat-file", "-e", f"{R25_BASE}^{{commit}}"], cwd=RAIZ,
                          capture_output=True).returncode == 0


def reproduzidos(reg: list[dict] | None = None) -> tuple[int, list[str]]:
    """Números reproduzidos de ponta a ponta: linha identificada, número pego por teste (o teste compara o README com a
    tabela) e todas as tabelas da linha iguais na r25 e sem mudança no git desde a base da r25. Precisa do histórico."""
    import subprocess
    reg = ler_registro() if reg is None else reg
    if not tem_historico():
        # Clone raso (CI): sem a base da r25 não dá para saber se a tabela mudou depois. Usa o valor do relatório
        # versionado, calculado com histórico; localmente o indicador é sempre recalculado.
        t = RELATORIO.read_text(encoding="utf-8")
        m = re.search(r"\| Reproduzidos de ponta a ponta \(microdado → tabela → README\) \| (\d+) \|", t)
        ids = re.search(r"sem mudança no git desde então\. Linhas: ([^.]*)\.", t)
        if not (m and ids):
            raise RuntimeError("sem histórico do git e sem o indicador no relatório versionado")
        lista = [] if ids.group(1) == "nenhuma" else ids.group(1).split(", ")
        return int(m.group(1)), lista
    rodadas = []
    for base, arq in ((R25_BASE, R25_COMPARACAO), (R6_BASE, R6_COMPARACAO)):
        if arq.exists():
            with arq.open(encoding="utf-8") as f:
                rodadas.append((base, {r["arquivo"]: r["classe"] for r in csv.DictReader(f)}))

    def reproduzida(t: str) -> bool:
        """Igual numa das reproduções em clone limpo e sem mudança no git desde a base dela."""
        for base, classe in rodadas:
            if classe.get(t) in R25_IGUAL and not subprocess.run(
                    ["git", "log", "--format=%h", f"{base}..HEAD", "--", t], cwd=RAIZ,
                    capture_output=True, text=True, check=True).stdout.strip():
                return True
        return False

    n, ids = 0, []
    for r in reg:
        if r["situacao"] != "identificada" or not r["testados"]:
            continue
        tabs = [t.strip() for t in r["tabela"].split(";") if t.strip()]
        if tabs and all(reproduzida(t) for t in tabs):
            n += len(r["testados"].split(" | "))
            ids.append(r["id"])
    return n, ids


def relatorio() -> str:
    reg = ler_registro()
    k = indicadores(reg)
    rep, rep_ids = reproduzidos(reg)
    pct = lambda a: f"{100 * a / k['numeros']:.0f}%".replace(".", ",")   # noqa: E731
    L = ["# Proveniência dos números do README", "",
         "<!-- Gerado por `python -m src.auditoria.proveniencia_readme`; não editar à mão. -->", "",
         "Registro: [`docs/proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv), uma entrada por linha do "
         "README com número (revisão 5, 22/12/2026). Definições no início de `src/auditoria/proveniencia_readme.py`.",
         "Os indicadores são **separados** e não se somam.", "",
         "| Indicador | Números | % |", "|---|---|---|",
         f"| Números no README (fora anos e marcadores) | {k['numeros']} em {k['linhas']} linhas | 100% |",
         f"| Proveniência identificada (ficha, tabela, chave, gerador, período) | {k['identificados']} | "
         f"{pct(k['identificados'])} |",
         f"| Pegos por teste automático (mutação) | {k['testados']} | {pct(k['testados'])} |",
         f"| Reproduzidos de ponta a ponta (microdado → tabela → README) | {rep} | {pct(rep)} |", "",
         f"Reproduzido de ponta a ponta = proveniência identificada, número pego por teste que o compara com a tabela, "
         f"e cada tabela da linha igual numa reprodução em clone limpo: a r25 (13–15/12/2026, main `{R25_BASE}`, roteiro "
         f"inteiro) ou a da revisão 6 (29–30/12/2026, `{R6_BASE}`, só os passos da manchete, T, E1, C, D e D1; "
         "[revisao6_reproducao](auditoria/revisao6_reproducao.md)); mesma máquina, tolerância 1e-9, e sem mudança no git "
         "desde então. Linhas: "
         f"{', '.join(rep_ids) or 'nenhuma'}. Um número só conta aqui se o "
         "registro o liga a uma tabela; os pendentes não entram, mesmo que a tabela deles tenha saído igual. "
         "Não é reprodução em outra máquina nem por outra pessoa.", "",
         "Pendente = origem não reconstruída nesta revisão; não quer dizer número errado, quer dizer que o registro "
         "ainda não aponta tabela, chave e gerador.", "",
         "| id | Situação | Números | Testados | Ficha | Tabela |", "|---|---|---|---|---|---|"]
    for r in reg:
        L.append(f"| {r['id']} | {r['situacao']} | {r['numeros']} | {r['testados'] or '—'} | {r['ficha'] or '—'} | "
                 f"{r['tabela'] or '—'} |")
    return "\n".join(L) + "\n"


def aplicar_readme(T, texto: str) -> None:
    """Troca o README visto pelo módulo de teste, com as formas derivadas. README_N (sem quebras de linha) é calculado na
    importação do módulo; até 24/12/2026 a mutação trocava só README, e os testes que leem README_N (D1, G1, FR3 e
    outros) nunca viam a mutação: esses números contavam como não testados."""
    T.README = texto
    T.README_N = " ".join(texto.split())


def mutacao() -> dict[int, dict[str, list[str]]]:
    """Linha → {número: [testes que reprovam quando um dígito dele muda no README]}. Lento (~4 min)."""
    sys.path.insert(0, str(RAIZ))
    import tests.test_readme_faseR as T
    orig = T.README
    fns = [(n, f) for n, f in inspect.getmembers(T, inspect.isfunction)
           if n.startswith("test") and not inspect.signature(f).parameters]
    por_linha = numeros_por_linha(orig)
    linhas = orig.split("\n")
    inicio = [0]
    for ln in linhas:
        inicio.append(inicio[-1] + len(ln) + 1)
    out: dict[int, dict[str, list[str]]] = {}
    m = _mascara(orig)
    for i, (_, nums) in por_linha.items():
        ln = linhas[i - 1]
        res = {}
        for x in _NUM.finditer(ln):
            s = x.group().rstrip(".")
            if s not in nums or m[inicio[i - 1] + x.start()]:
                continue
            pos = inicio[i - 1] + x.start() + len(s) - 1
            aplicar_readme(T, orig[:pos] + str((int(orig[pos]) + 1) % 10) + orig[pos + 1:])
            falhas = []
            for n, f in fns:
                try:
                    f()
                except Exception:  # noqa: BLE001 — qualquer reprovação conta
                    falhas.append(n)
            if falhas:
                res.setdefault(s, sorted(set(res.get(s, []) + falhas)))
        out[i] = res
    aplicar_readme(T, orig)
    return out


def main(argv: list[str]) -> int:
    if "--mutacao" in argv:
        reg = {r["trecho"]: r for r in ler_registro()}
        por_linha = numeros_por_linha()
        for i, res in mutacao().items():
            r = reg.get(por_linha[i][0])
            if r is not None:
                r["testados"] = " | ".join(n for n in por_linha[i][1] if n in res)
                r["teste"] = ";".join(sorted({f"tests/test_readme_faseR.py::{t}" for v in res.values() for t in v}))
        gravar_registro(list(reg.values()))
    RELATORIO.write_text(relatorio(), encoding="utf-8")
    e = problemas()
    print(f"{indicadores()} — {len(e)} problema(s)")
    for x in e[:20]:
        print("  ", x)
    return 1 if e else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
