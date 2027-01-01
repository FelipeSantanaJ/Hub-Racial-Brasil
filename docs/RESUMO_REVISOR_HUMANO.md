# Resumo para um revisor humano

Para quem trabalha com estatística de pesquisas domiciliares ou demografia e aceitou olhar o Hub. Lê-se em 10 minutos.
Diz o que o projeto afirma, o que já foi conferido (por quem e como) e onde o seu julgamento vale mais. Os números
não estão aqui de propósito: cada um tem tabela, ficha e teste, e o caminho está em
[ROTEIRO_REVISOR.md](ROTEIRO_REVISOR.md).

## O que o Hub é

Um repositório que estima diferenças raciais de renda, escolaridade, trabalho, saúde, moradia e violência no Brasil a
partir de microdados públicos, sobretudo a PNAD Contínua trimestral. Cada estudo tem uma ficha com pergunta,
universo, estimando, método, decisões registradas antes de ver o resultado e a frase aprovada para o README. Os
resultados são descritivos e associativos; o texto evita leitura causal, e um teste de frases proibidas confere isso
(`tests/frases_proibidas.toml`).

## O que já foi feito e o que isso não prova

- **Seis revisões por agente de IA**, a última em 28/12/2026 ([revisao6_relatorio.md](auditoria/revisao6_relatorio.md)),
  e as correções dela (branch `revisao6/correcoes`). Um agente lê código e texto e roda scripts; não substitui o
  julgamento de quem conhece a pesquisa. O próprio autor trabalhou com ajuda de um agente.
- **Testes** conferem que o README e as fichas trazem os números das tabelas, que as funções estatísticas acertam
  casos sintéticos e, desde a revisão 6, casos calculados à mão (`tests/test_r6_m7_valores_a_mao.py`). Isso mostra
  consistência, não que o desenho do estudo está certo.
- **Reprodução em clone limpo na mesma máquina**: o roteiro inteiro em dezembro
  ([r25_reproducao.md](auditoria/r25_reproducao.md)) e, na revisão 6, os geradores da manchete, de T, E1, C, D e D1
  ([revisao6_reproducao.md](auditoria/revisao6_reproducao.md)). Nenhuma outra pessoa ou máquina rodou o roteiro
  ([ROTEIRO_OUTRA_MAQUINA.md](ROTEIRO_OUTRA_MAQUINA.md)).
- **Proveniência por número**: [PROVENIENCIA_README.md](PROVENIENCIA_README.md) diz, para cada número do README, se a
  origem está identificada, se um teste o pega e se foi reproduzido de ponta a ponta. A maior parte ainda está
  pendente.

## Onde o seu julgamento vale mais

Em ordem de prioridade, pelo que a revisão 6 não conseguiu decidir sozinha:

1. **Tendências e reclassificação racial** (M1). As mudanças no tempo da manchete, da E1 e da T trazem IC da mudança,
   com as UPAs comuns aos dois períodos; as demais aparecem como pontos. A autodeclaração muda entre anos (ficha B2).
   Pergunta: a ressalva escrita basta, ou alguma tendência deveria sair?
2. **Numerador e denominador de fontes diferentes** (M8): taxas de saúde e violência com a cor anotada no registro
   administrativo do DATASUS (a declaração de óbito, por exemplo) sobre a população com cor autodeclarada (Censo,
   PNAD). Fichas SA1, VI1 e VI2. Pergunta: o
   viés de classificação está dito de modo suficiente, e a direção provável está certa?
3. **Decomposições e controles** (D1 por Gelbach e Shapley-Shorrocks; D2, com controles só de idade, sexo e
   território; B5): escala log e a leitura de "parte associada". Pergunta: o texto deixa claro que a parte não
   associada não mede discriminação?
4. **Variância** (`src/inference/variancia.py`): linearização por estrato/UPA, graus de liberdade de Welch com n
   efetivo (m11), universo da variância de domínio (m12) e EP das regressões conferido com os pesos replicados do IBGE
   só na D1 (m10). Seção "Múltiplas comparações" e seguintes em
   [LIMITACOES_E_METODOLOGIA.md](LIMITACOES_E_METODOLOGIA.md).
5. **Escolhas que estão só no código**: definição de setor público, trimestres da dummy da B5, colinearidade da E8.

## Como começar

1. Leia o README até "Leitura principal" e a ficha da manchete (`docs/studies/R8.2.0/ficha.md`).
2. Escolha duas ou três manchetes no [ROTEIRO_REVISOR.md](ROTEIRO_REVISOR.md); cada uma traz tabela, chave e teste.
3. Para rodar algo, não é preciso o roteiro inteiro: `python -m pytest -q` roda sem microdado.

## Como devolver

Uma issue no repositório ou um arquivo `docs/auditoria/revisor_humano_<data>.md` com: quem revisou, o que leu, cada
problema com arquivo e linha, e se ele muda algum número ou só o texto. O autor registra a revisão e responde a cada
ponto; nada é corrigido sem o registro.
