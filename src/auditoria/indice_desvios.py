"""Índice de desvios do plano (revisão independente de 17/12/2026, T8, achado 16).

Lê os registros onde os desvios foram decididos e gera `docs/DESVIOS.md` (uma linha por desvio):
  - Desvios 1–78: lista "Desvios do plano" do `docs/rumo8/ESTADO.md` ("N. data · fase · o quê · decisão do Felipe");
  - 79: item da Fase R do ESTADO; 80–85: tabela de `docs/auditoria/faseR2_r23.md` e aprovação na R2.3 (85 não
    aprovado); 86: seção "### Desvio 86" do ESTADO;
  - locais (IR1-1, IR2-3 …): §14 "Decisões do Felipe" das fichas IR.
Colunas: id, data, fase/estudo, resumo, decisão, fichas que citam, onde está registrado.

Uso: python -m src.auditoria.indice_desvios   (grava docs/DESVIOS.md; --checar só compara)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ESTADO = RAIZ / "docs" / "rumo8" / "ESTADO.md"
R23 = RAIZ / "docs" / "auditoria" / "faseR2_r23.md"
FICHAS = RAIZ / "docs" / "studies"
SAIDA = RAIZ / "docs" / "DESVIOS.md"
RESUMO_MAX = 160


def _curto(t: str, n: int = RESUMO_MAX) -> str:
    t = re.sub(r"\s+", " ", t.replace("|", "/")).strip()
    return t if len(t) <= n else t[: t.rfind(" ", 0, n)] + " …"


def _linhas(p: Path) -> list[str]:
    return p.read_text(encoding="utf-8").split("\n")


def _globais() -> list[dict]:
    L = _linhas(ESTADO)
    ini = L.index("## Desvios do plano")
    fim = next(i for i in range(ini + 1, len(L)) if L[i].startswith("## "))
    out = []
    for i in range(ini, fim):
        m = re.match(r"^(\d{1,3})\. (\d\d/\d\d/2026) · ([^·]+) · (.*)$", L[i])
        if not m:
            continue
        corpo = m.group(4)
        k = corpo.rfind("decisão do Felipe")
        dec = corpo[k + len("decisão do Felipe"):].lstrip(" :") if k >= 0 else ""
        pend = "_pendente_" in dec[:40]
        out.append({"id": m.group(1), "data": m.group(2), "fase": m.group(3).strip(),
                    "resumo": _curto((corpo[:k] if k >= 0 else corpo).replace("**", "")),
                    "decisao": "pendente (informativo)" if pend else _curto(dec, 140),
                    "onde": f"docs/rumo8/ESTADO.md:{i + 1}"})
    # 79: Fase R (proposto e decidido em itens do ESTADO)
    i79 = next(i for i, l in enumerate(L) if l.lstrip().startswith("- **Desvio 79:**"))
    d79 = next(i for i in range(i79, len(L)) if "Desvio 79 (a)" in L[i])
    out.append({"id": "79", "data": "27/11/2026", "fase": "Fase R (F2)",
                "resumo": _curto(L[i79].split("**Desvio 79:**", 1)[1]),
                "decisao": _curto(L[d79].split("Felipe:", 1)[1], 140), "onde": f"docs/rumo8/ESTADO.md:{i79 + 1}"})
    # 80–85: tabela da R2.3; aprovação de 80–84 (85 fica registrado)
    ap = next(i for i, l in enumerate(L) if "aprovo 80 a 84" in l)
    for j, l in enumerate(_linhas(R23)):
        m = re.match(r"^\| (8[0-5]) \| (.+?) \|", l)
        if m:
            n = m.group(1)
            out.append({"id": n, "data": "05/12/2026", "fase": "Roteiro 2 (R2.3)", "resumo": _curto(m.group(2).replace("**", "")),
                        "decisao": ('"aprovo 80 a 84, pode commitar a R2.3"' if n != "85"
                                    else "não aprovado (fica registrado)"),
                        "onde": f"docs/auditoria/faseR2_r23.md:{j + 1}; docs/rumo8/ESTADO.md:{ap + 1}"})
    # 86 em diante: seções "### Desvio N — título (data, ...)" não cobertas acima
    feitos = {d["id"] for d in out}
    for i, l in enumerate(L):
        m = re.match(r"^### Desvio (\d+) — (.+?) \((\d\d/\d\d/2026)", l)
        if m and m.group(1) not in feitos:
            dec = re.search(r'Decisão do Felipe \([^)]*\): ("[^"]+")', "\n".join(L[i:i + 6]))
            fase = re.search(r"^Fase: (.+?)\.?$", "\n".join(L[i:i + 6]), re.M)  # desde o Desvio 88; 86–87 sem a linha
            out.append({"id": m.group(1), "data": m.group(3), "fase": fase.group(1) if fase else "Revisão de 17/12/2026",
                        "resumo": _curto(m.group(2)), "decisao": dec.group(1) if dec else "ver seção",
                        "onde": f"docs/rumo8/ESTADO.md:{i + 1}"})
    return out


def _locais() -> list[dict]:
    out = []
    for p in sorted(FICHAS.glob("IR*/ficha.md")):
        L = _linhas(p)
        ini = next(i for i, l in enumerate(L) if l.startswith("## 14"))
        itens, atual = [], None                       # itens da §14: "- ..." com as linhas de continuação
        for i in range(ini + 1, len(L)):
            if L[i].startswith("- "):
                atual = [i, L[i][2:]]
                itens.append(atual)
            elif L[i].startswith("  ") and atual is not None:
                atual[1] += " " + L[i].strip()
        vistos = set()
        for i, txt in itens:
            for n in re.findall(rf"Desvios? ({p.parent.name}-\d)", txt) + re.findall(rf"e ({p.parent.name}-\d)", txt):
                if n in vistos:
                    continue
                vistos.add(n)
                aprov = re.search(r"aprovad[oa]s? em (\d\d/\d\d/2026)", txt)
                datas = re.findall(r"\d\d/\d\d/2026", txt)
                quote = re.search(r'"([^"]+)"', txt)
                k = txt.find(f"Desvio {n}") if f"Desvio {n}" in txt else txt.find(n)
                resto = txt[k + len(f"Desvio {n}"):]
                if ").**" in resto[:300]:                  # cabeçalho "(proposto em …; aprovado em …: "…").**"
                    resto = resto.split(").**", 1)[1]
                resto = re.sub(r"^\s*(e IR\d-\d\s*)?(\*\*)?\s*(\([a-z]\))?\s*[:.]?\s*", "", resto)
                out.append({"id": n, "data": aprov.group(1) if aprov else (datas[0] if datas else ""),
                            "fase": p.parent.name, "resumo": _curto(resto.replace("**", "")),
                            "decisao": f'"{quote.group(1)}"' if quote else "aprovado",
                            "onde": f"{p.relative_to(RAIZ).as_posix()}:{i + 1}"})
    return out


def _citacoes() -> dict[str, list[str]]:
    cit: dict[str, set[str]] = {}
    for p in sorted(FICHAS.glob("*/ficha.md")):
        t = p.read_text(encoding="utf-8")
        ids = set(re.findall(r"Desvios? (IR\d-\d|\d{1,3})\b", t))
        ids |= set(re.findall(r"\bIR\d-\d\b", t))
        for n in ids:
            cit.setdefault(n, set()).add(p.parent.name)
    return {k: sorted(v) for k, v in cit.items()}


def desvios() -> list[dict]:
    cit = _citacoes()
    g = sorted(_globais(), key=lambda d: int(d["id"]))
    loc = sorted(_locais(), key=lambda d: (d["id"].split("-")[0], int(d["id"].split("-")[1])))
    for d in g + loc:
        d["fichas"] = ", ".join(cit.get(d["id"], [])) or "—"
    return g + loc


def gerar() -> str:
    ds = desvios()
    linhas = ["# Índice de desvios do plano", "",
              "Gerado por `src/auditoria/indice_desvios.py` a partir do `docs/rumo8/ESTADO.md`, de "
              "`docs/auditoria/faseR2_r23.md` e da §14 das fichas IR (revisão de 17/12/2026, achado 16). Não editar à "
              "mão: o teste `tests/test_indice_desvios.py` confere que este arquivo é a saída do script.", "",
              f"Desvios numerados (1–{max(int(d['id']) for d in ds if d['id'].isdigit())}) valem para o projeto; os "
              "locais (IRk-n) valem só para a ficha do estudo. O resumo e a decisão estão cortados; o texto inteiro está "
              "em \"onde\".", "",
              "| Id | Data | Fase / estudo | Resumo | Decisão do Felipe | Fichas que citam | Onde |", "|---|---|---|---|---|---|---|"]
    for d in ds:
        linhas.append(f"| {d['id']} | {d['data']} | {d['fase']} | {d['resumo']} | {d['decisao']} | {d['fichas']} | "
                      f"`{d['onde']}` |")
    return "\n".join(linhas) + "\n"


def main() -> int:
    novo = gerar()
    if "--checar" in sys.argv:
        ok = SAIDA.exists() and SAIDA.read_text(encoding="utf-8") == novo
        print("DESVIOS.md em dia" if ok else "DESVIOS.md desatualizado: rode python -m src.auditoria.indice_desvios")
        return 0 if ok else 1
    SAIDA.write_text(novo, encoding="utf-8")
    print(f"{SAIDA.relative_to(RAIZ)}: {novo.count(chr(10)) - 8} desvios")
    return 0


if __name__ == "__main__":
    sys.exit(main())
