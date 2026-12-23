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
"reproduzido em ambiente limpo a partir do microdado", é relatado à parte (hoje só o recorte da faseR_f2).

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
# Reproduzido do microdado em ambiente limpo (faseR_f2, 27/11/2026): só 2026T1–T2 das tabelas de agregacoes_pnadc.
REPRODUCAO_LIMPA = "faseR_f2: extrato 2026T1–T2 e 72 tabelas de agregacoes_pnadc (2e-13); nada além disso"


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


def relatorio() -> str:
    reg = ler_registro()
    k = indicadores(reg)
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
         f"| Reproduzidos do microdado em ambiente limpo | ver nota | — |", "",
         f"Reprodução limpa: {REPRODUCAO_LIMPA}. Nenhum número do README foi reproduzido de ponta a ponta em ambiente "
         "limpo.", "",
         "Pendente = origem não reconstruída nesta revisão; não quer dizer número errado, quer dizer que o registro "
         "ainda não aponta tabela, chave e gerador.", "",
         "| id | Situação | Números | Testados | Ficha | Tabela |", "|---|---|---|---|---|---|"]
    for r in reg:
        L.append(f"| {r['id']} | {r['situacao']} | {r['numeros']} | {r['testados'] or '—'} | {r['ficha'] or '—'} | "
                 f"{r['tabela'] or '—'} |")
    return "\n".join(L) + "\n"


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
            T.README = orig[:pos] + str((int(orig[pos]) + 1) % 10) + orig[pos + 1:]
            falhas = []
            for n, f in fns:
                try:
                    f()
                except Exception:  # noqa: BLE001 — qualquer reprovação conta
                    falhas.append(n)
            if falhas:
                res.setdefault(s, sorted(set(res.get(s, []) + falhas)))
        out[i] = res
    T.README = orig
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
