"""Fase 8, tarefa 8.3: estado de publicação das fichas do Rumo ao 8 (Desvio 78 (a), 25/11/2026). Idempotente.

1. Registra na §14 de R8.1.1 e R8.2.11 a aprovação da §11 ("Aprovo as duas", 25/11/2026).
2. Alinha o campo "Estado de publicação" do cabeçalho das 49 fichas do Rumo ao 8 ao que o Felipe aprovou.
3. Escreve a seção "Rumo ao 8" do `docs/studies/INDICE.md` entre marcadores `<!-- r8f8:indice:inicio/fim -->`.

Regra: "Aprovado com ressalvas" só se a §14 da ficha registra aprovação do Felipe (o script falha se não registrar).
Os 46 estudos anteriores não mudam de estado (decisão do Desvio 78 (a)).
"""

import re
from pathlib import Path

from src.auditoria.r8_f8_decisoes import registrar

RAIZ = Path(__file__).resolve().parents[2]
ESTUDOS = RAIZ / "docs" / "studies"
INDICE = ESTUDOS / "INDICE.md"
INI, FIM = "<!-- r8f8:indice:inicio -->", "<!-- r8f8:indice:fim -->"
ANCORA = "O que já existe no Hub e a qual pergunta corresponde"

MSG_78 = '"Aprovo as duas" (25/11/2026, resposta à pergunta sobre a §11 de R8.1.1 e R8.2.11)'
DECISOES = {
    "R8.1.1": f"- 25/11/2026: {MSG_78} — §11 aprovada como redigida.",
    "R8.2.11": f"- 25/11/2026: {MSG_78} — §11 aprovada como redigida; a ficha segue exploratória (Desvio 23).",
}

PREFIXOS = ("R8.", "EF", "SA", "HB", "VI")
FASE = {"R8.1": 1, "R8.2": 2, "R8.3": 3, "R8.4": 4, "EF": 5, "SA": 6, "HB": 6, "VI": 6}
SEM_CONTEUDO = ("SA", "HB", "VI")  # Fase 6: "nada vira conteúdo" (21/11/2026); no README desde 24/12/2026
BLOQUEADAS = {
    "R8.4.9": "**Bloqueado (por poder)** — EMD pior caso 1,43 > 1 (§10)",
}
# R8.4.5 saiu de BLOQUEADAS na revisão 5 (24/12/2026): bloqueada em 14/11 (R não instalado, Desvio 32 (a)), foi
# implementada em Python na Fase R (F4) e a §10 e a §11 foram aprovadas em 28/11/2026 (§14 da ficha). O cabeçalho da
# ficha já dizia "Aprovado com ressalvas" desde então; o índice ficou com o estado antigo porque vinha daqui.
CABECALHOS = {
    "R8.4.5": "**Aprovado com ressalvas** (Fase R, F4; §10 e §11 aprovadas pelo Felipe em 28/11/2026; implementação "
              "em Python)",
}
RELACIONA = {"R8.4.6": ["G1"], "R8.4.7": ["G1"]}
NOTA_F6 = ("sem conteúdo de 21/11/2026 (aprovação da Fase 6: \"nada vira conteúdo\") a 24/12/2026, quando entrou no README, "
           "seção \"Saúde, moradia e violência\" (decisão do Felipe: \"faça todos os estudos. siga suas sugestões\"); "
           "SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); "
           "sem revisor humano")


def _fase(fid: str) -> int:
    return next(v for k, v in FASE.items() if fid.startswith(k))


def _ordem(fid: str):
    pre = next(p for p in ("R8.", "EF", "SA", "HB", "VI") if fid.startswith(p))
    num = tuple(int(x) for x in re.findall(r"\d+", fid[len(pre):] if pre != "R8." else fid[3:]))
    return (_fase(fid), PREFIXOS.index(pre), num)


def fichas() -> list[str]:
    ids = [d.name for d in ESTUDOS.iterdir() if (d / "ficha.md").exists() and d.name.startswith(PREFIXOS)]
    return sorted(ids, key=_ordem)


def _ler(fid: str) -> str:
    return (ESTUDOS / fid / "ficha.md").read_bytes().decode("utf-8")


def _aprovada(texto: str) -> bool:
    s14 = texto.split("\n## 14", 1)[1] if "\n## 14" in texto else ""
    return bool(re.search(r"aprov", s14, re.I))


def estado(fid: str, texto: str) -> tuple[str, str]:
    """(cabeçalho da ficha, célula do índice)."""
    if fid in BLOQUEADAS:
        cab = BLOQUEADAS[fid]
        return cab, cab.split(" — ")[0].replace("**", "")
    if not _aprovada(texto):
        raise SystemExit(f"{fid}: §14 sem aprovação do Felipe; não posso marcar 'Aprovado com ressalvas'")
    cab = CABECALHOS.get(fid, "**Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14)")
    idx = "Aprovado com ressalvas"
    if fid == "EF3":
        cab += "; fluxo individual por raça **Bloqueado (por dado)** (Desvio 38)"
        idx += "; fluxo individual Bloqueado (por dado)"
    if fid == "R8.2.11":
        cab += "; exploratória (Desvio 23)"
        idx += " (exploratória)"
    if fid.startswith(SEM_CONTEUDO):
        cab += f"; {NOTA_F6}"
        idx += " · no README (24/12/2026)"
    return cab, idx


def titulo(texto: str) -> str:
    m = re.search(r"^# .*?·\s*(.+)$", texto, re.M)
    return m.group(1).strip().replace("|", "\\|")


def relaciona(fid: str, texto: str) -> list[str]:
    if fid in RELACIONA:
        return RELACIONA[fid]
    m = re.search(r"^\| ID no plano \|(.+)$", texto, re.M)
    cands = re.findall(r"`([A-Z][A-Z0-9.]*)`", m.group(1)) if m else []
    return [c for c in dict.fromkeys(cands) if c != fid and (ESTUDOS / c / "ficha.md").exists()]


def atualizar_cabecalho(fid: str, cab: str) -> bool:
    p = ESTUDOS / fid / "ficha.md"
    t = _ler(fid)
    novo = re.sub(r"^(\| Estado de publicação \| ).+?( \|)\s*$", lambda m: m.group(1) + cab + m.group(2),
                  t, count=1, flags=re.M)
    if "\r\n" in t:
        novo = novo.replace("\r\n", "\n").replace("\n", "\r\n")
    if novo == t:
        return False
    p.write_bytes(novo.encode("utf-8"))
    return True


def secao(linhas: list[str]) -> str:
    cab = [
        INI,
        "## Rumo ao 8 (auditoria e estudos novos, 01–21/11/2026)",
        "",
        "Fichas pré-registradas no plano [`docs/rumo8/`](../rumo8/LEIA-ME.md). As `R8.*` refazem ou auditam estudos da "
        "tabela acima (coluna \"Relaciona-se a\"); o estado desses estudos não muda por elas — o que muda é o texto "
        "permitido, na §11 de cada ficha. EF = trilha educacional (Fase 5); SA, HB, VI = saúde, habitação e "
        f"violência (Fase 6): {NOTA_F6}.",
        "",
        "Gerado por `src/auditoria/r8_f8_status.py` (não editar à mão).",
        "",
        "| ID | Pergunta (resumo) | Fase | Estado | Ficha | Relaciona-se a |",
        "|---|---|---|---|---|---|",
    ]
    return "\n".join(cab + linhas + ["", FIM])


def escrever_indice(bloco: str) -> bool:
    b = INDICE.read_bytes()
    nl = "\r\n" if b"\r\n" in b else "\n"
    t = b.decode("utf-8").replace("\r\n", "\n")
    if INI in t:
        novo = re.sub(re.escape(INI) + r".*?" + re.escape(FIM), lambda _: bloco, t, flags=re.S)
    else:
        if ANCORA not in t:
            raise SystemExit("âncora do INDICE não encontrada")
        novo = t.replace(ANCORA, bloco + "\n\n" + ANCORA, 1)
    if novo == t:
        return False
    INDICE.write_bytes(novo.replace("\n", nl).encode("utf-8"))
    return True


def main() -> None:
    for fid, linha in DECISOES.items():
        print("§14", fid, registrar(fid, linha))
    linhas, n_cab = [], 0
    for fid in fichas():
        t = _ler(fid)
        cab, idx = estado(fid, t)
        n_cab += atualizar_cabecalho(fid, cab)
        rel = ", ".join(f"[{r}]({r}/ficha.md)" for r in relaciona(fid, t)) or "—"
        linhas.append(f"| {fid} | {titulo(t)} | {_fase(fid)} | {idx} | [{fid}/ficha.md]({fid}/ficha.md) | {rel} |")
    print("fichas:", len(linhas), "| cabeçalhos alterados:", n_cab, "| INDICE alterado:", escrever_indice(secao(linhas)))


if __name__ == "__main__":
    main()
