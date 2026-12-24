"""Revisão 5, item 8: o relatório é a saída do script e os vereditos não mudam sem regerar."""
from src.auditoria import revisao5_comparar as C


def _ler(f):
    return f.read_text(encoding="utf-8").replace("\r\n", "\n")


def test_relatorio_e_csv_sao_a_saida_do_script():
    L = C.linhas()
    assert _ler(C.MD) == C.relatorio(L), "rode python -m src.auditoria.revisao5_comparar"


def test_alvos_reproduzem_e_so_v2_com_faixas_proprias_diverge():
    L = C.linhas()
    for l in L:
        if l["alvo"] in ("V2h", "V3", "V4") or (l["alvo"] == "V1" and l["tolerancia"] != "0,05 (MC)"):
            assert l["veredito"] == "reproduz", l
        if l["alvo"] == "V1b":
            assert l["veredito"] == "consistente (Monte Carlo)", l
    assert any(l["alvo"] == "V2" and l["veredito"] == "investigar" for l in L)  # explicado pelas faixas de idade


def test_relatorio_registra_mudancas_posteriores_e_nao_altera_o_hub():
    t = _ler(C.MD)
    assert "Mudanças feitas depois de ver a comparação" in t
    assert "Nenhum resultado do Hub foi alterado" in t
