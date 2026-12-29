"""Fase R, roteiro F3 (ficha `docs/studies/FR3/ficha.md`, §1–9 fixadas antes de abrir a RAIS).

Etapas:
  baixar <ano>     RAIS_VINC_PUB_*.7z do FTP do PDET → data/raw/externos/rais/<ano>/ (+ _fonte.json com SHA-256)
  agregar <ano>    7-Zip extrai uma região por vez; DuckDB lê só as colunas da ficha e agrega por raça; o .txt é apagado
                   → data/raw/externos/rais/agregado_<ano>.csv
  pnadc            PNADC formal (VD4009 01/03/05/07) no 4º trimestre e na média anual, 2019–2022, com EP (Taylor
                   conjunto) → docs/auditoria/faseR_f3_pnadc_formal.csv
  resultado        H_RAIS, Δ, categoria pela §8 → docs/auditoria/faseR_f3_rais.csv e faseR_f3.md

Códigos de raça/cor (dicionário RAIS_vinculos_layout2020.xls): 1 Indígena, 2 Branca, 4 Preta, 6 Amarela, 8 Parda,
9 não identificado, −1 ignorado.
"""
from __future__ import annotations

import ftplib
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.faseR_f1_tendencia import DEFLATOR, EXTRATO, var_taylor, z_upa

RAIZ = Path(__file__).resolve().parents[2]
DIR = RAIZ / "data" / "raw" / "externos" / "rais"
AUD = RAIZ / "docs" / "auditoria"
FTP, BASE = "ftp.mtps.gov.br", "/pdet/microdados/RAIS"
# 7-Zip: `HUB_7Z`, no PATH (`7z`/`7za`) ou na pasta de programas do Windows (Desvio 83, achado C4 da R2.3; revisão 6,
# M6: a pasta vem de %ProgramFiles%, sem caminho fixo)
SETE_ZIP = (os.environ.get("HUB_7Z") or shutil.which("7z") or shutil.which("7za")
            or next((str(c) for c in [Path(os.environ.get("ProgramFiles", "")) / "7-Zip" / "7z.exe"]
                     if os.environ.get("ProgramFiles") and c.exists()), None))
ANOS = (2019, 2020, 2021, 2022)
ANOS_RAIS = (2019, 2022)   # escopo reduzido (ficha FR3, decisão do Felipe de 27/11/2026)
RACA = {"2": "Branca", "4": "Preta", "8": "Parda", "1": "Indígena", "6": "Amarela", "9": "Não identificado", "-1": "Ignorado"}


# ----------------------------------------------------------------------------------------------------------------- #
def baixar(ano: int) -> None:
    socket.setdefaulttimeout(120)
    dest = DIR / str(ano); dest.mkdir(parents=True, exist_ok=True)
    fonte = json.loads((dest / "_fonte.json").read_text(encoding="utf-8")) if (dest / "_fonte.json").exists() else {}
    def conecta():
        f = ftplib.FTP(FTP, encoding="latin-1", timeout=120); f.login(); f.cwd(f"{BASE}/{ano}"); return f
    f = conecta()
    meta = {n: (f.size(n), f.sendcmd(f"MDTM {n}")[4:]) for n in sorted(x for x in f.nlst() if x.startswith("RAIS_VINC_PUB"))}
    f.close()
    for n, (tam, mdtm) in meta.items():
        alvo = dest / n
        for tentativa in range(5):
            if not (alvo.exists() and alvo.stat().st_size == tam):
                f = conecta()
                try:   # a conexão de controle pode cair no fim de uma transferência longa: confere-se o tamanho
                    with open(alvo, "wb") as out:
                        f.retrbinary(f"RETR {n}", out.write, blocksize=1 << 20)
                except (TimeoutError, OSError, EOFError, ftplib.Error) as e:
                    print(ano, n, "aviso:", type(e).__name__, flush=True)
                finally:
                    try:
                        f.close()
                    except Exception:
                        pass
            if alvo.exists() and alvo.stat().st_size == tam:
                break
        assert alvo.stat().st_size == tam, f"{n}: tamanho {alvo.stat().st_size} ≠ {tam}"
        if n not in fonte or fonte[n].get("bytes") != tam:
            h = hashlib.sha256()
            with open(alvo, "rb") as x:
                for b in iter(lambda: x.read(1 << 20), b""):
                    h.update(b)
            fonte[n] = {"url": f"ftp://{FTP}{BASE}/{ano}/{n}", "bytes": tam, "sha256": h.hexdigest(), "mdtm": mdtm}
            (dest / "_fonte.json").write_text(json.dumps(fonte, indent=2, ensure_ascii=False), encoding="utf-8")
        print(ano, n, tam, flush=True)


def _col(cols: list[str], padrao: str) -> str:
    c = [x for x in cols if re.search(padrao, x, re.I)]
    assert len(c) == 1, f"coluna {padrao!r}: {c}"
    return c[0]


def agregar(ano: int) -> pd.DataFrame:
    partes = []
    for z in sorted((DIR / str(ano)).glob("RAIS_VINC_PUB_*.7z")):
        with tempfile.TemporaryDirectory(dir=DIR) as tmp:
            if SETE_ZIP is None:
                raise RuntimeError("7-Zip não encontrado: instale-o (7z no PATH) para extrair a RAIS")
            subprocess.run([SETE_ZIP, "e", "-y", f"-o{tmp}", str(z)], check=True, capture_output=True)
            txt = [p for p in Path(tmp).iterdir() if p.suffix.lower() in (".txt", ".csv", "")][0]
            cols = duckdb.sql(f"select * from read_csv('{txt.as_posix()}', delim=';', header=true, all_varchar=true, "
                              f"encoding='latin-1', sample_size=1000) limit 0").columns
            c_raca, c_ativo = _col(cols, r"ra.a.?cor"), _col(cols, r"ativo 31/12")
            c_idade = _col(cols, r"^idade$")
            c_dez, c_med = _col(cols, r"remun dezembro nom"), _col(cols, r"remun m.dia nom")
            c_nat = _col(cols, r"natureza jur")
            num = lambda c: f"try_cast(replace(\"{c}\", ',', '.') as double)"  # noqa: E731
            enx = DIR / str(ano) / (z.stem + ".parquet")   # vínculos ativos 18+, só as colunas da ficha
            duckdb.sql(f"""
                copy (select trim("{c_raca}") raca, {num(c_dez)} dez, {num(c_med)} med,
                             left(trim("{c_nat}"), 1) <> '1' privado
                      from read_csv('{txt.as_posix()}', delim=';', header=true, all_varchar=true, encoding='latin-1')
                      where trim("{c_ativo}") = '1' and try_cast("{c_idade}" as int) >= 18)
                to '{enx.as_posix()}' (format parquet, compression zstd)""")
            q = f"""
                with v as (select * from read_parquet('{enx.as_posix()}'))
                select raca, privado,
                       count(*) filter (where dez > 0) n_dez, sum(dez) filter (where dez > 0) soma_dez,
                       count(*) filter (where med > 0) n_med, sum(med) filter (where med > 0) soma_med,
                       max(dez) max_dez
                from v group by raca, privado"""
            d = duckdb.sql(q).df(); d["arquivo"] = z.name
            partes.append(d)
            print(ano, z.name, int(d.n_dez.sum()), flush=True)
    out = pd.concat(partes, ignore_index=True)
    out["raca"] = out.raca.str.lstrip("0").replace({"": "0"}).map(lambda r: r if r in RACA else r)
    out.to_csv(DIR / f"agregado_{ano}.csv", index=False)
    return out


# ----------------------------------------------------------------------------------------------------------------- #
FORMAL = {"formal": ("01", "03", "05", "07"), "privado": ("01",)}


def totais_formal(ano: int, tri: int, vd4009: tuple[str, ...]) -> pd.DataFrame:
    lista = ", ".join(f"'{x}'" for x in vd4009)
    return duckdb.sql(f"""
        select p.UPA upa, any_value(p.Estrato) estrato,
               sum(case when p.V2010 = '1' then p.V1028 * p.VD4016 else 0 end) S_B,
               sum(case when p.V2010 = '1' then p.V1028 else 0 end) W_B,
               sum(case when p.V2010 in ('2','4') then p.V1028 * p.VD4016 else 0 end) S_N,
               sum(case when p.V2010 in ('2','4') then p.V1028 else 0 end) W_N
        from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
        where p.VD4002 = '1' and p.V2009 >= 18 and p.VD4016 > 0 and p.V2010 in ('1','2','4')
          and p.VD4009 in ({lista})
        group by p.UPA""").df()


def _h(T):
    return 100 * ((T.S_B.sum() / T.W_B.sum()) / (T.S_N.sum() / T.W_N.sum()) - 1)


def pnadc() -> pd.DataFrame:
    linhas = []
    for nome, vd in FORMAL.items():
        T4 = {a: totais_formal(a, 4, vd) for a in ANOS}
        for a in ANOS:
            linhas.append(dict(universo=nome, janela="T4", item=f"H {a}", valor=_h(T4[a]),
                               ep=np.sqrt(var_taylor(T4[a].assign(z=z_upa(T4[a]))))))
        # Δ 2019→2022 (T4), Taylor conjunto
        p = pd.concat([T4[2019].assign(z=z_upa(T4[2019])), T4[2022].assign(z=-z_upa(T4[2022]))])
        linhas.append(dict(universo=nome, janela="T4", item="Δ 2019→2022", valor=_h(T4[2019]) - _h(T4[2022]),
                           ep=np.sqrt(var_taylor(p))))
        # média anual dos 4 trimestres (sensibilidade): H médio
        for a in (2019, 2022):
            hs = [_h(totais_formal(a, t, vd)) for t in (1, 2, 3, 4)]
            linhas.append(dict(universo=nome, janela="média anual", item=f"H {a}", valor=float(np.mean(hs))))
    out = pd.DataFrame(linhas)
    d = out[(out.universo == "formal") & (out.janela == "média anual")].set_index("item").valor
    out.loc[len(out)] = dict(universo="formal", janela="média anual", item="Δ 2019→2022", valor=d["H 2019"] - d["H 2022"])
    out.to_csv(AUD / "faseR_f3_pnadc_formal.csv", index=False, float_format="%.8g")
    return out


def br(x: float, c: int = 1) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def h_rais(ano: int, valor: str = "dez", so_privado: bool = False) -> dict:
    d = pd.read_csv(DIR / f"agregado_{ano}.csv", dtype={"raca": str})
    if so_privado:
        d = d[d.privado]
    g = d.groupby("raca")[[f"n_{valor}", f"soma_{valor}"]].sum()
    m = lambda rs: g.loc[[r for r in rs if r in g.index], f"soma_{valor}"].sum() / g.loc[[r for r in rs if r in g.index], f"n_{valor}"].sum()  # noqa: E731
    total = g[f"n_{valor}"].sum()
    # 99 não está no dicionário; o layout manda tratar código fora da lista como ignorado
    sem = g.loc[[r for r in g.index if r not in ("2", "4", "8", "1", "6")], f"n_{valor}"].sum()
    return dict(H=100 * (m(["2"]) / m(["4", "8"]) - 1), pct_sem_raca=100 * sem / total, n_vinculos=int(total),
                max_remun=float(d.max_dez.max()))


def categoria(d_rais: float, d_pf: float, ep_pf: float) -> str:
    """Regra da §8 da ficha FR3 (fixada antes de abrir a RAIS)."""
    lo, hi = d_pf - 1.959963984540054 * ep_pf, d_pf + 1.959963984540054 * ep_pf
    if lo <= 0 <= hi:
        return "(0) sem poder"
    if d_rais >= 1 and d_rais >= lo:
        return "(A) aparece"
    if (d_rais < 1 or d_rais <= d_pf / 3) and d_rais < lo:
        return "(B) não aparece"
    return "(C) parcial"


RELATORIO = AUD / "faseR_f3.md"


def resultado() -> str:
    pf = pd.read_csv(AUD / "faseR_f3_pnadc_formal.csv")
    linhas = []
    for nome, valor, priv, univ in (("principal: dezembro, todos os vínculos", "dez", False, "formal"),
                                    ("sens.: remuneração média do ano", "med", False, "formal"),
                                    ("sens.: só setor privado", "dez", True, "privado")):
        hs = {a: h_rais(a, valor, priv) for a in ANOS_RAIS}
        x = pf[(pf.universo == univ) & (pf.janela == "T4")].set_index("item")
        d_r = hs[2019]["H"] - hs[2022]["H"]
        d_pf, ep = x.loc["Δ 2019→2022", "valor"], x.loc["Δ 2019→2022", "ep"]
        linhas.append(dict(especificacao=nome, **{f"H_RAIS_{a}": hs[a]["H"] if a in hs else float("nan") for a in ANOS},
                           **{f"H_PF_{a}": x.loc[f"H {a}", "valor"] for a in ANOS},
                           delta_RAIS=d_r, delta_PF=d_pf, ep_delta_PF=ep, categoria=categoria(d_r, d_pf, ep),
                           **{f"pct_sem_raca_{a}": hs[a]["pct_sem_raca"] for a in ANOS_RAIS},
                           **{f"n_vinculos_{a}": hs[a]["n_vinculos"] for a in ANOS_RAIS},
                           max_remun=max(hs[a]["max_remun"] for a in ANOS_RAIS)))
    r = pd.DataFrame(linhas)
    r.to_csv(AUD / "faseR_f3_rais.csv", index=False, float_format="%.8g")
    p = r.iloc[0]
    ma = pf[(pf.universo == "formal") & (pf.janela == "média anual")].set_index("item").valor
    L = [
        "# Fase R, roteiro F3 — a queda aparece na RAIS? (ficha FR3)",
        "",
        "Gerado por `python -m src.auditoria.faseR_f3_rais resultado` a partir de `faseR_f3_rais.csv` e",
        "`faseR_f3_pnadc_formal.csv`. Regra da §8 da ficha `docs/studies/FR3/ficha.md`, fixada antes de abrir a RAIS.",
        "",
        "## Hiato % Branca × Negra (Negra = Preta + Parda)",
        "",
        "| Especificação | Fonte | 2019 | 2020 | 2021 | 2022 | Δ 2019→2022 |", "|---|---|---|---|---|---|---|",
        *[f"| {x.especificacao} | RAIS (vínculos, 31/12) | {' | '.join(br(getattr(x, f'H_RAIS_{a}')) if a in ANOS_RAIS else '—' for a in ANOS)} | "
          f"**{br(x.delta_RAIS)}** |\n| | PNADC formal, 4º tri | {' | '.join(br(getattr(x, f'H_PF_{a}')) for a in ANOS)} | "
          f"{br(x.delta_PF)} (EP {br(x.ep_delta_PF)}) |" for x in r.itertuples()],
        "",
        f"PNADC formal, média dos 4 trimestres (sensibilidade): Δ = {br(ma['Δ 2019→2022'])} p.p.",
        "",
        "## Categoria pela regra",
        "",
        *[f"- {x.especificacao}: **{x.categoria}**" for x in r.itertuples()],
        "",
        f"IC 95% de Δ_PF (principal): {br(p.delta_PF - 1.96 * p.ep_delta_PF)} a {br(p.delta_PF + 1.96 * p.ep_delta_PF)} p.p.",
        "",
        "## Armadilhas medidas",
        "",
        "- % de vínculos sem raça (não identificado + ignorado): "
        + ", ".join(f"{a}: {br(p[f'pct_sem_raca_{a}'])}%" for a in ANOS_RAIS)
        + (" — variação acima de 5 p.p.: resultado com ressalva." if abs(p.pct_sem_raca_2022 - p.pct_sem_raca_2019) > 5 else
           " — variação abaixo de 5 p.p."),
        f"- Vínculos no principal: " + ", ".join(f"{a}: {int(p[f'n_vinculos_{a}']):,}".replace(",", ".") for a in ANOS_RAIS) + ".",
        f"- Maior remuneração de dezembro: R$ {br(p.max_remun, 0)}"
        + (" (acima de R$ 1 milhão: aparo 1%/99% a fazer como sensibilidade)." if p.max_remun > 1e6 else "."),
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    etapa = sys.argv[1]
    if etapa == "resultado":
        print(resultado())
    if etapa == "baixar":
        for a in map(int, sys.argv[2:]):
            baixar(a)
    elif etapa == "agregar":
        for a in map(int, sys.argv[2:]):
            print(agregar(a).groupby("raca")[["n_dez", "n_med"]].sum())
    elif etapa == "pnadc":
        print(pnadc().to_string())
