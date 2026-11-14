"""R8.3.8, passo 0 (mecânico, antes de mudar código): inventário das tabelas sujeitas à regra de
supressão. Entra toda tabela com coluna `publicavel*` e toda tabela de hiato por célula feita com
`pnadc_core.tabela_hiatos_significancia` (média de dois grupos raciais dentro de uma célula
geográfica/demográfica). Tabelas de modelo (regressão, decomposição, quantis por bootstrap) não
publicam média de célula e ficam de fora, com o motivo na coluna `fora_do_escopo`.

Saída: docs/auditoria/r8_f3_supressao_inventario.csv. Uso:
    .venv\\Scripts\\python.exe -m src.auditoria.r8_f3_supressao_inventario
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[2]
PROC = RAIZ / "data" / "processed"
SAIDA = RAIZ / "docs" / "auditoria" / "r8_f3_supressao_inventario.csv"
FONTES = sorted((RAIZ / "src" / "processing").glob("*.py"))

# hiatos por célula feitos com tabela_hiatos_significancia (nome do parquet ou prefixo)
HIATO_CELULA = re.compile(r"^(hiato_(?!racial\.|preta_parda\.|branca_indigena\.).+|habitacao_hiato_.+)\.parquet$")


def _gerador(nome: str) -> str:
    """Arquivo e função que gravam o parquet (busca textual do nome no código)."""
    base = nome.removesuffix(".parquet")
    if (base.startswith("hiato_") and base.endswith(("_todas", "_pretaparda"))
            and "historico" not in base and "regional" not in base):
        return "src/processing/agregacoes_pnadc.py:_gerar_hiato_multidimensional_para_escopo"
    for f in FONTES:
        if f.name.startswith(("graficos", "apresentacao")):  # consumidores, não geradores
            continue
        linhas = f.read_text(encoding="utf-8").splitlines()
        for i, ln in enumerate(linhas):
            if f'"{nome}"' in ln:
                fn = next((re.match(r"def (\w+)", linhas[j]).group(1) for j in range(i, -1, -1)
                           if linhas[j].startswith("def ")), "?")
                return f"{f.relative_to(RAIZ).as_posix()}:{fn}"
    return "?"


def main() -> None:
    linhas = []
    for f in sorted(PROC.glob("*.parquet")):
        cols = pq.read_schema(f).names
        pub = [c for c in cols if c.startswith("publicavel")]
        hiato = bool(HIATO_CELULA.match(f.name))
        if not pub and not hiato:
            continue
        inds = [c.removeprefix("publicavel_") for c in pub if c != "publicavel"]
        if hiato:
            publica = "hiato"
        elif f.name.startswith(("c123", "s03", "e1_", "h1_", "c5_")):
            publica = "nível e diferença"
        else:
            publica = "nível"
        linhas.append({"tabela": f.name, "gerador": _gerador(f.name), "n_linhas": pq.ParquetFile(f).metadata.num_rows,
                       "indicadores": ";".join(inds) or ("renda (hiato)" if hiato else "principal"),
                       "publica": publica, "tem_publicavel_hoje": bool(pub),
                       "tem_n_kish_hoje": any("kish" in c for c in cols)})
    df = pd.DataFrame(linhas).sort_values(["publica", "tabela"])
    df.to_csv(SAIDA, index=False, encoding="utf-8")
    print(df.groupby(["publica", "tem_publicavel_hoje"]).size().to_string())
    print(f"{len(df)} tabelas -> {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
