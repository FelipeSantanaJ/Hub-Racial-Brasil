"""Grafo de dependências do roteiro (revisão 5, item 7) e rastreamento das gravações por passo."""
import csv
import io
import subprocess
import sys

from src import reproduzir as R
from src.auditoria import grafo_dependencias as G


def test_relatorio_e_arestas_sao_a_saida_do_script():
    ar = G.arestas()
    ler = lambda f: f.read_text(encoding="utf-8").replace("\r\n", "\n")  # checkout com CRLF no Windows
    assert ler(G.SAIDA_CSV) == G._csv(ar), "rode python -m src.auditoria.grafo_dependencias"
    assert ler(G.SAIDA_MD) == G.relatorio(ar) + "\n"


def test_insumos_estao_no_manifest_ou_no_codigo():
    manifest = (R.RAIZ / "data" / "raw" / "MANIFEST.md").read_text(encoding="utf-8")
    codigo = "\n".join(p.read_text(encoding="utf-8") for p in (R.RAIZ / "src").rglob("*.py"))
    fora = [n for n in G.INSUMOS_RAW if n not in manifest and n not in codigo]
    assert not fora, f"insumos sem registro no MANIFEST nem uso no código: {fora}"


def test_citacao_classifica_leitura_e_gravacao():
    nomes = {"tab_um": ["data/processed/tab_um.parquet"], "tab_dois": ["docs/auditoria/tab_dois.csv"],
             "tab_tres": ["docs/auditoria/tab_tres.csv"], "renda": ["data/processed/renda.parquet"]}
    codigo = '''"""Docstring cita tab_tres.csv e não conta."""
df = pd.read_parquet(P / "tab_um.parquet")
SAIDA = A / "tab_dois.csv"
x = renda.mean()  # "renda" sem extensão e de uma palavra só não conta
df.to_csv(SAIDA)
'''
    assert G.citacoes(codigo, nomes) == {"tab_um": "le", "tab_dois": "grava"}


def test_leitura_na_linha_vence_variavel_usada_depois_em_escrita():
    nomes = {"tab_um": ["docs/auditoria/tab_um.csv"]}
    codigo = 'p = pd.read_csv(A / "tab_um.csv")\nsalvar(p, "outra")\n'
    assert G.citacoes(codigo, nomes) == {"tab_um": "le"}


def test_casos_de_ordem_estao_todos_conferidos():
    s = G.resumo(G.arestas())
    sem = [(l, a) for l, a, _ in s["ordem"] if G.conferencia(l, a)[0] == "não conferido"]
    assert not sem, f"leitura antes da geração sem conferência manual: {sem}"


def test_roteiro_nao_le_arquivo_antes_de_gera_lo():
    """Reordenação de 23/12/2026: nenhum caso real de leitura antes da geração (só falsos positivos conferidos)."""
    s = G.resumo(G.arestas())
    reais = [(l, a) for l, a, _ in s["ordem"] if G.conferencia(l, a)[0] != "falso positivo"]
    assert not reais, f"passo lê arquivo que o roteiro só gera depois: {reais}"


def test_graficos_rodam_depois_do_precisao_graficos_e_dos_seus_insumos():
    ordem = [f"{p.modulo} {' '.join(p.args)}".strip() for e in R.ETAPAS for p in e.passos]
    prec = ordem.index("processing.precisao_graficos")
    for m in ("fase1", "arvore", "aprofundamentos"):
        assert ordem.index(f"processing.graficos_{m} --modo registro") < prec < ordem.index(f"processing.graficos_{m}")
    for m in ("extremos", "onda1", "onda2", "onda4"):  # chamam definir_modo("aplicar") no main
        assert prec < ordem.index(f"processing.graficos_{m}")
    assert ordem.index("auditoria.r8_quebra") < ordem.index("processing.graficos_onda2")
    assert ordem.index("auditoria.r8_f4_g1") < ordem.index("processing.graficos_onda5")


def test_relatorio_nao_declara_reproducao_integral():
    t = G.SAIDA_MD.read_text(encoding="utf-8")
    assert "aproximação" in t and "ainda não foi feita" in t
    assert "não comparado" in t


def test_diferenca_detecta_criado_alterado_removido():
    antes = {"a": (1, 10), "b": (1, 10), "c": (1, 10)}
    depois = {"a": (1, 10), "b": (2, 10), "d": (1, 5)}
    assert R.diferenca(antes, depois) == [("b", "alterado"), ("c", "removido"), ("d", "criado")]


def test_rastrear_registra_gravacoes_por_passo(tmp_path, monkeypatch):
    raiz = tmp_path
    (raiz / "docs").mkdir()
    (raiz / "docs" / "velho.csv").write_text("x", encoding="utf-8")
    monkeypatch.setattr(R, "RAIZ", raiz)
    monkeypatch.setattr(R, "ETAPAS", (R.Etapa(1, "teste", (R.Passo("um"), R.Passo("dois"))),))
    script = {"um": "open('docs/novo.csv','w').write('1')", "dois": "import os; os.remove('docs/velho.csv')"}
    monkeypatch.setattr(R, "comando", lambda p: [sys.executable, "-c", script[p.modulo]])
    saida = raiz / "docs" / "proveniencia" / "rastro.csv"
    assert R.executar(rastrear=True, saida_rastro=saida) == 0
    linhas = list(csv.DictReader(io.StringIO(saida.read_text(encoding="utf-8"))))
    assert [(l["passo"], l["arquivo"], l["evento"]) for l in linhas] == [
        ("001 um", "docs/novo.csv", "criado"), ("002 dois", "docs/velho.csv", "removido")]


def test_reproduzir_aceita_rastrear():
    r = subprocess.run([sys.executable, "-m", "src.reproduzir", "--help"], cwd=R.RAIZ, capture_output=True,
                       text=True, encoding="utf-8")
    assert "--rastrear" in r.stdout
