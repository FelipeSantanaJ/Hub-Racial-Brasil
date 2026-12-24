# Revisão 6: relatório final

*24/12/2026. Branch `revisao6/diagnostico`, a partir da main `90b1cfe`. Fases anteriores:
[diagnóstico](revisao6_diagnostico.md) (Fase A) e [verificação por amostra](revisao6_verificacao.md) (Fase B).*

**Quem revisou e com que independência.** A revisão foi feita pelo Claude Code (Opus 5.5), o mesmo tipo de agente que
executou a maior parte do projeto. A independência é de código (nenhum script desta revisão importa `src/`) e de
leitura (as revisões anteriores, o `ESTADO.md` e o `DESVIOS.md` só foram abertos depois de a nota abaixo estar escrita
e commitada). Não é independência de pessoa nem de ferramenta. Um contato involuntário está declarado no diagnóstico:
o índice de memórias do usuário entra sozinho no contexto e mostrou as notas anteriores.

## 1. Nota: 7,2 de 10

A nota não é a média simples dos eixos (7,1). Pesei um pouco mais o que diz se os **números publicados estão
certos** (método e verificação) do que a apresentação. Para quem cita, um número certo com ressalva enterrada é menos
grave que um número errado.

| Eixo | Nota | Justificativa curta |
|---|---|---|
| 1. Pergunta e afirmação | 7,5 | As fichas são exemplares: estimando, população, rivais, afirmações proibidas, nenhuma leitura causal achada na amostra. Perde pelas tendências fora da manchete sem erro amostral nem ressalva de reclassificação (M1), pelas seções antigas sem ficha (M2), pela D2 lida como resíduo da D1 (M3) e pela frase de geração da B4 (m8). |
| 2. Método | 8,0 | O EP de desenho está correto e conferido contra as réplicas do IBGE; a covariância entre trimestres entra nas tendências; os cenários de identificação parcial da manchete são honestos; o G1 é um desenho cuidadoso com conclusão "não afirmável". Perde por: asteriscos nominais nos gráficos (m1); EP de regressões sem checagem externa (m10); numerador e denominador de fontes diferentes sem ressalva em VI1/VI2 (M8). |
| 3. Dados | 7,5 | URL, tamanho e SHA-256 registrados para Censo, POF, PNS, INEP, DATASUS e RAIS; universos e exclusões contados nas fichas. Perde porque a fonte principal, a PNADC, tem hash em só 2 de 58 zips e a versão dos outros 56 é inferida (M5), e porque o MANIFEST saiu de um script não versionado. |
| 4. Reprodutibilidade | 6,0 | Há roteiro único com 205 passos, grafo e comparação arquivo a arquivo, e a Fase B mostrou que os números saem do microdado seguindo só as fichas. Mas tudo rodou numa só máquina, com caminhos do Windows (M6); 1054 de 1471 arquivos não têm gerador identificado; só 26% dos números do README têm ligação registrada da tabela ao texto, quase todos da seção de saúde (M4); duas leituras dependem de escolhas não escritas (setor público; dummy de pandemia da B5). |
| 5. Código e testes | 6,5 | O núcleo de variância está correto, e os testes dele checam propriedades e valores feitos à mão; a suíte passa (674). Mas 116 dos 151 scripts de `src/auditoria`, que geram a maior parte dos números citados, não têm teste; os testes de texto conferem README = tabela, não acerto (M7); a especificação E8 da D1 tem uma colinearidade exata não documentada. |
| 6. Clareza para leigo | 5,5 | O sumário "Como ler estes números" é bom. O corpo é denso: o mesmo cenário aparece em três versões, há frases de cerca de 90 palavras e jargão sem explicação (M9); textos desatualizados (LIMITACOES, roadmap, "sem o microdado do Censo"; m2, m3); números parecidos sem dizer por que diferem (1,4% × 1,1%; 12 × 13,9 p.p.; m4, m5). |
| 7. Verificação por amostra | 9,0 | 15 de 15 reproduzem, 14 deles do microdado público por caminhos próprios (RAIS dos `.7z`, SIM do `.dbc`, POF dos `.txt`), batendo com os valores não arredondados das fichas. Não leva 10 porque só 2 dos 15 conferem incerteza (EP e IC), e porque um deles (N15) só reproduz com uma leitura que a ficha não fixa. |

**Leitura da nota.** Os números do Hub parecem certos. O que limita a nota é o que um terceiro precisa para confiar
neles sem refazer o trabalho: reprodução fora desta máquina, ligação número → tabela → código para todo o README, uma
porta de entrada que um leigo consiga ler, e alguém que não seja o autor (nem a ferramenta do autor) tenha
conferido.

## 2. Os 5 achados que mais mudariam a confiança no projeto

1. **Toda a validação é do mesmo autor, com a mesma ferramenta, numa só máquina** (M6, M7; seção 0 de cada fase).
   - As "verificações independentes" das fichas, a reprodução r25, a F3 da fase 6 e esta revisão foram feitas pelo
     Claude Code a partir das mesmas fichas.
   - Um erro que esteja **na ficha** (a definição errada de um universo, por exemplo) passa por todos esses cálculos.
   - É o achado que mais muda a confiança porque nenhum outro pode ser corrigido de dentro.
2. **As tendências fora da manchete não carregam o rigor da manchete** (M1).
   - A queda do hiato de renda vem com IC, cenários de reclassificação e de renda ausente, e pode até inverter.
   - Já "a diferença de diploma superior aumentou", "a parte associada à instrução caiu de 27% para 22%" e "o hiato
     domiciliar caiu de 99% para 82%" aparecem como fatos, sem erro amostral da mudança e sem a ressalva de que quem
     se declara negro mudou no período.
3. **A ligação número → tabela → código cobre pouco do README, e o que falta é justamente o que um terceiro citaria**
   (M4, M2; Fase B, achado 2).
   - Fora da seção de saúde, 30 números estão reproduzidos de ponta a ponta. A manchete não está entre eles, embora a
     Fase B mostre que ela está certa.
   - As seções antigas (topo 10%, quartis, setor público, R$ 3.000) não têm ficha. Para refazer o "48%" do setor
     público, tive de adivinhar a definição.
4. **A D2 é apresentada como se fosse a parte não associada da D1** (M3).
   - "A sobra é o dobro entre diplomados" usa um modelo com 3 blocos de controle (idade, sexo, lugar), e não os 8 da
     D1.
   - É o tipo de erro de rótulo que um terceiro repete numa citação.
5. **Saúde e violência: quem informa o numerador não é quem informa o denominador, e a ressalva só aparece na SA1**
   (M8).
   - Cor e escolaridade do óbito são informadas por terceiros; as do Censo, pelo próprio morador.
   - Isso pode puxar as razões de homicídio e o gradiente por escolaridade (225 → 4,8 por 100 mil) em direções que o
     texto não discute.

## 3. O que falta para o Hub ser citável por um terceiro

Em ordem de custo crescente:

1. **Uma versão citável.** Não há `CITATION.cff`, release nem DOI. Há duas tags (`baseline-20261020`, `v-rumo8`), mas
   nenhuma corresponde ao texto atual. Falta um release fixo (commit + hashes dos insumos), de preferência com DOI
   (Zenodo), e um parágrafo "como citar" no README.
2. **Hash de todos os zips da PNADC** baixados hoje, registrados em `pnadc_zips.csv` (M5), e o script do MANIFEST
   versionado.
3. **Marcar ou tirar as seções antigas do README** que não têm ficha (M2), e corrigir os rótulos (M3) e os textos
   desatualizados (m2, m3). Isso não muda nenhum número.
4. **Aplicar às outras tendências a mesma ressalva da manchete**, pelo menos uma frase sobre reclassificação e o IC da
   mudança onde ele existe (M1). Onde ele não existe (D1, instrução 27 → 22), calcular ou retirar a afirmação de
   tendência.
5. **Completar o registro de proveniência** para os números que um terceiro citaria primeiro (manchete, E1, T, D1–D3,
   C1, C5) e escrever nas fichas as escolhas que hoje só estão no código (definição de setor público; trimestres da
   dummy da B5; colinearidade da E8).
6. **Reprodução em outra máquina, por outra pessoa**, seguindo o `ROTEIRO_OUTRA_MAQUINA.md`. Antes, trocar os caminhos
   do Windows por caminhos portáveis.
7. **Revisão metodológica humana** por alguém de estatística de pesquisas domiciliares ou de demografia, com foco em
   M1, M8 e nas decomposições. Nenhuma revisão por agente substitui isso; esta inclusive.

---

## 4. Comparação com as revisões anteriores

*Seção escrita depois de a nota acima estar commitada.*

<!-- comparação: preenchida na próxima etapa -->
