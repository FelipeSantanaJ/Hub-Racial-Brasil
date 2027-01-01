"""Revisão 5, item 15 (24/12/2026): os roteiros do revisor e de outra máquina são a saída do script e cobrem as
manchetes com origem identificada."""
from src.auditoria import proveniencia_readme as P
from src.auditoria import roteiros_revisao as RR


def test_roteiros_sao_a_saida_do_script():
    assert RR.REVISOR.read_text(encoding="utf-8") == RR.revisor(), "rode python -m src.auditoria.roteiros_revisao"
    assert RR.OUTRA.read_text(encoding="utf-8") == RR.outra_maquina(), "rode python -m src.auditoria.roteiros_revisao"


def test_revisor_lista_toda_linha_identificada_com_tabela_e_chave():
    t = RR.revisor()
    for r in P.ler_registro():
        if r["situacao"] == "identificada":
            assert RR._cel(r["trecho"]) in t, r["id"]
            assert r["chave"] and r["tabela"], r["id"]
    for f in ("D1", "I1", "G1", "FR3", "EF6"):    # manchetes do item 13
        assert f"### {f} (" in t, f


def test_outra_maquina_avisa_o_que_nao_foi_feito_e_o_obstaculo_conhecido():
    t = RR.outra_maquina()
    assert "só rodou na máquina do autor" in t and "revisao6_reproducao" in t   # revisão 6, Fase 4
    assert "Sem tempo para o roteiro inteiro" in t
    assert "HUB_VENV_DATASUS" in t and "bin/python" in t and "não rodaram fora do Windows" in t   # revisão 6, M6
    assert "--aceitar-nova-versao" in t and "Não atualize" in t
