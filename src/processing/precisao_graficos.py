"""Regra de supressão (R8.3.8) no GRÃO PLOTADO dos gráficos de nível (Fase 8, 8.2 i; Desvio 73 a).

Método fixado antes do código em `docs/auditoria/r8_f8_precisao_graficos_desenho.md`. Resumo:

- Os gráficos combinam células das tabelas de nível (`graficos_fase1.media_ponderada_celulas`); o
  ponto plotado não tem marca própria. O DOMÍNIO do ponto é a conjunção `coluna IN (valores
  distintos das células combinadas)` sobre as colunas-chave (`CHAVES_DOMINIO`).
- Três modos (`definir_modo`):
  * "registro": cada combinação anota (tabela, col_valor, domínio, valor plotado) e devolve o
    valor sem mudar nada;
  * "aplicar": devolve NaN se o domínio não for publicável segundo
    `data/processed/precisao_graficos.parquet`; domínio ausente do parquet ⇒ erro (não plota
    sem marca);
  * None (padrão para quem importa as funções sem rodar `main`): sem marca, comportamento antigo.
- `calcular()` lê o registro, refaz as somas Σw·y, Σw, Σw², n por (domínio, estrato, UPA) no
  DuckDB sobre a mesma `base` de `agregacoes_pnadc` e combina por `precisao.cv_de_totais_upa`
  (a função validada da R8.3.8), com o universo do trimestre (ou dos trimestres agrupados).

Uso:
    python -m src.processing.graficos_fase1 --modo registro
    python -m src.processing.precisao_graficos            # calcula e grava o parquet + T1/T2
    python -m src.processing.graficos_fase1 --modo aplicar
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.inference import precisao

REPO_ROOT = Path(__file__).resolve().parents[2]
DESTINO = REPO_ROOT / "data" / "processed" / "precisao_graficos.parquet"
REGISTRO = REPO_ROOT / "data" / "processed" / "precisao_graficos_registro.json"
TESTES = REPO_ROOT / "docs" / "auditoria" / "r8_f8_precisao_graficos_testes.json"

CHAVES_DOMINIO = ["nivel_geografico", "geografia", "ano", "trimestre", "raca_cor", "sexo", "faixa_etaria",
                  "nivel_instrucao", "geracao", "grupamento_ocupacional"]
COLUNA_TABELA = "_tabela"
NOTA_SUPRESSAO = "Célula suprimida: n efetivo < 30 ou CV > 30% (regra R8.3.8)."

_modo: str | None = None
_registro: dict[str, dict] = {}
_marcas: dict[str, bool] | None = None
_suprimidos: int = 0


# --------------------------------------------------------------------------------------------- #
# Especificação: (tabela, coluna plotada) → indicador, escala e universo
# --------------------------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Especificacao:
    indicador_attr: str           # nome da constante em agregacoes_pnadc (ex.: "IND_RENDA_14")
    escala: float = 1.0           # valor plotado = escala × média (100 para %)
    filtro: str = "TRUE"          # filtro do universo da tabela (além do domínio)
    n_trimestres_agrupados: int | None = None  # tabelas sem ano/trimestre (últimos N agrupados)


_RENDA14 = {"renda_habitual_real_media": Especificacao("IND_RENDA_14"),
            "renda_efetiva_real_media": Especificacao("IND_RENDA_EFETIVA_14")}
_RENDA18 = {"renda_habitual_real_media": Especificacao("IND_RENDA"),
            "renda_efetiva_real_media": Especificacao("IND_RENDA_EFETIVA")}
ESPECIFICACOES: dict[str, dict[str, Especificacao]] = {
    "renda": _RENDA14,
    "renda_completa": _RENDA14,
    "renda_por_escolaridade": _RENDA18,
    "renda_por_geracao": _RENDA18,
    "renda_completa_geracao": _RENDA18,
    "renda_multidimensional_faixa": {"renda_habitual_real_media": Especificacao(
        "IND_RENDA_14", filtro="grupamento_ocupacional IS NOT NULL", n_trimestres_agrupados=8)},
    "renda_multidimensional_geracao": {"renda_habitual_real_media": Especificacao(
        "IND_RENDA", filtro="grupamento_ocupacional IS NOT NULL", n_trimestres_agrupados=8)},
    "informalidade": {"pct_com_carteira": Especificacao("IND_CARTEIRA", 100.0),
                      "pct_estatutario_militar": Especificacao("IND_ESTATUTARIO_MILITAR", 100.0),
                      "pct_contribui_previdencia": Especificacao("IND_PREVIDENCIA", 100.0)},
    "horas_trabalhadas": {"horas_semanais_media": Especificacao("IND_HORAS"),
                          "renda_por_hora_real_media": Especificacao("IND_RENDA_HORA")},
    "alfabetizacao": {"pct_alfabetizado": Especificacao("IND_ALFABETIZADO", 100.0)},
    "desalento_subutilizacao": {"pct_desalento": Especificacao("IND_DESALENTO", 100.0),
                                "pct_forca_trabalho_potencial": Especificacao("IND_FORCA_POTENCIAL", 100.0)},
    "sobrequalificacao": {"pct_sobrequalificado": Especificacao("IND_SOBREQUALIFICADO", 100.0)},
    "ocupacao": {"taxa_desocupacao_pct": Especificacao("IND_DESOCUPACAO", 100.0)},
}
# Participações por soma de `populacao_estimada` (desenho, item 5): col_valor = "pct_nivel_instrucao=<nível>";
# o estimando é a proporção no domínio (y = estar no nível; denominador = as células do domínio).
PREFIXO_PCT_NIVEL = "pct_nivel_instrucao="


def especificacao(tabela: str, col_valor: str) -> Especificacao:
    if tabela == "escolaridade" and col_valor.startswith(PREFIXO_PCT_NIVEL):
        return Especificacao(col_valor, 100.0)
    try:
        return ESPECIFICACOES[tabela][col_valor]
    except KeyError:
        raise KeyError(f"sem especificação de precisão para {tabela}.{col_valor}") from None


def indicador(esp: Especificacao):
    """IndicadorPrecisao da especificação (os mesmos objetos de agregacoes_pnadc)."""
    from src.processing import agregacoes_pnadc as ag
    if esp.indicador_attr.startswith(PREFIXO_PCT_NIVEL):
        nivel = esp.indicador_attr[len(PREFIXO_PCT_NIVEL):].replace("'", "''")
        return ag.IndicadorPrecisao("pct_nivel", ag._bool_sql(f"nivel_instrucao = '{nivel}'"), "TRUE")
    return getattr(ag, esp.indicador_attr)


# --------------------------------------------------------------------------------------------- #
# Modo, rótulo da tabela e domínio
# --------------------------------------------------------------------------------------------- #
def definir_modo(modo: str | None) -> None:
    """None | "registro" | "aplicar". "aplicar" carrega as marcas e falha sem o parquet."""
    global _modo, _registro, _marcas, _suprimidos
    if modo not in (None, "registro", "aplicar"):
        raise ValueError(f"modo inválido: {modo}")
    _modo, _registro, _marcas, _suprimidos = modo, {}, None, 0
    if modo == "aplicar":
        if not DESTINO.exists():
            raise FileNotFoundError(f"{DESTINO.name} não existe: rode o modo 'registro' e `calcular()` antes "
                                    "(o modo 'aplicar' não plota sem marca)")
        p = pd.read_parquet(DESTINO, columns=["chave", "publicavel"])
        _marcas = dict(zip(p["chave"], p["publicavel"].astype(bool)))


def modo() -> str | None:
    return _modo


def suprimidos() -> int:
    return _suprimidos


def rotular(df: pd.DataFrame, tabela: str) -> pd.DataFrame:
    """Marca o DataFrame com o nome da tabela de origem (coluna `_tabela`), para o domínio saber
    de onde veio. Sem efeito fora dos modos registro/aplicar."""
    if _modo is None:
        return df
    out = df.copy()
    out[COLUNA_TABELA] = tabela
    return out


def _valor_json(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    return v


def dominio(celulas: pd.DataFrame) -> dict[str, list]:
    """Valores distintos de cada coluna-chave presente nas células combinadas."""
    return {c: sorted({_valor_json(v) for v in celulas[c].dropna().unique()}, key=str)
            for c in CHAVES_DOMINIO if c in celulas.columns}


def chave_dominio(tabela: str, col_valor: str, dom: dict[str, list]) -> str:
    return json.dumps({"tabela": tabela, "col_valor": col_valor, "dominio": dom},
                      ensure_ascii=False, sort_keys=True)


def marcar(celulas: pd.DataFrame, col_valor: str, valor: float) -> float:
    """Chamada por `media_ponderada_celulas` com as células efetivamente combinadas (depois do
    filtro `ok`). Registro: anota e devolve o valor. Aplicar: NaN se não publicável."""
    global _suprimidos
    if _modo is None or not np.isfinite(valor):
        return valor
    if COLUNA_TABELA not in celulas.columns:
        raise ValueError(f"células sem `{COLUNA_TABELA}`: use precisao_graficos.rotular() ao ler a tabela")
    tabela = str(celulas[COLUNA_TABELA].iloc[0])
    especificacao(tabela, col_valor)
    dom = dominio(celulas)
    chave = chave_dominio(tabela, col_valor, dom)
    if _modo == "registro":
        _registro[chave] = {"tabela": tabela, "col_valor": col_valor, "dominio": dom, "valor": float(valor),
                            "n_celulas": int(len(celulas))}
        return valor
    if chave not in _marcas:
        raise KeyError(f"domínio sem marca no {DESTINO.name} (registro desatualizado?): {chave[:300]}")
    if _marcas[chave]:
        return valor
    _suprimidos += 1
    return np.nan


def mascarar_linhas(df: pd.DataFrame, colunas: list[str], col_marca: str = "publicavel") -> pd.DataFrame:
    """Células plotadas DIRETAMENTE (desenho, item 4: a marca é a da própria linha). Chamar só com
    as linhas que vão ser desenhadas. No "aplicar": NaN em `colunas` onde `col_marca` é False
    (coluna ausente ou marca nula ⇒ erro) e soma as linhas mascaradas ao contador da nota da imagem.
    Fora do "aplicar", devolve o DataFrame como veio."""
    global _suprimidos
    if _modo != "aplicar" or df.empty:
        return df
    if col_marca not in df.columns:
        raise KeyError(f"tabela sem a marca `{col_marca}`: não plota sem marca")
    if df[col_marca].isna().any():
        raise ValueError(f"{int(df[col_marca].isna().sum())} linha(s) plotada(s) com `{col_marca}` nula: "
                         "marca nunca calculada; não plota sem marca")
    ok = df[col_marca].astype(bool)
    if ok.all():
        return df
    out = df.copy()
    out.loc[~ok, colunas] = np.nan
    _suprimidos += int((~ok).sum())
    return out


def gravar_registro(origem: str) -> Path:
    """Junta o registro desta execução ao arquivo (um bloco por script de origem)."""
    atual = json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else {}
    atual[origem] = sorted(_registro.values(), key=lambda r: chave_dominio(r["tabela"], r["col_valor"], r["dominio"]))
    REGISTRO.write_text(json.dumps(atual, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    return REGISTRO


def suavizar(serie: pd.Series, janela: int = 4, min_periods: int = 2) -> pd.Series:
    """Média móvel centrada dos gráficos (Indígena). No modo "aplicar" ela NÃO muda valores: o
    ponto suavizado some se algum trimestre da janela foi suprimido (NaN); com a janela completa,
    a média sobre a série mascarada é a mesma da série original. Fora do "aplicar", é a de antes."""
    suav = serie.rolling(janela, center=True, min_periods=min_periods).mean()
    if _modo != "aplicar":
        return suav
    tem_suprimido = serie.isna().astype(float).rolling(janela, center=True, min_periods=1).max() > 0
    return suav.mask(tem_suprimido)


# --------------------------------------------------------------------------------------------- #
# Cálculo (DuckDB sobre a base de agregacoes_pnadc)
# --------------------------------------------------------------------------------------------- #
def _membros(registros: list[dict], colunas: list[str]) -> pd.DataFrame:
    """Uma linha por (domínio, célula do produto cartesiano das listas)."""
    linhas = []
    for r in registros:
        listas = [r["dominio"][c] for c in colunas]
        for combo in itertools.product(*listas):
            linhas.append((r["id"], *combo))
    return pd.DataFrame(linhas, columns=["dom", *colunas])


def calcular(origens: list[str] | None = None) -> pd.DataFrame:
    """Calcula n_kish, CV e `publicavel` de cada domínio registrado e grava o parquet."""
    import duckdb

    from src.inference.saida import salvar_tabela
    from src.processing import agregacoes_pnadc as ag

    reg_arq = json.loads(REGISTRO.read_text(encoding="utf-8"))
    registros = [r for o, rs in reg_arq.items() if origens is None or o in origens for r in rs]
    unicos: dict[str, dict] = {}
    for r in registros:
        unicos.setdefault(chave_dominio(r["tabela"], r["col_valor"], r["dominio"]), r)
    registros = [{**r, "chave": k, "id": i} for i, (k, r) in enumerate(unicos.items())]
    print(f"{len(registros):,} domínios registrados".replace(",", "."), flush=True)

    con = duckdb.connect()
    con.execute("SET preserve_insertion_order = false")
    con.execute(ag.CRIAR_BASE)
    geo = {nivel: (expr, filtro) for nivel, expr, filtro, _ in ag.NIVEIS_GEOGRAFICOS}

    # grupos: (tabela, col_valor, nivel, colunas-chave, período)
    grupos: dict[tuple, list[dict]] = {}
    for r in registros:
        esp = especificacao(r["tabela"], r["col_valor"])
        d = r["dominio"]
        niveis = d.get("nivel_geografico", ["brasil"])
        if len(niveis) != 1:
            raise ValueError(f"domínio com mais de um nível geográfico: {r['chave'][:200]}")
        if esp.n_trimestres_agrupados:
            if "ano" in d or "trimestre" in d:
                raise ValueError("tabela agrupada com ano/trimestre no domínio")
            periodos = [("agrupado", esp.n_trimestres_agrupados)]
        else:
            periodos = list(itertools.product(d["ano"], d["trimestre"]))
            if len(periodos) != 1:
                raise ValueError(f"domínio com mais de um trimestre: {r['chave'][:200]}")
        cols = tuple(c for c in CHAVES_DOMINIO if c in d and c not in ("nivel_geografico", "ano", "trimestre"))
        grupos.setdefault((r["tabela"], r["col_valor"], niveis[0], cols, periodos[0]), []).append(r)

    resultados = []
    cache_nh: dict = {}
    for (tabela, col_valor, nivel, cols, per), regs in sorted(grupos.items(), key=lambda kv: str(kv[0])):
        esp = especificacao(tabela, col_valor)
        ind = indicador(esp)
        cond_per = (ag.sql_ultimos_trimestres(per[1]) if per[0] == "agrupado"
                    else f"ano = {int(per[0])} AND trimestre = {int(per[1])}")
        if cond_per not in cache_nh:
            cache_nh[cond_per] = con.execute(
                f"SELECT estrato, COUNT(DISTINCT upa) AS n_h FROM base WHERE {cond_per} GROUP BY estrato").df()
        geo_expr, geo_filtro = geo[nivel]
        membros = _membros(regs, list(cols))
        con.register("membros", membros)
        juncao = " AND ".join(f"b.{c} = m.{c}" for c in cols) or "TRUE"
        y_col = f", ({ind.y_sql}) AS _y" if ind.y_sql else ""
        y = "SUM(b.peso * b._y) AS A, " if ind.y_sql else ""
        tot = con.execute(f"""
            WITH b AS (SELECT *, {geo_expr} AS geografia {y_col} FROM base
                       WHERE {cond_per} AND {geo_filtro} AND {esp.filtro} AND {ind.dominio_sql})
            SELECT m.dom, b.estrato, b.upa, {y} SUM(b.peso) AS B, SUM(b.peso * b.peso) AS B2, COUNT(*) AS n
            FROM b JOIN membros m ON {juncao}
            GROUP BY ALL""").df()
        con.unregister("membros")
        r = precisao.cv_de_totais_upa(tot, ["dom"], cache_nh[cond_per], tipo="media" if ind.y_sql else "total")
        r["escala"] = esp.escala
        resultados.append(r)
        print(f"  {tabela}.{col_valor} {nivel} {per}: {len(regs)} domínios", flush=True)

    res = pd.concat(resultados, ignore_index=True)
    base = pd.DataFrame([{k: r[k] for k in ("id", "chave", "tabela", "col_valor", "valor", "n_celulas")} for r in registros])
    out = base.merge(res, left_on="id", right_on="dom", how="left", validate="one_to_one").drop(columns="dom")
    out["valor_recalculado"] = out["estimativa"] * out["escala"]
    out["n_kish"] = out["n_kish"].fillna(0.0)
    out["publicavel"] = precisao.publicavel(out["n_kish"], out["cv"])
    out = out[["chave", "tabela", "col_valor", "n_celulas", "valor", "valor_recalculado", "n", "n_kish", "cv",
               "publicavel"]].sort_values("chave", ignore_index=True)
    salvar_tabela(out, DESTINO, regra_supressao=precisao.REGRA_SUPRESSAO,
                  metodo="Fase 8 (8.2 i): precisão no grão plotado; docs/auditoria/r8_f8_precisao_graficos_desenho.md")
    return out


# --------------------------------------------------------------------------------------------- #
# Testes de aceite T1 e T2 (desenho §"Testes que podem falhar")
# --------------------------------------------------------------------------------------------- #
def teste_t1(out: pd.DataFrame, tol: float = 1e-9) -> dict:
    """Valor recalculado no domínio = valor plotado (diferença relativa ≤ 1e-9)."""
    rel = (out["valor_recalculado"] - out["valor"]).abs() / out["valor"].abs().where(out["valor"] != 0, 1.0)
    falhas = out[~(rel <= tol)]
    return {"teste": "T1", "n": int(len(out)), "max_dif_rel": float(rel.max()), "tolerancia": tol,
            "falhas": int(len(falhas)), "exemplos": falhas["chave"].head(5).tolist(), "passou": bool(falhas.empty)}


def teste_t2(out: pd.DataFrame, tol_n: float = 1e-9, tol_cv: float = 1e-6) -> dict:
    """Domínio de uma célula: n_kish e CV iguais aos da linha do parquet de origem."""
    um = out[out["n_celulas"] == 1]
    comp = []
    for tabela, g in um.groupby("tabela"):
        orig = pd.read_parquet(REPO_ROOT / "data" / "processed" / f"{tabela}.parquet")
        for _, r in g.iterrows():
            ch = json.loads(r["chave"])
            esp = especificacao(tabela, ch["col_valor"])
            if esp.indicador_attr.startswith(PREFIXO_PCT_NIVEL):
                continue  # proporção nunca é uma célula da tabela (o denominador soma níveis)
            nome = indicador(esp).nome
            m = pd.Series(True, index=orig.index)
            for c, vals in ch["dominio"].items():
                m &= orig[c].isin(vals)
            linha = orig[m]
            if len(linha) != 1:
                comp.append((r["chave"], np.nan, np.nan))
                continue
            l0 = linha.iloc[0]
            dn = abs(l0[f"n_kish_{nome}"] - r["n_kish"]) / max(abs(r["n_kish"]), 1.0)
            dc = abs(l0[f"cv_{nome}"] - r["cv"]) if np.isfinite(r["cv"]) else (0.0 if not np.isfinite(l0[f"cv_{nome}"]) else math.inf)
            comp.append((r["chave"], dn, dc))
    c = pd.DataFrame(comp, columns=["chave", "dif_n_kish_rel", "dif_cv"])
    falhas = c[~((c["dif_n_kish_rel"] <= tol_n) & (c["dif_cv"] <= tol_cv))]
    return {"teste": "T2", "n": int(len(c)), "max_dif_n_kish_rel": float(c["dif_n_kish_rel"].max()) if len(c) else None,
            "max_dif_cv": float(c["dif_cv"].max()) if len(c) else None, "tolerancias": [tol_n, tol_cv],
            "falhas": int(len(falhas)), "exemplos": falhas["chave"].head(5).tolist(), "passou": bool(falhas.empty)}


SEMENTE_T3 = 20261121


def amostra_t3(out: pd.DataFrame, n: int = 30, semente: int = SEMENTE_T3) -> pd.DataFrame:
    """30 pontos AGREGADOS (n_celulas > 1), estratificados por (tabela, col_valor): rodízio entre
    os estratos, cada um embaralhado com a semente fixa."""
    ag = out[out["n_celulas"] > 1]
    rng = np.random.default_rng(semente)
    filas = {k: list(g.index[rng.permutation(len(g))]) for k, g in ag.groupby(["tabela", "col_valor"], sort=True)}
    escolhidos = []
    while len(escolhidos) < n and any(filas.values()):
        for k in sorted(filas):
            if filas[k] and len(escolhidos) < n:
                escolhidos.append(filas[k].pop(0))
    return ag.loc[escolhidos]


def teste_t3(out: pd.DataFrame, tol_cv: float = 1e-6, tol_n: float = 1e-9) -> dict:
    """Verificação independente (regra 3): para a amostra, traz ao pandas TODAS as linhas da base no
    período (universo) com y, peso, UPA, estrato e a máscara do domínio, e calcula o CV por
    `variancia.erro_padrao_media_design` (linha a linha; outro motor e outra implementação) e o
    n_kish por (Σw)²/Σw². Compara com o parquet."""
    import duckdb

    from src.inference import variancia
    from src.processing import agregacoes_pnadc as ag

    con = duckdb.connect()
    con.execute(ag.CRIAR_BASE)
    geo = {nivel: (expr, filtro) for nivel, expr, filtro, _ in ag.NIVEIS_GEOGRAFICOS}
    linhas = []
    for _, r in amostra_t3(out).iterrows():
        ch = json.loads(r["chave"])
        esp = especificacao(ch["tabela"], ch["col_valor"])
        ind = indicador(esp)
        d = ch["dominio"]
        nivel = d.get("nivel_geografico", ["brasil"])[0]
        geo_expr, geo_filtro = geo[nivel]
        cond_per = (ag.sql_ultimos_trimestres(esp.n_trimestres_agrupados) if esp.n_trimestres_agrupados
                    else f"ano = {int(d['ano'][0])} AND trimestre = {int(d['trimestre'][0])}")
        cols = [c for c in d if c not in ("nivel_geografico", "ano", "trimestre")]
        y = f"COALESCE(({ind.y_sql}), 0.0)" if ind.y_sql else "1.0"
        u = con.execute(f"""
            SELECT estrato, upa, peso, {y} AS y,
                   ({geo_filtro}) AND ({esp.filtro}) AND ({ind.dominio_sql}) AS no_dom_base,
                   {geo_expr} AS geografia, {", ".join(c for c in cols if c != "geografia") or "NULL AS _x"}
            FROM base WHERE {cond_per}""").df()
        dom = u["no_dom_base"].fillna(False).to_numpy(dtype=bool).copy()
        for c in cols:
            dom = dom & u[c].isin(d[c]).to_numpy()
        w = u["peso"].to_numpy(dtype=float)
        media = float(np.sum(w[dom] * u["y"].to_numpy()[dom]) / w[dom].sum())
        ep = variancia.erro_padrao_media_design(u["y"], w, u["upa"], u["estrato"], dominio=dom)
        cv_ind = ep / abs(media) if media != 0 else np.nan
        nk_ind = float(w[dom].sum() ** 2 / (w[dom] ** 2).sum())
        linhas.append({"chave": r["chave"], "tabela": ch["tabela"], "col_valor": ch["col_valor"],
                       "valor": r["valor"], "valor_indep": media * esp.escala,
                       "cv": r["cv"], "cv_indep": cv_ind, "n_kish": r["n_kish"], "n_kish_indep": nk_ind,
                       "dif_cv": abs(cv_ind - r["cv"]), "dif_n_kish_rel": abs(nk_ind - r["n_kish"]) / r["n_kish"]})
    t = pd.DataFrame(linhas)
    ok = (t["dif_cv"] <= tol_cv) & (t["dif_n_kish_rel"] <= tol_n)
    t["passou"] = ok
    return {"teste": "T3", "n": int(len(t)), "semente": SEMENTE_T3, "max_dif_cv": float(t["dif_cv"].max()),
            "max_dif_n_kish_rel": float(t["dif_n_kish_rel"].max()), "tolerancias": [tol_cv, tol_n],
            "falhas": int((~ok).sum()), "passou": bool(ok.all()),
            "pontos": t.drop(columns=["chave"]).assign(dominio=[json.loads(c)["dominio"] for c in t["chave"]])
                       .to_dict("records")}


VERIFICACOES = REPO_ROOT / "docs" / "auditoria" / "verificacoes_fase8.md"
MARCA_INI, MARCA_FIM = "<!-- r8f8:precisao_graficos:inicio -->", "<!-- r8f8:precisao_graficos:fim -->"


def escrever_verificacoes() -> Path:
    """Seção de `verificacoes_fase8.md` (entre marcadores; idempotente) a partir do JSON dos testes."""
    r = json.loads(TESTES.read_text(encoding="utf-8"))
    t = {x["teste"]: x for x in r["testes"]}
    f = lambda v: f"{v:.1e}".replace(".", ",")  # noqa: E731
    linhas = [MARCA_INI, "## 8.2 (i) — Regra de supressão no grão plotado (`graficos_fase1`, `graficos_arvore`)", "",
              "Gerado por `python -m src.processing.precisao_graficos` (não editar à mão). Método: "
              "`docs/auditoria/r8_f8_precisao_graficos_desenho.md`.", "",
              f"Pontos: {r['dominios']:,} · publicáveis {r['publicaveis']:,} · não publicáveis {r['nao_publicaveis']:,}."
              .replace(",", "."), "",
              "| Teste | O que compara | n | Maior diferença | Tolerância | Resultado |", "|---|---|---|---|---|---|"]
    if "T1" in t:
        linhas.append(f"| T1 | valor plotado × média no domínio (DuckDB, microdado) | {t['T1']['n']} | "
                      f"{f(t['T1']['max_dif_rel'])} (relativa) | 1e-9 | {'passou' if t['T1']['passou'] else 'FALHOU'} |")
    if "T2" in t:
        linhas.append(f"| T2 | ponto de uma célula × linha do parquet (n_kish; CV) | {t['T2']['n']} | "
                      f"{f(t['T2']['max_dif_n_kish_rel'])}; {f(t['T2']['max_dif_cv'])} | 1e-9; 1e-6 | "
                      f"{'passou' if t['T2']['passou'] else 'FALHOU'} |")
    if "T3" in t:
        linhas.append(f"| T3 | CV por `variancia.erro_padrao_media_design` linha a linha (pandas) e n_kish "
                      f"(Σw)²/Σw², amostra de pontos agregados, semente {t['T3']['semente']} | {t['T3']['n']} | "
                      f"{f(t['T3']['max_dif_cv'])}; {f(t['T3']['max_dif_n_kish_rel'])} | 1e-6; 1e-9 | "
                      f"{'passou' if t['T3']['passou'] else 'FALHOU'} |")
        linhas += ["", "Pontos do T3:", "", "| Tabela | Indicador | Valor publicado | Valor independente | CV | CV independente "
                   "| n_kish | n_kish independente |", "|---|---|---|---|---|---|---|---|"]
        for p in t["T3"]["pontos"]:
            linhas.append(f"| {p['tabela']} | {p['col_valor']} | {p['valor']:.6f} | {p['valor_indep']:.6f} | "
                          f"{p['cv']:.6f} | {p['cv_indep']:.6f} | {p['n_kish']:.3f} | {p['n_kish_indep']:.3f} |")
    linhas += ["", "T4: `tests/test_precisao_graficos.py` (ponto com n_kish < 30 mascarado; publicável não; "
               "modo aplicar sem parquet falha; suavização não muda valor; `mascarar_linhas`: marca da própria linha, "
               "marca nula ou ausente falha).", MARCA_FIM]
    bloco = "\n".join(linhas)
    atual = VERIFICACOES.read_text(encoding="utf-8") if VERIFICACOES.exists() else "# Verificações — Fase 8\n"
    if MARCA_INI in atual:
        ini, fim = atual.index(MARCA_INI), atual.index(MARCA_FIM) + len(MARCA_FIM)
        atual = atual[:ini] + bloco + atual[fim:]
    else:
        atual = atual.rstrip("\n") + "\n\n" + bloco + "\n"
    VERIFICACOES.write_text(atual, encoding="utf-8")
    return VERIFICACOES


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificacoes", action="store_true", help="só reescreve a seção de verificacoes_fase8.md")
    ap.add_argument("--origens", nargs="*", default=None)
    ap.add_argument("--so-t3", action="store_true", help="lê o parquet já gravado e roda só o T3")
    args = ap.parse_args()
    if args.verificacoes:
        print(escrever_verificacoes())
        return
    if args.so_t3:
        out = pd.read_parquet(DESTINO)
        resumo = json.loads(TESTES.read_text(encoding="utf-8"))
        resumo["testes"] = [t for t in resumo["testes"] if t["teste"] != "T3"] + [teste_t3(out)]
        TESTES.write_text(json.dumps(resumo, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        t3 = resumo["testes"][-1]
        print({k: v for k, v in t3.items() if k != "pontos"})
        if not t3["passou"]:
            raise SystemExit("T3 falhou: PARE e reporte")
        return
    out = calcular(args.origens)
    testes = [teste_t1(out), teste_t2(out)]
    resumo = {"dominios": int(len(out)), "publicaveis": int(out["publicavel"].sum()),
              "nao_publicaveis": int((~out["publicavel"]).sum()),
              "por_tabela": out.groupby("tabela")["publicavel"].agg(["size", "sum"]).astype(int)
                               .rename(columns={"size": "dominios", "sum": "publicaveis"}).to_dict("index"),
              "testes": testes}
    TESTES.write_text(json.dumps(resumo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=1))
    if not all(t["passou"] for t in testes):
        raise SystemExit("T1/T2 falharam: PARE e reporte (não ajustar tolerância)")


if __name__ == "__main__":
    main()
