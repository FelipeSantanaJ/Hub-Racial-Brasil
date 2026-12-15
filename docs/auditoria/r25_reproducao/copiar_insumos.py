"""Copia do projeto original para o clone os itens do MANIFEST sob os prefixos dados, conferindo o SHA-256.
Uso (de dentro do clone): python copiar_insumos.py <raiz do original> <prefixo> [<prefixo> ...]"""
import os, shutil, sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from src.ingestion import manifest as m  # noqa: E402

orig = Path(sys.argv[1]) / "data" / "raw"
its = m.itens((m.RAW / "MANIFEST.md").read_text(encoding="utf-8"))
log = Path(__file__).with_name("insumos_copiados.csv")
n = erros = 0
for it in its:
    if not any(it["item"].startswith(p) for p in sys.argv[2:]):
        continue
    dst = m.RAW / it["item"]
    part = it["tipo"] != "arquivo"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if part else shutil.copy2)(orig / it["item"], dst)
    ok = (m.sha_particao(dst) if part else m.sha_arquivo(dst)) == it["sha"]
    n += 1; erros += not ok
    with log.open("a", encoding="utf-8") as f:
        f.write(f"{it['item']};{'ok' if ok else 'DIFERENTE'}\n")
print(f"copiados/conferidos: {n}; divergentes: {erros}")
sys.exit(1 if erros else 0)
