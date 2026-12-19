"""T6 (IR1 §15): média por raça pelo grão de centésimos. Sem microdados: casos sintéticos."""
import numpy as np

from src.auditoria.ir1_t6_spe import decisao, grade, medias_por_grao


def test_media_geral_igual_nos_dois_graos():
    rng = np.random.default_rng(1)
    Y, W, R = rng.lognormal(10, 1, 5000), rng.uniform(0.5, 2, 5000), rng.integers(0, 3, 5000)
    for topo in (False, True):
        m = medias_por_grao(Y, W, R, grade(topo))
        pop = np.bincount(R, W, 3)
        assert np.isclose(np.sum(m * pop) / pop.sum(), np.sum(W * Y) / W.sum(), rtol=1e-12)


def test_grao_fino_reproduz_media_das_pessoas():
    # 100 pessoas de peso igual, cada uma é um centésimo: o grão não muda nada
    Y = np.arange(1, 101, dtype=float)
    W = np.ones(100)
    R = np.array([0, 1] * 50)
    m = medias_por_grao(Y, W, R, grade(False))
    assert np.isclose(m[0], Y[R == 0].mean()) and np.isclose(m[1], Y[R == 1].mean())


def test_peso_na_fronteira_e_repartido():
    # duas pessoas, cada uma com metade da população; grade de 2 grupos coincide; grade de 1 grupo dá a média geral
    Y, W, R = np.array([10.0, 30.0]), np.array([1.0, 1.0]), np.array([1, 0])
    m = medias_por_grao(Y, W, R, np.array([1.0]))
    assert np.allclose(m[:2], [20.0, 20.0])
    # grade (0,25; 1): 1º grupo = 0,5 de peso do negro (μ 10); 2º = 0,5 do negro + 1,0 do branco (μ 70/3)
    m = medias_por_grao(Y, W, R, np.array([0.25, 1.0]))
    assert np.isclose(m[1], (0.5 * 10 + 0.5 * 70 / 3) / 1.0)
    assert np.isclose(m[0], 70 / 3)


def test_regra_da_ficha():
    assert decisao(110.0, 39.1e3, 125.5) == "explica"
    assert decisao(115.5, 38.8e3, 125.5) == "explica em parte"
    assert decisao(121.0, 38.8e3, 125.5) == "não explica"
    assert decisao(100.0, 38.8e3, 125.5) == "não explica"    # passou de 103
    assert decisao(108.0, 30.0e3, 125.5) == "não explica"    # média geral fora
