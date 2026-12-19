"""T8 (revisão de 17/12/2026, achado 16): o índice de desvios é gerado por script e cobre tudo o que as fichas citam."""
import re
from pathlib import Path

from src.auditoria import indice_desvios as I

RAIZ = Path(__file__).resolve().parents[1]


def test_arquivo_versionado_e_a_saida_do_script():
    assert I.SAIDA.read_text(encoding="utf-8") == I.gerar(), "rode python -m src.auditoria.indice_desvios"


def test_numerados_continuos_e_sem_duplicata():
    ids = [d["id"] for d in I.desvios()]
    assert len(ids) == len(set(ids))
    num = sorted(int(i) for i in ids if i.isdigit())
    assert num == list(range(1, max(num) + 1))


def test_todo_desvio_citado_nas_fichas_esta_no_indice():
    ids = {d["id"] for d in I.desvios()}
    citados = set()
    for p in (RAIZ / "docs" / "studies").glob("*/ficha.md"):
        t = p.read_text(encoding="utf-8")
        citados |= set(re.findall(r"Desvios? (IR\d-\d|\d{1,3})\b", t))
    assert not (citados - ids), sorted(citados - ids)


def test_todo_desvio_tem_data_resumo_e_decisao():
    for d in I.desvios():
        assert re.fullmatch(r"\d\d/\d\d/2026", d["data"]), d
        assert d["resumo"] and d["decisao"], d
