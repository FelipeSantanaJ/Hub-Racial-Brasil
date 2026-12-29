"""Seção "Saúde, moradia e violência" do README, gerada das fichas da Fase 6 (SA, HB, VI).

Decisão do Felipe em 24/12/2026 ("faça todos os estudos. siga suas sugestões"), sobre a tabela de escolha dos 11
estudos: os de qualidade do campo raça (SA0, HB0, VI0) entram como nota de método; SA1 só causas externas e o mapa por
UF (sem a razão de todas as causas no texto); SA2 pré-natal e mortalidade materna, sem mortalidade infantil; SA3, HB1,
HB2, HB3, VI1 e VI2 com as frases aprovadas.

Nenhum número é digitado aqui: cada frase é copiada da §11 da ficha (bloco `r8f6:<id>:s11`, gerado por
`r8_f6_fichas.py` a partir das tabelas `docs/auditoria/r8_f6_*.csv` e aprovado pelo Felipe em 20–21/11/2026). O texto
de ligação é meu e não tem número, salvo as contagens da validação independente (F3), lidas de
`docs/auditoria/fase6_f3.csv` (frase aprovada pelo Felipe em 24/12/2026). O README guarda a seção entre `<!-- fase6:inicio -->` e `<!-- fase6:fim -->`.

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


F3 = RAIZ / "docs" / "auditoria" / "fase6_f3.csv"


def contagens_f3() -> dict[str, int]:
    """Contagens da validação independente (F3), lidas de `fase6_f3.csv` (gerado por `fase6_f3_comparar`).

    Itens = linhas da comparação sem as segundas leituras (alvo `di*`, acrescentadas depois da comparação)."""
    import csv
    with F3.open(encoding="utf-8") as fh:
        r = [x for x in csv.DictReader(fh) if not x["alvo"].startswith("di")]
    fora = [x for x in r if x["veredito"] != "reproduz"]
    if {x["bloco"] for x in fora} - {"1"}:
        raise ValueError("F3: item fora da tolerância fora do bloco 1; revise o texto da seção")
    return {"itens": len(r), "reproduz": len(r) - len(fora), "fora": len(fora),
            "texto_igual": sum(x["texto"] == "igual" for x in r),
            "texto_diferente": sum(x["texto"] not in ("", "igual") for x in r)}


def secao() -> str:
    c = contagens_f3()
    if c["texto_diferente"]:
        raise ValueError("F3: texto do README diferente em algum número; revise o texto da seção")
    b = []
    b.append(_par(
        "Resultados da fase de saúde, habitação e violência (fichas SA, HB e VI), aprovada em 21/11/2026 e incluída "
        "neste texto em 24/12/2026 por decisão do autor. As frases são as aprovadas em cada ficha, copiadas por script "
        "(`src/auditoria/readme_fase6.py`); são descritivas ou de associação, nenhuma é causal. Estes números passaram, "
        "em 24/12/2026, por uma reprodução independente do código: um segundo cálculo, escrito só a partir das fichas "
        "e dos arquivos públicos originais, sem o código do Hub, chega aos mesmos valores em "
        f"{c['reproduz']} de {c['itens']} itens conferidos, e os {c['texto_igual']} números do texto que não são "
        "constantes saem iguais ([docs/auditoria/fase6_f3.md](docs/auditoria/fase6_f3.md)). "
        f"Os {c['fora']} itens de fora são do DATASUS e têm causa achada: a ficha não diz sobre qual universo a conta "
        "é feita. Nenhum deles muda o texto. A independência é de código, não de pessoa: o segundo cálculo foi feito na "
        "mesma máquina, pelo mesmo autor da fase, já conhecendo os números. Por isso ele não substitui o revisor humano "
        "nem a reprodução em outra máquina. Antes disso, os números já tinham sido recalculados por outro caminho na "
        "própria fase e, em parte, conferidos com o TabNet e o SIDRA."))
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
    # revisão 6 (m4): o % sem cor da VI1 e o da VI0 têm universos diferentes; (M8): quem informa a cor
    ign_vi1 = trecho_item("VI1", 1, r"([\d,]+%) dos homicídios não têm cor")
    ign_vi0 = trecho_item("VI0", 1, r"([\d,]+%) dos homicídios")
    b.append(_bullet(f"{frase('VI1', 1)} Esse {ign_vi1} conta só os homicídios com idade e sexo conhecidos, que entram "
                     f"na razão; o {ign_vi0} da VI0 conta todos. A cor no óbito é informada por terceiros (família, "
                     f"médico ou quem preenche a declaração) e a do Censo, usada no denominador, pelo morador; essa "
                     f"diferença pode mudar a razão, para mais ou para menos. {_f('VI1')}"))
    ign = trecho_item("VI1", 2, r"cor ignorada, ([\d,]+%)")
    b.append(_bullet(f"{frase('VI1', 2)} Sem cor registrada: {ign}. {frase('VI1', 3)} É descrição, não efeito da cor. "
                     f"{_f('VI1')}"))
    b.append(_bullet(f"{frase('VI1', 4)} {_f('VI1')}"))
    b.append(_bullet(f"{frase('VI2', 1)} Ressalva: {frase('VI2', 1, 1)}. {frase('VI2', 2)} A escolaridade no óbito "
                     f"também é informada por terceiros, e a do Censo, no denominador, pelo morador: se a dos jovens "
                     f"mortos for registrada mais baixa do que eles declarariam, a taxa dos níveis mais baixos fica "
                     f"maior e a dos mais altos, menor, não necessariamente na mesma medida nas duas raças. "
                     f"{frase('VI2', 3)} A parte que fica dentro de cada nível não é discriminação medida. {_f('VI2')}"))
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
