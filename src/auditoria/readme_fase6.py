"""Seção "Saúde, moradia e violência" do README, gerada das fichas da Fase 6 (SA, HB, VI).

Decisão do Felipe em 24/12/2026 ("faça todos os estudos. siga suas sugestões"), sobre a tabela de escolha dos 11
estudos: os de qualidade do campo raça (SA0, HB0, VI0) entram como nota de método; SA1 só causas externas e o mapa por
UF (sem a razão de todas as causas no texto); SA2 pré-natal e mortalidade materna, sem mortalidade infantil; SA3, HB1,
HB2, HB3, VI1 e VI2 com as frases aprovadas.

Nenhum número é digitado aqui: cada frase é copiada da §11 da ficha (bloco `r8f6:<id>:s11`, gerado por
`r8_f6_fichas.py` a partir das tabelas `docs/auditoria/r8_f6_*.csv` e aprovado pelo Felipe em 20–21/11/2026). O texto
de ligação é meu e não tem número. O README guarda a seção entre `<!-- fase6:inicio -->` e `<!-- fase6:fim -->`.

Uso: python -m src.auditoria.readme_fase6 [--checar]
"""
from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
README = RAIZ / "README.md"
INICIO, FIM = "<!-- fase6:inicio -->", "<!-- fase6:fim -->"
LARGURA = 118


def bloco_s11(ficha: str) -> str:
    t = (RAIZ / "docs" / "studies" / ficha / "ficha.md").read_text(encoding="utf-8")
    m = re.search(rf"<!-- r8f6:{ficha.lower()}:s11:inicio -->(.*?)<!-- r8f6:{ficha.lower()}:s11:fim -->", t, re.S)
    if not m:
        raise ValueError(f"{ficha}: bloco s11 não encontrado")
    return m.group(1)


def itens(ficha: str) -> list[str]:
    return re.split(r"\n(?=\d+\. )", bloco_s11(ficha))[1:]


def frase(ficha: str, item: int, q: int = 0) -> str:
    """q-ésima citação entre aspas do item (1-based) da §11, com espaços normalizados."""
    cit = re.findall(r'"([^"]*)"', itens(ficha)[item - 1], re.S)
    return " ".join(cit[q].split())


def sentenca(ficha: str, item: int, k: int, q: int = 0) -> str:
    """k-ésima sentença (0-based) de uma citação."""
    return re.split(r"(?<=\.) (?=[A-ZÁÉÍÓÚ0-9])", frase(ficha, item, q))[k]


def trecho_item(ficha: str, item: int, padrao: str) -> str:
    m = re.search(padrao, " ".join(itens(ficha)[item - 1].split()))
    if not m:
        raise ValueError(f"{ficha} item {item}: {padrao!r} não encontrado")
    return m.group(1)


def _f(fid: str) -> str:
    return f"[{fid}](docs/studies/{fid}/ficha.md)"


def _bullet(texto: str) -> str:
    return textwrap.fill(texto, LARGURA, initial_indent="- ", subsequent_indent="  ", break_long_words=False,
                         break_on_hyphens=False)


def _par(texto: str) -> str:
    return textwrap.fill(texto, LARGURA, break_long_words=False, break_on_hyphens=False)


def secao() -> str:
    b = []
    b.append(_par(
        "Resultados da fase de saúde, habitação e violência (fichas SA, HB e VI), aprovada em 21/11/2026 e incluída "
        "neste texto em 24/12/2026 por decisão do autor. As frases são as aprovadas em cada ficha, copiadas por script "
        "(`src/auditoria/readme_fase6.py`); são descritivas ou de associação, nenhuma é causal. Estes números ainda "
        "**não** passaram por reprodução independente: só pela verificação feita na própria "
        "fase, com os números recalculados por outro caminho e, em parte, conferidos com o TabNet e o SIDRA. As tabelas "
        "de onde saem foram refeitas a partir do microdado, iguais, na reprodução em clone limpo de dezembro (mesma "
        "máquina, mesmo código)."))
    b.append("")
    b.append("**Qualidade do campo raça (lida antes de qualquer resultado).**")
    b.append("")
    b.append(_bullet(f"{frase('SA0', 1)} {_f('SA0')}"))
    b.append(_bullet(f"{frase('SA0', 3)} {_f('SA0')}"))
    b.append(_bullet(f"{frase('HB0', 1)} {frase('HB0', 2)} {_f('HB0')}"))
    b.append(_bullet(f"{frase('VI0', 1)} {_f('VI0')}"))
    b.append("")
    b.append("**Saúde.**")
    b.append("")
    b.append(_bullet(f"{frase('SA1', 2)} Sem leitura de causa. {_f('SA1')}"))
    b.append(_bullet(f"{frase('SA1', 3)} É descrição, não efeito da região. {sentenca('SA1', 1, 1)} "
                     f"Por isso a razão de todas as causas no país fica só na ficha. {_f('SA1')}"))
    b.append(_bullet(f"{frase('SA2', 1)} É registro de consultas, não qualidade do pré-natal. {frase('SA2', 2)} "
                     f"{_f('SA2')}"))
    b.append(_bullet(f"{frase('SA2', 3)} A mortalidade infantil por raça não entra: a cor no óbito e no nascimento é "
                     f"informada por pessoas diferentes, sem ligação pública entre os registros. {_f('SA2')}"))
    b.append(_bullet(f"{frase('SA3', 1)} {frase('SA3', 2)} {frase('SA3', 3)} Escolaridade e renda aparecem só como "
                     f"associadas, nunca como explicação. {_f('SA3')}"))
    b.append("")
    b.append("**Moradia.**")
    b.append("")
    b.append(_bullet(f"{frase('HB1', 1)} {_f('HB1')}"))
    b.append(_bullet(f"{frase('HB2', 1)} {frase('HB2', 2)} Onde se mora também está ligado à raça; isso não separa "
                     f"o que é racial do que é regional. {frase('HB2', 4)} {_f('HB2')}"))
    b.append(_bullet(f"{frase('HB3', 1)} Valor declarado pelo morador. {frase('HB3', 2)} Lidas juntas, a precariedade "
                     f"e o valor falam do mesmo ativo: {frase('HB3', 3)}; não são duas desvantagens independentes. "
                     f"{_f('HB3')}"))
    b.append("")
    b.append("**Violência.**")
    b.append("")
    b.append(_bullet(f"{frase('VI1', 1)} {_f('VI1')}"))
    ign = trecho_item("VI1", 2, r"cor ignorada, ([\d,]+%)")
    b.append(_bullet(f"{frase('VI1', 2)} Sem cor registrada: {ign}. {frase('VI1', 3)} É descrição, não efeito da cor. "
                     f"{_f('VI1')}"))
    b.append(_bullet(f"{frase('VI1', 4)} {_f('VI1')}"))
    b.append(_bullet(f"{frase('VI2', 1)} Ressalva: {frase('VI2', 1, 1)}. {frase('VI2', 2)} {frase('VI2', 3)} A parte que "
                     f"fica dentro de cada nível não é discriminação medida. {_f('VI2')}"))
    return "\n".join(b)


def aplicar(texto: str) -> str:
    i, j = texto.index(INICIO), texto.index(FIM)
    return texto[: i + len(INICIO)] + "\n" + secao() + "\n" + texto[j:]


def main(argv: list[str]) -> int:
    atual = README.read_text(encoding="utf-8")
    novo = aplicar(atual)
    if "--checar" in argv:
        if novo != atual:
            print("README desatualizado: rode python -m src.auditoria.readme_fase6")
            return 1
        print("README em dia")
        return 0
    README.write_text(novo, encoding="utf-8")
    print("README atualizado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
