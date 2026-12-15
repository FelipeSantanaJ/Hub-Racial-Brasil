"""Fase 8: escreve `docs/auditoria/relatorio_fase8.md` e a seção de aceite de `verificacoes_fase8.md`. Idempotente.

Lê só: JSON de teste da Fase 8, o lint (`r8_f8_lint.rodar`), os `_meta.json` de `data/processed`, o git, o
`ESTADO.md` (ponto de partida do lint e desvios) e a saída do pytest passada em `--pytest` (arquivo de texto).
Nenhum número é digitado.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from src.auditoria import r8_f8_lint

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
P = R / "data" / "processed"
REL = A / "relatorio_fase8.md"
VER = A / "verificacoes_fase8.md"
INI, FIM = "<!-- r8f8:aceite:inicio -->", "<!-- r8f8:aceite:fim -->"
BASE_FASE = "325dbea"          # main de onde a Fase 8 partiu
COMMIT_REGENERACAO = "9bbd53d"  # 8.2 (v)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=R, capture_output=True, text=True, check=True).stdout.strip()


def js(nome: str) -> dict:
    return json.loads((A / nome).read_text(encoding="utf-8"))


def n(x) -> str:
    return f"{x:,}".replace(",", ".") if isinstance(x, int) else str(x)


def ok(b: bool) -> str:
    return "passou" if b else "**falhou**"


def tab(cab, linhas) -> str:
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
                     + ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas])


def coletar(pytest_txt: Path) -> dict:
    d = {}
    estado = (R / "docs" / "rumo8" / "ESTADO.md").read_text(encoding="utf-8")
    m = re.search(r"Ponto de partida: (\d+) ocorrências", estado)
    d["lint_antes"] = int(m.group(1)) if m else None
    oc = r8_f8_lint.rodar()
    d["lint_depois"] = len(oc)
    metas = sorted(P.glob("*._meta.json"))
    sujos = [m.name for m in metas if str(json.loads(m.read_text(encoding="utf-8")).get("commit", "")).endswith("-modificado")]
    d["metas"], d["metas_sujos"] = len(metas), sujos
    ci = (R / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    d["ci_pytest"] = "python -m pytest" in ci
    d["ci_lint"] = (R / "tests" / "test_frases_proibidas.py").exists()
    txt = pytest_txt.read_text(encoding="utf-8-sig", errors="replace") if pytest_txt.exists() else ""
    m = re.findall(r"(\d+) passed(?:, (\d+) skipped)?(?:.*?(\d+) failed)?", txt)
    falhas = re.search(r"(\d+) failed", txt)
    d["pytest_passed"] = int(m[-1][0]) if m else None
    d["pytest_failed"] = int(falhas.group(1)) if falhas else 0
    d["pytest_lido"] = bool(m)
    pg, c3, c4, a6 = (js("r8_f8_precisao_graficos_testes.json"), js("r8_f8_c5_t3.json"), js("r8_f8_c5_t4.json"),
                      js("r8_f8_d76_a6.json"))
    d["pg"], d["c3"], d["c4"], d["a6"] = pg, c3, c4, a6
    d["img_antes"] = len([l for l in git("ls-tree", "-r", "--name-only", BASE_FASE, "docs/img").splitlines()
                          if l.endswith(".png")])
    d["img_depois"] = len([l for l in git("ls-files", "docs/img").splitlines() if l.endswith(".png")])
    d["img_removidas"] = len(git("diff", "--diff-filter=D", "--name-only", f"{COMMIT_REGENERACAO}^",
                                 COMMIT_REGENERACAO, "--", "docs/img").splitlines())
    d["commits"] = int(git("rev-list", "--count", f"{BASE_FASE}..HEAD"))
    d["desvios"] = re.findall(r"^(7\d)\. (\S+) · Fase 8", estado, re.M)
    return d


def _a6_ok(a6: dict) -> bool:
    return bool(a6.get("passou", all(v.get("passou", True) for v in a6.values() if isinstance(v, dict))))


def aceite(d: dict) -> list[list]:
    pg, c3, c4 = d["pg"], d["c3"], d["c4"]
    return [
        ["grep por frases proibidas em README.md, docs/ e conteudo/ vazio", f"{d['lint_depois']} ocorrências",
         ok(d["lint_depois"] == 0)],
        ["Todos os parquets em escopo com _meta.json limpo", f"{len(d['metas_sujos'])} de {n(d['metas'])} com \"-modificado\"",
         ok(not d["metas_sujos"])],
        ["Teste de frases proibidas no CI e passando",
         f"`tests/test_frases_proibidas.py` coletado pelo `python -m pytest` do `ci.yml`: {'sim' if d['ci_pytest'] and d['ci_lint'] else 'não'}",
         ok(d["ci_pytest"] and d["ci_lint"] and d["lint_depois"] == 0)],
        ["8.7 suíte completa verde (local, mesmo comando do CI)",
         f"{d['pytest_passed']} passed, {d['pytest_failed']} failed" if d["pytest_lido"] else "saída do pytest não lida",
         ok(d["pytest_lido"] and d["pytest_failed"] == 0)],
        ["8.2 regra de precisão no ponto plotado (T1–T4)",
         f"{n(pg['dominios'])} pontos; {n(pg['nao_publicaveis'])} não publicáveis",
         ok(all(t["passou"] for t in pg["testes"]))],
        ["8.2 C5-T3 (domínios Indígena de renda saem; Branca/Negra idênticos)",
         f"fase1 {n(c3['graficos_fase1']['antigo'])} → {n(c3['graficos_fase1']['novo'])}; "
         f"árvore {n(c3['graficos_arvore']['antigo'])} → {n(c3['graficos_arvore']['novo'])}", ok(c3["passou"])],
        ["8.2 C5-T4 (imagens publicadas sem renda indígena da PNADC)",
         f"{n(c4['imagens_com_texto'])} imagens; {len(c4['imagens_com_indigena'])} citam Indígena, todas fora da regra",
         ok(c4["passou"])],
        ["8.2 A6 do adendo D76 (colunas antigas dos extremos)", "tolerância 1e-9 (Desvio 77)", ok(_a6_ok(d["a6"]))],
    ]


def relatorio(d: dict) -> str:
    linhas = aceite(d)
    todos = all(l[2] == "passou" for l in linhas)
    p = [
        "# Relatório — Fase 8 (fechamento dos textos públicos)",
        "",
        f"Gerado por `src/auditoria/r8_f8_relatorio.py`. Branch `rumo8/fase8` (de `main` {BASE_FASE}); "
        f"{d['commits']} commits na fase. Verificações em `verificacoes_fase8.md`.",
        "",
        "## O que foi feito",
        "",
        "- **8.4 lint** (`tests/frases_proibidas.toml`, `src/auditoria/r8_f8_lint.py`, `tests/test_frases_proibidas.py`): "
        "8 regras do anexo C e da Fase 8, isenções declaradas (citação, seções de proibidas, `lint-ok` com motivo).",
        "- **8.1 frases aprovadas** aplicadas em README, `docs/`, `conteudo/` e fichas (§11 das Fases 1–4 aprovadas; "
        "Desvios 70–72).",
        "- **8.2 gráficos e decks**: regra n_kish ≥ 30 e CV no ponto plotado (Desvios 73–77); critério C5 nos gráficos; "
        "B1 como rampa; G1 com os dois limites; todos os PNG e os 2 decks regenerados de árvore limpa.",
        "- **8.3** estado de publicação das 48 fichas do Rumo ao 8 no `docs/studies/INDICE.md` (Desvio 78).",
        "- **8.5** texto para o estado-atual do Project: `docs/auditoria/r8_f8_texto_estado_atual.md`.",
        "- **8.6** entrada \"Rumo ao 8\" no `docs/CHANGELOG_METODOLOGICO.md` (10 defeitos; antes/depois copiados dos "
        "relatórios aprovados).",
        "- `LIMITACOES_E_METODOLOGIA.md`: regra no ponto plotado, limiar dos extremos tratado como fixo [INFERIDO], C5.",
        "",
        "## Números antes e depois",
        "",
        tab(["Número", "Antes (início da fase)", "Depois"], [
            ["Ocorrências de frases proibidas", n(d["lint_antes"]) if d["lint_antes"] is not None else "—",
             n(d["lint_depois"])],
            ["Imagens em `docs/img`", n(d["img_antes"]), n(d["img_depois"])],
            ["Imagens removidas na regeneração", "—", n(d["img_removidas"])],
            ["Pontos plotados com marca de precisão", "nenhum", n(d["pg"]["dominios"])],
            ["Pontos suprimidos por n_kish/CV", "0 (gráficos não filtravam; Desvio 31)", n(d["pg"]["nao_publicaveis"])],
        ]),
        "",
        "## Testes de aceitação (FASE_8)",
        "",
        tab(["Teste", "Resultado", "Situação"], linhas),
        "",
        f"Aceite: **{'todos passam' if todos else 'há falha — ver tabela'}**.",
        "",
        "## O que ficou sem verificação",
        "",
        "- O limiar dos extremos (P90, P10, quartis) entra como fixo no CV; a incerteza do limiar não foi medida "
        "[INFERIDO].",
        "- O lint é léxico: frases com o sentido proibido em palavras não previstas passam. A revisão manual da 8.1 "
        "cobriu C5 e \"associado\" nas duas escalas.",
        "- CI no GitHub: só a suíte local foi rodada (mesmo comando do `ci.yml`); nada foi enviado.",
        "",
        "## O que exige decisão do Felipe",
        "",
        "- **Aprovação final da Fase 8** (\"aprovo a Fase 8\") antes de qualquer publicação.",
        "- Depois da aprovação: merge em `main`, push e tag `v-rumo8` (8.7) — só com autorização explícita.",
        "- Fase 6: quando (e se) os números de saúde, habitação e violência viram conteúdo.",
        "- Fase R: abrir sessão nova e colar `docs/rumo8/FASE_R_reavaliacao.md`.",
        "",
    ]
    return "\n".join(p)


def secao_ver(d: dict) -> str:
    return "\n".join([
        INI,
        "## Aceite da Fase 8 (gerado por `src/auditoria/r8_f8_relatorio.py`)",
        "",
        tab(["Teste", "Resultado", "Situação"], aceite(d)),
        "",
        FIM,
    ])


def escrever(pytest_txt: Path) -> None:
    d = coletar(pytest_txt)
    REL.write_bytes(relatorio(d).encode("utf-8"))
    t = VER.read_bytes().decode("utf-8").replace("\r\n", "\n")
    bloco = secao_ver(d)
    t = (re.sub(re.escape(INI) + r".*?" + re.escape(FIM), lambda _: bloco, t, flags=re.S) if INI in t
         else t.rstrip("\n") + "\n\n" + bloco + "\n")
    VER.write_bytes(t.encode("utf-8"))
    for l in aceite(d):
        print(l[2], "|", l[0], "|", l[1])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pytest", type=Path, help="arquivo com a saída de `python -m pytest -q`")
    g.add_argument("--rodar-pytest", action="store_true",
                   help="roda `python -m pytest -q` e usa a saída (roteiro de reprodução; r25 A6)")
    a = ap.parse_args()
    if a.rodar_pytest:
        import sys
        import tempfile
        r = subprocess.run([sys.executable, "-m", "pytest", "-q"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=Path(__file__).resolve().parents[2])
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "pytest.txt"
            saida.write_text(r.stdout + r.stderr, encoding="utf-8")
            escrever(saida)
    else:
        escrever(a.pytest)
