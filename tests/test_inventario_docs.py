"""Inventário dos documentos citados pelo README e pelo PAUTAS (revisão 4, melhoria 5; revisão 5, achado A6).

No CI (checkout raso, sem histórico) a hora de revisão do texto vem do próprio arquivo versionado; o resto (lista de
documentos, tabelas, metas, os seis indicadores) é recalculado. Com o histórico do git, confere também a hora.
A revisão 5 separou o indicador único ("em dia"/"pendente") em seis (A–F); estes testes garantem a separação.
"""
import json
import os
import shutil
import subprocess

import pytest

from src.auditoria import inventario_docs as I


@pytest.fixture(scope="module")
def versionado():
    return I.SAIDA.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def ls(versionado):
    return I.linhas(revisto=I.ler_revisto(versionado))


def test_inventario_e_a_saida_do_script(versionado):
    assert I.gerar(revisto=I.ler_revisto(versionado)) == versionado, "rode python -m src.auditoria.inventario_docs"


def test_cobre_todo_documento_citado_que_cita_tabela(versionado):
    geracao = I.geracao_tabelas()
    com_tabela = {d for d in I.documentos() if I.tabelas_citadas(d, geracao)}
    assert com_tabela == set(I.ler_revisto(versionado))
    assert {"docs/LIMITACOES_E_METODOLOGIA.md", "docs/ANALISE_CAUSAL_COTAS.md"} <= com_tabela


def test_seis_indicadores_com_definicao(versionado):
    assert set(I.INDICADORES) == set("ABCDEF")
    for k in "ABCDEF":
        assert f"| {k}. {I.INDICADORES[k]} |" in versionado
        assert f"\n{k}. **" in I.__doc__, f"definição de {k} na docstring"


def test_relatorio_nao_confunde_indicador_com_auditoria(versionado):
    assert "Nenhum indicador, nem todos juntos, é auditoria científica concluída" in versionado
    assert "pendentes" not in versionado.split("| Documento |")[0]   # a manchete antiga ("0 pendentes") não volta


def test_atualizado_e_comparado_por_hora_e_nao_por_dia(ls):
    for l in ls:
        if l["doc"].startswith(I.REGISTROS):
            assert l["A"].startswith("n/a"), l["doc"]
        else:
            assert (l["A"] == "sim") == (l["revisto_em"] >= l["gerada_em"]), l["doc"]
    # regressão: no mesmo dia, tabela 7 min depois do texto = não atualizado (antes saía "em dia")
    assert I._sim("2026-12-22 21:14" >= "2026-12-22 21:21") == "não"


def test_atualizado_nao_implica_conferido(ls):
    """A e C são independentes: há documento atualizado sem conferência e conferido sem estar atualizado."""
    assert any(l["A"] == "sim" and l["C"] == "não" for l in ls)
    assert all(l["C"] in {"não", "teste", "marca", "teste + marca"} for l in ls)


def test_validacao_independente_vale_so_depois_da_geracao():
    estudo, quando, tabs = I.VALIDACOES_INDEPENDENTES[0]
    assert estudo == "R8.1.6" and "renda" in tabs
    assert I.validacao_independente("hiato_racial", "2026-11-02T12:06:31+00:00") == "R8.1.6"
    assert I.validacao_independente("renda", "2026-11-14T21:29:50+00:00") == ""      # regerada depois
    assert I.validacao_independente("tabela_qualquer", "2026-01-01T00:00:00+00:00") == ""


def test_vinculado_confere_nome_e_linhas(tmp_path, monkeypatch):
    import pandas as pd
    monkeypatch.setattr(I, "PROCESSED", tmp_path)
    pd.DataFrame({"x": [1, 2, 3]}).to_parquet(tmp_path / "t.parquet")
    assert I.vinculado("t", {"arquivo": "t.parquet", "n_linhas": 3})
    assert not I.vinculado("t", {"arquivo": "t.parquet", "n_linhas": 4})
    assert not I.vinculado("t", {"arquivo": "outra.parquet", "n_linhas": 3})


def test_metas_do_repo_descrevem_seus_parquets():
    ms = I.metas()
    ruins = [n for n, m in ms.items() if not I.vinculado(n, m)]
    assert not ruins, ruins


def test_marca_de_conferencia_tem_data_e_motivo():
    for d in I.documentos():
        t = (I.RAIZ / d).read_text(encoding="utf-8")
        assert t.count("conferido-contra-tabelas") == len(I._CONFERIDO.findall(t)), d


def test_marca_exige_motivo(tmp_path, monkeypatch):
    monkeypatch.setattr(I, "RAIZ", tmp_path)
    (tmp_path / "x.md").write_text("texto\n<!-- conferido-contra-tabelas: 2026-12-22 (tabelas idênticas) -->\n"
                                   "<!-- conferido-contra-tabelas: 2026-11-01 (antes) -->\n", encoding="utf-8")
    assert I.conferido_em("x.md") == "2026-12-22"
    (tmp_path / "y.md").write_text("<!-- conferido-contra-tabelas: 2026-12-22 -->\n", encoding="utf-8")
    assert I.conferido_em("y.md") == ""


def test_restrito_marca_f(tmp_path, monkeypatch):
    assert I._RESTRITO.search("Resultado X: DEPENDE DE ACESSO RESTRITO (FASE_P2).")
    assert not I._RESTRITO.search("dados públicos do IBGE")


def _git_com_historico() -> bool:
    if not shutil.which("git"):
        return False
    r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=I.RAIZ, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == "false"


# Revisão 5, item 14: no CI (HUB_EXIGE_HISTORICO=1, checkout completo) este teste roda e não pode pular.
@pytest.mark.skipif(not _git_com_historico() and os.environ.get("HUB_EXIGE_HISTORICO") != "1",
                    reason="sem histórico do git (clone raso)")
def test_horas_de_revisao_batem_com_o_git(versionado):
    assert I.ler_revisto(versionado) == {l["doc"]: l["revisto_em"] for l in I.linhas()}
