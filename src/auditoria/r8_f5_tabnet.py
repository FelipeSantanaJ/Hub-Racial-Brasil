"""Fase 5 (Rumo ao 8; EF5 §5, verificação independente): contagens de 2022 do SIM e do SINASC por UF × cor/raça,
extraídas do TabNet (DATASUS) por consulta automática ao formulário público, contra os parquets do FTP
(`src/ingestion/datasus_f5.py`). Tolerância 0 (contagens).

Caminhos distintos: TabNet = tabulação do próprio DATASUS sobre as suas bases (`obtuf22.dbf`, `nvuf22.dbf`); o lado
local = arquivos nacionais DOBR2022/DNBR2022 lidos no venv separado e contados aqui em DuckDB.

Limite do TabNet: no SINASC a cor/raça disponível é a do NASCIDO (`RACACOR`), não a da mãe (`RACACORMAE`, usada no EF5).
A conferência do SINASC é, portanto, da extração (mesmos registros, UF e um campo de raça), não do campo da mãe.

Tabelas conferidas: SIM todas as idades e 15–29 (faixas TabNet 15–19 + 20–29 = IDADE 415–429); SINASC todas e mãe
15–19 (IDADEMAE 15–19). UF de residência.
Saídas: docs/auditoria/r8_f5_tabnet_{sim,sinasc}_2022.csv (TabNet bruto), r8_f5_tabnet_conferencia.csv e .md.
Uso: python -m src.auditoria.r8_f5_tabnet
"""
import html
import io
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

import duckdb
import pandas as pd
import requests
from bs4 import BeautifulSoup

RAIZ = Path(__file__).resolve().parents[2]
DATASUS = RAIZ / "data" / "raw" / "externos" / "datasus"
SAIDA = RAIZ / "docs" / "auditoria"
BASE = "http://tabnet.datasus.gov.br"
H = {"User-Agent": "Mozilla/5.0"}
RACA = {"Branca": "1", "Preta": "2", "Amarela": "3", "Parda": "4", "Indígena": "5", "Ignorado": "ign"}

CONSULTAS = [
    # (fonte, recorte, def, arquivo, filtros {select: [valores]}, condição SQL local, coluna de raça local)
    ("sim", "todas", "sim/cnv/obt10uf.def", "obtuf22.dbf", {}, "true", "RACACOR"),
    ("sim", "15-29", "sim/cnv/obt10uf.def", "obtuf22.dbf", {"SFaixa_Etária": ["5", "6"]},
     "try_cast(IDADE as int) between 415 and 429", "RACACOR"),
    ("sinasc", "todas", "sinasc/cnv/nvuf.def", "nvuf22.dbf", {}, "true", "RACACOR"),
    ("sinasc", "mae 15-19", "sinasc/cnv/nvuf.def", "nvuf22.dbf", {"SIdade_da_mãe": ["3"]},
     "try_cast(IDADEMAE as int) between 15 and 19", "RACACOR"),
]


def tabnet(defp: str, arquivo: str, filtros: dict) -> pd.DataFrame:
    r = requests.get(f"{BASE}/cgi/deftohtm.exe?{defp}", headers=H, timeout=120)
    r.encoding = "latin-1"
    form = BeautifulSoup(r.text, "html.parser").find("form")
    pares = []
    for sel in form.find_all("select"):
        n = sel.get("name")
        if not n or n.startswith("listahidden"):
            continue
        if n == "Linha":
            pares.append((n, "Unidade_da_Federação"))
        elif n == "Coluna":
            pares.append((n, "Cor/raça"))
        elif n == "Arquivos":
            pares.append((n, arquivo))
        elif n in filtros:
            pares += [(n, v) for v in filtros[n]]
        else:
            op = sel.find("option", selected=True) or sel.find("option")
            pares.append((n, op.get("value")))
    pares += [("formato", "prn"), ("mostre", "Mostra")]
    corpo = "&".join(f"{quote(k.encode('latin-1'))}={quote(v.encode('latin-1'))}" for k, v in pares)
    rr = requests.post(BASE + form.get("action"), data=corpo, timeout=300,
                       headers={**H, "Content-Type": "application/x-www-form-urlencoded"})
    rr.encoding = "latin-1"
    m = re.search(r"<PRE>(.*?)</PRE>", rr.text, re.S | re.I)
    texto = html.unescape(m.group(1) if m else rr.text).strip().rstrip("&").strip()
    df = pd.read_csv(io.StringIO(texto), sep=";", dtype=str)
    df = df.rename(columns={df.columns[0]: "uf"})
    df = df[df["uf"] != "Total"].copy()
    df["uf"] = df["uf"].str[:2]
    for c in df.columns[1:]:
        df[c] = pd.to_numeric(df[c].replace("-", "0"))
    return df


def local(fonte: str, cond: str, col: str) -> pd.DataFrame:
    arq = (DATASUS / fonte / "parquet" / f"{fonte}_2022.parquet").as_posix()
    q = f"""select substr(CODMUNRES, 1, 2) uf,
              case when {col} in ('1','2','3','4','5') then {col} else 'ign' end raca, count(*) n
            from read_parquet('{arq}') where {cond} group by 1, 2"""
    return duckdb.sql(q).df()


def main() -> None:
    linhas, md = [], ["# Fase 5 — conferência SIM/SINASC 2022 contra o TabNet (tolerância 0)", "",
                      f"Gerado por `src/auditoria/r8_f5_tabnet.py` em {date.today():%d/%m/%Y}. TabNet consultado por "
                      "script (formulário público, formato \"prn\"). No SINASC, raça = do nascido (o TabNet não tabula "
                      "a raça da mãe).", "",
                      "| Fonte | Recorte | Células | Diferentes | Total TabNet | Total local | Resultado |",
                      "|---|---|---|---|---|---|---|"]
    for fonte, recorte, defp, arq, filtros, cond, col in CONSULTAS:
        tn = tabnet(defp, arq, filtros)
        tn.to_csv(SAIDA / f"r8_f5_tabnet_{fonte}_2022_{recorte.replace(' ', '_')}.csv", index=False)
        tn_l = tn.melt(id_vars="uf", var_name="raca_nome", value_name="tabnet")
        tn_l = tn_l[tn_l.raca_nome.isin(RACA)]
        tn_l["raca"] = tn_l.raca_nome.map(RACA)
        lo = local(fonte, cond, col)
        c = tn_l.merge(lo, on=["uf", "raca"], how="outer").fillna({"tabnet": 0, "n": 0})
        c["dif"] = c["n"] - c["tabnet"]
        c.insert(0, "recorte", recorte)
        c.insert(0, "fonte", fonte)
        linhas.append(c)
        ndif = int((c["dif"] != 0).sum())
        md.append(f"| {fonte} | {recorte} | {len(c)} | {ndif} | {int(c.tabnet.sum()):,} | {int(c.n.sum()):,} | "
                  f"{'confere' if ndif == 0 else 'NÃO confere'} |".replace(",", "."))
    tudo = pd.concat(linhas, ignore_index=True)
    tudo.to_csv(SAIDA / "r8_f5_tabnet_conferencia.csv", index=False)
    dif = tudo[tudo["dif"] != 0]
    if len(dif):
        md += ["", "Células diferentes:", "", dif.to_markdown(index=False)]
    (SAIDA / "r8_f5_tabnet_conferencia.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
