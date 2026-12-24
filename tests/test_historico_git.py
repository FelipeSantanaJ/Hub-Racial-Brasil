"""Revisão 5, item 14 (24/12/2026): testes que precisam do histórico do git.

No CI o checkout é completo (fetch-depth 0, com tags) e HUB_EXIGE_HISTORICO=1: sem histórico, estes testes reprovam
em vez de pular, e os indicadores deixam de vir do relatório versionado. Localmente, num clone raso, eles pulam.
"""
import os
import subprocess
from pathlib import Path

import pytest

from src.auditoria import proveniencia_readme as P

RAIZ = Path(__file__).resolve().parents[1]
EXIGE = os.environ.get("HUB_EXIGE_HISTORICO") == "1"


def _raso() -> bool:
    r = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=RAIZ, capture_output=True, text=True)
    return r.returncode != 0 or r.stdout.strip() != "false"


def _tags() -> set[str]:
    return set(subprocess.run(["git", "tag"], cwd=RAIZ, capture_output=True, text=True).stdout.split())


def _historico_ok() -> bool:
    return not _raso() and P.tem_historico() and {"baseline-20261020", "v-rumo8"} <= _tags()


def test_ci_tem_historico_completo():
    """Com HUB_EXIGE_HISTORICO=1 (CI), clone raso ou sem as tags V0/V1 é falha, não pulo."""
    if not EXIGE:
        pytest.skip("só exigido no CI (HUB_EXIGE_HISTORICO=1)")
    assert not _raso(), "checkout raso: o ci.yml precisa de fetch-depth: 0"
    assert P.tem_historico(), f"sem a base da r25 ({P.R25_BASE})"
    assert {"baseline-20261020", "v-rumo8"} <= _tags(), "sem as tags V0/V1: o ci.yml precisa de fetch-tags: true"


historico = pytest.mark.skipif(not _historico_ok() and not EXIGE, reason="sem histórico do git (clone raso)")


@historico
def test_reproduzidos_recalculado_pelo_git_bate_com_o_relatorio():
    """Com histórico, o indicador "reproduzido" é recalculado (tabelas iguais na r25 e sem mudança desde então) e
    tem de bater com o relatório versionado; sem histórico, o código só copiaria o relatório."""
    n, ids = P.reproduzidos()
    t = P.RELATORIO.read_text(encoding="utf-8")
    assert f"| Reproduzidos de ponta a ponta (microdado → tabela → README) | {n} |" in t
    assert f"Linhas: {', '.join(ids) or 'nenhuma'}." in t


@historico
def test_versoes_recalculadas_sem_mudanca_sem_registro():
    """Refaz a comparação de versões (revisão 5, item 9) até o HEAD, em vez de só ler o CSV versionado: nenhuma
    mudança de resultado sem registro em nenhum par, e de V2 (main 22/12) ao HEAD só tabelas novas (nenhum resultado
    publicado muda). Lento (~4 min)."""
    import pandas as pd
    from src.auditoria import revisao5_versoes as V
    d = pd.DataFrame(V.comparar())
    assert not (d.categoria == "sem registro").any(), d[d.categoria == "sem registro"][["par", "arquivo"]].to_string()
    assert set(d[d.par == "V2→V3"].categoria) <= {"tabela nova"}, d[d.par == "V2→V3"].to_string()
    conf = V.conferir_changelog()
    assert all(c["confere"] for c in conf)
