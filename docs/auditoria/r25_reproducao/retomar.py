"""Roda o plano de src/reproduzir.py a partir de um passo (índice global), incluindo os passos do venv DATASUS.
Uso (de dentro do clone): python retomar.py <indice_inicial> [indice_final]   |   python retomar.py --listar
Grava tempos em repro_tempos.csv (pasta deste script)."""
import os, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, os.getcwd())
from src import reproduzir as r  # noqa: E402

passos = [(e.numero, p) for e in r.ETAPAS for p in e.passos]
if sys.argv[1] == "--listar":
    for i, (n, p) in enumerate(passos):
        print(i, n, " ".join(r.comando(p)[1:]))
    sys.exit(0)
seguir = "--seguir" in sys.argv
args = [a for a in sys.argv[1:] if a != "--seguir"]
ini = int(args[0]); fim = int(args[1]) if len(args) > 1 else len(passos) - 1
falhas = []
log = Path(__file__).with_name("repro_tempos.csv")
for i in range(ini, fim + 1):
    n, p = passos[i]
    cmd = r.comando(p)
    cmd[0] = os.path.expanduser(cmd[0])
    print(f"[{i} | etapa {n}] {' '.join(cmd)}", flush=True)
    t = time.time()
    rc = subprocess.run(cmd, cwd=r.RAIZ).returncode
    with log.open("a", encoding="utf-8") as f:
        f.write(f"{i};{n};{p.modulo} {' '.join(p.args)};{rc};{time.time() - t:.0f}\n")
    if rc != 0:
        print(f"ERRO (código {rc}) no passo {i} ({p.modulo}); {'seguindo' if seguir else 'parado'}.", flush=True)
        if not seguir:
            sys.exit(rc)
        falhas.append(i)
print("FIM", "OK" if not falhas else f"com falhas nos passos {falhas}", flush=True)
sys.exit(1 if falhas else 0)
