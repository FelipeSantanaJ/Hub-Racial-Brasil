"""Revisão 6, M7: geradores dos números citados testados contra valores calculados à mão (não contra uma saída anterior
do mesmo código). Cobre a manchete (hiato trimestral, `agregacoes_pnadc.gerar_hiato_racial`), a mudança com UPAs comuns
(E1, `bloco_eh.mudanca`; T, `revisao6_f2_mudancas`, mesma conta), T (hiato da renda domiciliar per capita) e as razões
padronizadas de VI1 (`r8_f6_sa1`, usado por `r8_f6_vi1`) e VI2 (`r8_f6_vi2.taxas`). As contas à mão estão nos
comentários de cada teste.

Não cobre: o IC de Welch da manchete (só que contém o ponto), o bootstrap da C1, a D1 (Gelbach/Shapley) e os demais
geradores do README.
"""
from __future__ import annotations

import math

import duckdb
import numpy as np
import pandas as pd
import pytest

from src.auditoria import r8_f6_sa1 as sa1
from src.auditoria import r8_f6_vi1 as vi1
from src.auditoria import r8_f6_vi2 as vi2
from src.auditoria import revisao6_f2_mudancas as mud
from src.processing import agregacoes_pnadc as agr
from src.processing import bloco_eh


def test_hiato_racial_trimestral_a_mao(tmp_path, monkeypatch):
    """Branca: 4000 (peso 1), 2000 (1), 6000 (2) → média (4000 + 2000 + 12000) / 4 = 4500.
    Negra = Preta + Parda: 3000 (1), 1000 (1), 2000 (2) → (3000 + 1000 + 4000) / 4 = 2000.
    Hiato absoluto 2500; percentual 100 × 2500 / 2000 = 125. Ficam fora: Amarela, linha fora da população de
    referência e linha sem renda."""
    con = duckdb.connect()
    linhas = [  # raca, renda, peso, upa, estrato, na população
        ("Branca", 4000, 1, "u1", "e1", True), ("Branca", 2000, 1, "u2", "e1", True),
        ("Branca", 6000, 2, "u3", "e2", True), ("Preta", 3000, 1, "u1", "e1", True),
        ("Parda", 1000, 1, "u2", "e1", True), ("Parda", 2000, 2, "u4", "e2", True),
        ("Amarela", 99999, 1, "u3", "e2", True), ("Branca", 1_000_000, 1, "u4", "e2", False),
        ("Branca", None, 1, "u4", "e2", True),
    ]
    df = pd.DataFrame(linhas, columns=["raca_cor", "renda_referencia_real", "peso", "upa", "estrato",
                                       "em_populacao_referencia"]).assign(ano=2026, trimestre=2)
    con.register("df", df)
    con.execute("CREATE TABLE base AS SELECT * FROM df")
    monkeypatch.setattr(agr, "OUTPUT_DIR", tmp_path)
    agr.gerar_hiato_racial(con)
    r = pd.read_parquet(tmp_path / "hiato_racial.parquet").iloc[0]
    assert r.renda_media_branca == pytest.approx(4500)
    assert r.renda_media_negra == pytest.approx(2000)
    assert r.hiato_absoluto == pytest.approx(2500)
    assert r.hiato_percentual == pytest.approx(125)
    assert r.ic_inferior < r.hiato_absoluto < r.ic_superior


def test_mudanca_com_upas_comuns_a_mao():
    """Um estrato; ψ do período 0 nas UPAs a, b = (1, −1); ψ do período 1 = (2, −2).
    Mesmas UPAs: totais por UPA de (−ψ0, ψ1): a = −1 + 2 = 1, b = 1 − 2 = −1; média 0;
    variância = 2/(2 − 1) × (1² + 1²) = 4 → EP 2.
    UPAs diferentes (c, d no período 1): totais −1, 1, 2, −2; média 0; variância = 4/3 × 10 = 13,33 → EP 3,651."""
    ch = ("medio_completo", "19", "Negra")
    g0 = {"upa": np.array(["a", "b"]), "est": np.array(["1", "1"]), ch: (0.30, np.array([1.0, -1.0]))}
    g1 = {"upa": np.array(["a", "b"]), "est": np.array(["1", "1"]), ch: (0.20, np.array([2.0, -2.0]))}
    r = bloco_eh.mudanca(g0, g1, [ch])[0]
    assert r["estimativa"] == pytest.approx(-0.10)
    assert r["ep"] == pytest.approx(2.0)
    g1i = dict(g1, upa=np.array(["c", "d"]))
    assert bloco_eh.mudanca(g0, g1i, [ch])[0]["ep"] == pytest.approx(math.sqrt(40 / 3))


def test_hiato_renda_per_capita_t_a_mao():
    """Branca: 900 (peso 1) e 300 (1) → média 600. Negra: 400 (1) e 200 (3) → (400 + 600) / 4 = 250.
    Hiato = 100 × (600 / 250 − 1) = 140. A variável linearizada soma zero (a média ponderada de ψ é zero)."""
    m = pd.DataFrame({"renda_pc": [900, 300, 400, 200], "peso": [1, 1, 1, 3],
                      "raca": ["Branca", "Branca", "Negra", "Negra"]})
    h, z = mud.z_hiato(m)
    assert h == pytest.approx(140)
    assert z.sum() == pytest.approx(0, abs=1e-9)


def test_taxa_padronizada_e_razoes_vi1_a_mao():
    """Grupo 1: óbitos (10, 20), população (1000, 4000); pesos iguais (0,5; 0,5).
    Taxa = 0,5 × 10/1000 + 0,5 × 20/4000 = 0,0075 → 750 por 100 mil.
    Variância = 0,25 × 10/1000² + 0,25 × 20/4000² = 2,8125e-6 → 28.125 (por 100 mil, ao quadrado).
    Grupo 2: (5, 5) em (1000, 1000) → 500; variância 0,25 × 5e-6 × 2 = 2,5e-6 → 25.000.
    Razão = 1,5; EP do log = √(28.125/750² + 25.000/500²) = √(0,05 + 0,1) = 0,3873;
    IC = 1,5 × exp(±1,96 × 0,3873) = 0,7021 a 3,2045.
    Razão bruta (30/5000) ÷ (10/2000) = 1,2, EP do log √(1/30 + 1/10) = 0,3651."""
    w = np.array([1.0, 1.0])
    a = sa1.taxa_padronizada(np.array([10.0, 20.0]), np.array([1000.0, 4000.0]), w)
    b = sa1.taxa_padronizada(np.array([5.0, 5.0]), np.array([1000.0, 1000.0]), w)
    assert a["tp"] == pytest.approx(750) and a["var_tp"] == pytest.approx(28125)
    assert b["tp"] == pytest.approx(500) and b["var_tp"] == pytest.approx(25000)
    r = sa1.razao(a, b)
    assert r["razao"] == pytest.approx(1.5) and r["ep_log"] == pytest.approx(math.sqrt(0.15))
    assert r["ic_inf"] == pytest.approx(0.70214, abs=1e-4) and r["ic_sup"] == pytest.approx(3.20450, abs=1e-4)
    rb = sa1.razao_bruta(30, 5000, 10, 2000)
    assert rb["razao"] == pytest.approx(1.2) and rb["ep_log"] == pytest.approx(math.sqrt(1 / 30 + 1 / 10))


def test_classificacao_cid_e_ic_poisson_vi1_a_mao():
    """Homicídio: X85–Y09, Y35, Y36; intenção indeterminada: Y10–Y34.
    IC exato de Poisson (Garwood): n = 0 → (0; −ln 0,025 = 3,6889); n = 1 → (−ln 0,975 = 0,02532; 5,5716)."""
    d = pd.DataFrame({"cb": ["X85", "X99", "Y09", "Y10", "Y34", "Y35", "Y36", "W00"]})
    assert vi1.hom(d).tolist() == [True, True, True, False, False, True, True, False]
    assert vi1.indet(d).tolist() == [False, False, False, True, True, False, False, False]
    assert vi1.ic_poisson(0) == pytest.approx((0.0, 3.68888), abs=1e-4)
    assert vi1.ic_poisson(1) == pytest.approx((0.025318, 5.57164), abs=1e-4)


def test_taxas_por_escolaridade_vi2_a_mao():
    """Cada nível: Negra 30 óbitos e Branca 10, população 100 mil cada, 3 anos.
    Taxa Negra = 1e5 × 30 / 3 / 1e5 = 10; Branca = 3,333; razão 3.
    Sem variância da população: EP do log = √(1/30 + 1/10) = 0,36515; IC = 3 × exp(±1,96 × 0,36515) = 3 ÷ 2,04557 a 3 × 2,04557 = 1,4666 a 6,1367.
    Bruta: o nível "X" (sem escolaridade válida) só entra no denominador: 90 óbitos ÷ 3 anos ÷ 350 mil × 1e5 = 8,571."""
    assert vi2.ANOS == (2022, 2023, 2024) and vi2.NIVEIS == ["L1", "L2", "L3"]
    ob = pd.DataFrame([(r, n, 30.0 if r == "Negra" else 10.0) for r in vi2.RACAS for n in vi2.NIVEIS],
                      columns=["raca", "nivel", "obitos"])
    pop = pd.DataFrame([(r, n, 1e5 if n != "X" else 5e4) for r in vi2.RACAS for n in vi2.NIVEIS + ["X"]],
                       columns=["raca", "nivel", "pop"])
    var_ln = {f"{k}|{n}": 0.0 for k in vi2.RACAS + ["dif"] for n in vi2.NIVEIS + ["bruta"]}
    linhas = {x["nivel"]: x for x in vi2.taxas(ob, pop, var_ln, ob)}
    l1 = linhas["L1"]
    assert l1["taxa_negra"] == pytest.approx(10) and l1["taxa_branca"] == pytest.approx(10 / 3)
    assert l1["razao"] == pytest.approx(3) and l1["ep_log"] == pytest.approx(0.365148, abs=1e-6)
    assert l1["ic_inf"] == pytest.approx(1.46658, abs=1e-4) and l1["ic_sup"] == pytest.approx(6.13672, abs=1e-4)
    assert linhas["bruta"]["taxa_negra"] == pytest.approx(1e5 * 90 / 3 / 350000)
    assert linhas["bruta"]["razao"] == pytest.approx(3)
