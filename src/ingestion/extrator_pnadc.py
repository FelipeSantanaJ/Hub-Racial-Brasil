"""Extrai a série histórica da PNAD Contínua Trimestral (IBGE) direto do FTP público.

Baixa cada trimestre (zip de microdados de largura fixa), interpreta o layout SAS
oficial, seleciona as colunas de interesse do projeto e grava em Parquet particionado
por ano/trimestre (data/raw/pnadc_extraido_v2/parquet/ano=AAAA/trimestre=T/parte_NNNN.parquet;
a v1 em data/raw/pnadc_extraido/ é preservada).

Idempotente: um trimestre já processado (marcador _SUCCESS) é pulado. Pode ser
reexecutado a qualquer momento para só buscar trimestres novos. Com `--pesos-replicados`, um trimestre
processado sem a partição dos replicados é baixado de novo (r25 A5).

Versão do microdado (Desvio 83, achados C2 e C11 da R2.3): cada zip baixado tem nome e SHA-256 conferidos contra o
registro versionado `data/raw/pnadc_zips.csv`. Zip diferente do registrado (o IBGE republicou) → o trimestre falha, a
menos que se passe `--aceitar-nova-versao` (aí o registro é atualizado). Trimestre sem registro → registrado no
download. Qualquer trimestre que não termine "ok"/"já processado" faz o processo sair com código ≠ 0.

Uso:
    python -m src.ingestion.extrator_pnadc                  # série completa 2012-atual
    python -m src.ingestion.extrator_pnadc --ano-inicial 2026 --ano-final 2026
"""
import argparse
import csv
import hashlib
import json
import os
import re
import time
import zipfile
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from bs4 import BeautifulSoup
from tqdm.auto import tqdm

BASE_URL = (
    "https://ftp.ibge.gov.br/Trabalho_e_Rendimento/"
    "Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados"
)
DOC_URL = f"{BASE_URL}/Documentacao/"

REPO_ROOT = Path(__file__).resolve().parents[2]
# Extração v2 (12/10/2026, Etapa 2 da auditoria): pasta NOVA, para não sobrescrever o
# extrato v1 (data/raw/pnadc_extraido), que segue sendo a base de produção até a troca
# da população/renda de referência (Fase 2) — o marcador _SUCCESS faria a v1 pular
# todos os trimestres sem acrescentar as colunas novas.
OUTPUT_DIR = REPO_ROOT / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
# Pesos replicados (V1028001..V1028200) em dataset SEPARADO (mesma partição ano/trimestre,
# mesma ordem de linhas + chaves de ligação), só quando pedido com --pesos-replicados:
# são 200 colunas e multiplicam o tamanho da base. Decisão de 12/10/2026: não extrair
# por enquanto (EP por linearização Estrato/UPA).
OUTPUT_DIR_REPLICADOS = REPO_ROOT / "data" / "raw" / "pnadc_extraido_v2" / "pesos_replicados"
RAW_TMP_DIR = REPO_ROOT / "data" / "raw" / "pnadc_extraido_v2" / "_tmp"

CHUNKSIZE = 200_000
HEADERS = {"User-Agent": "Mozilla/5.0 (datahub-racial-brasil)"}

# Colunas mantidas na base final: identificação/desenho amostral, geografia (incl.
# RM_RIDE para Região Metropolitana), demografia, educação, mercado de trabalho e
# rendimento. "ano"/"trimestre" não entram aqui: viram colunas de partição via
# hive partitioning (ano=/trimestre=) ao ler com DuckDB.
VARIAVEIS_DESEJADAS = [
    # identificação / desenho amostral
    "UF", "Capital", "RM_RIDE", "UPA", "Estrato",
    "V1008", "V1014", "V1016", "V1022", "V1023", "V1028",
    # domicílio / pessoa
    "V2001", "V2003", "V2005", "V2007", "V2008", "V20081", "V20082",
    "V2009", "V2010",
    # educação
    "VD3004", "VD3005",
    # mercado de trabalho (condição, ocupação, posição, rendimento)
    "VD4001", "VD4002", "VD4003", "VD4004A", "VD4005", "VD4008",
    "VD4009", "VD4010", "VD4011", "VD4012", "VD4016", "VD4017",
    "VD4019", "VD4020",
    # outras
    "V3001", "V3009A", "V3014", "VD4031", "VD4035",
    # --- acrescentadas na extração v2 (12/10/2026; ver docs/auditoria/fase0_relatorio.md) ---
    # desenho amostral / calibração (F5: variância, pós-estratos)
    "V1027", "V1029", "V1033", "posest", "posest_sxi",
    # composição do domicílio (C4-C6, H: ligação filhos-pais)
    "VD2002", "VD2003", "VD2004",
    # educação: frequência, rede, curso, série (Bloco E). V3003 vale até 3T2015 e V3003A
    # a partir de 4T2015 (categorias diferentes); V3002A só a partir de 4T2015.
    "V3002", "V3002A", "V3003", "V3003A", "V3004", "V3005", "V3005A", "V3006", "V3006A",
    "V3007", "V3008", "V3009", "V3010", "V3011", "V3011A", "V3012", "V3013", "V3013A",
    "V3013B", "VD3006",
    # trabalho principal (D3.3 CBO 4 dígitos, D5 informalidade/setor, D6 experiência,
    # F2: horas do trabalho principal coerentes com VD4016)
    "V4010", "V4012", "V40121", "V4013", "V4019", "V4028", "V4029", "V4032",
    "V4039", "V4040", "V40401", "V40402", "V40403",
    "VD4007", "VD4015", "VD4018", "VD4032", "VD4036",
]

PESOS_REPLICADOS = [f"V1028{i:03d}" for i in range(1, 201)]
CHAVES_LIGACAO = ["UPA", "V1008", "V1014", "V2003"]


def listar_diretorio(url: str, tentativas: int = 4) -> list[str]:
    """Retorna a lista de nomes de arquivos/pastas de um índice do FTP HTTP do IBGE."""
    for i in range(tentativas):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
            nomes = []
            for a in soup.find_all("a"):
                href = a.get("href", "")
                if href in ("../", "/") or href.startswith("?"):
                    continue
                nomes.append(href)
            return nomes
        except Exception as e:
            print(f"  tentativa {i + 1} falhou para {url}: {e}")
            time.sleep(3)
    raise RuntimeError(f"Não foi possível listar {url}")


def baixar_arquivo(url: str, destino: Path, tentativas: int = 4) -> Path:
    """Baixa um arquivo com streaming, pulando se já existir (retomada simples)."""
    if destino.exists() and destino.stat().st_size > 0:
        return destino
    for i in range(tentativas):
        try:
            with requests.get(url, headers=HEADERS, stream=True, timeout=120) as r:
                r.raise_for_status()
                tmp = destino.with_suffix(destino.suffix + ".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            f.write(chunk)
                tmp.rename(destino)
            return destino
        except Exception as e:
            print(f"  tentativa {i + 1} falhou para {url}: {e}")
            time.sleep(5)
    raise RuntimeError(f"Não foi possível baixar {url}")


ARQUIVO_FONTE = "_fonte.json"
COLUNAS_FONTE = ["arquivo_zip", "last_modified_servidor", "tamanho_bytes", "url", "sha256"]


def info_remota(url: str) -> dict:
    """Nome, `Last-Modified` e tamanho do arquivo no servidor (HEAD), para registrar QUAL
    publicação do IBGE foi extraída (R15 da auditoria Rodada 2: a versão dos microdados só
    era conhecida por inferência). Falha de rede não interrompe a extração: vira None."""
    info = {"arquivo_zip": url.split("/")[-1], "url": url, "last_modified_servidor": None, "tamanho_bytes": None,
            "sha256": None}   # preenchido depois do download (conferir_versao)
    try:
        r = requests.head(url, headers=HEADERS, timeout=60, allow_redirects=True)
        r.raise_for_status()
        info["last_modified_servidor"] = r.headers.get("Last-Modified")
        tamanho = r.headers.get("Content-Length")
        info["tamanho_bytes"] = int(tamanho) if tamanho and tamanho.isdigit() else None
    except Exception as e:
        print(f"  aviso: HEAD falhou para {url}: {e}")
    return info


def gravar_fonte(particao_dir: Path, info: dict) -> None:
    (particao_dir / ARQUIVO_FONTE).write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_fonte(particao_dir: Path) -> dict:
    """`_fonte.json` da partição, ou campos vazios (partições extraídas antes de 13/10/2026)."""
    caminho = particao_dir / ARQUIVO_FONTE
    if not caminho.exists():
        return {c: None for c in COLUNAS_FONTE}
    info = json.loads(caminho.read_text(encoding="utf-8"))
    return {c: info.get(c) for c in COLUNAS_FONTE}


REGISTRO_ZIPS = REPO_ROOT / "data" / "raw" / "pnadc_zips.csv"   # versionado (exceção no .gitignore)
CAMPOS_REGISTRO = ["ano", "trimestre", "arquivo_zip", "sha256", "tamanho_bytes", "situacao"]


def ler_registro() -> dict[tuple[int, int], dict]:
    if not REGISTRO_ZIPS.exists():
        return {}
    with open(REGISTRO_ZIPS, encoding="utf-8", newline="") as f:
        return {(int(r["ano"]), int(r["trimestre"])): r for r in csv.DictReader(f)}


def gravar_registro(reg: dict[tuple[int, int], dict]) -> None:
    with open(REGISTRO_ZIPS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_REGISTRO, lineterminator="\n")
        w.writeheader()
        for k in sorted(reg):
            w.writerow({c: reg[k].get(c, "") for c in CAMPOS_REGISTRO})


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


class VersaoDiferente(RuntimeError):
    pass


def conferir_versao(ano: int, trimestre: int, nome_zip: str, caminho: Path, aceitar_nova: bool) -> str:
    """Confere o zip baixado contra o registro; registra se ainda não houver entrada. Devolve o SHA-256."""
    sha = sha256_arquivo(caminho)
    reg = ler_registro()
    atual = reg.get((ano, trimestre))
    # o nome do zip traz a data da publicação; nome diferente = republicação, mesmo sem SHA registrado
    if atual and (atual["arquivo_zip"] != nome_zip or (atual.get("sha256") and atual["sha256"] != sha)):
        if not aceitar_nova:
            raise VersaoDiferente(
                f"{ano}T{trimestre}: o FTP tem {nome_zip} ({sha[:12]}…), o registro tem {atual['arquivo_zip']} "
                f"({atual['sha256'][:12]}…). Use --aceitar-nova-versao para trocar (e regenere as tabelas).")
    if not atual or not atual.get("sha256") or aceitar_nova:
        reg[(ano, trimestre)] = {"ano": ano, "trimestre": trimestre, "arquivo_zip": nome_zip, "sha256": sha,
                                 "tamanho_bytes": caminho.stat().st_size,
                                 "situacao": f"registrado no download de {time.strftime('%Y-%m-%d')}"}
        gravar_registro(reg)
    return sha


def encontrar_zip_trimestre(ano: int, trimestre: int) -> str | None:
    """Procura, na pasta do ano, o zip de dados do trimestre. Falha de rede sobe como erro (não vira "indisponível")."""
    url_ano = f"{BASE_URL}/{ano}/"
    arquivos = listar_diretorio(url_ano)
    padrao = re.compile(rf"^PNADC_{trimestre:02d}{ano}.*\.zip$", re.IGNORECASE)
    candidatos = sorted(a for a in arquivos if padrao.match(a))
    return url_ano + candidatos[-1] if candidatos else None


def parse_layout_sas(caminho_txt: Path) -> pd.DataFrame:
    """Interpreta o layout de posição fixa em formato SAS usado pelo IBGE.

    Ex.: "@1  Ano  4."  ->  (nome=Ano, inicio=1, largura=4, texto=False)
    """
    padrao = re.compile(r"@(\d+)\s+(\S+)\s+(\$)?(\d+)\.?")
    registros = []
    with open(caminho_txt, "r", encoding="latin-1") as f:
        for linha in f:
            m = padrao.search(linha)
            if not m:
                continue
            inicio, nome, eh_texto, largura = (
                int(m.group(1)), m.group(2), m.group(3) == "$", int(m.group(4))
            )
            registros.append((nome, inicio, largura, eh_texto))

    layout = pd.DataFrame(registros, columns=["nome", "inicio", "largura", "texto"])
    layout = layout.drop_duplicates(subset="nome").reset_index(drop=True)
    layout["fim"] = layout["inicio"] + layout["largura"] - 1
    return layout


def obter_layout() -> tuple[pd.DataFrame, Path]:
    """Baixa e interpreta o dicionário/input (layout de largura fixa) do trimestre mais recente."""
    arquivos = listar_diretorio(DOC_URL)
    candidatos = sorted(a for a in arquivos if re.match(r"^Dicionario_e_input.*\.zip$", a, re.IGNORECASE))
    if not candidatos:
        raise RuntimeError("Não encontrei o arquivo Dicionario_e_input*.zip na pasta Documentacao.")
    nome_zip = candidatos[-1]
    destino_zip = RAW_TMP_DIR / nome_zip
    baixar_arquivo(DOC_URL + nome_zip, destino_zip)

    pasta_extraida = RAW_TMP_DIR / "dicionario"
    pasta_extraida.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino_zip) as z:
        z.extractall(pasta_extraida)

    input_txt = next(
        (p for p in pasta_extraida.rglob("*.txt")
         if p.name.lower().startswith("input_pnadc_trimestral")),
        None,
    )
    if input_txt is None:
        raise RuntimeError("Não encontrei input_PNADC_trimestral.txt dentro do zip do dicionário.")

    return parse_layout_sas(input_txt), pasta_extraida


def montar_colspecs(layout: pd.DataFrame, variaveis_desejadas: list[str] | None):
    """Monta colspecs/nomes/dtypes para pandas.read_fwf a partir do layout e da seleção de variáveis."""
    if variaveis_desejadas is not None:
        faltando = [v for v in variaveis_desejadas if v not in set(layout["nome"])]
        if faltando:
            print("Aviso: variáveis não encontradas no layout:", faltando)
        layout_sel = layout[layout["nome"].isin(variaveis_desejadas)].copy()
    else:
        layout_sel = layout.copy()

    layout_sel = layout_sel.sort_values("inicio")
    colspecs = [(int(r.inicio) - 1, int(r.fim)) for r in layout_sel.itertuples()]
    nomes = list(layout_sel["nome"])
    dtypes = {n: (str if t else "float64") for n, t in zip(layout_sel["nome"], layout_sel["texto"])}
    return colspecs, nomes, dtypes


def faltam_replicados(ano: int, trimestre: int, nomes_colunas) -> bool:
    """Pediu os pesos replicados e a partição deles não existe (r25 A5).

    As partes dos replicados são gravadas antes do `_SUCCESS` da partição principal, na mesma passada; com o
    `_SUCCESS` presente, ter alguma parte basta para saber que os replicados saíram completos.
    """
    if not any(c in PESOS_REPLICADOS for c in nomes_colunas):
        return False
    particao_rep = OUTPUT_DIR_REPLICADOS / f"ano={ano}" / f"trimestre={trimestre}"
    return not any(particao_rep.glob("parte_*.parquet"))


def processar_trimestre(ano: int, trimestre: int, colspecs, nomes_colunas, dtypes, aceitar_nova: bool = False) -> str:
    """Baixa e converte um trimestre para Parquet particionado. Idempotente via marcador _SUCCESS."""
    particao_dir = OUTPUT_DIR / f"ano={ano}" / f"trimestre={trimestre}"
    marcador = particao_dir / "_SUCCESS"
    if marcador.exists() and not faltam_replicados(ano, trimestre, nomes_colunas):
        return "já processado"

    url_zip = encontrar_zip_trimestre(ano, trimestre)
    if url_zip is None:
        return "indisponível no servidor"

    nome_zip = url_zip.split("/")[-1]
    destino_zip = RAW_TMP_DIR / nome_zip
    fonte = info_remota(url_zip)
    baixar_arquivo(url_zip, destino_zip)
    fonte["sha256"] = conferir_versao(ano, trimestre, nome_zip, destino_zip, aceitar_nova)

    pasta_extraida = RAW_TMP_DIR / f"extraido_{ano}_{trimestre}"
    pasta_extraida.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino_zip) as z:
        z.extractall(pasta_extraida)

    txt_candidatos = list(pasta_extraida.glob("*.txt"))
    if not txt_candidatos:
        return "arquivo .txt de dados não encontrado no zip"
    caminho_txt = txt_candidatos[0]

    particao_dir.mkdir(parents=True, exist_ok=True)
    leitor = pd.read_fwf(
        caminho_txt,
        colspecs=colspecs,
        names=nomes_colunas,
        dtype=dtypes,
        chunksize=CHUNKSIZE,
        encoding="latin-1",
    )

    replicados = [c for c in nomes_colunas if c in PESOS_REPLICADOS]
    if replicados:
        particao_rep = OUTPUT_DIR_REPLICADOS / f"ano={ano}" / f"trimestre={trimestre}"
        particao_rep.mkdir(parents=True, exist_ok=True)

    total_linhas = 0
    for i, bloco in enumerate(leitor):
        for col, tipo in dtypes.items():
            if tipo == "float64":
                bloco[col] = pd.to_numeric(bloco[col], errors="coerce")
        if replicados:
            pq.write_table(
                pa.Table.from_pandas(bloco[CHAVES_LIGACAO + replicados], preserve_index=False),
                particao_rep / f"parte_{i:04d}.parquet", compression="zstd",
            )
            bloco = bloco.drop(columns=replicados)
        tabela = pa.Table.from_pandas(bloco, preserve_index=False)
        pq.write_table(
            tabela,
            particao_dir / f"parte_{i:04d}.parquet",
            compression="snappy",
        )
        total_linhas += len(bloco)

    gravar_fonte(particao_dir, fonte)
    marcador.write_text(str(total_linhas))

    # limpeza dos arquivos brutos do trimestre para economizar espaço em disco
    destino_zip.unlink()
    for f in pasta_extraida.iterdir():
        f.unlink()
    pasta_extraida.rmdir()

    return f"ok ({total_linhas:,} linhas)".replace(",", ".")


# Último trimestre da série publicada (Desvio 79 (a), Fase R F2): sem `--ate`, o extrator não passa daqui, para que
# uma reprodução não baixe trimestres que as tabelas versionadas não têm.
TETO_PADRAO = (2026, 2)


def main(ano_inicial: int, ano_final: int, pesos_replicados: bool = False, ate: tuple[int, int] = TETO_PADRAO,
         aceitar_nova: bool = False) -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_TMP_DIR.mkdir(parents=True, exist_ok=True)

    print("Baixando e interpretando o dicionário de variáveis (input SAS)...")
    layout, _ = obter_layout()
    print(f"Layout carregado: {len(layout)} variáveis identificadas.")
    variaveis = VARIAVEIS_DESEJADAS + (PESOS_REPLICADOS if pesos_replicados else [])
    colspecs, nomes_colunas, dtypes = montar_colspecs(layout, variaveis)
    print(f"{len(nomes_colunas)} colunas serão extraídas de cada registro.")

    combinacoes = [(a, t) for a in range(ano_inicial, ano_final + 1) for t in (1, 2, 3, 4) if (a, t) <= ate]
    resultados = []
    for ano, trimestre in tqdm(combinacoes, desc="Trimestres PNAD Contínua"):
        try:
            status = processar_trimestre(ano, trimestre, colspecs, nomes_colunas, dtypes, aceitar_nova)
        except Exception as e:
            status = f"ERRO: {e}"
        resultados.append({"ano": ano, "trimestre": trimestre, "status": status,
                           **ler_fonte(OUTPUT_DIR / f"ano={ano}" / f"trimestre={trimestre}")})
        print(f"{ano} T{trimestre}: {status}")

    resumo_novo = pd.DataFrame(resultados)
    resumo_path = OUTPUT_DIR / "_resumo_extracao.csv"
    if resumo_path.exists():
        # Mescla com o resumo existente: mantém trimestres fora do intervalo desta
        # execução e substitui só os que acabaram de ser (re)processados.
        resumo_anterior = pd.read_csv(resumo_path)
        chaves_novas = set(zip(resumo_novo["ano"], resumo_novo["trimestre"]))
        resumo_anterior = resumo_anterior[
            ~resumo_anterior.apply(lambda r: (r["ano"], r["trimestre"]) in chaves_novas, axis=1)
        ]
        resumo = pd.concat([resumo_anterior, resumo_novo], ignore_index=True)
        resumo = resumo.sort_values(["ano", "trimestre"]).reset_index(drop=True)
    else:
        resumo = resumo_novo
    resumo.to_csv(resumo_path, index=False)
    print(resumo)
    falhas = resumo_novo[~resumo_novo.status.str.startswith(("ok", "já processado"))]
    if len(falhas):
        print(f"FALHA em {len(falhas)} trimestre(s):\n{falhas[['ano', 'trimestre', 'status']].to_string(index=False)}")
        return 1
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ano-inicial", type=int, default=2012)
    parser.add_argument("--ano-final", type=int, default=2026)
    parser.add_argument("--pesos-replicados", action="store_true",
                        help="também extrai V1028001..V1028200 (dataset separado)")
    parser.add_argument("--ate", default=f"{TETO_PADRAO[0]}T{TETO_PADRAO[1]}",
                        help="último trimestre a extrair, ex. 2026T2 (padrão: o da série publicada)")
    parser.add_argument("--aceitar-nova-versao", action="store_true",
                        help="aceita zip diferente do registrado em data/raw/pnadc_zips.csv e atualiza o registro")
    args = parser.parse_args()
    a, t = args.ate.upper().split("T")
    raise SystemExit(main(args.ano_inicial, args.ano_final, args.pesos_replicados, (int(a), int(t)),
                          args.aceitar_nova_versao))
