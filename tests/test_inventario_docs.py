"""Revisão independente 4, melhoria 5: o inventário dos documentos citados pelo README e pelo PAUTAS está em dia.

No CI (checkout raso, sem histórico) a data de revisão do texto vem do próprio arquivo versionado; o resto (lista de
documentos, tabelas citadas, data de geração e situação) é recalculado. Com o histórico do git, confere também a data.
"""
import shutil
import subprocess

import pytest

from src.auditoria import inventario_docs as I


@pytest.fixture(scope="module")
def versionado():
    return I.SAIDA.read_text(encoding="utf-8")


def test_inventario_e_a_saida_do_script(versionado):
    revisto = I.ler_revisto(versionado)
    assert I.gerar(revisto=revisto) == versionado, "rode python -m src.auditoria.inventario_docs"


def test_cobre_todo_documento_citado_que_cita_tabela(versionado):
    geracao = I.geracao_tabelas()
    com_tabela = {d for d in I.documentos() if I.tabelas_citadas(d, geracao)}
    assert com_tabela == set(I.ler_revisto(versionado))
    # os dois documentos dos achados 1 e 2 da revisão 4 estão no inventário
    assert {"docs/LIMITACOES_E_METODOLOGIA.md", "docs/ANALISE_CAUSAL_COTAS.md"} <= com_tabela


def test_situacao_segue_as_datas(versionado):
    for l in I.linhas(revisto=I.ler_revisto(versionado)):
        if l["doc"].startswith(I.REGISTROS):
            assert l["situacao"] == "registro datado", l["doc"]
        else:
            assert (l["situacao"] == "pendente") == (l["gerada_em"] > l["revisto_em"]), l["doc"]


def test_marca_de_conferencia_tem_data_e_motivo():
    """Toda marca `conferido-contra-tabelas` nos documentos do inventário segue o formato (data e motivo)."""
    for d in I.documentos():
        t = (I.RAIZ / d).read_text(encoding="utf-8")
        assert t.count("conferido-contra-tabelas") == len(I._CONFERIDO.findall(t)), d


def test_marca_de_conferencia_vale_como_revisao(tmp_path, monkeypatch):
    monkeypatch.setattr(I, "RAIZ", tmp_path)
    (tmp_path / "x.md").write_text("texto\n<!-- conferido-contra-tabelas: 2026-12-22 (tabelas idênticas) -->\n"
                                   "<!-- conferido-contra-tabelas: 2026-11-01 (antes) -->\n", encoding="utf-8")
    assert I.conferido_em("x.md") == "2026-12-22"
    (tmp_path / "y.md").write_text("<!-- conferido-contra-tabelas: 2026-12-22 -->\n", encoding="utf-8")
    assert I.conferido_em("y.md") == ""  # sem motivo não vale
    assert I.situacao("docs/auditoria/z.md", "2026-12-22", "2026-01-01") == "registro datado"
    assert I.situacao("docs/x.md", "2026-12-22", "2026-12-21") == "pendente"


def _git_com_historico() -> bool:
    if not shutil.which("git"):
        return False
    r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=I.RAIZ, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == "false"


@pytest.mark.skipif(not _git_com_historico(), reason="sem histórico do git (CI com checkout raso)")
def test_datas_de_revisao_batem_com_o_git(versionado):
    assert I.ler_revisto(versionado) == {l["doc"]: l["revisto_em"] for l in I.linhas()}
