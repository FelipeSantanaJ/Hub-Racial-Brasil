"""R8.3.8: regenera, com árvore limpa, só as tabelas do inventário
(`docs/auditoria/r8_f3_supressao_inventario.csv`) depois da troca da regra de supressão.

Uso (da raiz, com PYTHONUTF8=1):
    .venv\\Scripts\\python.exe -m src.auditoria.r8_f3_regenera_supressao
"""
from __future__ import annotations

import subprocess
import sys

import duckdb

from src.processing import agregacoes_pnadc as ag

GERADORES_PNADC = [
    "gerar_renda", "gerar_escolaridade", "gerar_renda_por_escolaridade", "gerar_renda_por_geracao",
    "gerar_renda_completa", "gerar_renda_completa_geracao", "gerar_renda_multidimensional_faixa",
    "gerar_renda_multidimensional_geracao", "gerar_ocupacao", "gerar_informalidade", "gerar_horas_trabalhadas",
    "gerar_alfabetizacao", "gerar_desalento_subutilizacao", "gerar_sobrequalificacao",
    "gerar_desocupacao_por_escolaridade", "gerar_faixas_salario_minimo",
    "gerar_hiatos_multidimensionais", "gerar_hiatos_arvore", "gerar_hiatos_historicos_por_categoria",
    "gerar_hiato_por_geracao", "gerar_hiato_regional", "gerar_hiato_regional_indigena",
    "gerar_hiato_regional_preta_parda", "gerar_hiato_setor_publico_privado", "gerar_hiato_capital_interior",
    "gerar_hiato_formal_informal",
]
BLOCOS = [
    ["src.processing.bloco_c", "--so", "c123", "c5"],
    ["src.processing.bloco_eh", "--so", "e1", "h1"],
    ["src.processing.bloco_s", "--so", "s03"],
    ["src.processing.bloco_t", "--so", "t4"],
    ["src.processing.agregacoes_habitacao"],
]


def main() -> None:
    sujo = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True).stdout
    if sujo.strip():
        sys.exit("árvore com modificações: commite antes de regenerar (regra 13)")
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    con.execute(ag.CRIAR_BASE)
    for nome in GERADORES_PNADC:
        getattr(ag, nome)(con)
    con.close()
    for cmd in BLOCOS:
        print(">>", " ".join(cmd), flush=True)
        subprocess.run([sys.executable, "-m", *cmd], check=True)


if __name__ == "__main__":
    main()
