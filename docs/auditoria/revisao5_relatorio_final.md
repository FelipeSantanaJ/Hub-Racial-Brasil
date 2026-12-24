# Revisão 5: relatório final (Fase F)

<!-- Gerado por `python -m src.auditoria.revisao5_relatorio_final`; não editar à mão. -->

Hub-Racial-Brasil, branch `auditoria/revisao5` (PR #27, 70 commits sobre a main `dfe2f60` quando este relatório foi
gerado; o merge é do Felipe). Revisão feita entre 22 e 23/12/2026 por Claude Code, a pedido do Felipe, com o roteiro dele (Fases A–F). Os
números deste relatório saem de `src/auditoria/revisao5_relatorio_final.py`, que os lê dos artefatos da revisão; a
avaliação é minha. Detalhes: diagnóstico em [`revisao5_diagnostico_2212.md`](revisao5_diagnostico_2212.md),
histórico em `docs/rumo8/ESTADO.md`.

## 1. Nota: 7,8 de 10

O que pesa a favor: a cadeia microdado → tabela → texto é aberta e verificável; a validação independente desta
revisão reproduziu os quatro alvos que escolhi (C1, D1, I1, E3) com outro código; a comparação entre versões não
achou nenhuma mudança de número sem registro; o roteiro rodou inteiro em clone limpo (r25) e a etapa de gráficos
e decks foi rodada de novo nesta revisão, com resultado igual. Ressalvas e desvios estão registrados, não escondidos.

O que segura a nota: só 22% dos números do README têm proveniência identificada e só 9%
estão reproduzidos de ponta a ponta pela definição estrita (seção 6); a reprodução foi na mesma máquina e pelo mesmo
agente que escreveu o código; não houve revisor humano independente (passo 7 do plano, do Felipe); parte das
perguntas depende de dado restrito. A nota é minha e não é comparável, ponto a ponto, às das revisões anteriores
(outros roteiros e critérios).

## 2. Problemas encontrados

Diagnóstico (Fase A, 13 achados, A1–A13) e achados novos durante a Fase C.

| Achado | Gravidade | Situação |
|---|---|---|
| A1 deck: 61 de 515 slides com gráfico sem título editável; README dizia o contrário | alta | corrigido |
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

- Antes (Fase A, main): 545 passed, 0 skipped. Depois (última rodada completa, local):
  635 passed. No CI, os golden com microdado pulam (o CI não tem `data/raw`); isso já era assim.
- Mutação do README (Fase A): de 355 ocorrências numéricas, 118 quebravam algum teste.
  Hoje: 177 de 347 números (51%) são pegos por teste.
- Testes novos desta revisão: grafo e ordem do roteiro, item 8 (relatório = comparação), item 9 (relatório = CSV,
  PR não muda resultado), inferência, lint, inventário e proveniência.

## 5. Validação independente (item 8)

Código novo, sem importar `src` nem usar DuckDB, a partir dos microdados extraídos. Pontos com tolerância de 1e-6
relativa; erros-padrão 1e-3; parte associada 0,05 p.p.

| Alvo | O que | Dentro da tolerância |
|---|---|---|
| V1 | C1: médias e EP Taylor do hiato | 10 de 10 |
| V1b | C1: IC por Rao–Wu (bootstrap próprio) | 3 de 3 (consistente no erro de Monte Carlo) |
| V2h | D1: E0–E8, PPML e log-OLS, faixas do Hub | 10 de 10 |
| V2 | D1 com faixas de idade escolhidas antes de ver o código | 3 de 10 (ver ficha D1) |
| V3 | I1: Censo × PNADC, Brasil e 27 UFs | 5 de 5 |
| V4 | E3: SAEB 9º ano | 12 de 12 |

Limites: a validação foi feita por mim, que já conhecia o projeto (contaminação declarada no desenho); os zips
originais não foram lidos (o ponto de partida são os parquets da ingestão do Hub); só quatro estudos.

## 6. Rastreabilidade dos números do README

Indicadores separados, que não se somam (`docs/PROVENIENCIA_README.md`):

| Indicador | Números | % |
|---|---|---|
| No README (fora anos e marcadores) | 347 em 165 linhas | 100 |
| Proveniência **identificada** (ficha, tabela, chave, gerador, período) | 76 | 22 |
| Pegos por teste automático | 177 | 51 |
| **Reproduzidos** de ponta a ponta (identificado, testado, tabela igual no r25 e sem mudança depois) | 30 | 9 |

"Identificada" não é "reproduzido": a primeira diz de onde o número vem; a segunda, que ele foi refeito do
microdado e bate. Os 30 reproduzidos estão nas linhas L157, L158, L011, L012, L049, L050, L051, L088, L163, L165, L095, L096, L097. Os demais identificados ficam
fora porque a tabela mudou depois do r25 (a correção do sorteio, A1) ou porque nenhum teste os pega. Os pendentes
não têm proveniência inventada.

## 7. Reprodução

- r25 (13–15/12/2026): roteiro inteiro em clone limpo, mesma máquina; 1441 de 1529
  arquivos iguais (bytes, 1e-9 ou só metadado) e 88 diferentes, 88 deles com motivo
  anotado em `r25_reproducao/comparacao.csv` (sorteio não determinístico, dois parquets desatualizados, relatórios
  regerados); os dois primeiros foram corrigidos em 14–15/12.
- Grafo estático (192 passos, 1456 arquivos): 1049 arquivos sem gerador
  identificado no código (nome montado em tempo de execução, documento escrito à mão). É aproximação declarada.
- Etapa 5 (gráficos e decks) rodada de novo em 23/12 com a ordem corrigida: igual aos versionados dentro de 1e-9.
- Comparação entre versões (item 9): 0 mudanças de número sem registro; 20
  registradas só no commit do r25 A1; o PR #27 acrescenta 3 arquivos e não muda nenhum existente
  (0 modificados). 17 linhas do CHANGELOG conferidas contra as tags.
- Não feito: reprodução em outra máquina ou por outra pessoa.

## 8. Documentação

Inventário (`docs/INVENTARIO_DOCS.md`), por indicador: A atualizado 52 de 54 (os 6 registros datados de `docs/auditoria/` ficam fora); B vinculado 60 de 60;
C conferido 14 de 60 (teste: 6; marca: 8); D gerado por código versionado 57 de 60; E validado por implementação independente
1 de 60 com todas as tabelas; 13 com parte; F depende de dado inacessível 0 de 60. Nenhum indicador é auditoria científica concluída.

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
