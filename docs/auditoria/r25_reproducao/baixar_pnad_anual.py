"""Baixa os zips da PNAD anual listados no MANIFEST (seção R8.4.9) e confere o SHA-256. Uso: python baixar_pnad_anual.py <raiz do clone>"""
import hashlib, re, sys, urllib.request
from pathlib import Path

raiz = Path(sys.argv[1])
base = "https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_anual/microdados/"
txt = (raiz / "data/raw/MANIFEST.md").read_text(encoding="utf-8")
sec = txt.split("PNAD anual 2002")[1].split("Deflator do salário mínimo")[0]
dest = raiz / "data/raw/pnad_anual"
dest.mkdir(parents=True, exist_ok=True)
erros = 0
for sha, cam in re.findall(r"\| `([0-9a-f]{64})` \| (\S+) \|", sec):
    alvo = dest / cam.replace("/", "__")
    if not alvo.exists():
        urllib.request.urlretrieve(base + cam, alvo)
    h = hashlib.sha256(alvo.read_bytes()).hexdigest()
    ok = h == sha
    erros += not ok
    print(("ok  " if ok else "DIF ") + cam, flush=True)
print("divergentes:", erros)
sys.exit(1 if erros else 0)
