"""Fase 6, F3 (validação independente da seção Saúde, moradia e violência): relatório em dia e regras do desenho.

O cálculo precisa dos `.dbc` do DATASUS e da API do SIDRA (fora do CI); o teste confere o comparador e o relatório
versionados contra o CSV do cálculo, sem rodá-lo.
"""
import ast
import csv
from pathlib import Path

from src.auditoria import fase6_f3_comparar as C

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = ["src/auditoria/fase6_f3_dbc.py", "src/auditoria/fase6_f3_datasus.py"]


def test_relatorio_em_dia():
    linhas = C.comparar()
    assert C.SAIDA_CSV.read_text(encoding="utf-8") == C.gravar_csv(linhas)
    assert C.SAIDA_MD.read_text(encoding="utf-8") == C.relatorio(linhas)


def test_scripts_independentes_sem_src_duckdb_statsmodels():
    for s in SCRIPTS:
        arv = ast.parse((RAIZ / s).read_text(encoding="utf-8"))
        mods = {a.name.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.Import) for a in n.names}
        mods |= {n.module.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.ImportFrom) and n.module}
        assert not mods & {"src", "duckdb", "statsmodels"}, (s, mods)


def test_bloco1_texto_do_readme_igual_e_divergencias_conhecidas():
    linhas = list(csv.DictReader(open(C.SAIDA_CSV, encoding="utf-8")))
    assert all(x["texto"] in ("igual", "") for x in linhas)
    fora = {x["item"] for x in linhas if x["veredito"] != "reproduz"}
    assert fora <= {"peso da intenção indeterminada 2022 (%)", "7+ consultas 2024, diferença bruta (p.p.)",
                    "7+ consultas 2015, diferença bruta (p.p.)"}, fora
    assert all(x["veredito"] == "reproduz" for x in linhas if x["tolerancia"] == "igual")   # regras
    assert all(x["veredito"] == "reproduz" for x in linhas if x["alvo"] == "diag")   # 2ªs leituras: causa achada


def test_bloco1_cobre_todos_os_numeros_das_linhas():
    assert C.cobertura(C.comparar())["faltam"] == []


def test_entrada_conferida():
    calc = C._calc("datasus")
    assert calc["sidra_iguais_ao_guardado"] == "1"
    for f, anos in (("sim", (2022, 2023, 2024)), ("sinasc", (2015, 2022, 2023, 2024))):
        for a in anos:
            assert calc[f"{f} {a} registros = _downloads"] == "1"
