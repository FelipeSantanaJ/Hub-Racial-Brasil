"""Fase 6, F3 (validação independente da seção Saúde, moradia e violência): relatório em dia e regras do desenho.

O cálculo precisa dos `.dbc` do DATASUS, da API do SIDRA e dos zips do Censo 2022, da PNS 2019, da POF 2017-18 e da Visita 1 da PNADC (fora do CI); o teste confere o comparador e o relatório
versionados contra o CSV do cálculo, sem rodá-lo.
"""
import ast
import csv
from pathlib import Path

from src.auditoria import fase6_f3_comparar as C

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = ["src/auditoria/fase6_f3_dbc.py", "src/auditoria/fase6_f3_datasus.py", "src/auditoria/fase6_f3_censo.py",
           "src/auditoria/fase6_f3_pns.py", "src/auditoria/fase6_f3_pof.py",
           "src/auditoria/fase6_f3_visita1.py", "src/auditoria/fase6_f3_visita1_baixar.py"]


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


def test_bloco2_reproduz_e_entrada_conferida():
    linhas = list(csv.DictReader(open(C.SAIDA_CSV, encoding="utf-8")))
    b2 = [x for x in linhas if x["bloco"] == "2"]
    assert {x["estudo"] for x in b2} == {"HB0", "HB2", "VI2"}
    assert all(x["veredito"] == "reproduz" for x in b2)
    assert sum(x["texto"] == "igual" for x in b2) == 19
    calc = C._calc("censo")
    assert calc["censo zips de microdados com SHA-256 igual ao MANIFEST"] == "27 de 27"
    assert calc["agregados Parte 2 SHA-256 igual ao MANIFEST"] == "1"
    # numerador da VI2 vem do bloco 1 e tem de ser o total de óbitos válidos da VI2
    assert C._calc("datasus")["VI2 obitos 15-29 gravados para o bloco 2"] == "63499"


def test_bloco4_reproduz_e_entrada_conferida():
    linhas = list(csv.DictReader(open(C.SAIDA_CSV, encoding="utf-8")))
    b4 = [x for x in linhas if x["bloco"] == "4"]
    assert {x["estudo"] for x in b4} == {"SA3"}
    assert all(x["veredito"] == "reproduz" for x in b4)
    assert sum(x["texto"] == "igual" for x in b4) == 7
    calc = C._calc("pns")
    assert calc["PNS_2019_20220525.zip SHA-256 igual ao MANIFEST"] == "1"
    assert calc["Dicionario_e_input_20220530.zip SHA-256 igual ao MANIFEST"] == "1"
    assert (calc["SA3 A1 linhas validas"], calc["SA3 A2 linhas validas"]) == ("88531", "207845")   # §10 da SA3
    assert all(calc[f"SA3 {a} estratos de UPA unica"] == "0" for a in ("A1", "A2", "A3"))


def test_bloco5_reproduz_e_entrada_conferida():
    linhas = list(csv.DictReader(open(C.SAIDA_CSV, encoding="utf-8")))
    b5 = [x for x in linhas if x["bloco"] == "5"]
    assert {x["estudo"] for x in b5} == {"HB3"}
    assert all(x["veredito"] == "reproduz" for x in b5)
    assert sum(x["texto"] == "igual" for x in b5) == 2
    calc = C._calc("pof")
    assert all(calc[f"{n} SHA-256 igual ao MANIFEST"] == "1"
               for n in ("Dados_20230713.zip", "Documentacao_20230713.zip", "Programas_de_Leitura_20230713.zip"))
    # contagens da §10 da HB3
    assert (calc["POF domicilios"], calc["POF domicilios com mais de uma UC"]) == ("57920", "112")
    assert calc["POF domicilios com referencia Amarela"] == "301"
    assert calc["POF populacao B / N"] == "15310 / 23794"
    # leitura 13 (decisão do Felipe depois da parada): 1 estrato de UPA única com contribuição zero
    assert calc["POF estratos de UPA unica (contribuicao zero, leitura 13)"] == "1"


def test_bloco3_reproduz_e_entrada_conferida():
    linhas = list(csv.DictReader(open(C.SAIDA_CSV, encoding="utf-8")))
    b3 = [x for x in linhas if x["bloco"] == "3"]
    assert {x["estudo"] for x in b3} == {"HB0", "HB1"}
    assert all(x["veredito"] == "reproduz" for x in b3)
    assert sum(x["texto"] == "igual" for x in b3) == 3
    calc = C._calc("visita1")
    assert all(calc[f"visita1 {a} linhas = _resumo_extracao do Hub"] == "1" for a in C.ANOS_V1)
    reg = list(csv.DictReader(open(RAIZ / "docs/auditoria/fase6_f3_visita1_downloads.csv", encoding="utf-8")))
    assert sorted(int(r["ano"]) for r in reg if r["arquivo"].endswith(".zip")) == list(C.ANOS_V1)
    assert all(len(r["sha256"]) == 64 for r in reg)


def test_cobertura_completa_sem_outro_bloco():
    cob = C.cobertura(C.comparar())
    assert cob["outro_bloco"] == 0 and cob["faltam"] == []
