"""Para cada passo com falha no log, mostra o arquivo que faltou ou as últimas linhas. Uso: python causas.py <log>"""
import re, sys

txt = open(sys.argv[1], encoding="utf-8", errors="replace").read()
for b in re.split(r"\n(?=\[\d+ \| etapa)", txt):
    m = re.match(r"\[(\d+) \| etapa \d+\] \S+ (?:-m )?(\S+)", b)
    if not m or "ERRO (código" not in b:
        continue
    j = re.sub(r"\r?\n", "", b)  # o PowerShell quebra linhas longas
    f = re.findall(r"(?:No such file or directory: '|pattern \")([^'\"]+)", j)
    if f:
        cau = "FALTA " + re.sub(r".*hub_limpo_r25[\\/]+", "", f[-1]).replace("\\\\", "/")
    else:
        ls = [l.strip() for l in b.splitlines() if l.strip() and "ERRO (código" not in l and not l.startswith(("+", "CategoryInfo"))]
        cau = " || ".join(x[:100] for x in ls[-3:])
    print(f"{m.group(1):>4} {m.group(2).replace('src.auditoria.', '')[:28]:28} {cau[:230]}")
