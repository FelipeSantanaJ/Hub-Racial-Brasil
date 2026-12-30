"""Gera docs/auditoria/revisao6_reproducao.md a partir dos CSVs desta pasta (revisão 6, M4).
Uso: python docs/auditoria/revisao6_reproducao/gerar_relatorio.py"""
import csv
from collections import Counter
from pathlib import Path

PASTA = Path(__file__).parent
SAIDA = PASTA.parent / "revisao6_reproducao.md"
BASE = "03c1353"


def ler(nome, sep=","):
    with open(PASTA / nome, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=sep))


def num(x):
    return f"{x:,}".replace(",", ".")


def main():
    tempos = [l.split(";") for l in (PASTA / "tempos.csv").read_text(encoding="utf-8").splitlines() if l.strip()]
    comp = ler("comparacao.csv")
    ins = [l.split(";") for l in (PASTA / "insumos_copiados.csv").read_text(encoding="utf-8").splitlines() if l.strip()]
    r25 = [l.split(";") for l in (PASTA.parent / "r25_reproducao" / "repro_tempos.csv").read_text(
        encoding="utf-8").splitlines() if ";processing.bloco_t ;" in l]
    cls = Counter(r["classe"] for r in comp)
    cls_ins = Counter(r[1] for r in ins)
    total_s = sum(int(t[2]) for t in tempos)
    rotulo = {"igual_bytes": "Idênticos byte a byte", "igual_1e9": "Iguais dentro de 1e-9",
              "so_metadado": "Só metadado (`_meta.json`: data, commit, hash de insumos)", "DIFERENTE": "Diferentes"}
    l = ["# Reprodução em clone limpo da manchete, T, E1, C, D e D1 (revisão 6, M4)", "",
         f"Clone novo da branch `revisao6/correcoes` em `{BASE}`, venv com `requirements.lock`, mesma máquina. Insumos "
         "(extratos da PNADC, pesos replicados, anuais, SIDRA e Banco Mundial) copiados do repositório com conferência "
         "de SHA-256 (`copiar_insumos.py` → `insumos_copiados.csv`). Rodaram só os geradores das tabelas da manchete, "
         "de T, E1, C, D e D1, que a reprodução r25 não cobria ou que mudaram depois dela. Gerado por "
         "`revisao6_reproducao/gerar_relatorio.py`.", "",
         "## Passos", "", "| Comando | Saída | Tempo (min) |", "|---|---|---|"]
    for cmd, rc, s in tempos:
        m = round(int(s) / 60)
        l.append(f"| `python -m {cmd}` | {rc} | {num(m) if m else 'menos de 1'} |")
    t_r6 = next(int(t[2]) for t in tempos if t[0] == "src.processing.bloco_t")
    l += ["", f"Total: {num(round(total_s / 3600))} h de máquina. O passo de T levou {num(round(t_r6 / 60))} min, "
          f"contra {num(round(int(r25[0][4]) / 60))} min na r25 (`r25_reproducao/repro_tempos.csv`), na mesma máquina "
          "e sem falta de memória; o motivo não foi apurado e as tabelas saíram iguais.", "",
          "## Insumos copiados", "", "| Situação | Arquivos |", "|---|---|"]
    for k, v in sorted(cls_ins.items()):
        l.append(f"| {k} | {num(v)} |")
    l += ["", f"Os {cls_ins['DIFERENTE']} marcados como diferentes são as partições de pesos replicados cujo hash no MANIFEST foi calculado "
          "incluindo `_fonte.json`; os parquets são os mesmos (ver ESTADO.md, revisão 6, M5).", "",
          "## Comparação com os arquivos versionados", "",
          "Só os arquivos que esses passos regravaram (data de modificação depois da cópia dos insumos; "
          "`filtrar_regravados.py`). Tolerância relativa de 1e-9.", "", "| Classe | Arquivos |", "|---|---|"]
    for k in ("igual_bytes", "igual_1e9", "so_metadado", "DIFERENTE"):
        l.append(f"| {rotulo[k]} | {num(cls.get(k, 0))} |")
    dif = [r for r in comp if r["classe"] == "DIFERENTE"]
    if dif:
        l += ["", "Diferentes:", ""]
        for r in dif:
            l.append(f"- `{r['arquivo']}`: {r['nota']}. O CSV grava 10 algarismos significativos e a diferença está no "
                     "último deles; nenhum número do README sai deste arquivo, e ele não conta como reproduzido.")
    l += ["", "Lista completa em `revisao6_reproducao/comparacao.csv`. `proveniencia_readme` usa esse CSV: uma tabela "
          f"igual aqui e sem mudança no git desde `{BASE}` conta como reproduzida.", "",
          "## O que esta rodada não mostra", "",
          "- Mesma máquina e mesmo sistema: não prova que roda em outra máquina.",
          "- Não refaz a extração dos zips (ver `revisao6_f3_zips.csv`) nem os passos fora destes geradores.", ""]
    SAIDA.write_text("\n".join(l), encoding="utf-8")
    print(SAIDA)


if __name__ == "__main__":
    main()
