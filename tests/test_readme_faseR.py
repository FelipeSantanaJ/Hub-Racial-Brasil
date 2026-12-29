"""Fase R (roteiro, passos 1 e 2): o README não pode voltar a derivar do código e das tabelas.

Os números vêm de src/auditoria/faseR_numeros_readme.py (tabelas versionadas em docs/auditoria e contagens do repo).
"""
import re
from pathlib import Path

import pytest

from src.auditoria import faseR_numeros_readme as fr
from src.auditoria import r8_f8_lint as lint

RAIZ = Path(__file__).resolve().parents[1]
README = (RAIZ / "README.md").read_text(encoding="utf-8")
N = fr.numeros()


def test_manchete_traz_faixa_e_cenario_adverso():
    assert f"entre {N['faixa_L']} e {N['faixa_U']} p.p." in README
    rn = " ".join(README.split())
    # revisão 17/12, achado 10: limite com IC e limite pontual ditos como tais
    assert (f"o limite inferior com IC é {N['adverso_origem_LI']} p.p. (pontual {N['adverso_max']}); sem nenhuma "
            f"suposição sobre a renda ausente, o limite pontual já é {N['adverso_min']} p.p.") in rn
    assert "a queda deixa de ser afirmável" in rn
    # revisão 3 de 22/12/2026, achado 7: o 1,7 inclui a renda ausente (C1, cenário e); o 2,1 da R8.2.4 é só a troca
    assert "(troca de 3 p.p., com a renda ausente entre P10 e P90, como na faixa principal), o limite inferior" in rn
    assert "se concentra entre 2020T4 e 2021T4" not in rn   # achado 6


def test_sha256_dos_zips_no_readme():
    """Revisão 17/12, achado 8: o README diz quantos trimestres têm SHA-256 registrado."""
    rn = " ".join(README.split())
    assert f"nos {N['zips_com_sha']} de {N['zips_total']} trimestres com SHA-256 registrado" in rn
    assert "confere o nome e o SHA-256 de cada zip" not in rn


def test_preta_parda_com_as_duas_janelas():
    assert f"({N['d_preta_2021']} e {N['d_parda_2021']} p.p.)" in README
    assert f"pessoas pardas ({N['d_parda_pontas']} p.p." in README
    assert f"pretas ({N['d_preta_pontas']} p.p." in README


def test_fim_de_2021():
    assert f"~{N['h_fim_2021']}% no fim de 2021" in README


def test_d84_numeros_sem_teste_ate_a_r23():
    rn = " ".join(README.replace("\n> ", "\n").split())
    esperadas = [
        f"caiu de {N['h_2012t1']}% (2012T1) para {N['h_2026t2']}% (2026T2)",
        f"(z entre {N['z_min']} e {N['z_max']})",
        f"mais entre mulheres (+{N['p4_mulheres']} p.p. em média nos trimestres de 2012 a 2026)",
        f"o hiato era de {N['t1_2012']}% em 2012 e de {N['t1_2025']}% em 2025",
        f"{N['pob_meio_sm_N']}% das pessoas negras viviam abaixo de meio salário mínimo por pessoa ({N['pob_meio_sm_B']}% das brancas)",
        f"são {N['pob_ppc830_N']}% das pessoas negras e {N['pob_ppc830_B']}% das brancas",
    ]
    faltam = [f for f in esperadas if f not in rn]
    assert not faltam, faltam


def test_d82_frases_alinhadas_as_fichas():
    rn = " ".join(README.replace("\n> ", "\n").split())
    esperadas = [
        f"atribui {N['theil_t']}% da desigualdade total de renda à diferença entre as médias das raças "
        f"({N['theil_l']}% pelo Theil L)",
        f"ele sobe nas {N['rais_n_espec']} especificações (de {N['rais_sobe_min']} a {N['rais_sobe_max']} p.p.)",
        # revisão 6, Fase 2 (M1): o "(18 p.p. em 2012)" saiu, sem IC da mudança na idade simples
        f"a proporção na etapa adequada é {N['e1_etapa15']} p.p. maior entre as brancas; o indicador",
        f"cresceu de {N['e1_freq1824_2012']} para {N['e1_freq1824']} p.p.",
        f"subiu de {N['topo10_2012_sem']}% (2012 T1) para {round(float(N['topo10_sem_rateio'].replace(',', '.')))}% (2026 T2), contando "
        f"os empatados do mesmo jeito nos dois anos (+{N['topo10_var_comparavel']} p.p.; sem IC da mudança",
        f"Com o peso empatado repartido, como no resto do Hub, seriam {N['topo10_com_rateio']}%.",
        # T4 (revisão 17/12, achado 13): razão de probabilidades + RC, e IC da mudança desde 2012
        f"a probabilidade de uma pessoa negra estar entre os 10% mais ricos é cerca de {N['t4_rr']}% da de uma pessoa "
        f"branca ({N['t4_p_negra']}% contra {N['t4_p_branca']}% em 2025; razão de chances {N['t4_rc']}). "
        f"A razão de chances era {N['t4_rc_2012']} em 2012, e a mudança não é detectada "
        f"(razão 2025/2012 de {N['t4_mud_lo']} a {N['t4_mud_hi']};",
        f"razão {N['med_cine']}, Medicina pela CINE 0912; pelo nome do curso, que inclui Biomedicina, a razão é {N['med_nome']}",
        f"+{N['b5_coef']} p.p. por ponto de desocupação, IC {N['b5_lo']} a {N['b5_hi']}, descontada a tendência, "
        "com o erro amostral entre trimestres incluído",
        f"Na decomposição em log, cerca de {N['b5_frac_emprego']}% dessa associação vem da diferença de ocupação entre os grupos",
    ]
    faltam = [f for f in esperadas if f not in rn]
    assert not faltam, faltam
    for velha in ("só ~7%", "10% a mais das brancas", "Ela ficou parada", "Censo 2022 bloqueado",
                  "primeira identificação causal", "revista em 21/11/2026", "um quarto da", "saltou de 37%",
                  "Por que a diferença existe", "barreira à formalidade", "três grupos",
                  "a definição principal, a razão"):
        assert velha not in rn, velha


def test_d81_manchete_t_medido_imputacao_e_queda_2021():
    rn = " ".join(README.replace("\n> ", "\n").split())
    frase = (f"Com a taxa de troca medida no painel ({N['t_medido']} p.p., a mesma usada na faixa principal), o primeiro "
             f"desses cenários dá {N['adverso_t_medido']} p.p.; se 5% da renda fosse imputada nos extremos, a faixa iria "
             f"de {N['g5_L']} a {N['g5_U']} p.p. (pior caso, não estimativa;")
    assert rn.count(frase) == 1                # seção do hiato; na leitura principal, o quadro (test_r24_...)
    assert (f"O hiato caiu cerca de {N['queda_2021_q4q4']} p.p. (de ~{N['h_fim_2020']}% no fim de 2020 para "
            f"~{N['h_fim_2021']}% no fim de 2021; 2020T4 a 2021T4)") in rn   # revisão 5, A12: janela rotulada
    assert (f"corresponde a ~{N['comp_pct']}% da queda de 2020T3 a 2021T4, com IC de {N['comp_ic_lo']}% a "
            f"{N['comp_ic_hi']}%") in rn


def test_r24_leitura_principal_e_arredondamento():
    topo = README[README.index("## Leitura principal"):README.index("> **Período:**")]
    t = " ".join(topo.split())
    ic = f"(IC95% {N['d_simples_LI']} a {N['d_simples_LS']})"
    esperadas = [
        f"caiu de {N['h_2012t1']}% (2012T1) para {N['h_2026t2']}% (2026T2): {N['d_simples']} p.p. a menos {ic}",
        "Não dá para afirmar quanto dessa queda é mudança real de renda",
        f"| Nada: a diferença medida | {N['d_simples']} p.p. {ic} |",
        f"| {N['faixa_L']} a {N['faixa_U']} p.p. (IC95% {N['regra_LI']} a {N['regra_LS']}) |",
        f"| Troca de {N['t_medido']} p.p. de branca para negra (soma das trocas no painel, que não mede deslocamento "
        f"da população)", f"| {N['troca_rho']} p.p. |",
        f"A mesma troca de {N['t_medido']} p.p.", f"| {N['adverso_t_medido']} p.p. (o hiato aumenta) |",
        f"data mais provável em {N['data_queda']} (IC de {N['data_ic_ini']} a {N['data_ic_fim']})",
        "uma queda gradual desde cerca de 2016 não é excluída",
        f"| {N['g5_L']} a {N['g5_U']} p.p. |",
    ]
    assert not [f for f in esperadas if f not in t]
    rn = " ".join(README.split())
    assert f"caiu de {N['e1_em19_2012']} para {N['e1_em19']} pontos" in rn
    assert f"de {N['e1_sup_2012']} para {N['e1_sup']} pontos" in rn
    assert f"(de {N['pub_min']}% a {N['pub_max']}% entre 2012 e 2026; mediana {N['pub_median']}%)" in rn
    assert f"(de {N['priv_min']}% a {N['priv_max']}%; mediana {N['priv_median']}%)" in rn


def test_contagens_de_imagens():
    assert f"**{N['n_img']} imagens em `docs/img`** ({N['n_img_arvore']} da árvore `arv_*`" in README
    assert f"usa {N['n_img_galeria']} delas" in README


def test_slides_do_deck():
    # python-pptx está no lock e o deck é versionado: ausência é falha, não pulo (Desvio 84)
    assert N["deck_estado"] == "ok", f"deck publicado não verificado ({N['deck_estado']}): {N['deck_motivo']}"
    assert re.search(rf"Datahub_Racial_Brasil_Fase1\.pptx\), {N['n_slides_fase1']}\s+slides", README)


def test_extrato_citado_e_o_que_o_codigo_le():
    from src.processing import agregacoes_pnadc as ag
    extrato = Path(ag.PARQUET_GLOB).parts
    pasta = next(p for p in extrato if p.startswith("pnadc_extraido"))
    assert f"lê o extrato trimestral {'v2' if pasta.endswith('_v2') else 'v1'} (`data/raw/{pasta}`)" in README


def test_readme_nao_diz_graficos_desatualizados():
    assert "**Desatualizados** até a regeneração" not in README


def test_imagens_citadas_existem():
    faltam = [f for f in re.findall(r"docs/img/[\w.-]+\.png", README) if not (RAIZ / f).exists()]
    assert not faltam, faltam


@pytest.mark.parametrize(
    "frase, regra",
    [
        ("Considerando renda ausente, a queda fica entre 8,1 e 12,5 p.p.", "faixa_queda_sem_adverso"),
        ("A queda aparece entre pardas. Entre pessoas pretas não foi detectada.", "preta_parda_uma_janela"),
        ("A queda fica entre 8,1 e 12,5 p.p.; no pior caso, entre −1,6 e 1,7, e deixa de ser afirmável.",
         "faixa_queda_sem_t_medido"),
        ("A decomposição mostra que só ~7% da desigualdade vem de diferença entre raças.", "theil_so_pct"),
    ],
)
def test_lint_faseR_detecta(tmp_path, frase, regra):
    p = tmp_path / "x.md"
    p.write_text(frase, encoding="utf-8")
    assert regra in [o.regra for o in lint.lint_md(p, lint.carregar_regras(), tmp_path)]


def test_passo3_replicados_no_readme():
    assert (f"seriam {N['topo10_sem_rateio']}% (a diferença, {N['topo10_dif_convencao']} p.p., é maior que o erro "
            f"amostral, EP {N['topo10_ep']} p.p.") in README
    assert f"{N['quantis_massa']} dos {N['quantis_total']} percentis P10/P50/P90" in README
    # revisão 3 de 22/12/2026, achado 4: R$ 3.000 lido do gerador (era "P77"), com a convenção de empate dita
    rn = " ".join(README.split())
    assert (f"{N['quantis_redondos']} dos {N['quantis_total']} percentis P10/P50/P90 de brancos e negros caem em "
            "valores redondos") in rn
    assert (f"R$3.000 é a renda mediana das pessoas brancas, e ganham até esse valor {N['pv3000_branca']}% delas e "
            f"{N['pv3000_negra']}% das pessoas negras (2026 T2)") in rn
    assert "P77" not in README and "pouco acima da mediana" not in README
    assert f"EP {N['d_rep_pct_min']}% a {N['d_rep_pct_max']}% acima do Rao–Wu" in README
    assert f"EP por réplicas de {N['theil_ep_min']} a {N['theil_ep_max']} p.p." in README
    assert f"fora de ±10% em {N['quantis_fora']} de {N['quantis_com_ep']} casos" in README
    assert f"soma ~{N['theil_amarela']} p.p. ao % entre raças" in README
    assert "Amarela fora de Theil" not in README


def test_relatorio_passo3_regenera_igual():
    """O relatório do passo 3 sai do CSV: regenerar não pode mudar o arquivo versionado."""
    from src.auditoria import faseR_replicados as fr3
    atual = fr3.RELATORIO.read_text(encoding="utf-8")
    assert fr3.relatorio() == atual


# --- passo 3b: segundo cálculo do D1 (Shapley) e do G1 (bootstrap) -------------------------------------------- #
AUD = RAIZ / "docs" / "auditoria"
README_N = " ".join(README.split())   # frases podem quebrar de linha no README


def test_d1_shapley_segundo_calculo_bate():
    import pandas as pd
    d = pd.read_csv(AUD / "faseR_d1_shapley.csv")
    b = d.dropna(subset=["contribuicao_lp"])
    assert len(b) == 64
    assert ((-b.valor_lp - b.contribuicao_lp).abs() / b.ep).max() <= 0.05
    from src.auditoria import faseR_passo3b as p3b
    t = d[d.bloco.str.startswith(("E0", "E8"))].assign(contrib=lambda x: -x.valor_lp)
    assert p3b.totais(t) < 1e-8


def test_readme_instrucao_27_para_22_e_71_associado():
    import pandas as pd
    d = pd.read_csv(AUD / "faseR_d1_shapley.csv")
    ins = d[(d.raca == "Negra") & (d.escala == "PPML") & (d.bloco == "Instrução (VD3004)")].set_index("amostra").pct_do_bruto
    assert round(ins["2012"]) == 27 and round(ins["2025T3-2026T2"]) == 22
    # revisão 6, Fase 2 (M1): a tendência saiu do README (sem IC da mudança de uma parcela de Shapley)
    assert "caiu de 27% para 22% do hiato" not in README_N
    e = d[(d.raca == "Negra") & (d.escala == "PPML") & (d.amostra == "2025T3-2026T2")].set_index("bloco").valor_lp
    assert round(100 * (1 - e["E8 (completo)"] / e["E0 (bruto)"])) == 71
    assert "cerca de 71% do hiato" in README_N


def test_g1_segundo_calculo_bate_e_readme():
    import pandas as pd
    g = pd.read_csv(AUD / "faseR_g1_boot.csv").set_index("item")
    th = g[g.index.str.startswith("θ")]
    assert ((th.valor - th.publicado).abs() < 1e-6).all()
    assert ((th.ep_cr1 / th.ep_cr1_pub - 1).abs() < 1e-6).all()
    assert (th.ep >= th.ep_boot).all()          # CR1 domina: EMD e limites não dependem do bootstrap
    assert round(g.loc["União IC95 inferior 2016–2019"].valor) == -19
    assert round(g.loc["União IC95 superior 2016–2019"].valor) == 25
    assert "vai de −19 a +25 p.p." in README_N
    emd = [round(g.loc[f"EMD {y} 2016–2019"].valor) for y in ("Y1", "Y1c", "Y1b")]
    assert emd == [9, 15, 22]
    assert "cerca de 9 p.p. entre declarados" in README_N and "de 15 a 22 p.p. nos limites" in README_N


def test_g1_conjunto_em_ponto_do_readme_bate_com_a_decisao_c3():
    # 19/12/2026 (divisor da Onda 5): "entre −3 e +15 p.p." vem da decisão principal da regra C3 (r8_f4_g1_decisao.json),
    # o mesmo arquivo que escreve a ficha G1 e o divisor do deck.
    from src.processing.legendas_ondas import numeros as ondas
    o = ondas()
    assert f"mudou entre {o['g1_ponto_ini']} e {o['g1_ponto_fim']} p.p. em 2016–2019" in README_N
    assert f"vai de {o['g1_ic_ini']} a {o['g1_ic_fim']} p.p." in README_N


def test_relatorio_passo3b_regenera_igual():
    from src.auditoria import faseR_passo3b as p3b
    assert p3b.relatorio() == p3b.RELATORIO.read_text(encoding="utf-8")


# --- F1: tendência com erro amostral, segundo cálculo da C1 e da EF4.2, deflator nacional ----------------------- #
def _f1():
    import pandas as pd
    return {k: pd.read_csv(AUD / f"faseR_f1_{k}.csv") for k in ("tendencia", "coerencia", "c1", "ef42", "deflator")}


def test_f1_criterios_de_validacao():
    """Critérios fixados em faseR_f1_desenho.md antes de rodar (A1–A3, B1–B2, E1–E3)."""
    t = _f1()
    tr = t["tendencia"]
    assert tr[tr.contraste.str.startswith("A1")].valor.iloc[0] <= 1e-6
    assert tr.razao_rep_D.dropna().between(0.9, 1.1).all() and len(tr.razao_rep_D.dropna()) == 4
    assert tr.razao_D2_D.dropna().between(0.9, 1.1).all()
    assert (t["coerencia"][["corr_r1", "corr_r2", "corr_r50"]].abs() < 0.1).all().all()   # réplicas independentes
    c1 = t["c1"]
    assert c1.dif_max_pontual.max() <= 1e-6
    ic = c1.dropna(subset=["ep_D_L"])
    assert ic.razao_ep_L.between(0.9, 1.1).all() and ic.razao_ep_U.between(0.9, 1.1).all()
    assert (ic.degrau_com_IC == ic.pub_degrau_com_IC).all() and (c1.degrau_sem_IC == c1.pub_degrau_sem_IC).all()
    ef = t["ef42"]
    assert (ef.n == ef.pub_n).all() and ef[["dif_delta_prop", "dif_R", "dif_mqo_prop"]].max().max() <= 1e-9
    assert ef.dif_mqo_ep_prop.max() <= 1e-6 and ef.razao_ep.between(0.9, 1.1).all()


def test_f1_ic_da_queda_no_readme_e_o_mais_conservador():
    from src.auditoria.faseR_numeros_readme import br
    r = _f1()["c1"].query("cenario.str.startswith('REGRA')", engine="python").iloc[0]
    li, ls = br(min(r.LI, r.pub_LI)), br(max(r.LS, r.pub_LS))
    assert f"(IC95% {li} a {ls})" in README_N


def test_f1_tendencia_no_readme_segue_a_regra():
    from src.auditoria import faseR_f1_relatorio as f1
    n = f1.numeros()
    if n["antes_estavel"] == "não":
        assert "2020 ficou estável" not in README_N and "2020 o hiato ficou estável" not in README_N
    assert (f"o dado não detectaria mudanças menores que ~{n['emd_antes']} p.p. por ano de 2012 a 2020 e "
            f"~{n['emd_depois']} p.p. por ano depois de 2021") in README_N
    assert f"{n['razao_ep_antes']} vezes (2012–2020) e {n['razao_ep_depois']} vezes" in README_N


def test_f1_deflator_no_readme():
    from src.auditoria import faseR_f1_relatorio as f1
    n = f1.numeros()
    assert n["deflator_muda"] == "sim"   # pela regra: se mudar, o README tem de dizer
    assert (f"a queda de ponta a ponta é {n['d_nac']} p.p. ({n['d_uf']} com o deflator por UF) e a de 2021 (2020T3 a 2021T4) é "
            f"{n['q21_nac']} p.p. ({n['q21_uf']})") in README_N
    assert (_f1()["deflator"].dif_nacional_nominal < 1e-9).all()


def test_f1_ef42_fora_do_readme():
    assert "studies/EF4/" not in README


def test_relatorio_f1_regenera_igual():
    from src.auditoria import faseR_f1_relatorio as f1
    assert f1.relatorio() == f1.RELATORIO.read_text(encoding="utf-8")


# --- F2: reprodução limpa de 1 trimestre ---------------------------------------------------------------------- #
def test_f2_reproducao_criterios_e_readme():
    import pandas as pd
    from src.auditoria.faseR_numeros_readme import br
    rn = " ".join(README.replace("\n>", "\n").split())   # nota em citação (>)
    a = pd.read_csv(AUD / "faseR_f2_r1_extrato.csv")
    arq = a[~a.arquivo.str.startswith(("(", "_fonte"))]
    part = a[a.arquivo.str.startswith("(")]
    assert arq.igual.all() and part.igual.all() and len(part) == 2          # R1: aceite literal
    t = pd.read_csv(AUD / "faseR_f2_r3_tabelas.csv")
    ok = t[t.situacao == "ok"]
    assert not t.situacao.isin(["DIFERE", "chaves/contagem diferentes", "colunas diferentes"]).any()
    assert ok.max_dif_relativa.max() <= 1e-9                                 # R3
    assert f"8 de 8 arquivos" in rn and f"{len(arq)} de {len(arq)} arquivos" in rn
    assert f"{ok.tabela.nunique()} tabelas de `agregacoes_pnadc` batem a {ok.max_dif_relativa.max():.0e}" in rn
    e = pd.read_csv(AUD / "faseR_f2_r2b_efeito_deflator.csv").set_index("item")
    hs = e.loc[["H 2012T1", "H 2020T3", "H 2021T4", "H 2026T2"], "diferenca"]
    assert f"sobe ~{br(hs.mean(), 2)} p.p." in rn and f"(a queda, {br(e.loc['D 2012T1→2026T2', 'diferenca'], 2)}" in rn


def test_relatorio_f2_regenera_igual():
    from src.auditoria import faseR_f2_reproducao as f2
    assert f2.relatorio() == f2.RELATORIO.read_text(encoding="utf-8")


def test_desvio79_teto_e_deflator_fixos():
    """Desvio 79 (a): teto do extrator = último trimestre publicado; deflator versionado com base nesse trimestre."""
    import pandas as pd
    from src.ingestion.extrator_pnadc import TETO_PADRAO
    h = pd.read_parquet(RAIZ / "data" / "processed" / "hiato_racial.parquet")
    ultimo = h.sort_values(["ano", "trimestre"]).iloc[-1]
    assert TETO_PADRAO == (int(ultimo.ano), int(ultimo.trimestre)) == (2026, 2)
    d = pd.read_parquet(RAIZ / "data" / "processed" / "deflator_ibge.parquet")
    ref = d[d.deflator_habitual == 1.0][["ano", "trimestre"]].drop_duplicates()
    assert list(map(tuple, ref.to_numpy())) == [TETO_PADRAO]


# --- F3: RAIS (ficha FR3) ------------------------------------------------------------------------------------ #
def test_f3_rais_categoria_e_textos():
    import pandas as pd
    from src.auditoria.faseR_f3_rais import br, categoria
    r = pd.read_csv(AUD / "faseR_f3_rais.csv")
    p = r.iloc[0]
    assert p.especificacao.startswith("principal")
    assert all(categoria(x.delta_RAIS, x.delta_PF, x.ep_delta_PF) == x.categoria for x in r.itertuples())
    assert (r.categoria == "(0) sem poder").all()
    lo, hi = p.delta_PF - 1.96 * p.ep_delta_PF, p.delta_PF + 1.96 * p.ep_delta_PF
    frase = (f"a PNADC mostra só {br(p.delta_PF)} p.p. de queda de 2019 para 2022 (IC {br(lo)} a {br(hi)}), e a RAIS, "
             f"registro administrativo que não depende de entrevista, mostra o hiato dos vínculos subindo "
             f"{br(-p.delta_RAIS)} p.p. (de {br(p.H_RAIS_2019)}% para {br(p.H_RAIS_2022)}%; "
             f"{round(p.pct_sem_raca_2019)}% a {round(p.pct_sem_raca_2022)}% dos vínculos sem raça)")
    ficha = " ".join((RAIZ / "docs" / "studies" / "FR3" / "ficha.md").read_text(encoding="utf-8").split())
    assert frase in README_N and frase in ficha
    assert p.delta_RAIS < 0                        # contra a tese: publicado como está


def test_f3_categoria_regra():
    from src.auditoria.faseR_f3_rais import categoria
    assert categoria(5, 2.9, 2.8) == "(0) sem poder"
    assert categoria(5, 6, 1) == "(A) aparece" and categoria(0.5, 6, 1) == "(B) não aparece"
    assert categoria(3, 6, 1) == "(C) parcial"


# --- Roteiro 2, R2.1: data e forma com erro amostral ------------------------------------------------------- #
def test_r21_regras_e_readme():
    import pandas as pd
    r = pd.read_csv(AUD / "faseR2_r21.csv").set_index("item")
    v = lambda k: float(r.loc[k, "valor"])  # noqa: E731
    assert abs(v("sup-Wald observado") - float(r.loc["sup-Wald observado", "referencia"])) < 1e-6   # reproduz a R8.1.3
    assert abs(v("D observado (AIC degrau − AIC rampa)") - float(r.loc["D observado (AIC degrau − AIC rampa)", "referencia"])) < 1e-6
    assert v("T1 existe mudança de patamar") == float(v("T1 p usado (máx. desenho, AR1)") < 0.05)
    identificada = v("D observado (AIC degrau − AIC rampa)") >= max(2.0, v("T3 quantil 95% de D sob degrau"))
    assert v("T3 rampa identificada") == float(identificada)
    if not identificada:
        assert "queda foi gradual" not in README_N and "numa queda gradual" not in README_N
        assert "não dá para distinguir uma queda gradual de uma mudança de patamar" in README_N
    # desde o Desvio 80, o README cita o envelope de sementes (faseR2_d80), não a realização da R2.1
    assert f"IC de {r.loc['T2 IC95 data início', 'rotulo']} a" not in README_N


def test_relatorio_r21_regenera_igual():
    from src.auditoria import faseR2_r21_quebra as r21
    assert r21.relatorio() == r21.RELATORIO.read_text(encoding="utf-8")


def test_d80_regra_readme_e_adendos():
    import pandas as pd
    from src.auditoria import faseR2_d80_data as d80
    r = pd.read_csv(AUD / "faseR2_d80.csv").set_index("item")
    v = lambda k: float(r.loc[k, "valor"])  # noqa: E731
    rot = lambda k: r.loc[k, "rotulo"]  # noqa: E731
    p, e = v("principal P(τ ≥ 2022T1)"), 1.96 * v("principal EP Monte Carlo")
    fora = p + e < d80.CORTE and v("envelope sementes com fim ≥ 2022T1") == 0
    classe = "fora" if fora else ("dentro" if p - e > d80.CORTE else "borda")
    assert rot("H6 classe") == classe
    ic_env = f"IC de {rot('envelope IC início (menor)')} a {rot('envelope IC fim (maior)')} (envelope de 10 simulações)"
    assert ic_env in README_N
    assert ("2022T1 fica fora, mas perto do limite" in README_N) == (classe == "fora")
    assert "a mesma amostra é visitada por até cinco trimestres" not in README_N
    assert v("correlação média de Σ, defasagem 20") > 0.1      # persistência além das 5 visitas
    for ficha in ("B1", "R8.1.3"):
        t = " ".join((RAIZ / "docs" / "studies" / ficha / "ficha.md").read_text(encoding="utf-8").split())
        assert f"IC {rot('principal IC início')} a {rot('principal IC fim')} (principal)" in t
        assert f"{rot('envelope IC início (menor)')} a {rot('envelope IC fim (maior)')} (envelope)" in t
        assert f"p + 1,96·EP = {f'{p + e:.3f}'.replace('.', ',')} contra 0,025" in t


def test_relatorio_d80_regenera_igual():
    from src.auditoria import faseR2_d80_data as d80
    assert d80.relatorio() == d80.RELATORIO.read_text(encoding="utf-8")


def test_secao_saude_moradia_violencia_igual_as_fichas():
    """24/12/2026: a seção da Fase 6 é copiada por script da §11 aprovada de cada ficha (SA, HB, VI)."""
    from src.auditoria import readme_fase6 as f6
    assert README == f6.aplicar(README), "rode python -m src.auditoria.readme_fase6"
    rn = " ".join(README.split())
    # 24/12/2026: ressalva trocada com aprovação do Felipe, depois da F3; contagens lidas de fase6_f3.csv
    c = f6.contagens_f3()
    assert f"chega aos mesmos valores em {c['reproduz']} de {c['itens']} itens conferidos" in rn
    assert f"e os {c['texto_igual']} números do texto que não são constantes saem iguais" in rn
    assert f"Os {c['fora']} itens de fora são do DATASUS e têm causa achada" in rn
    assert "A independência é de código, não de pessoa" in rn
    assert "não substitui o revisor humano nem a reprodução em outra máquina" in rn
    assert "ainda **não** passaram por reprodução independente" not in rn
    assert "foram refeitos por um segundo cálculo, sem o código do Hub, mas ainda não por outra pessoa" in rn


def test_revisao5_textos_ressalvas_das_fichas():
    """Revisão 5, textos (24/12/2026): ressalvas das fichas no README, com os números das tabelas versionadas."""
    rn = " ".join(README.split())
    # manchete: os dois cenários da troca de 6,1 p.p. junto do item 2 (R8.2.4)
    assert (f"Num cenário de troca de {N['t_medido']} p.p. de branca para negra, a queda vai a {N['troca_rho']} p.p. "
            f"se quem troca ganha como quem foi observado trocando, ou a {N['adverso_t_medido']} p.p. (o hiato "
            "aumenta)") in rn
    # D4: capital × resto da UF só como exploratória; a pré-registrada ao lado (decisão de 13/11/2026, D4 §14)
    assert f"(+{N['d4_explor']} log-pontos; IC {N['d4_explor_LI']} a {N['d4_explor_LS']})" in rn
    assert f"a diferença é {N['d4_prereg']} (IC {N['d4_prereg_LI']} a {N['d4_prereg_LS']}) e não se distingue" in rn
    assert "Numa análise exploratória, acrescentada depois do registro prévio" in rn
    assert "Dentro da mesma UF, o hiato é maior na capital" not in rn
    # R8.3.6: as duas medidas de patrimônio
    assert (f"é {N['pof_razao']} vez o de pessoas negras (IC {N['pof_LI']} a {N['pof_LS']}); sem veículos, "
            f"{N['pof_sem_veiculos']}") in rn
    # R8.3.5: atrito da carteira
    assert f"Cerca de {N['h42_nao_reencontrados']}% das pessoas não são reencontradas" in rn
    assert "os dados não identificam nem o sinal da diferença" in rn
    # S1.3: sem sensibilidade ao piso e ao teto; R8.2.9: ordem dos ajustes
    assert "não foi feito teste de sensibilidade a eles" in rn
    assert "na ordem inversa a PNAD passaria no critério" in rn
    # trilha EF: etapas não se somam (EF8 §12)
    assert "as etapas **não se somam**" in rn and "o funil explica" not in rn.lower()


def test_revisao5_manchetes_d1_i1_cotas_ef6():
    """Revisão 5, Fase B, item 13 (24/12/2026): números das manchetes D1, I1, cotas e EF6 que nenhum teste pegava."""
    rn = " ".join(README.split())
    # D1 (faseR_d1_shapley.csv, Negra, 2025T3–2026T2): parte associada, sobra e as duas escalas
    assert f"cerca de {N['d1_assoc']}% do hiato de renda entre brancos e negros ocupados" in rn
    assert f"Os {N['d1_sobra']}% restantes equivalem a cerca de {N['d1_sobra_renda']}% de renda média" in rn
    assert f"a parte associada é {N['d1_assoc_log']}%; a escala muda a leitura em cerca de {N['d1_escala']} p.p." in rn
    assert (f"sobra uma diferença de cerca de {N['d1_sobra_renda']}% na renda média ({N['d1_sobra_renda_log']}% em "
            "médias geométricas)") in rn
    # I1 (r8_f3_i1_decisao.json e r8_f3_i1_cortes.csv)
    assert (f"ficam a {N['i1_dif']} p.p. uma da outra no hiato de renda do trabalho entre brancos e negros (sem "
            f"diferença detectada; menor diferença detectável ≈ {N['i1_emd']} p.p.); entre quem ganha até "
            f"{N['i1_corte_max']}, a distância cai para no máximo {N['i1_dif_cortes_max']} p.p.") in rn
    assert (f"a correlação entre os estados foi {N['i1_pearson']}, abaixo do limiar de {N['i1_limiar']}. Corrigida "
            f"pelo ruído amostral da PNADC por UF, seria {N['i1_disatenuada']}") in rn
    # cotas: o poder do EMD é o do código (faseR_g1_boot.Z_EMD)
    assert f"o desenho só detectaria com {N['g1_poder']}% de chance um efeito de cerca de" in rn
    # EF6 (r8_f5_ef6_alto_retorno.csv, Medicina pela CINE 0912, 2023)
    assert f"({N['med_pct_negros']}% × {N['med_pct_brancos']}% em 2023, razão {N['med_cine']}" in rn


# --- revisão 6, Fase 1 (texto) ------------------------------------------------------------------------------ #
def test_r6_m5_duas_janelas_da_queda_de_2021_ligadas():
    rn = " ".join(README.split())
    assert (f"Contada a partir de 2020T3, a janela usada no resto desta seção, a queda é de {N['d_negra_2021']} p.p. "
            f"(IC95% {N['d_negra_2021_lo']} a {N['d_negra_2021_hi']};") in rn


def test_r6_m9_d44_com_escala():
    rn = " ".join(README.split())
    assert f"a diferença é de {N['d44_setor']}% no setor e de {N['d44_distrito']}% no distrito" in rn
    assert "Setor censitário não é bairro" in rn


def test_r6_m3_d2_nao_e_a_sobra_da_d1():
    rn = " ".join(README.split())
    assert "a parte não associada às características observáveis é o dobro" not in rn
    assert "e é o dobro entre pessoas com diploma superior" not in rn
    assert "o hiato com controles só de idade, sexo e território é o dobro" in rn


def test_r6_m2_secoes_antigas_marcadas():
    i = README.index("## Explorações de outubro de 2026 (sem ficha)")
    for titulo in ("### Escolaridade no topo 10% de cada raça", "### Escolaridade por quartil de renda de cada raça",
                   "### Hiato no setor público e no privado", "### Onde fica R$ 3.000 na renda de cada raça"):
        assert README.index(titulo) > i, titulo
    assert "Quanto mais alto na distribuição de renda, maior o hiato educacional" not in README
    assert "em todos os trimestres" not in README
    assert " pra " not in README and "DENTRO" not in README


def test_r6_m8_quem_informa_numerador_e_denominador():
    rn = " ".join(README.split())
    assert rn.count("é informada por terceiros") >= 3      # SA1, VI1 e VI2 (escolaridade: "também é informada")
    assert "A escolaridade no óbito também é informada por terceiros" in rn


# --- revisão 6, Fase 2 (M1): IC da mudança e ressalva de reclassificação nas tendências -------------------- #
def test_r6_m1_ic_da_mudanca():
    rn = " ".join(README.split())
    assert (f"cresceu de {N['e1_freq1824_2012']} para {N['e1_freq1824']} p.p. (+{N['r6_e1_freq1824_d']} p.p.; "
            f"IC95% {N['r6_e1_freq1824_lo']} a {N['r6_e1_freq1824_hi']})") in rn
    assert (f"para {N['e1_em19']} pontos ({N['r6_e1_em19_d']}; IC95% {N['r6_e1_em19_lo']} a {N['r6_e1_em19_hi']})") in rn
    assert (f"para {N['e1_sup']} pontos (+{N['r6_e1_sup_d']}; IC95% {N['r6_e1_sup_lo']} a {N['r6_e1_sup_hi']})") in rn
    assert (f"de {N['t1_2025']}% em 2025 ({N['r6_t1_d']} p.p. a menos; IC95% {N['r6_t1_lo']} a {N['r6_t1_hi']},") in rn
    assert rn.count("[B2](docs/studies/B2/ficha.md)") >= 4      # manchete/B2, E1, T e topo 10%


def test_r6_m1_csv_t1_bate_com_a_tabela():
    import pandas as pd
    t = {r["estatistica"]: float(r["valor"]) for r in fr._linhas("revisao6_f2_mudancas.csv")}
    t1 = pd.read_parquet(RAIZ / "data" / "processed" / "t1_renda_domiciliar_per_capita.parquet")
    t1 = t1[(t1.recorte == "raca_pessoa") & (t1.grupo == "Negra")].set_index("ano").hiato_percentual
    assert abs(t["T1 hiato Negra 2012"] - t1[2012]) < 1e-9 and abs(t["T1 hiato Negra 2025"] - t1[2025]) < 1e-9
    assert abs(t["T1 mudança Negra 2012→2025"] - (t1[2025] - t1[2012])) < 1e-9


def test_r6_m10_m11_m12_textos_saem_dos_csv():
    rn = " ".join(README.split())
    assert (f"o EP por réplicas fica {N['r6_m10_e0_pct']}% acima do linearizado no hiato bruto e "
            f"{N['r6_m10_e8_pct']}% abaixo no condicional (E8)") in rn
    assert "Não vale para regressões" not in rn
    lim = " ".join((RAIZ / "docs" / "LIMITACOES_E_METODOLOGIA.md").read_text(encoding="utf-8").split())
    assert (f"nas {N['r6_m11_celulas']} células Branca × Negra e Branca × Indígena do Brasil e das regiões, usar o "
            f"menor dos dois deixaria a meia-largura do IC no máximo {N['r6_m11_max_pct']}% maior") in lim
    assert f"({N['r6_m12_upas_2012T1']} em 2012T1 e {N['r6_m12_upas_2026T2']} em 2026T2)" in lim
    assert f"muda, no máximo, na ordem de {N['r6_m12_dif_max']} (relativo)" in lim
    assert "Múltiplas comparações: sem correção formal" not in lim


def test_r6_m1_graficos_usam_p_ajustado():
    from src.processing import graficos_fase1 as g
    assert g.P_GRAFICO == "p_valor_bh" and "FDR" in g.LEGENDA_P
    fontes = [(RAIZ / "src" / "processing" / f).read_text(encoding="utf-8") for f in ("graficos_arvore.py", "graficos_fase1.py")]
    assert all('"p_valor"]' not in s and 'values="p_valor"' not in s and 'd["p_valor"]' not in s for s in fontes)


def test_r6_m4_onda1_c1_c5_saem_das_tabelas():
    """Revisão 6, M4: números do README que não tinham teste (L031, L060–L062)."""
    assert f"é de {N['h_2026t2']}% (2026 T2): pessoas negras ganham {N['neg_ganha_pct']}% do que" in README_N
    assert f"mulheres negras ganham {N['c1_mn_sobre_hb']}% do que ganham homens brancos" in README_N
    assert (f"{N['c5_dom_N']}% das mulheres negras ocupadas com renda são trabalhadoras domésticas, contra "
            f"{N['c5_dom_B']}% das brancas") in README_N


def test_r6_m4_d2_dobro_entre_diplomados():
    """Revisão 6, M4: "o dobro do dos outros níveis" (D2 §12, H1): o hiato condicional (idade, sexo, território) dos
    diplomados é cerca de 2× a média dos outros níveis nas duas janelas (2,1 e 2,4 em 29/12/2026)."""
    import pandas as pd
    assert "território é o dobro do dos outros níveis" in README_N
    d = pd.read_parquet(RAIZ / "data" / "processed" / "d2_hiato_por_nivel.parquet")
    d = d[(d.raca == "Negra") & d.especificacao.str.startswith("condicional") & ~d.nivel.str.contains("−")]
    for _, g in d.groupby("periodo"):
        x = g.set_index("nivel").estimativa
        sup = x.pop("Superior completo")
        assert 1.75 <= sup / x.mean() <= 2.75 and sup > x.max()
