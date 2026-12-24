"""Revisão 5 (22/12/2026), achado A4: abrir um arquivo publicado distingue ok, inexistente, dependência ausente e
ilegível, e nenhum desses vira teste aprovado nem pulado em silêncio."""
import builtins
from pathlib import Path

import pytest

from src.auditoria import faseR_numeros_readme as fr
from src.auditoria import r8_f8_lint as lint

RAIZ = Path(__file__).resolve().parents[1]


def test_deck_publicado_ok():
    estado, n, motivo = fr.estado_pptx(RAIZ / "docs" / "Datahub_Racial_Brasil_Fase1.pptx")
    assert (estado, motivo) == ("ok", "") and n > 0


def test_inexistente(tmp_path):
    estado, n, motivo = fr.estado_pptx(tmp_path / "nao_existe.pptx")
    assert estado == "inexistente" and n is None and "nao_existe.pptx" in motivo


def test_ilegivel(tmp_path):
    p = tmp_path / "corrompido.pptx"
    p.write_bytes(b"isto nao e um zip")
    estado, n, motivo = fr.estado_pptx(p)
    assert estado == "ilegivel" and n is None and "corrompido.pptx" in motivo


def test_dependencia_ausente(tmp_path, monkeypatch):
    p = tmp_path / "qualquer.pptx"
    p.write_bytes(b"x")
    real = builtins.__import__

    def sem_pptx(nome, *a, **k):
        if nome == "pptx" or nome.startswith("pptx."):
            raise ImportError("simulado")
        return real(nome, *a, **k)

    monkeypatch.setattr(builtins, "__import__", sem_pptx)
    estado, n, motivo = fr.estado_pptx(p)
    assert estado == "dependencia_ausente" and n is None and "requirements.lock" in motivo


def test_estados_declarados():
    assert set(fr.ESTADOS_ARQUIVO) == {"ok", "inexistente", "dependencia_ausente", "ilegivel"}


def test_lint_nao_pula_deck_ausente(tmp_path):
    regras = tmp_path / "regras.toml"
    regras.write_text('[escopo]\narquivos = []\npastas = []\npptx = ["sumiu.pptx"]\nignorar_pastas = []\n'
                      'ignorar_arquivos = []\nsecoes_isentas = "x"\nsecoes_aspas_valem = "x"\n'
                      '[[regra]]\nid = "r"\npadrao = "zzz"\npor_que = "teste"\nexceto_se = []\n', encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="sumiu.pptx"):
        lint.rodar(raiz=tmp_path, regras=regras)
