"""Testes de unidade dos números centrais (revisão independente de 22/12/2026, achado 15; tarefa T12).

Dados sintéticos com resposta conhecida, sem microdado (rodam no CI). Desenho de cada caso:

- C1 (`r8_f2_c1`, faixa da manchete): `Trimestre.massas` com poucas pessoas e pesos inteiros, comparada aos limites de
  Manski calculados à mão; teto fixo dá [0; teto]; `s` move a parcela imputada de P1 para os quantis da célula;
  `limites_2026` com troca zero reproduz `limites_2012` (mesmas massas, sem troca); `limites_2026` na grade com
  t > 0 e duas seleções contra o contrafactual reescrito à mão; `avalia` monta D_L, D_U e o IC (revisão 3 de 22/12).
- Painel (`r8_f2_painel`): `hiato_cf` conserva a renda total e, com troca zero, devolve o hiato observado; troca com a
  renda média do grupo que cede não muda a média dele; `_soma_liquida` dá a taxa líquida ponderada feita à mão;
  `media_extrema` tira a massa da base ou do topo com corte fracionário.
- IR1 (`ir1_f3_bfm`): `DistIR` com colchetes gerados por uma Pareto exata (α = 2,5, acima de R$ 1.000): as pessoas
  acima de z e a renda média acima de z batem com as fórmulas fechadas (S(z)·D e α/(α−1)·z), nos dois métodos;
  `hiato`, `combinado` e `topo_racial` em casos pequenos.
- IR5 (`ir5_regioes`): a `Mistura` de duas distribuições conserva pessoas e renda e, em qualquer z, as pessoas acima
  de z são a soma das partes.
- FR3 (`faseR_f3_rais`): as quatro saídas da regra `categoria` (§8 da FR3) e o hiato `_h` de uma tabela de somas.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.auditoria import faseR_f3_rais as rais
from src.auditoria import ir1_f3_bfm as bfm
from src.auditoria import ir5_regioes as ir5
from src.auditoria import r8_f2_c1 as c1
from src.auditoria import r8_f2_painel as painel


# ------------------------------------------------------------------ C1: faixa da manchete
def _trimestre(y, w, branca, p1, nr, qL, qU):
    """Trimestre sem microdado: só os vetores que `massas` usa."""
    t = object.__new__(c1.Trimestre)
    t.y, t.w = np.asarray(y, float), np.asarray(w, float)
    t.gb = np.asarray(branca, bool)
    t.gn = ~t.gb
    t.p1, t.nr = np.asarray(p1, bool), np.asarray(nr, bool)
    t.qL, t.qU = np.asarray(qL, float), np.asarray(qU, float)
    return t


@pytest.fixture
def tri():
    # Branca: 2 com renda (100 e 300, pesos 1 e 1) + 1 sem renda (peso 2, célula de quantis 50–500).
    # Negra: 2 com renda (60 e 140, pesos 1 e 3) + 1 sem renda (peso 1, célula 20–200).
    return _trimestre(y=[100, 300, 0, 60, 140, 0], w=[1, 1, 2, 1, 3, 1],
                      branca=[1, 1, 1, 0, 0, 0], p1=[1, 1, 0, 1, 1, 0], nr=[0, 0, 1, 0, 0, 1],
                      qL=[50, 50, 50, 20, 20, 20], qU=[500, 500, 500, 200, 200, 200])


def test_c1_massas_reproduz_manski_a_mao(tri):
    m = tri.massas()
    assert m["W_Branca"] == 2 and m["M_Branca"] == pytest.approx(200)
    assert m["W_Negra"] == 4 and m["M_Negra"] == pytest.approx(120)
    assert m["L_Branca"] == pytest.approx((400 + 2 * 50) / 4)      # 125
    assert m["U_Branca"] == pytest.approx((400 + 2 * 500) / 4)     # 350
    assert m["L_Negra"] == pytest.approx((480 + 20) / 5)           # 100
    assert m["U_Negra"] == pytest.approx((480 + 200) / 5)          # 136
    assert m["W_P1"] == 6


def test_c1_teto_fixo_e_parcela_imputada(tri):
    m = tri.massas(teto_fixo=1000)
    assert m["L_Branca"] == pytest.approx(400 / 4) and m["U_Branca"] == pytest.approx((400 + 2000) / 4)
    s = tri.massas(s=0.5)   # metade de P1 tratada como imputada: vai para qL/qU da célula
    assert s["L_Branca"] == pytest.approx((400 + 100 + 0.5 * (100 - 400)) / 4)
    assert s["U_Negra"] == pytest.approx((480 + 200 + 0.5 * (800 - 480)) / 5)


def test_c1_limites_sem_troca_igual_2012(tri):
    m = tri.massas()
    lo12, hi12 = c1.limites_2012(m)
    assert lo12 == pytest.approx(100 * (125 / 136 - 1)) and hi12 == pytest.approx(100 * (350 / 100 - 1))
    lo, hi, _, _ = c1.limites_2026(m, np.array([0.0]), lambda mm, t: [mm["M_Negra"]])
    assert (lo, hi) == pytest.approx((lo12, hi12))


def _h_cf(wb, mb, wn, mn, w_p1, t, ms):
    """Contrafactual N→B escrito de novo aqui, sem `hiato_cf`: τ = t% de P1 sai de Negra (renda ms) e entra em Branca."""
    tau = t / 100 * w_p1
    return 100 * ((wb * mb + tau * ms) / (wb + tau) / ((wn * mn - tau * ms) / (wn - tau)) - 1)


def test_c1_limites_2026_com_troca_na_grade(tri):
    """Revisão 3 de 22/12/2026, achado 6: a faixa da manchete vem da grade com t > 0 e duas seleções, nos dois lados
    (U: Branca no teto e Negra no piso; L: o contrário). Mínimo, máximo e o ponto que os dá, contados à mão."""
    m = tri.massas()
    wb, wn = 2 + 2, 4 + 1                          # P1 + não resposta de cada grupo
    lados = {"U": (350.0, 100.0), "L": (125.0, 136.0)}
    grade = np.array([0.0, 5.0, 10.0])
    sel = lambda mm, t: [mm["M_Negra"], 60.0]      # noqa: E731  (j = 0: média de quem cede; j = 1: R$ 60)
    esperado = [(_h_cf(wb, lados[ld][0], wn, lados[ld][1], wb + wn, t, ms), (t, j), ld)
                for ld in ("L", "U") for t in grade for j, ms in enumerate([lados[ld][1], 60.0])]
    tau_max = 10 / 100 * (wb + wn)
    assert min(wn * mn - tau_max * 60.0 for _, mn in lados.values()) > 0   # médias contrafactuais positivas
    lo, hi, a_lo, a_hi = c1.limites_2026(m, grade, sel)
    # empates ficam com o primeiro ponto na ordem da grade (lado L, depois U; t; seleção), como no código
    e_lo, e_hi = min(esperado, key=lambda e: e[0]), max(esperado, key=lambda e: e[0])
    assert lo == pytest.approx(e_lo[0]) and a_lo == e_lo[1] and e_lo[2] == "L"
    assert hi == pytest.approx(e_hi[0]) and a_hi == e_hi[1] and e_hi[2] == "U"
    # troca máxima com R$ 60: no lado L baixa a média Branca (piso 125) e sobe a Negra → mínimo
    assert a_lo == (10.0, 1) and lo < c1.limites_2012(m)[0]


def test_c1_avalia_monta_d_e_ic(tri, monkeypatch):
    """`avalia` sem variância nas réplicas: D_L = H12_L − H26_U, D_U = H12_U − H26_L e, com EP zero, o IC de
    Imbens–Manski colapsa nos limites. Com réplicas que variam, o IC contém [D_L, D_U]."""
    monkeypatch.setattr(c1, "N_BOOT", 4)
    tri.u = np.zeros(len(tri.y), int)
    tri.mult = np.ones((1, 4))
    r = c1.avalia(tri, tri, np.array([0.0]), lambda mm, t: [mm["M_Negra"]], "teste")
    l12, u12 = 100 * (125 / 136 - 1), 100 * (350 / 100 - 1)
    assert r["D_L"] == pytest.approx(l12 - u12) and r["D_U"] == pytest.approx(u12 - l12)
    assert r["ep_D_L"] == 0 and r["LI"] == pytest.approx(r["D_L"]) and r["LS"] == pytest.approx(r["D_U"])
    assert r["degrau_com_IC"] == "não afirmável"
    tri.u = np.arange(len(tri.y))
    tri.mult = np.random.default_rng(0).uniform(0.5, 1.5, (len(tri.y), 4))
    r = c1.avalia(tri, tri, np.array([0.0, 10.0]), lambda mm, t: [mm["M_Negra"], 60.0], "teste")
    assert r["ep_D_L"] > 0 and r["ep_D_U"] > 0
    assert r["LI"] < r["D_L"] <= r["D_U"] < r["LS"]
    assert 1.6448 <= r["c_IM"] <= 1.96


def test_c1_quantil_ponderado():
    y, w = np.array([5.0, 1.0, 3.0]), np.array([1.0, 1.0, 2.0])
    assert c1._q_pond(y, w, 0.25) == 1.0 and c1._q_pond(y, w, 0.5) == 3.0 and c1._q_pond(y, w, 0.99) == 5.0


# ------------------------------------------------------------------ painel: troca de classificação
M_PAINEL = {"W_Branca": 40.0, "W_Negra": 60.0, "W_P1": 100.0, "M_Branca": 3000.0, "M_Negra": 1800.0}


def test_painel_hiato_cf_conserva_renda_e_sem_troca_e_o_observado():
    assert painel.hiato_cf(M_PAINEL, 0.0, 999.0) == pytest.approx(100 * (3000 / 1800 - 1))
    t, ms = 5.0, 2500.0
    tau = t / 100 * M_PAINEL["W_P1"]
    h = painel.hiato_cf(M_PAINEL, t, ms, "N→B")
    mb = (40 * 3000 + tau * ms) / (40 + tau)
    mn = (60 * 1800 - tau * ms) / (60 - tau)
    assert h == pytest.approx(100 * (mb / mn - 1))
    assert (40 + tau) * mb + (60 - tau) * mn == pytest.approx(40 * 3000 + 60 * 1800)


def test_painel_troca_com_media_do_grupo_que_cede_nao_muda_esse_grupo():
    t = 3.0
    tau = t / 100 * M_PAINEL["W_P1"]
    h = painel.hiato_cf(M_PAINEL, t, M_PAINEL["M_Negra"], "N→B")
    mb = (40 * 3000 + tau * 1800) / (40 + tau)
    assert h == pytest.approx(100 * (mb / 1800 - 1))


def test_painel_soma_liquida_a_mao():
    # 1 trimestre, W = 10; B→N com peso 3, N→B com peso 1 → taxa líquida 100·(3 − 1)/10 = 20 p.p.
    d = pd.DataFrame({"w": [3.0, 1.0, 6.0], "r0": ["Branca", "Parda", "Branca"], "r1": ["Preta", "Branca", "Branca"],
                      "q": ["2015T1"] * 3, "upa": [1, 2, 3], "estrato": [1, 1, 1]})
    t, ep, taxas = painel._soma_liquida(d, ["Branca"], ["Preta", "Parda"])
    assert t == pytest.approx(20.0) and taxas.iloc[0] == pytest.approx(20.0) and ep >= 0


def test_painel_media_extrema_base_e_topo():
    d = pd.DataFrame({"renda": list(range(1, 11)) + [100.0] * 10, "w": [1.0] * 20, "p1": [True] * 20,
                      "raca": ["Parda"] * 10 + ["Branca"] * 10})
    assert painel.media_extrema(d, "Negra", 10, "base") == pytest.approx(1.5)    # τ = 2 → (1+2)/2
    assert painel.media_extrema(d, "Negra", 10, "topo") == pytest.approx(9.5)    # (10+9)/2
    assert painel.media_extrema(d, "Negra", 12.5, "base") == pytest.approx((1 + 2 + 0.5 * 3) / 2.5)
    assert painel.media_extrema(d, "Negra", 0, "base") == 0.0


# ------------------------------------------------------------------ IR1: correção BFM com Pareto exata
ALFA, Y0, D = 2.5, 1000.0, 1e6


def _S(y):
    return (np.asarray(y, float) / Y0) ** (-ALFA)


def _colchetes_pareto():
    """Colchete i = [lim[i−1], lim[i]); o último é aberto. Abaixo de Y0 não há ninguém (colchete 0 vazio)."""
    sup = Y0 * 2.0 ** np.arange(0, 16)                      # 1.000, 2.000, …, 32.768.000
    inf = np.concatenate([[0.0], sup[:-1]])
    S_inf, S_sup = _S(np.maximum(inf, Y0)), _S(sup)
    S_inf[0] = 1.0
    n = D * (S_inf - S_sup)
    n[0] = 0.0
    k = ALFA / (ALFA - 1) * Y0 ** ALFA
    soma = D * k * (np.maximum(inf, Y0) ** (1 - ALFA) - sup ** (1 - ALFA))
    soma[0] = 0.0
    # último colchete aberto: de sup[-2] ao infinito
    n = np.append(n, D * _S(sup[-1]))
    soma = np.append(soma, D * k * sup[-1] ** (1 - ALFA))
    lim = np.append(sup, np.inf)
    return pd.DataFrame({"n": n, "soma": soma, "lim": lim, "dep": 0.0})


def test_ir1_distir_gpi_reproduz_pareto():
    """GPI (método principal): contagem e média acima de z exatas em qualquer ponto, dentro ou entre colchetes."""
    dist = bfm.DistIR(_colchetes_pareto(), metodo="gpi")
    for z in (1500.0, 7000.0, 50_000.0, 400_000.0):
        assert float(dist.acima(z)) == pytest.approx(D * _S(z), rel=2e-3)
        i = np.searchsorted(dist.y, z, side="right")
        media = (dist.y[i:] * dist.m[i:]).sum() / dist.m[i:].sum()
        assert media == pytest.approx(ALFA / (ALFA - 1) * z, rel=5e-3)


def test_ir1_distir_linear_bate_nos_limites():
    """Sensibilidade 'interpolação linear': quantil em linha reta entre limites, então só a contagem NOS
    limites é exata; dentro do colchete a média sai alta (~15% com colchetes que dobram) por desenho."""
    dist = bfm.DistIR(_colchetes_pareto(), metodo="linear")
    for z in (2000.0, 8000.0, 64_000.0, 512_000.0):
        assert float(dist.acima(z)) == pytest.approx(D * _S(z), rel=2e-3)
        i = np.searchsorted(dist.y, z, side="right")
        media = (dist.y[i:] * dist.m[i:]).sum() / dist.m[i:].sum()
        assert ALFA / (ALFA - 1) * z < media < 1.2 * ALFA / (ALFA - 1) * z


def test_ir1_hiato_combinado_e_topo():
    Y, W, R = np.array([300.0, 100.0, 50.0]), np.array([1.0, 2.0, 2.0]), np.array([0, 1, 1])
    assert bfm.hiato(Y, W, R) == pytest.approx(100 * (300 / 75 - 1))
    c = {"comp_s0": np.array([0.5, 0.25, 0.25]), "ys": np.array([1000.0]), "wn": np.array([1.0, 1.0]),
         "ws": np.array([4.0])}
    Y2, W2, R2 = bfm.combinado(np.array([10.0, 20.0]), np.array([0, 1]), c)
    assert list(Y2) == [10.0, 20.0, 1000.0, 1000.0, 1000.0] and list(W2) == [1.0, 1.0, 2.0, 1.0, 1.0]
    assert list(R2) == [0, 1, 0, 1, 2]
    y = np.arange(1.0, 2001.0)
    peso, n = bfm.topo_racial(y, np.ones_like(y), np.where(y > 1999, 1, 0))
    assert n == 2 and list(peso) == [1.0, 1.0, 0.0]


# ------------------------------------------------------------------ IR5: soma das regiões
def test_ir5_mistura_conserva_pessoas_e_renda():
    a = bfm.DistIR(_colchetes_pareto(), metodo="linear")
    b = bfm.DistIR(_colchetes_pareto().assign(n=lambda x: x.n / 2, soma=lambda x: x.soma / 2), metodo="linear")
    mix = ir5.Mistura([a, b])
    assert mix.m.sum() == pytest.approx(a.m.sum() + b.m.sum())
    assert (mix.y * mix.m).sum() == pytest.approx((a.y * a.m).sum() + (b.y * b.m).sum())
    for z in (2000.0, 30_000.0):
        assert float(mix.acima(z)) == pytest.approx(float(a.acima(z)) + float(b.acima(z)), rel=1e-9)


# ------------------------------------------------------------------ FR3: regra da RAIS
@pytest.mark.parametrize("d_rais, d_pf, ep_pf, esperado", [
    (2.0, 1.0, 1.0, "(0) sem poder"),      # IC da PNADC contém zero
    (3.0, 4.0, 1.0, "(A) aparece"),        # RAIS ≥ 1 e ≥ limite inferior (2,04)
    (0.5, 4.0, 1.0, "(B) não aparece"),    # RAIS < 1 e abaixo do limite inferior
    (1.5, 4.0, 1.0, "(C) parcial"),        # RAIS ≥ 1, > 4/3, mas abaixo do limite inferior
])
def test_fr3_categoria(d_rais, d_pf, ep_pf, esperado):
    assert rais.categoria(d_rais, d_pf, ep_pf) == esperado


def test_fr3_hiato_de_somas():
    T = pd.DataFrame({"S_B": [300.0, 300.0], "W_B": [1.0, 1.0], "S_N": [100.0, 200.0], "W_N": [1.0, 2.0]})
    assert rais._h(T) == pytest.approx(100 * (300 / 100 - 1))
