"""Revisão 5 (22/12/2026), achados A8–A10: propriedades conhecidas que faltavam nos testes da inferência.

- A razão de médias (o hiato % é razão − 1) pelo método delta: EP bate com o DP Monte Carlo e o IC cobre ~95%.
- Graus de liberdade: documenta onde Welch com n efetivo (usado nas tabelas de hiato) e os gl do desenho
  (nº de UPAs − nº de estratos) divergem, e quanto isso pesa no IC.
- Benjamini-Hochberg: p ausente fica fora da família; família com p dependentes positivos segue o FDR nominal.
"""
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.inference import multiplicidade as m
from src.inference import variancia as v
from tests.test_variancia import _amostra_conglomerada


def _razao(y, w, upa, est, ga, gb):
    za, ma = v.influencia_media(y, w, ga)
    zb, mb = v.influencia_media(y, w, gb)
    # razão de médias = razão de totais normalizados; o z da média já é o da razão total_y/total_w do domínio
    r = ma / mb
    ep = v.razao_delta_design(za, zb, ma, mb, upa, est)
    return r, ep


def test_razao_delta_monte_carlo_ep_e_cobertura():
    """O hiato % do README é razão de médias − 1 com IC pelo método delta. Em desenho estratificado por
    conglomerados com efeito de UPA, o EP médio bate com o DP Monte Carlo e o IC de 95% cobre perto de 95%."""
    rng = np.random.default_rng(11)
    # verdade: razão das médias populacionais aproximada por uma amostra muito grande do mesmo processo
    grande = [_amostra_conglomerada(np.random.default_rng(900 + k), n_estratos=20, upas_por_estrato=40)
              for k in range(3)]
    verd = np.mean([np.average(y[g], weights=w[g]) / np.average(y[~g], weights=w[~g]) for y, w, _, _, g in grande])
    rs, eps, cobre = [], [], []
    for _ in range(400):
        y, w, upa, est, g = _amostra_conglomerada(rng)
        r, ep = _razao(y, w, upa, est, g, ~g)
        rs.append(r); eps.append(ep)
        cobre.append(abs(r - verd) <= 1.96 * ep)
    assert np.mean(eps) == pytest.approx(np.std(rs, ddof=1), rel=0.12)
    # 400 réplicas: erro Monte Carlo da cobertura ≈ 1,1 p.p.; folga para o viés pequeno da razão
    assert 0.91 <= np.mean(cobre) <= 0.985


def test_gl_do_desenho():
    rng = np.random.default_rng(3)
    y, w, upa, est, _ = _amostra_conglomerada(rng, n_estratos=5, upas_por_estrato=4)
    _, diag = v.erro_padrao_media_design(y, w, upa, est, diagnostico=True)
    assert (diag.n_upas, diag.n_estratos, diag.graus_liberdade) == (20, 5, 15)


def test_welch_com_n_efetivo_pode_passar_dos_gl_do_desenho():
    """Limitação documentada (A9): com poucas UPAs e muitas pessoas, o Welch com n efetivo dá gl muito acima dos gl
    do desenho. O t crítico quase não muda quando os gl do desenho são grandes (nacional: milhares de UPAs), mas
    muda em domínios com poucas UPAs. As tabelas de hiato usam Welch; a diferença é registrada, não corrigida."""
    rng = np.random.default_rng(5)
    y, w, upa, est, g = _amostra_conglomerada(rng, n_estratos=3, upas_por_estrato=3, pessoas_por_upa=200)
    r = v.diferenca_medias_design(y, w, upa, est, g, ~g)
    n1 = v.n_efetivo_desenho(y[g], w[g], r["ep_a"])
    n2 = v.n_efetivo_desenho(y[~g], w[~g], r["ep_b"])
    gl_welch = v.graus_liberdade_welch(r["ep_a"], r["ep_b"], n1, n2)
    gl_desenho = r["diagnostico"].graus_liberdade
    assert gl_desenho == 6 and gl_welch > 5 * gl_desenho
    assert stats.t.ppf(0.975, gl_desenho) / stats.t.ppf(0.975, gl_welch) > 1.15   # IC ≥ 15% mais largo
    # com gl grandes a escolha é irrelevante: t(0,975; 1000) / t(0,975; 10000) < 1,002
    assert stats.t.ppf(0.975, 1000) / stats.t.ppf(0.975, 10000) < 1.002


def test_bh_ignora_p_ausente_no_tamanho_da_familia():
    df = pd.DataFrame({"f": ["a"] * 4, "p_valor": [0.01, 0.04, np.nan, np.nan]})
    out = m.adicionar_fdr(df, ["f"])
    # família de 2 (não 4): p_BH de 0,04 é 0,04 (2/2 × 0,04), não 0,08
    assert out["p_valor_bh"].iloc[1] == pytest.approx(0.04)
    assert out["p_valor_bh"].iloc[2:].isna().all() and not out["significativo_fdr"].iloc[2:].any()


def test_bh_fdr_nominal_com_dependencia_positiva():
    """BH controla o FDR sob independência ou dependência positiva (PRDS), o caso de comparações da mesma tabela
    que dividem UPAs e período. Simulação: 20 testes com correlação 0,5, 5 deles com efeito; FDR ≤ 5% + folga."""
    rng = np.random.default_rng(8)
    k, efeito, fdps = 20, np.r_[np.full(5, 3.0), np.zeros(15)], []
    for _ in range(2000):
        comum = rng.normal()
        z = efeito + np.sqrt(0.5) * comum + np.sqrt(0.5) * rng.normal(size=k)
        p = 2 * stats.norm.sf(np.abs(z))
        sig = m.adicionar_fdr(pd.DataFrame({"p_valor": p}), None)["significativo_fdr"].to_numpy()
        fdps.append(sig[5:].sum() / max(sig.sum(), 1))
    assert np.mean(fdps) <= 0.05 * 15 / 20 + 0.015
