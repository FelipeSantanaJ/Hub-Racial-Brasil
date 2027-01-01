"""Revisão 5 (22/12/2026), achado A5 / Correção 8: todo número do README tem entrada no registro de proveniência,
e o registro acompanha o README (linha editada sem atualizar o registro = reprovação)."""
import re

from src.auditoria import proveniencia_readme as P


def test_registro_sem_problemas():
    e = P.problemas()
    assert not e, "\n".join(e[:20])


def test_relatorio_em_dia():
    assert P.RELATORIO.read_text(encoding="utf-8") == P.relatorio(), "rode python -m src.auditoria.proveniencia_readme"


def test_indicadores_separados_no_relatorio():
    t = P.RELATORIO.read_text(encoding="utf-8")
    k = P.indicadores()
    assert f"| Proveniência identificada (ficha, tabela, chave, gerador, período) | {k['identificados']} |" in t
    assert f"| Pegos por teste automático (mutação) | {k['testados']} |" in t
    assert "não se somam" in t and "| Reproduzidos de ponta a ponta (microdado → tabela → README) |" in t
    assert "Não é reprodução em outra máquina nem por outra pessoa" in t


def test_readme_coerente_com_reproduzidos():
    """O README fala dos reproduzidos sem número (um número ali entraria na própria contagem) e aponta para o
    relatório; a frase tem de bater com o indicador calculado. Até 23/12 o README dizia 'nenhum' com 4 reproduzidos."""
    t = P.README.read_text(encoding="utf-8")
    n, ids = P.reproduzidos()
    pct = n / P.indicadores()["numeros"]
    assert "nenhum foi reproduzido" not in t.lower() or n == 0
    if n == 0:
        assert "nenhum foi reproduzido de ponta a ponta" in t
    else:
        # 24/12/2026: com a seção da fase 6 passou de 4 para 87 de 409; "pequena parte" virou "minoria"
        assert pct < 0.5, "o README diz 'minoria': rever a frase"
        assert t.count("só uma minoria") >= 2 and "reproduzida de ponta a ponta" in t
        # 31/12/2026 (revisão 6): com a reprodução da manchete, T, E1, C, D e D1 a seção de saúde, moradia e
        # violência deixou de ser a maior parte; a oração saiu do README e não pode voltar.
        assert "a maior parte é da seção de saúde, moradia e violência" not in t


def test_identificada_nao_e_inventada():
    """Só 'identificada' com todos os campos; o resto fica 'pendente' (e não vazio)."""
    for r in P.ler_registro():
        assert r["situacao"] in P.SITUACOES, r["id"]
        if r["situacao"] == "pendente":
            continue
        assert all(r[c] for c in ("ficha", "tabela", "chave", "gerador", "metodo", "populacao", "periodo", "unidade"))


def test_detecta_linha_editada_e_linha_nova():
    reg = P.ler_registro()
    texto = P.README.read_text(encoding="utf-8")
    alvo = next(r for r in reg if r["situacao"] == "identificada")
    num = alvo["numeros"].split(" | ")[0]
    editado = texto.replace(alvo["trecho"], alvo["trecho"].replace(num, num + "9", 1), 1)
    e = P.problemas(reg, editado)
    assert any(alvo["id"] in x and "não está mais no README" in x for x in e)
    assert any("sem entrada no registro" in x for x in e)


def test_detecta_fonte_inexistente():
    reg = [dict(r) for r in P.ler_registro()]
    alvo = next(r for r in reg if r["situacao"] == "identificada")
    alvo["tabela"] = "data/processed/nao_existe.parquet"
    alvo["gerador"] = "src/nao_existe.py"
    alvo["ficha"] = "docs/studies/XX/ficha.md"
    e = P.problemas(reg)
    for pal in ("tabela inexistente", "gerador inexistente", "ficha inexistente"):
        assert any(alvo["id"] in x and pal in x for x in e), pal


def test_detecta_unidade_e_situacao_invalidas():
    reg = [dict(r) for r in P.ler_registro()]
    reg[0]["unidade"], reg[0]["situacao"] = "quilos", "verificado"
    e = P.problemas(reg)
    assert any("unidade fora da lista" in x for x in e) and any("situação inválida" in x for x in e)


def test_contagem_ignora_anos_datas_e_marcadores():
    t = "1. Em 2012T1 e 28/11/2026 o hiato era 74,2% (n = 58)."
    assert P.numeros_por_linha(t) == {1: (t, ["74,2", "58"])}
    assert P.numeros_por_linha("Ver [link](docs/x_2026.md) e `cod 12`.") == {}


def test_periodo_das_identificadas_no_formato():
    """Trimestre (2025T3, 2025T3–2026T2) ou, para fonte anual (INEP, POF, Censo, RAIS), ano (2023, 2016–2019);
    o formato anual entrou na revisão 5, Fase B (24/12/2026)."""
    for r in P.ler_registro():
        if r["situacao"] == "identificada":
            # trimestre da PNADC; ano ou intervalo de anos para fontes anuais (Censo, SIM, SINASC, PNS, POF;
            # seção da fase 6, 24/12/2026)
            assert re.fullmatch(r"20\d\d(T[1-4])?(–20\d\d(T[1-4])?)?", r["periodo"]), r["id"]


def test_mutacao_alcanca_os_testes_que_leem_readme_n():
    """Revisão 5, textos (24/12/2026): a mutação trocava só README e os testes com README_N não a viam."""
    import pytest
    import tests.test_readme_faseR as T
    orig = T.README
    try:
        P.aplicar_readme(T, orig.replace("cerca de 71% do hiato", "cerca de 72% do hiato", 1))
        with pytest.raises(AssertionError):
            T.test_readme_instrucao_27_para_22_e_71_associado()
    finally:
        P.aplicar_readme(T, orig)
    T.test_readme_instrucao_27_para_22_e_71_associado()
