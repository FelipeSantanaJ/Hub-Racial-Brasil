"""Desvio 83 (achados C1–C6, C11, C12 da R2.3): roteiro mestre, versão do microdado, MANIFEST e caminhos portáveis."""
from __future__ import annotations

import csv
import os
import re
from pathlib import Path

import pytest

from src import reproduzir as R

RAIZ = Path(__file__).resolve().parents[1]
README = (RAIZ / "README.md").read_text(encoding="utf-8")


def test_roteiro_cobre_todos_os_scripts():
    cat = [p.modulo for e in R.ETAPAS for p in e.passos]
    todos = R.todos_os_scripts()
    outros = R.BIBLIOTECAS | set(R.FERRAMENTAS)
    assert not (todos - set(cat) - outros), sorted(todos - set(cat) - outros)
    assert not ((set(cat) | outros) - todos), sorted((set(cat) | outros) - todos)
    assert not (set(cat) & outros)
    assert [e.numero for e in R.ETAPAS] == list(range(1, len(R.ETAPAS) + 1))


def test_plano_lista_comandos_e_readme_aponta():
    plano = R.plano()
    assert "python -m src.auditoria.r8_replicados extrair 2012 1 2019 4 2025 2 2026 2" in plano
    assert "python -m src.processing.apresentacao_final --publicar" in plano
    assert "`python -m src.reproduzir` lista o plano" in README
    assert "renomear para" not in README


def test_sem_caminho_absoluto_da_maquina_do_autor():
    achados = [str(p.relative_to(RAIZ)) for p in (RAIZ / "src").rglob("*.py")
               if re.search(r"[A-Za-z]:\\\\?Users\\\\?", p.read_text(encoding="utf-8"))]
    assert not achados, achados


# --- versão do microdado (C2, C11) ------------------------------------------------------------------------------- #
@pytest.fixture
def ext(tmp_path, monkeypatch):
    from src.ingestion import extrator_pnadc as E
    monkeypatch.setattr(E, "REGISTRO_ZIPS", tmp_path / "pnadc_zips.csv")
    return E


def _zip(tmp_path, conteudo: bytes) -> Path:
    z = tmp_path / "x.zip"; z.write_bytes(conteudo); return z


def test_extrator_registra_confere_e_barra_republicacao(ext, tmp_path):
    z = _zip(tmp_path, b"publicacao A")
    sha = ext.conferir_versao(2020, 1, "PNADC_012020_20250815.zip", z, False)   # sem registro: registra
    assert ext.ler_registro()[(2020, 1)]["sha256"] == sha
    assert ext.conferir_versao(2020, 1, "PNADC_012020_20250815.zip", z, False) == sha   # mesma versão: passa
    z2 = _zip(tmp_path, b"publicacao B")
    with pytest.raises(ext.VersaoDiferente):
        ext.conferir_versao(2020, 1, "PNADC_012020_20250815.zip", z2, False)    # mesmo nome, SHA diferente
    with pytest.raises(ext.VersaoDiferente):
        ext.conferir_versao(2020, 1, "PNADC_012020_20261201.zip", z, False)     # nome (data) diferente
    sha2 = ext.conferir_versao(2020, 1, "PNADC_012020_20261201.zip", z2, True)  # --aceitar-nova-versao
    r = ext.ler_registro()[(2020, 1)]
    assert r["sha256"] == sha2 and r["arquivo_zip"] == "PNADC_012020_20261201.zip"


def test_extrator_nome_inferido_sem_sha_tambem_barra(ext, tmp_path):
    ext.gravar_registro({(2015, 4): {"ano": 2015, "trimestre": 4, "arquivo_zip": "PNADC_042015_20250815.zip",
                                     "sha256": "", "tamanho_bytes": "", "situacao": "INFERIDO"}})
    z = _zip(tmp_path, b"qualquer")
    with pytest.raises(ext.VersaoDiferente):
        ext.conferir_versao(2015, 4, "PNADC_042015_20261201.zip", z, False)
    ext.conferir_versao(2015, 4, "PNADC_042015_20250815.zip", z, False)          # mesmo nome: registra o SHA
    assert ext.ler_registro()[(2015, 4)]["sha256"]


def test_extrator_falha_de_rede_nao_vira_indisponivel(monkeypatch):
    from src.ingestion import extrator_pnadc as E
    def falha(url, tentativas=4):
        raise ConnectionError("sem rede")
    monkeypatch.setattr(E, "listar_diretorio", falha)
    with pytest.raises(ConnectionError):
        E.encontrar_zip_trimestre(2020, 1)


def test_extrator_refaz_trimestre_sem_replicados(tmp_path, monkeypatch):
    """r25 A5: com --pesos-replicados, trimestre com _SUCCESS mas sem a partição dos replicados não é pulado."""
    from src.ingestion import extrator_pnadc as E
    monkeypatch.setattr(E, "OUTPUT_DIR", tmp_path / "parquet")
    monkeypatch.setattr(E, "OUTPUT_DIR_REPLICADOS", tmp_path / "pesos_replicados")
    monkeypatch.setattr(E, "encontrar_zip_trimestre", lambda a, t: None)   # chegou a tentar baixar
    p = tmp_path / "parquet" / "ano=2020" / "trimestre=1"
    p.mkdir(parents=True); (p / "_SUCCESS").write_text("1")
    sem, com = ["V2007"], ["V2007", E.PESOS_REPLICADOS[0]]
    assert E.processar_trimestre(2020, 1, None, sem, None) == "já processado"
    assert E.processar_trimestre(2020, 1, None, com, None) == "indisponível no servidor"
    r = tmp_path / "pesos_replicados" / "ano=2020" / "trimestre=1"
    r.mkdir(parents=True); (r / "parte_0000.parquet").write_bytes(b"")
    assert E.processar_trimestre(2020, 1, None, com, None) == "já processado"


def test_roteiro_r25_a6():
    """r25 A6: o que o roteiro não roda virou ferramenta; o resto recebe os argumentos de que precisa."""
    passos = {(p.modulo, p.args) for e in R.ETAPAS for p in e.passos}
    for m in ("auditoria.r8_f3_regenera_supressao", "auditoria.r8_f3_supressao_antes_depois",
              "auditoria.r8_f8_estado_atual", "auditoria.r8_f8_relatorio"):
        assert m in R.FERRAMENTAS
    assert ("ingestion.extrator_pnadc", ("--pesos-replicados",)) not in passos   # r25 A5: réplicas vêm do r8_replicados
    assert "len(sys.argv) > 1" in (RAIZ / "src/auditoria/r8_f6_hb0_verif.py").read_text(encoding="utf-8")


def test_insumos_externos_registro_bate_com_o_manifest():
    """r25 A3/A4: todo insumo do registro está no MANIFEST com o mesmo SHA-256 e a mesma URL; só o dic_setores fica
    sem URL (saiu do FTP e nenhum script o lê)."""
    from src.ingestion import insumos_externos as I
    from src.ingestion import manifest as M
    reg = {r["caminho"]: r for r in I.ler_registro()}
    texto = M.MANIFEST.read_text(encoding="utf-8")
    man = {i["item"]: i for i in M.itens(texto)}
    for c, r in reg.items():
        assert c in man and man[c]["sha"] == r["sha256"], c
        assert r["via"] in ("requests", "curl") or not r["url"], c
        assert (r["url"] and r["url"] in texto) or c == "externos/censo_2022/doc/dic_setores.xlsx", c
    assert "[URL exata a confirmar]" not in texto
    passos = [(p.modulo, p.args) for e in R.ETAPAS for p in e.passos]
    assert ("ingestion.insumos_externos", ("baixar",)) in passos
    assert passos.index(("ingestion.pnadc_visita1_v1", ())) > passos.index(("ingestion.extrator_pnadc_visita_anual", ()))


def test_pnadc_visita1_v1_colunas():
    from src.ingestion import pnadc_visita1_v1 as V
    assert len(V.COLUNAS_V1) == 63 and V.ANOS == [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]


def test_registro_de_zips_versionado_bate_com_o_manifest():
    with open(RAIZ / "data" / "raw" / "pnadc_zips.csv", encoding="utf-8", newline="") as f:
        reg = {(int(r["ano"]), int(r["trimestre"])): r for r in csv.DictReader(f)}
    assert len(reg) == 58 and min(reg) == (2012, 1) and max(reg) == (2026, 2)
    man = (RAIZ / "data" / "raw" / "MANIFEST.md").read_text(encoding="utf-8")
    for (a, t), r in reg.items():
        assert r["arquivo_zip"] in man, (a, t)
        if r["sha256"]:
            assert r["sha256"] in man, (a, t)                  # os verificados por download estão no MANIFEST


# --- MANIFEST (C5, C6) ------------------------------------------------------------------------------------------ #
def test_manifest_formula_de_particao_igual_a_da_fase_r(tmp_path):
    from src.auditoria.faseR_f2_reproducao import hash_particao
    from src.ingestion import manifest as M
    raw = tmp_path / "raw"; d = raw / "x" / "ano=2020" / "trimestre=1"; d.mkdir(parents=True)
    for n, c in (("parte_0000.parquet", b"a"), ("_SUCCESS", b"1"), ("_fonte.json", b"{}")):
        (d / n).write_bytes(c)
    assert M.sha_particao(d, raw) == hash_particao(raw, d)
    assert M.sha_particao(d, raw, excluir=()) != M.sha_particao(d, raw)


def test_manifest_cabecalho_honesto_e_secao_rais():
    man = (RAIZ / "data" / "raw" / "MANIFEST.md").read_text(encoding="utf-8")
    assert "Gerado por script; não editar à mão." not in man
    assert "python -m src.ingestion.manifest verificar" in man
    sec = man.split("<!-- rais:inicio -->")[1].split("<!-- rais:fim -->")[0]
    assert len(re.findall(r"^\| externos/rais/(2019|2022)/RAIS_VINC_PUB_\w+\.7z \|", sec, re.M)) >= 2 * 5
    assert all(re.search(r"`[0-9a-f]{64}`", l) for l in sec.splitlines() if l.startswith("| externos/rais/"))


def test_rais_7zip_por_shutil():
    from src.auditoria import faseR_f3_rais as F
    assert F.SETE_ZIP is None or Path(F.SETE_ZIP).name.lower().startswith("7z")


def test_r6_m6_caminhos_portaveis(monkeypatch, tmp_path):
    """Revisão 6, M6: venv do DATASUS por variável ou ~/.venvs, com a pasta de executáveis do sistema; sem caminho fixo
    do Windows no roteiro nem no 7-Zip."""
    monkeypatch.setenv("HUB_VENV_DATASUS", str(tmp_path / "v"))
    esperado = tmp_path / "v" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    assert R.python_venv_datasus() == esperado
    monkeypatch.delenv("HUB_VENV_DATASUS")
    assert R.python_venv_datasus().parent.parent == Path.home() / ".venvs" / "r8_datasus"
    for arq in ("src/reproduzir.py", "src/auditoria/faseR_f3_rais.py"):
        texto = (R.RAIZ / arq).read_text(encoding="utf-8")
        assert "r8_datasus/Scripts" not in texto and r"C:\Program Files" not in texto, arq
