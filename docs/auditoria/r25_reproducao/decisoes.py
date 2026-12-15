"""Compara as folhas de texto/booleanas dos *_decisao.json (e afins) entre HEAD e o clone."""
import json, subprocess, sys
from pathlib import Path

def folhas(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from folhas(v, f"{p}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from folhas(v, f"{p}[{i}]")
    else:
        yield p, o

for f in sys.argv[1:]:
    a = json.loads(subprocess.run(["git", "show", f"HEAD:{f}"], capture_output=True).stdout)
    b = json.loads(Path(f).read_text(encoding="utf-8"))
    fa, fb = dict(folhas(a)), dict(folhas(b))
    txt = [(k, fa.get(k), fb.get(k)) for k in sorted(set(fa) | set(fb))
           if (isinstance(fa.get(k), (str, bool)) or isinstance(fb.get(k), (str, bool))) and fa.get(k) != fb.get(k)
           and not any(s in k.lower() for s in ("gerado", "commit", "data", "hora", "duracao", "tempo"))]
    num = [k for k in set(fa) & set(fb) if isinstance(fa[k], (int, float)) and not isinstance(fa[k], bool)
           and isinstance(fb[k], (int, float)) and abs(fa[k] - fb[k]) > 1e-9 * max(1, abs(fa[k]))]
    print(f"\n== {Path(f).name}: {len(num)} números diferentes; {len(txt)} textos/booleanos diferentes")
    for k, x, y in txt[:6]:
        print(f"   {k[:70]}: {str(x)[:60]!r} → {str(y)[:60]!r}")
