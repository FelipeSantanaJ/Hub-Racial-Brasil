"""Grafo de dependências do roteiro (revisão 5, item 7): insumos → passos → tabelas → auditoria → gráficos → decks → README.

**Método estático, aproximado.** Para cada passo de `src/reproduzir.py`, lê o código do módulo e procura citações
literais (nome do arquivo sem extensão) dos arquivos versionados em `data/processed` e `docs/`. Uma citação é
*gravação* quando está numa linha com chamada de escrita (`to_csv`, `to_parquet`, `salvar…`, `write_text`, `savefig`…)
ou numa variável atribuída ali e usada depois numa escrita; senão é *leitura*. Pastas e arquivos de `data/raw` são
procurados também nos módulos de `src` importados (os leitores de microdado ficam em bibliotecas). Nomes montados em
tempo de execução (f-strings, laços) não são vistos: esses arquivos aparecem como "gerador não identificado".
O grafo exato exige rodar o roteiro com `python -m src.reproduzir --executar --rastrear` (registra cada arquivo aberto).

A cobertura da reprodução vem da rodada r25 (13–15/12/2026, clone limpo, mesma máquina; `comparacao.csv`): a classe
de cada arquivo naquela rodada. Arquivos criados depois do r25 aparecem como "não comparado".

Saídas: `docs/proveniencia/grafo_dependencias.csv` (arestas) e `docs/REPRODUCAO_GRAFO.md` (camadas, cobertura,
pendências). Uso: python -m src.auditoria.grafo_dependencias
"""
from __future__ import annotations

import csv
import io
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from src import reproduzir as R

RAIZ = R.RAIZ
SAIDA_CSV = RAIZ / "docs" / "proveniencia" / "grafo_dependencias.csv"
SAIDA_MD = RAIZ / "docs" / "REPRODUCAO_GRAFO.md"
R25 = RAIZ / "docs" / "auditoria" / "r25_reproducao" / "comparacao.csv"
README = "README.md"

_ESCRITA = re.compile(r"to_csv|to_parquet|to_excel|ExcelWriter|salvar|gravar|escrever|write_text|write_bytes|savefig"
                      r"|\.save\(|json\.dump\(|open\([^)]*['\"][wa]b?['\"]")
_LEITURA = re.compile(r"read_csv|read_parquet|read_excel|read_text|read_bytes|json\.load\(|read_table|parquet_scan"
                      r"|read_parquet|open\([^)]*['\"]rb?['\"]")
_ATRIB = re.compile(r"^\s*([A-Za-z_]\w*)\s*(?::[^=]+)?=(?!=)")
_IMPORT = re.compile(r"^\s*(?:from\s+(src(?:\.\w+)+)\s+import\s+([\w, ]+)|import\s+(src(?:\.\w+)+))", re.M)
MIN_NOME = 5
EXT = (".parquet._meta.json", "._meta.json", ".parquet", ".csv.gz", ".csv", ".json", ".png", ".pptx", ".xlsx",
       ".md", ".txt", ".npz", ".gz", ".svg", ".html")
CAMADAS = ("insumo", "tabela", "auditoria", "grafico", "deck", "documento")
RASTRO = RAIZ / "docs" / "proveniencia" / "rastro_gravacoes.csv"
# Conferência manual (22/12/2026) de cada caso que o método estático aponta; (módulo, arquivo) → (veredito, motivo)
CONFERIDOS = {
    ("processing.graficos_fase1", "data/processed/precisao_graficos.parquet"): (
        "real", "modo padrão 'aplicar' lê o parquet (precisao_graficos.definir_modo); o roteiro não tem o passo "
        "'--modo registro' nem reroda os gráficos depois do precisao_graficos, fluxo descrito no docstring dele"),
    ("processing.graficos_arvore", "data/processed/precisao_graficos.parquet"): (
        "real", "mesmo caso do graficos_fase1"),
    ("processing.graficos_onda2", "docs/auditoria/r8_quebra_formas.csv"): (
        "real", "read_csv em graficos_onda2 (ajuste joinpoint da B1); o CSV é gravado por r8_quebra"),
    ("processing.graficos_onda5", "docs/auditoria/r8_f4_g1_contrastes.csv"): (
        "real", "read_csv em graficos_onda5 (figura do G1); o CSV é gravado por r8_f4_g1"),
    ("processing.graficos_fase1 --modo registro", "data/processed/precisao_graficos.parquet"): (
        "falso positivo", "no modo registro só anota os domínios; o parquet é lido no modo 'aplicar', que roda "
        "depois do precisao_graficos desde a reordenação de 23/12/2026"),
    ("processing.graficos_arvore --modo registro", "data/processed/precisao_graficos.parquet"): (
        "falso positivo", "mesmo caso do graficos_fase1 --modo registro"),
    ("auditoria.r8_f4_relatorio", "docs/CHANGELOG_METODOLOGICO.md"): (
        "falso positivo", "nome citado numa tabela de texto do relatório, não lido"),
    ("auditoria.r8_f6_relatorio", "docs/studies/INDICE.md"): (
        "falso positivo", "nome usado para conferir arquivos de um commit via git, não lido do disco"),
    ("processing.bloco_t", "data/processed/linhas_pobreza_ppc.parquet"): (
        "falso positivo", "bloco_t lê o parquet e o cita na proveniência; o gerador é ingestion.linhas_pobreza_ppc"),
}


def conferencia(passo: str, arquivo: str) -> tuple[str, str]:
    """Veredito manual de um caso: pelo rótulo completo do passo (módulo e argumentos) ou, senão, pelo módulo."""
    return CONFERIDOS.get((passo[4:], arquivo)) or CONFERIDOS.get((passo[4:].split()[0], arquivo)) or (
        "não conferido", "")


_CLASSES_R25 = {"igual_bytes": "igual byte a byte", "igual_1e9": "igual a 1e-9", "so_metadado": "só metadado",
                "DIFERENTE": "diferente"}


def _git_ls(*pref: str) -> list[str]:
    r = subprocess.run(["git", "ls-files", "--", *pref], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    return [l for l in r.stdout.splitlines() if l]


def _nome(caminho: str) -> str:
    n = caminho.rsplit("/", 1)[-1]
    for e in EXT:
        if n.endswith(e):
            return n[: -len(e)]
    return n.rsplit(".", 1)[0]


def camada(caminho: str) -> str:
    if caminho.startswith("data/raw"):
        return "insumo"
    if caminho.startswith("data/processed"):
        return "tabela"
    if caminho.endswith(".pptx"):
        return "deck"
    if caminho.startswith("docs/img") or caminho.endswith((".png", ".svg")):
        return "grafico"
    if caminho.endswith(".md") or caminho == README:
        return "documento"
    return "auditoria"


def artefatos() -> list[str]:
    """Arquivos versionados de data/processed e docs (sem os _meta.json, que acompanham a tabela)."""
    proprios = {f.relative_to(RAIZ).as_posix() for f in (SAIDA_CSV, SAIDA_MD, RASTRO)}
    return sorted(a for a in _git_ls("data/processed", "docs") if not a.endswith("_meta.json") and a not in proprios)


# Entradas de data/raw (não versionadas; a lista fica aqui para o grafo não depender da máquina). Conferidas contra o
# MANIFEST e o código pelo teste; `main` avisa se o disco tiver nomes fora dela.
INSUMOS_RAW = ("MANIFEST.md", "externos", "insumos_externos.csv", "pnad_anual", "pnadc_anual_v2", "pnadc_anual_visita1",
               "pnadc_anual_visita1_rep", "pnadc_extraido", "pnadc_extraido_v2", "pnadc_f5", "pnadc_pares_ef2",
               "pnadc_pares_h42", "pnadc_pares_r8211", "pnadc_pares_r824", "pnadc_pares_r835", "pnadc_zips.csv",
               "r8211_somas.npz")


def insumos() -> list[str]:
    return [f"data/raw/{n}" for n in sorted(INSUMOS_RAW)]


def insumos_fora_da_lista() -> list[str]:
    raw = RAIZ / "data" / "raw"
    return sorted(p.name for p in raw.iterdir() if p.name not in INSUMOS_RAW) if raw.exists() else []


def passos() -> list[tuple[int, int, R.Passo]]:
    out, i = [], 0
    for e in R.ETAPAS:
        for p in e.passos:
            i += 1
            out.append((i, e.numero, p))
    return out


def _fonte(modulo: str) -> Path:
    return RAIZ / "src" / (modulo.replace(".", "/") + ".py")


def _importados(modulo: str, vistos: set[str] | None = None) -> set[str]:
    """Fecho dos módulos de src importados (para achar leituras de data/raw feitas em bibliotecas)."""
    vistos = set() if vistos is None else vistos
    f = _fonte(modulo)
    if modulo in vistos or not f.exists():
        return vistos
    vistos.add(modulo)
    for m in _IMPORT.finditer(f.read_text(encoding="utf-8")):
        base = (m.group(1) or m.group(3))[4:]
        cands = [base] + ([f"{base}.{n.strip()}" for n in m.group(2).split(",")] if m.group(2) else [])
        for c in cands:
            if _fonte(c).exists():
                _importados(c, vistos)
    return vistos


def _indice_nomes(universo: list[str]) -> dict[str, list[str]]:
    idx = defaultdict(list)
    for a in universo:
        n = _nome(a)
        if len(n) >= MIN_NOME:
            idx[n].append(a)
    return idx


_TRIPLA = re.compile(r'(\"\"\"|\'\'\')[\s\S]*?\1')


def _so_codigo(texto: str) -> str:
    """Apaga strings de três aspas (docstrings, textos de relatório), comentários e textos de ajuda do argparse,
    mantendo a numeração das linhas: citação em texto não é leitura nem gravação."""
    t = _TRIPLA.sub(lambda m: "\n" * m.group(0).count("\n"), texto)
    return "\n".join("" if "help=" in l else re.sub(r"\s#\s.*$|^\s*#.*$", "", l) for l in t.splitlines())


def citacoes(texto: str, nomes: dict[str, list[str]]) -> dict[str, str]:
    """nome → 'grava' ou 'le', pelas linhas que o citam (nome ambíguo no universo é ignorado)."""
    linhas = _so_codigo(texto).splitlines()
    alt = "|".join(sorted(map(re.escape, nomes), key=len, reverse=True))
    # nome com extensão, ou entre aspas sozinho se tiver mais de uma palavra (nome de uma palavra só costuma ser coluna)
    pad = re.compile(r"(?<![\w])(" + alt + r")\.(?:parquet|csv|json|png|pptx|xlsx|md|txt|npz|gz|svg|html)\b"
                     r"|['\"](" + alt + r")['\"]")
    uso: dict[str, str] = {}
    for i, l in enumerate(linhas):
        achados = {a for a, _ in pad.findall(l) if a} | {b for _, b in pad.findall(l) if b and "_" in b}
        if not achados:
            continue
        janela = "\n".join(linhas[max(0, i - 3): i + 1])
        le = bool(_LEITURA.search(l)) and not _ESCRITA.search(l)
        grava = not le and bool(_ESCRITA.search(janela))
        m = _ATRIB.match(l)
        if not grava and not le and m:
            var = re.compile(rf"(?<![\w.]){re.escape(m.group(1))}(?![\w])")
            grava = any(var.search(x) and _ESCRITA.search(x) for j, x in enumerate(linhas) if j != i)
        for n in achados:
            if len(nomes[n]) == 1:
                uso[n] = "grava" if grava or uso.get(n) == "grava" else "le"
    return uso


def arestas() -> list[dict]:
    univ = artefatos()
    nomes = _indice_nomes(univ)
    nomes_raw = {p.rsplit("/", 1)[-1]: p for p in insumos()}
    pad_raw = re.compile(r"(?<![\w])(" + "|".join(map(re.escape, sorted(nomes_raw, key=len, reverse=True)))
                         + r")(?![\w])") if nomes_raw else None
    out = []
    for i, et, p in passos():
        f = _fonte(p.modulo)
        if not f.exists():
            continue
        passo = f"{i:03d} {p.modulo}{' ' + ' '.join(p.args) if p.args else ''}"
        for n, modo in sorted(citacoes(f.read_text(encoding="utf-8"), nomes).items()):
            a = nomes[n][0]
            ori, des = (passo, a) if modo == "grava" else (a, passo)
            out.append({"origem": ori, "destino": des, "tipo": modo, "etapa": et, "metodo": "estatico"})
        if pad_raw:
            vistos = set()
            for mod in sorted(_importados(p.modulo)):
                for r in set(pad_raw.findall(_fonte(mod).read_text(encoding="utf-8"))):
                    if r not in vistos:
                        vistos.add(r)
                        via = "" if mod == p.modulo else f" (via {mod})"
                        out.append({"origem": nomes_raw[r], "destino": passo, "tipo": "le" + via, "etapa": et,
                                    "metodo": "estatico"})
    if RASTRO.exists():  # gravações medidas numa rodada com --rastrear substituem as estimadas
        rastro = list(csv.DictReader(io.StringIO(RASTRO.read_text(encoding="utf-8"))))
        medidos = {r["passo"] for r in rastro}
        out = [e for e in out if not (e["tipo"] == "grava" and e["origem"] in medidos)]
        out += [{"origem": r["passo"], "destino": r["arquivo"], "tipo": "grava", "etapa": r["etapa"],
                 "metodo": "rastro"} for r in rastro if r["evento"] != "removido"]
    # README → tabelas: o registro de proveniência (coluna tabela) e as citações diretas
    for t in _tabelas_do_readme(univ):
        out.append({"origem": t, "destino": README, "tipo": "citada", "etapa": "", "metodo": "registro/texto"})
    return out


def _tabelas_do_readme(univ: list[str]) -> list[str]:
    s = set()
    reg = RAIZ / "docs" / "proveniencia" / "numeros_readme.csv"
    if reg.exists():
        for l in csv.DictReader(io.StringIO(reg.read_text(encoding="utf-8"))):
            s |= {t.strip() for t in (l.get("tabela") or "").split(";") if t.strip()}
    txt = (RAIZ / README).read_text(encoding="utf-8")
    s |= {f"data/processed/{n}.parquet" for n in re.findall(r"([a-z0-9_]+)\.parquet", txt)}
    s |= {a for a in univ if a.startswith("docs/") and not a.endswith(".md") and a in txt}
    return sorted(a for a in s if a in set(univ))


def classes_r25() -> dict[str, str]:
    if not R25.exists():
        return {}
    return {l["arquivo"]: _CLASSES_R25.get(l["classe"], l["classe"])
            for l in csv.DictReader(io.StringIO(R25.read_text(encoding="utf-8")))}


def resumo(ar: list[dict]) -> dict:
    univ = artefatos()
    idx = {a: i for i, a in enumerate(univ)}
    geradores = defaultdict(set)
    leitores = defaultdict(set)
    for e in ar:
        if e["tipo"] == "grava":
            geradores[e["destino"]].add(e["origem"])
        elif e["metodo"] == "estatico" and e["origem"] in idx:
            leitores[e["origem"]].add(e["destino"])
    ordem = []  # passo lê arquivo que só um passo posterior grava (estático)
    for a, ls in leitores.items():
        if geradores.get(a):
            prim = min(int(g[:3]) for g in geradores[a])
            ordem += [(l, a, min(geradores[a])) for l in sorted(ls) if int(l[:3]) < prim]
    c25 = classes_r25()
    cob = defaultdict(Counter)
    for a in univ:
        cob[camada(a)][c25.get(a, "não comparado")] += 1
    readme = _tabelas_do_readme(univ)
    return {"n_artefatos": len(univ), "n_passos": len(passos()), "geradores": geradores,
            "sem_gerador": [a for a in univ if a not in geradores],
            "varios_geradores": {a: g for a, g in geradores.items()
                                 if len({x[4:].split()[0] for x in g
                                         if CONFERIDOS.get((x[4:].split()[0], a), ("",))[0] != "falso positivo"}) > 1},
            "varios_geradores_brutos": {a: g for a, g in geradores.items() if len({x[4:].split()[0] for x in g}) > 1},
            "ordem": sorted(ordem), "cobertura": cob, "readme": readme,
            "readme_r25": Counter(c25.get(a, "não comparado") for a in readme),
            "passos_sem_saida": [f"{i:03d} {p.modulo}" for i, _, p in passos()
                                 if not any(e["origem"].startswith(f"{i:03d} ") and e["tipo"] == "grava" for e in ar)]}


def _csv(ar: list[dict]) -> str:
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=["origem", "destino", "tipo", "etapa", "metodo"], lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(ar, key=lambda e: (e["origem"], e["destino"], e["tipo"])))
    return b.getvalue()


def relatorio(ar: list[dict]) -> str:
    s = resumo(ar)
    cats = ["igual byte a byte", "igual a 1e-9", "só metadado", "diferente", "não comparado"]
    fluxo = Counter()
    camada_passo = {}
    for e in ar:
        if e["metodo"] != "estatico":
            continue
        if e["tipo"] == "grava":
            camada_passo.setdefault(e["origem"], Counter())[camada(e["destino"])] += 1
    for e in ar:
        if e["metodo"] != "estatico" or e["tipo"] == "grava":
            continue
        dest = camada_passo.get(e["destino"])
        if dest:
            fluxo[(camada(e["origem"]), dest.most_common(1)[0][0])] += 1
    L = ["# Grafo de dependências e cobertura da reprodução",
         "",
         "*Gerado por `python -m src.auditoria.grafo_dependencias`; não editar à mão. Revisão 5, item 7.*",
         "",
         "**Como foi feito.** Leitura estática do código de cada passo de `src/reproduzir.py`: citações literais de "
         "arquivos versionados, classificadas em gravação ou leitura pela linha onde aparecem. É uma aproximação: nomes "
         "montados em tempo de execução não são vistos, e uma citação pode ser classificada errado. As gravações exatas "
         "saem de uma rodada com `python -m src.reproduzir --executar --rastrear` (compara data e tamanho dos arquivos "
         "antes e depois de cada passo; grava `docs/proveniencia/rastro_gravacoes.csv`, que este script usa no lugar "
         "das gravações estimadas). Essa rodada ainda não foi feita. As leituras continuam estimadas: leituras de "
         "parquet em C++ (pyarrow, DuckDB) não passam pelo Python e não seriam vistas por um rastreador simples. A cobertura é a da "
         "rodada r25 (13–15/12/2026, clone limpo, mesma máquina; [r25_reproducao](auditoria/r25_reproducao.md)); "
         "arquivos posteriores a ela aparecem como não comparados.",
         "",
         f"Passos no roteiro: {s['n_passos']}. Arquivos versionados em `data/processed` e `docs/` (sem `_meta.json`): "
         f"{s['n_artefatos']}. Arestas: {len(ar)} (arquivo de arestas: "
         "[proveniencia/grafo_dependencias.csv](proveniencia/grafo_dependencias.csv)).",
         "",
         "## Camadas",
         "",
         "Fluxo entre camadas: número de leituras de arquivos de uma camada por passos cuja saída principal está na "
         "outra (estático).",
         "",
         "```mermaid",
         "flowchart LR"]
    for (a, b), n in sorted(fluxo.items(), key=lambda x: (CAMADAS.index(x[0][0]), CAMADAS.index(x[0][1]))):
        L.append(f"  {a} -->|{n}| {b}")
    L += ["  tabela -.->|citadas| README", "```", "",
          "## Cobertura da reprodução por camada (rodada r25)", "",
          "| Camada | " + " | ".join(cats) + " | Total |", "|---|" + "---:|" * (len(cats) + 1)]
    for c in CAMADAS[1:]:
        k = s["cobertura"].get(c, Counter())
        L.append(f"| {c} | " + " | ".join(str(k.get(x, 0)) for x in cats) + f" | {sum(k.values())} |")
    tot = sum((s["cobertura"][c] for c in s["cobertura"]), Counter())
    L.append("| **total** | " + " | ".join(str(tot.get(x, 0)) for x in cats) + f" | {sum(tot.values())} |")
    rr = s["readme_r25"]
    L += ["", "Insumos (`data/raw`) não são versionados: o r25 conferiu-os pelo SHA-256 do MANIFEST, não por esta "
          "tabela. \"Só metadado\" quer dizer que o conteúdo é igual e só mudou o `_meta.json` (data, commit, hash). "
          "\"Diferente\" está explicado arquivo a arquivo no r25 (achados A1 e A2, corrigidos depois na main); esta "
          "tabela não diz que as diferenças continuam.",
          "",
          f"**Arquivos citados no README** (registro de proveniência e caminhos no texto): {len(s['readme'])}; no r25: "
          + "; ".join(f"{x} {rr.get(x, 0)}" for x in cats) + ".",
          "",
          "## Pendências que o grafo mostra",
          "",
          f"- **Arquivos sem gerador identificado no código** (nome montado em tempo de execução, documento escrito à "
          f"mão ou gerador fora do roteiro): {len(s['sem_gerador'])} de {s['n_artefatos']}; por camada: "
          + ", ".join(f"{c} {n}" for c, n in sorted(Counter(camada(a) for a in s['sem_gerador']).items())) + ".",
          f"- **Arquivos com mais de um módulo gerador** (o último a rodar vence): {len(s['varios_geradores'])}.",
          f"- **Passos sem gravação identificada**: {len(s['passos_sem_saida'])} de {s['n_passos']} (conferências, "
          "ingestão para `data/raw`, ou saída com nome montado).",
          f"- **Leitura antes da geração** (passo lê arquivo que, pelo código, só um passo posterior grava): "
          f"{len(s['ordem'])}, dos quais {sum(conferencia(l, a)[0] == 'real' for l, a, _ in s['ordem'])} "
          "confirmados na conferência manual. Num caso real, o passo lê a versão versionada do arquivo, não a que o "
          "roteiro vai regerar: uma rodada do zero só fica consistente se o arquivo não mudar. O r25 não teria visto "
          "isso, porque partiu de um clone com os arquivos versionados.", ""]
    if s["ordem"]:
        L += ["| Passo que lê | Arquivo | Primeiro gerador | Conferência manual |", "|---|---|---|---|"]
        for l, a, g in s["ordem"]:
            v, mot = conferencia(l, a)
            L.append(f"| {l} | `{a}` | {g} | **{v}**{': ' + mot if mot else ''} |")
        L.append("")
    if s["varios_geradores"]:
        L += ["### Arquivos com mais de um gerador", "", "| Arquivo | Passos |", "|---|---|"]
        L += [f"| `{a}` | {'; '.join(sorted(g))} |" for a, g in sorted(s["varios_geradores"].items())]
    fp = sorted(set(s["varios_geradores_brutos"]) - set(s["varios_geradores"]))
    if fp:
        L += ["", "Apontados com mais de um gerador e descartados na conferência manual: "
              + "; ".join(f"`{a}` ({CONFERIDOS[(m, a)][1]})" for a in fp
                          for m in {x[4:].split()[0] for x in s["varios_geradores_brutos"][a]} if (m, a) in CONFERIDOS)
              + "."]
        L.append("")
    return "\n".join(L)


def main() -> int:
    ar = arestas()
    SAIDA_CSV.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_CSV.write_text(_csv(ar), encoding="utf-8", newline="\n")
    SAIDA_MD.write_text(relatorio(ar) + "\n", encoding="utf-8", newline="\n")
    s = resumo(ar)
    print(f"{s['n_passos']} passos, {s['n_artefatos']} arquivos, {len(ar)} arestas; sem gerador "
          f"{len(s['sem_gerador'])}; vários geradores {len(s['varios_geradores'])}; leitura antes da geração "
          f"{len(s['ordem'])}")
    if insumos_fora_da_lista():
        print("AVISO: data/raw tem entradas fora de INSUMOS_RAW:", ", ".join(insumos_fora_da_lista()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
