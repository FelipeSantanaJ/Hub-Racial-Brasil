"""Fase R, roteiro F2: compara uma rodada limpa (clone + venv novo + 1 ano extraído) com o projeto em uso.

Critérios fixados antes de rodar em `docs/auditoria/faseR_f2_desenho.md` (R1 extrato, R2 deflator, R3 tabelas).

Uso:
    python -m src.auditoria.faseR_f2_reproducao comparar <pasta do clone limpo>   → faseR_f2_*.csv
    python -m src.auditoria.faseR_f2_reproducao --relatorio                       → docs/auditoria/faseR_f2.md
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
TRIS = [(2026, 1), (2026, 2)]
TOL = 1e-9


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hash_particao(raw: Path, part: Path, excluir=("_fonte.json",)) -> str:
    """Fórmula do MANIFEST (calibrada na partição 2026T2 em uso): linhas `relativo-a-data/raw<TAB>sha256\\n`."""
    fs = sorted(f for f in part.rglob("*") if f.is_file() and f.name not in excluir)
    return hashlib.sha256("".join(f"{f.relative_to(raw).as_posix()}\t{sha(f)}\n" for f in fs).encode()).hexdigest()


def manifest(ano: int, tri: int) -> str:
    txt = (RAIZ / "data" / "raw" / "MANIFEST.md").read_text(encoding="utf-8")
    m = re.search(rf"pnadc_extraido_v2/parquet/ano={ano}/trimestre={tri}/ \|.*?`([0-9a-f]{{64}})`", txt)
    return m.group(1)


def r1(limpo: Path) -> pd.DataFrame:
    linhas = []
    for a, t in TRIS:
        rel = Path("pnadc_extraido_v2/parquet") / f"ano={a}" / f"trimestre={t}"
        pu, pl = RAIZ / "data" / "raw" / rel, limpo / "data" / "raw" / rel
        nomes = sorted({f.name for f in pu.iterdir()} | {f.name for f in pl.iterdir()})
        for n in nomes:
            fu, fl = pu / n, pl / n
            linhas.append(dict(trimestre=f"{a}T{t}", arquivo=n, sha_em_uso=sha(fu) if fu.exists() else "",
                               sha_limpo=sha(fl) if fl.exists() else ""))
        linhas.append(dict(trimestre=f"{a}T{t}", arquivo="(partição, fórmula do MANIFEST)", sha_em_uso=manifest(a, t),
                           sha_limpo=hash_particao(limpo / "data" / "raw", pl)))
    out = pd.DataFrame(linhas)
    out["igual"] = out.sha_em_uso == out.sha_limpo
    return out


def r2(limpo: Path) -> pd.DataFrame:
    k = ["ano", "trimestre", "UF"]
    u = pd.read_parquet(RAIZ / "data" / "processed" / "deflator_ibge.parquet")
    l_ = pd.read_parquet(limpo / "_fora" / "deflator_ibge_novo.parquet")   # baixado hoje, guardado antes da rodada B
    m = u.merge(l_, on=k, how="outer", suffixes=("_uso", "_limpo"), indicator=True)
    linhas = [dict(item="linhas em uso", valor=len(u)), dict(item="linhas limpo", valor=len(l_)),
              dict(item="só no limpo", valor=int((m._merge == "right_only").sum())),
              dict(item="só em uso", valor=int((m._merge == "left_only").sum()))]
    b = m[m._merge == "both"]
    for c in ("deflator_habitual", "deflator_efetivo"):
        linhas.append(dict(item=f"máx |dif| relativa {c}", valor=float(((b[f"{c}_limpo"] / b[f"{c}_uso"]) - 1).abs().max())))
    novos = m[m._merge == "right_only"][["ano", "trimestre"]].drop_duplicates()
    linhas.append(dict(item="trimestres só no limpo", valor=", ".join(f"{a}T{t}" for a, t in novos.itertuples(index=False))))
    return pd.DataFrame(linhas)


def _hash_linhas(df: pd.DataFrame) -> str:
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes()).hexdigest()


def r3(limpo: Path) -> pd.DataFrame:
    linhas = []
    for fl in sorted((limpo / "data" / "processed").glob("*.parquet")):
        fu = RAIZ / "data" / "processed" / fl.name
        if fl.name == "deflator_ibge.parquet":
            continue
        base = dict(tabela=fl.name)
        if not fu.exists():
            linhas.append({**base, "situacao": "só no limpo"}); continue
        if sha(fu) == sha(fl):
            linhas.append({**base, "situacao": "arquivo não regenerado (igual ao do git)"}); continue
        u, l_ = pd.read_parquet(fu), pd.read_parquet(fl)
        if not {"ano", "trimestre"} <= set(u.columns) or not {"ano", "trimestre"} <= set(l_.columns):
            linhas.append({**base, "situacao": "sem ano/trimestre: fora de R3"}); continue
        for a, t in TRIS:
            uu = u[(u.ano == a) & (u.trimestre == t)].reset_index(drop=True)
            ll = l_[(l_.ano == a) & (l_.trimestre == t)].reset_index(drop=True)
            r = {**base, "trimestre": f"{a}T{t}", "n_uso": len(uu), "n_limpo": len(ll)}
            if len(uu) == 0 and len(ll) == 0:
                continue
            if list(uu.columns) != list(ll.columns):
                linhas.append({**r, "situacao": "colunas diferentes"}); continue
            num = [c for c in uu.columns if pd.api.types.is_float_dtype(uu[c])]
            chaves = [c for c in uu.columns if c not in num]
            uu = uu.sort_values(chaves, kind="stable").reset_index(drop=True)
            ll = ll.sort_values(chaves, kind="stable").reset_index(drop=True)
            if len(uu) != len(ll) or not uu[chaves].astype(str).equals(ll[chaves].astype(str)):
                linhas.append({**r, "situacao": "chaves/contagem diferentes"}); continue
            x, y = uu[num].to_numpy(float), ll[num].to_numpy(float)
            nan_dif = int((np.isnan(x) != np.isnan(y)).sum())
            ok = ~np.isnan(x) & ~np.isnan(y)
            rel = np.abs(y[ok] - x[ok]) / np.maximum(np.abs(x[ok]), 1e-300)
            rel = np.where(np.abs(x[ok]) < 1e-12, np.abs(y[ok] - x[ok]), rel)
            dmax = float(rel.max()) if rel.size else 0.0
            linhas.append({**r, "situacao": "ok" if dmax <= TOL and nan_dif == 0 else "DIFERE",
                           "max_dif_relativa": dmax, "nan_diferentes": nan_dif,
                           "hash_conteudo_igual": _hash_linhas(uu) == _hash_linhas(ll)})
    return pd.DataFrame(linhas)


def r2b(deflator_novo: Path) -> pd.DataFrame:
    """Efeito do deflator baixado hoje (rebaseado) sobre H_t e D, com o microdado em uso."""
    import duckdb
    ext = (RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet").as_posix()

    def h(defl: Path, a: int, t: int) -> float:
        return duckdb.sql(f"""
            SELECT 100 * ((sum(CASE WHEN V2010 = '1' THEN V1028 * y END) / sum(CASE WHEN V2010 = '1' THEN V1028 END))
                        / (sum(CASE WHEN V2010 <> '1' THEN V1028 * y END) / sum(CASE WHEN V2010 <> '1' THEN V1028 END)) - 1)
            FROM (SELECT p.V2010, p.V1028, p.VD4016 * d.deflator_habitual y
                  FROM read_parquet('{ext}/ano={a}/trimestre={t}/*.parquet') p
                  JOIN read_parquet('{defl.as_posix()}') d ON d.ano = {a} AND d.trimestre = {t} AND d.UF = p.UF
                  WHERE p.VD4002 = '1' AND p.V2009 >= 18 AND p.VD4016 > 0 AND p.V2010 IN ('1','2','4'))""").fetchone()[0]
    uso = RAIZ / "data" / "processed" / "deflator_ibge.parquet"
    linhas = [dict(item=f"H {a}T{t}", versionado=h(uso, a, t), baixado_hoje=h(deflator_novo, a, t))
              for a, t in [(2012, 1), (2020, 3), (2021, 4), (2026, 2)]]
    out = pd.DataFrame(linhas).set_index("item")
    for nome, (x, y) in {"D 2012T1→2026T2": ("H 2012T1", "H 2026T2"), "queda 2020T3→2021T4": ("H 2020T3", "H 2021T4")}.items():
        out.loc[nome] = out.loc[x] - out.loc[y]
    out["diferenca"] = out.baixado_hoje - out.versionado
    return out.reset_index()


def comparar(limpo: Path) -> None:
    r1(limpo).to_csv(AUD / "faseR_f2_r1_extrato.csv", index=False)
    r2(limpo).to_csv(AUD / "faseR_f2_r2_deflator.csv", index=False)
    r2b(limpo / "_fora" / "deflator_ibge_novo.parquet").to_csv(AUD / "faseR_f2_r2b_efeito_deflator.csv", index=False,
                                                                float_format="%.10g")
    r3(limpo).to_csv(AUD / "faseR_f2_r3_tabelas.csv", index=False, float_format="%.3g")


RELATORIO = AUD / "faseR_f2.md"
COMANDOS = """```powershell
git clone --no-local --branch faseR/f1 <repo> f2_limpo        # commit 253409a; data/raw vazio
cd f2_limpo
python -m venv .venv_limpo                                    # Python 3.12.10
.venv_limpo\\Scripts\\python.exe -m pip install --no-cache-dir -r requirements.lock
$env:PYTHONUTF8 = "1"
.venv_limpo\\Scripts\\python.exe -m src.ingestion.extrator_pnadc --ano-inicial 2026 --ano-final 2026   # 16 min 43 s
.venv_limpo\\Scripts\\python.exe -m src.ingestion.baixar_deflator
# comparação no mesmo pé (B): 2026T3 movido para _fora\\; deflator versionado restaurado do git
git checkout -- data/processed/deflator_ibge.parquet
.venv_limpo\\Scripts\\python.exe -m src.processing.agregacoes_pnadc          # para em gerar_quebra_estrutural (6 min)
.venv_limpo\\Scripts\\python.exe -m src.processing.agregacoes_pnadc --apenas <34 geradores seguintes>   # 17 min 51 s
# no projeto:
python -m src.auditoria.faseR_f2_reproducao comparar <pasta do clone>
python -m src.auditoria.faseR_f2_reproducao --relatorio
```"""


def br(x: float, c: int = 2) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def relatorio() -> str:
    a, d, e = (pd.read_csv(AUD / f"faseR_f2_{n}.csv") for n in ("r1_extrato", "r2_deflator", "r2b_efeito_deflator"))
    t = pd.read_csv(AUD / "faseR_f2_r3_tabelas.csv")
    part = a[a.arquivo.str.startswith("(")]; arq = a[~a.arquivo.str.startswith(("(", "_fonte"))]
    dv = d.set_index("item").valor
    ok = t[t.situacao == "ok"]; dif = t[t.situacao.isin(["DIFERE", "chaves/contagem diferentes", "colunas diferentes"])]
    nreg = t[t.situacao.str.startswith("arquivo não")]; fora = t[t.situacao.str.startswith("sem ano")]
    ee = e.set_index("item")
    L = [
        "# Fase R, roteiro F2 — reprodução limpa de 1 trimestre (problema 9)",
        "",
        "Gerado por `python -m src.auditoria.faseR_f2_reproducao --relatorio` a partir dos CSVs `faseR_f2_*.csv`. Critérios",
        "fixados antes de rodar em `faseR_f2_desenho.md`. Ambiente: clone novo, venv novo, `pip install --no-cache-dir -r",
        "requirements.lock` (Python 3.12.10; `pip freeze` = lock nos 43 pacotes), 27/11/2026.",
        "",
        "## Comando exato",
        "",
        COMANDOS,
        "",
        "## R1 — extrato (aceite literal: hash dos parquets)",
        "",
        "| Trimestre | Arquivo | igual? |", "|---|---|---|",
        *[f"| {x.trimestre} | {x.arquivo} | {'sim' if x.igual else 'NÃO'} |" for x in a.itertuples()],
        "",
        f"**{int(arq.igual.sum())} de {len(arq)} arquivos byte a byte iguais; {int(part.igual.sum())} de {len(part)} "
        "partições com o hash do MANIFEST.** Única diferença: o `_fonte.json` (URL, Last-Modified e tamanho do zip), "
        "que o extrator atual grava e a extração de 13/10/2026 não gravou; fica fora do hash pela regra fixada.",
        "",
        "## R2 — deflator (divergência)",
        "",
        f"O deflator baixado hoje tem {int(dv['linhas limpo'])} linhas (versionado: {int(dv['linhas em uso'])}): "
        f"o IBGE já publicou **{dv['trimestres só no limpo']}**, e o arquivo vem **rebaseado** nesse trimestre "
        f"(diferença relativa até {br(100 * float(dv['máx |dif| relativa deflator_habitual']))}%, variando por UF). "
        "O microdado de 2026T3 também já está no FTP (533.366 linhas). Quem regenerar hoje recebe outra base de preços e "
        "um trimestre a mais. Efeito sobre o hiato (microdado em uso, P1):",
        "",
        "| Item | deflator versionado | deflator de hoje | diferença (p.p.) |", "|---|---|---|---|",
        *[f"| {x.item} | {br(x.versionado)} | {br(x.baixado_hoje)} | {br(x.diferenca, 3)} |" for x in e.itertuples()],
        "",
        f"A manchete do README (74,2% → 65,7%) sairia {br(ee.loc['H 2012T1', 'baixado_hoje'], 1)}% → "
        f"{br(ee.loc['H 2026T2', 'baixado_hoje'], 1)}%; a queda muda {br(ee.loc['D 2012T1→2026T2', 'diferenca'], 2)} p.p.",
        "",
        "## R3 — tabelas regeneradas (deflator versionado, 2026T1–T2)",
        "",
        f"- {len(ok)} comparações tabela × trimestre ({ok.tabela.nunique()} tabelas): todas com as mesmas chaves e "
        f"contagens; maior diferença relativa **{ok.max_dif_relativa.max():.1e}** (critério 1e-9); "
        f"{len(dif)} divergências. Hash do conteúdo idêntico em {int(ok.hash_conteudo_igual.sum())} de {len(ok)} "
        "(o resto difere abaixo de 1e-12 pela ordem das somas no DuckDB, como no Desvio 77).",
        f"- Fora de R3: {len(fora)} tabelas sem `ano`/`trimestre` (Oaxaca, perfis, transições: dependem da série ou do "
        f"painel) e {len(nreg)} arquivos que `agregacoes_pnadc` não gera (blocos A–H, Fases 1–8, fichas).",
        "- `gerar_quebra_estrutural` falha com menos de 3 trimestres (matriz singular): o pipeline padrão não roda com "
        "1 trimestre; os 34 geradores seguintes rodaram com `--apenas`.",
        "",
        "## Divergências e o que não foi verificado",
        "",
        "1. Deflator e trimestre novo (R2): a reprodução só é idêntica com o deflator versionado; o README manda baixar o "
        "deflator, o que hoje rebaseia tudo em 2026T3.",
        "2. `extrator_pnadc` não aceita trimestre isolado nem teto de trimestre: com `--ano-final 2026` baixa 2026T3.",
        "3. Pipeline de 1 trimestre não termina sem `--apenas` (quebra estrutural).",
        "4. Não verificado: os outros 56 trimestres, os scripts dos blocos/fichas, gráficos e decks; outra máquina ou "
        "sistema operacional (o clone limpo rodou na mesma máquina, com o mesmo Python instalado).",
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    if sys.argv[1] == "--relatorio":
        print(relatorio()); sys.exit(0)
    if sys.argv[1] == "comparar":
        comparar(Path(sys.argv[2]))
        for n in ("r1_extrato", "r2_deflator", "r3_tabelas"):
            print(pd.read_csv(AUD / f"faseR_f2_{n}.csv").to_string())
