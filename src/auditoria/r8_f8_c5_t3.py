"""C5-T3 (Fase 8, 8.2 ii): registro de graficos_fase1 e graficos_arvore com o C5 x registro commitado.

Uso: python -X utf8 src/auditoria/r8_f8_c5_t3.py  (grava docs/auditoria/r8_f8_c5_t3.json)
"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.processing import precisao_graficos as pg
antigo = json.loads(pg.REGISTRO.read_text(encoding="utf-8"))
tmp = Path(tempfile.mkdtemp(prefix="c5_t3_")); pg.REGISTRO = tmp / "registro.json"
from src.processing import graficos_fase1 as g, graficos_arvore as am
for f in (g.main, am.main):
    try:
        f(["--modo", "registro"])
    except ValueError as e:  # só o print do caminho relativo (registro fora do repo); o arquivo já foi gravado
        assert "subpath" in str(e), e
novo = json.loads(pg.REGISTRO.read_text(encoding="utf-8"))
ch = lambda rs: {pg.chave_dominio(r["tabela"], r["col_valor"], r["dominio"]): r for r in rs}
res = {}
for o in ("graficos_fase1", "graficos_arvore"):
    a, n = ch(antigo[o]), ch(novo[o])
    ind_novo = [k for k, r in n.items() if "Indígena" in r["dominio"].get("raca_cor", [])]
    sumiram = set(a) - set(n)
    sumiram_nao_ind = [k for k in sumiram if "Indígena" not in a[k]["dominio"].get("raca_cor", [])]
    nao_ind_antigo = {k for k, r in a.items() if "Indígena" not in r["dominio"].get("raca_cor", [])}
    renda = lambda r: r["tabela"].startswith("renda") or r["col_valor"].startswith("renda")
    ind_renda_novo = [k for k in ind_novo if renda(n[k])]
    res[o] = dict(antigo=len(a), novo=len(n), novos_fora_do_antigo=len(set(n) - set(a)), indigena_renda_no_novo=len(ind_renda_novo),
                  indigena_nao_renda_no_novo=len(ind_novo) - len(ind_renda_novo), sumiram=len(sumiram),
                  sumiram_sem_indigena=len(sumiram_nao_ind), branca_negra_iguais=nao_ind_antigo <= set(n))
print(json.dumps(res, indent=1, ensure_ascii=False))
ok = all(r["novos_fora_do_antigo"] == 0 and r["indigena_renda_no_novo"] == 0 and r["sumiram_sem_indigena"] == 0
         and r["branca_negra_iguais"] for r in res.values())
print("C5-T3", "passou" if ok else "FALHOU")
json.dump(res | {"passou": ok}, open(Path(__file__).resolve().parents[2] / "docs/auditoria/r8_f8_c5_t3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
