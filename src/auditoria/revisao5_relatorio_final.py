"""Revisão 5, Fase F: relatório final (`docs/auditoria/revisao5_relatorio_final.md`).

Os números saem dos artefatos da própria revisão (registro de proveniência, inventário, grafo, r25, itens 8 e 9,
ESTADO); o texto de avaliação é meu e está escrito aqui. Precisa do histórico do git (indicador "reproduzido" e
contagem de commits). Uso: python -m src.auditoria.revisao5_relatorio_final
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pandas as pd

from src.auditoria import proveniencia_readme as P

RAIZ = Path(__file__).resolve().parents[2]
A = RAIZ / "docs" / "auditoria"
SAIDA = A / "revisao5_relatorio_final.md"
NOTA = "7,8"  # minha avaliação; justificativa na seção 1


def _txt(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _re(padrao: str, texto: str, todos: bool = False):
    m = re.findall(padrao, texto)
    if not m:
        raise ValueError(f"padrão não achado: {padrao}")
    return m if todos else m[-1]


def _br(x: float, casas: int = 0) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def numeros() -> dict:
    n: dict = {}
    diag = _txt(A / "revisao5_diagnostico_2212.md")
    n["testes_antes"] = _re(r"(\d+) passed, 0 skipped", diag)
    n["mutacao_total"], n["mutacao_pega"] = _re(r"(\d+) ocorrências numéricas fora anos; (\d+) \(", diag)
    n["slides_sem_titulo"], n["slides_imagem"] = _re(r"(\d+) de (\d+) slides com imagem não têm caixa de título", diag)
    estado = _txt(RAIZ / "docs" / "rumo8" / "ESTADO.md")
    n["testes_depois"] = _re(r"Suíte: (\d+) passed", estado)
    k = P.indicadores()
    rep, rep_ids = P.reproduzidos()
    n.update(num_total=k["numeros"], num_linhas=k["linhas"], num_ident=k["identificados"], num_test=k["testados"],
             num_rep=rep, num_rep_ids=", ".join(rep_ids))
    inv = _txt(RAIZ / "docs" / "INVENTARIO_DOCS.md")
    for letra in "ABCDEF":
        n[f"inv_{letra}"] = _re(rf"\| {letra}\. [^|]*\| ([^|]+?) \|", inv).strip()
    g = _txt(RAIZ / "docs" / "REPRODUCAO_GRAFO.md")
    n["g_passos"] = _re(r"Passos no roteiro: (\d+)", g)
    n["g_arquivos"] = _re(r"\(sem `_meta.json`\): (\d+)", g)
    n["g_sem_gerador"] = _re(r"sem gerador identificado[^:]*: (\d+) de", g)
    c25 = pd.read_csv(A / "r25_reproducao" / "comparacao.csv")
    # como no texto do r25: `_meta.json` diferente conta como "só metadado"
    dif = (c25.classe == "DIFERENTE") & ~c25.arquivo.str.endswith("_meta.json")
    n["r25_total"] = len(c25)
    n["r25_dif"] = int(dif.sum())
    n["r25_dif_nota"] = int((dif & c25.nota.notna()).sum())
    n["r25_iguais"] = n["r25_total"] - n["r25_dif"]
    i8 = pd.read_csv(A / "revisao5_item8.csv")
    for alvo in ("V1", "V1b", "V2", "V2h", "V3", "V4"):
        g8 = i8[i8.alvo == alvo]
        n[f"i8_{alvo}"] = f"{(g8.veredito != 'investigar').sum()} de {len(g8)}"
    i9 = pd.read_csv(A / "revisao5_item9.csv")
    c9 = i9.groupby(["par", "categoria"]).size()
    n["i9_sem_registro"] = int((i9.categoria == "sem registro").sum())
    n["i9_commit"] = int(c9.get(("V1→V2", "registrada no commit"), 0))
    n["i9_v3"] = int((i9.par == "V2→V3").sum())
    n["i9_v3_mod"] = int(((i9.par == "V2→V3") & (i9.categoria != "tabela nova")).sum())
    n["i9_conf"] = len(re.findall(r"\| sim \|", _txt(A / "revisao5_item9.md")))
    n["commits"] = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], cwd=RAIZ, capture_output=True,
                                  text=True, check=True).stdout.strip()
    n["pct_ident"] = _br(100 * k["identificados"] / k["numeros"])
    n["pct_test"] = _br(100 * k["testados"] / k["numeros"])
    n["pct_rep"] = _br(100 * rep / k["numeros"])
    return n


def relatorio(n: dict) -> str:
    return f"""# Revisão 5: relatório final (Fase F)

<!-- Gerado por `python -m src.auditoria.revisao5_relatorio_final`; não editar à mão. -->

Hub-Racial-Brasil, branch `auditoria/revisao5` (PR #27, {n['commits']} commits sobre a main `dfe2f60` quando este relatório foi
gerado; o merge é do Felipe). Revisão feita entre 22 e 23/12/2026 por Claude Code, a pedido do Felipe, com o roteiro dele (Fases A–F). Os
números deste relatório saem de `src/auditoria/revisao5_relatorio_final.py`, que os lê dos artefatos da revisão; a
avaliação é minha. Detalhes: diagnóstico em [`revisao5_diagnostico_2212.md`](revisao5_diagnostico_2212.md),
histórico em `docs/rumo8/ESTADO.md`.

## 1. Nota: {NOTA} de 10

O que pesa a favor: a cadeia microdado → tabela → texto é aberta e verificável; a validação independente desta
revisão reproduziu os quatro alvos que escolhi (C1, D1, I1, E3) com outro código; a comparação entre versões não
achou nenhuma mudança de número sem registro; o roteiro rodou inteiro em clone limpo (r25) e a etapa de gráficos
e decks foi rodada de novo nesta revisão, com resultado igual. Ressalvas e desvios estão registrados, não escondidos.

O que segura a nota: só {n['pct_ident']}% dos números do README têm proveniência identificada e só {n['pct_rep']}%
estão reproduzidos de ponta a ponta pela definição estrita (seção 6); a reprodução foi na mesma máquina e pelo mesmo
agente que escreveu o código; não houve revisor humano independente (passo 7 do plano, do Felipe); parte das
perguntas depende de dado restrito. A nota é minha e não é comparável, ponto a ponto, às das revisões anteriores
(outros roteiros e critérios).

## 2. Problemas encontrados

Diagnóstico (Fase A, 13 achados, A1–A13) e achados novos durante a Fase C.

| Achado | Gravidade | Situação |
|---|---|---|
| A1 deck: {n['slides_sem_titulo']} de {n['slides_imagem']} slides com gráfico sem título editável; README dizia o contrário | alta | corrigido |
| A2 títulos rasterizados com leituras revogadas (B1, D1, H2, I1, Oaxaca-Blinder) | alta (científica) | corrigido |
| A3 figura ausente sumia do deck sem aviso | média | corrigido (vira erro) |
| A4 estado confuso ao abrir PPTX | média | corrigido |
| A5 números do README sem teste nem proveniência | alta | **em parte**: registro por linha; ver seção 6 |
| A6 inventário "em dia" por dia, manchete enganosa | média | corrigido (indicadores A–F) |
| A7 roteiro só listado, não verificado | alta | **em parte**: grafo de dependências, ordem corrigida, etapa 5 rodada de novo; sem reprodução em outra máquina |
| A8–A10 docstrings de réplicas, gl de Welch e BH | baixa | documentado e com testes de propriedade |
| A11 lint preso a frases antigas | média | 12 regras genéricas |
| A12 duas estimandas da queda da B1 sem rótulo | média | janela rotulada; diagnóstico parcialmente exagerado |
| A13 README sem sumário metodológico | baixa | seção "Como ler estes números" |
| Novo: 4 passos do roteiro liam arquivos antes de eles serem gerados | média | corrigido (reordenação de 23/12) |
| Novo: faltava `precisao_graficos --so-t3` no roteiro (T3/A3 sumiam ao regerar) | média | corrigido |
| Novo: fichas D1 (faixas de idade), I1 (18+ × 20+) e E3 (amostra com INSE) | baixa | notas nas fichas, sem mudar número |
| Novo: `PROVENIENCIA_README.md` dizia que só a faseR_f2 foi reproduzida (escrito por mim em 22/12, desatualizado desde o r25) | baixa | corrigido; indicador "reproduzido" passa a ser calculado |

Dependentes de acesso restrito (pedidos da `docs/rumo8/FASE_P2_pedidos_restritos.md`): **DEPENDE DE ACESSO
RESTRITO**. Nada foi pedido, simulado nem substituído.

## 3. Alterações feitas

Todas no branch, em commits separados por assunto; nenhuma na main.

- Deck e figuras: versões cruas das figuras, títulos e fontes como caixas de texto, títulos revogados trocados.
- Inventário dos documentos com seis indicadores separados; registro de proveniência por linha do README.
- Lint: regras genéricas contra causalidade sem desenho, "explica", "validou", condicional lida como total.
- Inferência: docstrings e testes de propriedade (delta da razão, gl do desenho, BH com NaN e correlação).
- README: "Como ler estes números" e "Como reproduzir" corrigido.
- Reprodução: `src/auditoria/grafo_dependencias.py`, `--rastrear` no `src/reproduzir.py`, etapa 5 reordenada e
  passo `--so-t3`.
- Validação independente (`revisao5_validacao.py`, `revisao5_comparar.py`) e comparação entre versões
  (`revisao5_versoes.py`), cada uma com desenho escrito e aprovado antes do código.
- Fichas D1, I1 e E3: notas datadas, registro prévio intacto.

**Nenhum resultado científico, estimando ou número publicado foi alterado.** Nenhum desvio ou limitação foi
apagado.

## 4. Testes

- Antes (Fase A, main): {n['testes_antes']} passed, 0 skipped. Depois (última rodada completa, local):
  {n['testes_depois']} passed. No CI, os golden com microdado pulam (o CI não tem `data/raw`); isso já era assim.
- Mutação do README (Fase A): de {n['mutacao_total']} ocorrências numéricas, {n['mutacao_pega']} quebravam algum teste.
  Hoje: {n['num_test']} de {n['num_total']} números ({n['pct_test']}%) são pegos por teste.
- Testes novos desta revisão: grafo e ordem do roteiro, item 8 (relatório = comparação), item 9 (relatório = CSV,
  PR não muda resultado), inferência, lint, inventário e proveniência.

## 5. Validação independente (item 8)

Código novo, sem importar `src` nem usar DuckDB, a partir dos microdados extraídos. Pontos com tolerância de 1e-6
relativa; erros-padrão 1e-3; parte associada 0,05 p.p.

| Alvo | O que | Dentro da tolerância |
|---|---|---|
| V1 | C1: médias e EP Taylor do hiato | {n['i8_V1']} |
| V1b | C1: IC por Rao–Wu (bootstrap próprio) | {n['i8_V1b']} (consistente no erro de Monte Carlo) |
| V2h | D1: E0–E8, PPML e log-OLS, faixas do Hub | {n['i8_V2h']} |
| V2 | D1 com faixas de idade escolhidas antes de ver o código | {n['i8_V2']} (ver ficha D1) |
| V3 | I1: Censo × PNADC, Brasil e 27 UFs | {n['i8_V3']} |
| V4 | E3: SAEB 9º ano | {n['i8_V4']} |

Limites: a validação foi feita por mim, que já conhecia o projeto (contaminação declarada no desenho); os zips
originais não foram lidos (o ponto de partida são os parquets da ingestão do Hub); só quatro estudos.

## 6. Rastreabilidade dos números do README

Indicadores separados, que não se somam (`docs/PROVENIENCIA_README.md`):

| Indicador | Números | % |
|---|---|---|
| No README (fora anos e marcadores) | {n['num_total']} em {n['num_linhas']} linhas | 100 |
| Proveniência **identificada** (ficha, tabela, chave, gerador, período) | {n['num_ident']} | {n['pct_ident']} |
| Pegos por teste automático | {n['num_test']} | {n['pct_test']} |
| **Reproduzidos** de ponta a ponta (identificado, testado, tabela igual no r25 e sem mudança depois) | {n['num_rep']} | {n['pct_rep']} |

"Identificada" não é "reproduzido": a primeira diz de onde o número vem; a segunda, que ele foi refeito do
microdado e bate. Os {n['num_rep']} reproduzidos estão nas linhas {n['num_rep_ids']}. Os demais identificados ficam
fora porque a tabela mudou depois do r25 (a correção do sorteio, A1) ou porque nenhum teste os pega. Os pendentes
não têm proveniência inventada.

## 7. Reprodução

- r25 (13–15/12/2026): roteiro inteiro em clone limpo, mesma máquina; {n['r25_iguais']} de {n['r25_total']}
  arquivos iguais (bytes, 1e-9 ou só metadado) e {n['r25_dif']} diferentes, {n['r25_dif_nota']} deles com motivo
  anotado em `r25_reproducao/comparacao.csv` (sorteio não determinístico, dois parquets desatualizados, relatórios
  regerados); os dois primeiros foram corrigidos em 14–15/12.
- Grafo estático ({n['g_passos']} passos, {n['g_arquivos']} arquivos): {n['g_sem_gerador']} arquivos sem gerador
  identificado no código (nome montado em tempo de execução, documento escrito à mão). É aproximação declarada.
- Etapa 5 (gráficos e decks) rodada de novo em 23/12 com a ordem corrigida: igual aos versionados dentro de 1e-9.
- Comparação entre versões (item 9): {n['i9_sem_registro']} mudanças de número sem registro; {n['i9_commit']}
  registradas só no commit do r25 A1; o PR #27 acrescenta {n['i9_v3']} arquivos e não muda nenhum existente
  ({n['i9_v3_mod']} modificados). {n['i9_conf']} linhas do CHANGELOG conferidas contra as tags.
- Não feito: reprodução em outra máquina ou por outra pessoa.

## 8. Documentação

Inventário (`docs/INVENTARIO_DOCS.md`), por indicador: A atualizado {n['inv_A']}; B vinculado {n['inv_B']};
C conferido {n['inv_C']}; D gerado por código versionado {n['inv_D']}; E validado por implementação independente
{n['inv_E']}; F depende de dado inacessível {n['inv_F']}. Nenhum indicador é auditoria científica concluída.

## 9. Riscos que ficam

1. A maior parte dos números do README não tem proveniência identificada; um erro de transcrição neles só é pego se
   algum teste os cobrir.
2. A reprodução e a validação foram feitas pelo mesmo agente, na mesma máquina; erros comuns de leitura do
   layout (como o P0180 = 99 do I1, que eu mesmo cometi e corrigi) podem passar pelos dois lados.
3. O grafo é estático: dependências com nome montado em tempo de execução não aparecem.
4. O CI não roda os golden com microdado nem a comparação entre versões (clone raso, sem `data/raw`).
5. Estudos que dependem de acesso restrito ficam sem resposta.
6. Os textos públicos (README, deck) passam pelo lint, que pega padrões conhecidos, não toda leitura indevida.

## 10. Dez prioridades

1. Revisor humano independente (passo 7 do plano), começando pelas manchetes da seção "Leitura principal".
2. Completar a proveniência das linhas do README com manchete (D1, I1, cotas, FR3, EF6) e ligar cada uma a teste.
3. Reprodução em outra máquina, por outra pessoa, a partir do `requirements.lock` e do MANIFEST.
4. Estender a validação independente a um estudo causal (G1) e a um da Fase 5 (EF7).
5. Rodar a comparação entre versões a cada tag nova e versionar o relatório.
6. CI com histórico completo para o teste de versões e o indicador "reproduzido".
7. Grafo com rastro medido (`--rastrear`) do roteiro inteiro, não só da etapa 5.
8. Decidir com o Felipe se as notas das fichas D1/I1/E3 viram desvios numerados.
9. Pedidos de dado restrito (FASE_P2), se o Felipe decidir enviar.
10. Reavaliar as regras do lint com casos reais dos próximos textos.

## 11. Veredito

O Hub está em bom estado para leitura crítica: os números que testei de forma independente batem, as mudanças
entre versões estão registradas, as ressalvas metodológicas estão no lugar e as leituras não causais foram
mantidas. **Não está pronto para ser citado como verificado de ponta a ponta**: a rastreabilidade do README é
baixa, e falta revisão humana independente. O PR #27 não muda nenhum resultado e pode ser avaliado só pelo que
acrescenta (documentação, testes, ferramentas de verificação).
"""


def main() -> None:
    SAIDA.write_text(relatorio(numeros()), encoding="utf-8")
    print(SAIDA)


if __name__ == "__main__":
    main()
