"""Fase 8, tarefa 8.6: entrada "Rumo ao 8" no `docs/CHANGELOG_METODOLOGICO.md`. Idempotente.

Nenhum número é digitado aqui:
- as tabelas "antes e depois" são copiadas, sem edição, dos relatórios aprovados das Fases 1–4
  (`docs/auditoria/relatorio_fase<N>.md`) e a tabela do anexo C do relatório da Fase 2;
- os números da Fase 8 saem dos JSON de teste (`r8_f8_precisao_graficos_testes.json`, `r8_f8_c5_t3.json`,
  `r8_f8_c5_t4.json`) e do git (imagens removidas no commit da regeneração).
A entrada fica entre `<!-- r8f8:changelog:inicio/fim -->`, logo abaixo do cabeçalho do arquivo.
"""

import json
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
CHANGELOG = RAIZ / "docs" / "CHANGELOG_METODOLOGICO.md"
INI, FIM = "<!-- r8f8:changelog:inicio -->", "<!-- r8f8:changelog:fim -->"
COMMIT_REGENERACAO = "9bbd53d"  # 8.2 (v): todos os PNG e os 2 decks de árvore limpa

# Os 10 problemas do anexo A (consolidação de 31/10/2026), em rótulo curto, e onde a correção está.
DEFEITOS = [
    (1, "Data e forma da queda do hiato escolhidas, não estimadas; teste de quebra sobredimensionado", 1,
     "data estimada, forma = rampa em 2021; crítico simulado (R8.1.3)"),
    (2, "G1 contra a base 2012, sem a média pré-lei; EMD subestimado", 4,
     "contraste contra a média 2009–2011, EMD com EP realizado, retrodesign (R8.4.1)"),
    (3, "Regra do G1 assimétrica; M̄ não interpretável", 4,
     "critério C3 por identificação parcial, [Y1b, Y1c] sempre juntos; M̄ retirado; HonestDiD bloqueado por ambiente (R8.4.5)"),
    (4, "Decomposição num estimando diferente do da manchete", 3, "PPML e log-OLS lado a lado, escala dita (R8.3.1)"),
    (5, "Reclassificação racial sem limites", 2, "taxa de troca medida no painel e tabela de limites (R8.2.x)"),
    (6, "EP sem validação independente; CR1 incompleto", 1,
     "replicados do IBGE em 3 trimestres (R8.1.1); CR1 completo"),
    (7, "Mediadoras usadas como controles (Oster, Cinelli–Hazlett, E3 com INSE individual)", 3,
     "sensibilidade só com pré-tratamento; E3 com INSE da escola (R8.3.2, R8.3.3)"),
    (8, "Proveniência \"-modificado\", CI só sintético, filtros sem teste, Theil divergente", 1,
     "árvore limpa em todos os parquets; golden com microdado real; testes de ingestão; Theil documentado"),
    (9, "Células finas publicadas; renda indígena da PNADC sem explicação", "2, 3, 8",
     "regra n_kish ≥ 30 + CV (R8.3.8) aplicada também aos gráficos; critério C5: renda indígena só pelo Censo"),
    (10, "Critérios pré-registrados reinterpretados; especificações fora do FDR", "1, 3",
     "registro global de especificações e testes; I1 \"refutada pelo critério\" (R8.3.4)"),
]


def _secao(caminho: Path, titulo_re: str) -> str:
    """Primeira tabela markdown da seção cujo título casa com `titulo_re`."""
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(linhas) if re.match(r"^## " + titulo_re, l))
    tab = []
    for l in linhas[i + 1:]:
        if l.startswith("## "):
            break
        if l.startswith("|"):
            tab.append(l)
        elif tab:
            break
    if not tab:
        raise SystemExit(f"sem tabela em {caminho.name} / {titulo_re}")
    return "\n".join(tab)


def _isento(tabela: str, fase: int) -> str:
    """Só a tabela da Fase 1 precisa: a coluna Antes cita o degrau de 2022T1 (o lint acusa; as demais passam)."""
    motivo = (f"tabela antes/depois copiada do relatório aprovado da Fase {fase}; a coluna Antes cita o número antigo, "
              "corrigido na coluna Depois")
    return f"<!-- lint-ok-inicio: {motivo} -->\n{tabela}\n<!-- lint-ok-fim -->"


def _json(nome: str) -> dict:
    return json.loads((AUD / nome).read_text(encoding="utf-8"))


def _imagens_removidas() -> int:
    out = subprocess.run(["git", "diff", "--diff-filter=D", "--name-only", f"{COMMIT_REGENERACAO}^",
                          COMMIT_REGENERACAO, "--", "docs/img"], cwd=RAIZ, capture_output=True, text=True, check=True)
    return len([l for l in out.stdout.splitlines() if l.strip()])


def _n(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def entrada() -> str:
    pg, c3, c4 = _json("r8_f8_precisao_graficos_testes.json"), _json("r8_f8_c5_t3.json"), _json("r8_f8_c5_t4.json")
    for nome, d in (("precisão", {"passou": all(t["passou"] for t in pg["testes"])}), ("C5-T3", c3), ("C5-T4", c4)):
        if not d["passou"]:
            raise SystemExit(f"teste {nome} não passou; a entrada não é escrita")
    f1, arv = c3["graficos_fase1"], c3["graficos_arvore"]
    p = [
        INI,
        "## 25/11/2026 — Rumo ao 8 (Fases 0–8): defeitos corrigidos e números antes e depois (branch `rumo8/fase8`)",
        "",
        "Plano em `docs/rumo8/`; relatórios e verificações por fase em `docs/auditoria/relatorio_fase<N>.md` e "
        "`verificacoes_fase<N>.md`. Gerado por `src/auditoria/r8_f8_changelog.py`: as tabelas abaixo são cópia dos "
        "relatórios aprovados pelo Felipe; nenhum número foi digitado.",
        "",
        "### Os 10 defeitos da revisão externa (anexo A) e onde foram tratados",
        "",
        "| # | Defeito | Fase | Correção |",
        "|---|---|---|---|",
        *[f"| {n} | {d} | {f} | {c} |" for n, d, f, c in DEFEITOS],
        "",
        "### Fase 1 — inferência e engenharia",
        "",
        _isento(_secao(AUD / "relatorio_fase1.md", "Números antes e depois"), 1),
        "",
        "### Fase 2 — estimando, população e rivais da queda de 2021",
        "",
        "Critérios do anexo C:",
        "",
        _secao(AUD / "relatorio_fase2.md", r"⚠️ Critérios do anexo C"),
        "",
        _secao(AUD / "relatorio_fase2.md", "Números antes e depois"),
        "",
        "### Fase 3 — decomposição, mediadoras e escala",
        "",
        _secao(AUD / "relatorio_fase3.md", "Números antes e depois"),
        "",
        "### Fase 4 — desenho causal (G1)",
        "",
        _secao(AUD / "relatorio_fase4.md", "Números antes e depois"),
        "",
        "### Fases 5 e 6 — estudos novos",
        "",
        "Trilha educacional (EF1–EF8) e saúde, habitação e violência (SA0–SA3, HB0–HB3, VI0–VI2) não substituem "
        "números publicados; resultados em `relatorio_fase5.md` e `relatorio_fase6.md`. As fichas da Fase 6 não viram "
        "conteúdo até decisão do Felipe. Fase 7 bloqueada por dado (só dados públicos, decisão de 21/11/2026).",
        "",
        "### Fase 8 — gráficos e textos públicos",
        "",
        f"- Regra de precisão (n_kish ≥ 30 e CV) aplicada ao ponto plotado: {_n(pg['dominios'])} pontos registrados, "
        f"{_n(pg['nao_publicaveis'])} não publicáveis, suprimidos nos gráficos (testes T1–T4 passam).",
        f"- Critério C5 nos gráficos: domínios de renda indígena da PNADC saem (gráficos da Fase 1: {_n(f1['antigo'])} → "
        f"{_n(f1['novo'])}; árvore: {_n(arv['antigo'])} → {_n(arv['novo'])}); Branca e Negra idênticos. "
        f"{len(c4['imagens_com_indigena'])} imagens seguem citando Indígena, todas fora da renda da PNADC.",
        f"- {_imagens_removidas()} imagens removidas na regeneração de árvore limpa (`{COMMIT_REGENERACAO}`); B1 passa a "
        "mostrar a rampa (`onda2_b1_rampa_hiato.png`) e G1 os dois limites (`onda5_g1_limites.png`).",
        "- Textos públicos com as frases aprovadas na §11 das fichas; lint de frases proibidas no CI "
        "(`tests/test_frases_proibidas.py`, regras em `tests/frases_proibidas.toml`).",
        "- Estado de publicação das 48 fichas do Rumo ao 8 no `docs/studies/INDICE.md` (Desvio 78).",
        "",
        "---",
        "",
        FIM,
    ]
    return "\n".join(p)


def escrever() -> bool:
    b = CHANGELOG.read_bytes()
    nl = "\r\n" if b"\r\n" in b else "\n"
    t = b.decode("utf-8").replace("\r\n", "\n")
    bloco = entrada()
    if INI in t:
        novo = re.sub(re.escape(INI) + r".*?" + re.escape(FIM), lambda _: bloco, t, flags=re.S)
    else:
        i = t.index("\n---\n") + len("\n---\n")
        novo = t[:i] + "\n" + bloco + "\n" + t[i:]
    if novo == t:
        return False
    CHANGELOG.write_bytes(novo.replace("\n", nl).encode("utf-8"))
    return True


if __name__ == "__main__":
    print("CHANGELOG alterado:", escrever())
