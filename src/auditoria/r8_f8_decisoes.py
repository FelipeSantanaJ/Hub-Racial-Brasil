"""Registra na §14 das fichas as decisões do Felipe de 21/11/2026 (Fase 8, Desvios 70 e 71). Idempotente."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MSG = '"Desvio 70: a; 71: b; 72: a"'
D70 = f"- 21/11/2026: {MSG} — Desvio 70 (a): {{oque}} aprovada como redigida (Fase 8 aplica nos textos públicos)."
TEXTOS = {
    **{f"R8.3.{i}": "§11" for i in range(1, 9)},
    **{f"R8.4.{i}": "§11" for i in (1, 4, 6, 7, 9)},
    "D1": "proposta do adendo 10B", "D8": "proposta do adendo 10B", "E3": "proposta do adendo 10B",
    "I1": "proposta do adendo 10B", "G1": "proposta do adendo 10c (nova §11)", "G4": "proposta do adendo 10b",
}
EXTRA = {
    "E6": f"- 21/11/2026: {MSG} — Desvio 71 (b): o README deixa de citar \"em Medicina são 32%\" (a palavra-chave pega "
          "Biomedicina) e passa a citar a razão negros ÷ brancos em Medicina pela CINE 0912 do EF6 (0,50); o E6 não é "
          "recalculado.",
    "EF6": f"- 21/11/2026: {MSG} — a §11 do G1 foi aprovada (Desvio 70 (a)); o Desvio 51 (a) deixa de ser necessário, "
           "mas a frase do EF6 (saída C do C3) não muda: ela já é compatível com a §11 aprovada.",
}


def registrar(ficha: str, linha: str) -> bool:
    p = RAIZ / "docs" / "studies" / ficha / "ficha.md"
    b = p.read_bytes()
    nl = "\r\n" if b"\r\n" in b else "\n"
    t = b.decode("utf-8")
    if linha in t:
        return False
    if "\n## 14" not in t:
        t = t.rstrip("\r\n") + nl + nl + "## 14. Decisões do Felipe" + nl
    t = t.rstrip("\r\n") + nl + linha + nl
    p.write_bytes(t.encode("utf-8"))
    return True


if __name__ == "__main__":
    for f, oque in TEXTOS.items():
        print(f, registrar(f, D70.format(oque=oque)))
    for f, linha in EXTRA.items():
        print(f, registrar(f, linha))
