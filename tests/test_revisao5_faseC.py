"""Revisão 5, Fase C: o relatório bate com os CSV e o segundo cálculo do G1 não usa código do Hub."""
import ast
import subprocess
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
AUD = RAIZ / "docs" / "auditoria"


def test_relatorio_em_dia_com_os_csv():
    r = subprocess.run([sys.executable, "-X", "utf8", "-m", "src.auditoria.revisao5_faseC_comparar", "--checar"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr


def test_calculo_independente_nao_importa_src_nem_duckdb():
    arv = ast.parse((RAIZ / "src" / "auditoria" / "revisao5_faseC_g1.py").read_text(encoding="utf-8"))
    mods = {a.name.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.Import) for a in n.names}
    mods |= {n.module.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.ImportFrom) and n.module}
    assert not mods & {"src", "duckdb", "statsmodels"}, mods


def test_g1_painel_e_regra_c3_reproduzem():
    df = pd.read_csv(AUD / "revisao5_faseC.csv")
    g = df[(df.estudo == "G1") & df.alvo.isin(["G1-1", "G1-3", "G1-4", "G1-5", "G1-6"]) & ~df.item.str.contains("Y2")]
    assert len(g) > 20
    assert (g.veredito == "reproduz").all(), g[g.veredito != "reproduz"].item.tolist()


def test_divergencias_do_g1_estao_so_no_y2_e_no_relatorio():
    df = pd.read_csv(AUD / "revisao5_faseC.csv")
    g = df[(df.estudo == "G1") & ~df.alvo.str.contains("2ª leitura|diagnóstico") & (df.veredito != "reproduz")]
    assert g.item.str.contains("Y2").all(), g.item.tolist()
    assert "### Divergência: Y2" in (AUD / "revisao5_faseC.md").read_text(encoding="utf-8")


def test_y2_com_a_regra_do_hub_reproduz():
    df = pd.read_csv(AUD / "revisao5_faseC.csv")
    d = df[df.alvo.str.contains("diagnóstico")]
    assert len(d) == 12
    assert (d.veredito == "reproduz").all(), d[d.veredito != "reproduz"].item.tolist()


def test_ef7_decisoes_reproduzem_e_so_ep_de_reamostragem_pode_divergir():
    df = pd.read_csv(AUD / "revisao5_faseC.csv")
    e = df[df.estudo == "EF7"]
    assert len(e) > 100
    assert (e[e.tipo.isin(["classe", "ponto", "contagem"])].veredito == "reproduz").all()
    assert set(e[e.veredito != "reproduz"].tipo) <= {"ep_reamostragem"}


def test_ef7_nao_importa_src_nem_duckdb():
    arv = ast.parse((RAIZ / "src" / "auditoria" / "revisao5_faseC_ef7.py").read_text(encoding="utf-8"))
    mods = {a.name.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.Import) for a in n.names}
    mods |= {n.module.split(".")[0] for n in ast.walk(arv) if isinstance(n, ast.ImportFrom) and n.module}
    assert not mods & {"src", "duckdb", "statsmodels"}, mods
