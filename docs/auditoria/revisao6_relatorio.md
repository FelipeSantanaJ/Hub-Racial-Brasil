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

Li depois do commit da nota (`93ccc71`): `revisao_independente_1712.md` (R1, nota 6,5), `revisao_independente_2212.md`
(R2, 7,2), `revisao_independente_2212b.md` (R3, 7,3), `revisao_independente_2212c.md` (R4, 7,6),
`revisao5_diagnostico_2212.md` e `revisao5_relatorio_final.md` (R5, 7,8) e `docs/DESVIOS.md` (1–92 e IR*-n). Das R1–R3
li as tabelas de achados, a situação dos achados anteriores e a tabela de números conferidos, não o texto inteiro.
Não li `revisao5_faseC*`, `revisao5_item8*`, `revisao5_item9*` nem o `docs/rumo8/ESTADO.md`. Na seção 4.3 digo, linha a
linha, o que conferi no arquivo atual da main (`90b1cfe`) e o que não conferi.

### 4.1 Achados desta revisão que nenhuma revisão anterior registrou

| Achado (diagnóstico / verificação) | Observação |
|---|---|
| M1: tendências fora da manchete sem IC e sem a ressalva de reclassificação (E1 6,9→11,8, Theil, D1 instrução 27→22, topo 37→57) | A R1 (12) e a R2 conferiram os pontos (27,35→21,73; 57,3), não a ausência de IC na variação. O Desvio 82 pôs a ressalva de construção no E1 (README:263–264, "só conta o atraso a partir dos 15"), que é outra ressalva |
| M2: seções antigas do README (347–395) sem ficha e sem IC; quartis dentro de cada raça | A R3 (achado 10) e a R4 conferiram números dessas seções (percentis, R$ 3.000), mas não o fato de não terem ficha nem estimando escrito. O N3 desta revisão (mediana do setor público) só reproduz com uma definição que eu tive de adivinhar |
| M3: D2 (idade, sexo, território) lida como resíduo da D1 | Novo |
| M6 (parte): caminhos do Windows fixos para o venv do DATASUS e o 7-Zip; 1054 de 1471 arquivos sem gerador | A R5 já contava os arquivos sem gerador (1049 de 1456); os caminhos fixos são novos |
| M8: ressalva de numerador e denominador de fontes diferentes só na SA1, não em VI1/VI2 | O Desvio 54 trata disso só para a mortalidade infantil (SA2); nada nas revisões sobre VI1/VI2 |
| M9: clareza para leigo (troca 6,1 / 3 / 0–3, frase de ~90 palavras, jargão, banner L3) | A R1 (3) tratou a troca como erro de leitura, já corrigido; a dificuldade para leigo é outro problema |
| m1: asteriscos dos gráficos da árvore pelo p nominal | Novo. As R2–R4 trataram p nominal em textos de cotas, não nos gráficos |
| m2: seção "Múltiplas comparações: sem correção formal" do LIMITACOES (hoje em L489–513) | A R4 corrigiu o item de múltiplas comparações **da seção de cotas**; esta seção geral, de 12/10, continua dizendo que nenhum teste usa BH, o que o próprio projeto já não faz (Desvio 14: BH global) |
| m3, m6, m7, m8, m9 (b), m12 | Novos |
| m4: homicídios sem cor 1,4% × 1,1% | Novo; a causa foi achada na Fase B (N8): 1,44% em todos os homicídios e 1,09% com idade e sexo conhecidos, ou seja, diferença de universo, não erro |
| N15: dummy de pandemia | Novo. Com a dummy em 2020T2–2021T4, o limite superior do IC da B5 vai a 2,50 e o texto arredondaria para 2,5, não 2,4. A ficha não diz quais trimestres a dummy cobre; só a janela 2020T2–2020T4 reproduz o publicado |
| Colinearidade na E8 da D1 | Novo como registro: a matriz tem posto 79 de 80 (dummy de VD4009 redundante com VD4010); o PPML não converge sem tirar a coluna. O Hub lida com isso no código, mas a ficha não diz |

### 4.2 Achados antigos que continuam abertos

| Achado antigo | Situação hoje | Evidência |
|---|---|---|
| R1-8 (SHA-256 só em 2 de 58 zips) | **Aberto na substância**, resolvido no texto: o README deixou de prometer SHA para todos (R2 marcou resolvido) | README:552 diz "nos 2 de 58 trimestres com SHA-256 registrado"; é o meu M5 |
| R5 A5 (proveniência dos números do README) | **Aberto, melhorou**: de 76/347 identificados e 30 reproduzidos (R5) para 163/434 e 113 (moldura de hoje); a manchete L008/L009 segue fora dos reproduzidos | `docs/proveniencia/numeros_readme.csv`; meu M4 |
| R5 A7, R5 risco 2, R4 limite (reprodução numa só máquina, pelo mesmo agente) | **Aberto** | Meu M6 e achado 1 da seção 2 |
| R4 melhoria 9, R5 risco 4 (CI sem microdado: os golden pulam) | **Aberto** | Meu M7 (golden autorreferente e pulado no CI) |
| R1-14, R5 A12 (queda de 2021 em janelas diferentes) | **Aberto em parte**: a R5 rotulou a janela; o README ainda traz 12 e 13,9 em lugares diferentes sem ligar os dois | Meu m5 (README:148, 185, 201) |
| R5 A9, Desvio 85 (gl de Welch com n efetivo; ressalvas de método nas fichas) | **Aberto como escolha documentada**: docstring e teste de propriedade feitos; o Desvio 85 ficou "não aprovado" | `variancia.py:279–283`; meu m11 |
| R1-21 (estrato com UPA única no Rao–Wu) | **Aberto como convenção**, mas sem efeito onde eu medi: nos 58 trimestres usados na B5 não há estrato com UPA única (54.172 UPAs) | `revisao6_pnadc.json`; não conferi o Censo nem a POF |
| R5 seção 10, itens 1 e 3 (revisor humano; reprodução por outra pessoa) | **Aberto** | Meu item 7 da seção 3 |
| Dado restrito (FASE_P2) | **Aberto**, fora do escopo; nada pedido nem simulado | — |

### 4.3 Achados antigos que considero resolvidos

Em cada linha digo o que conferi no arquivo atual e o que vem só da revisão que fechou o achado ("não refiz").

| Achado antigo | Evidência de que está resolvido |
|---|---|
| R1-4 (IC da B5 só com EWC, sem erro amostral entre trimestres) | O IC conservador de desenho existe e reproduz com código meu, com influência agregada por Estrato×UPA: limite superior 2,388 → 2,4 (N15) |
| R1-3 (6,1 p.p. lido como pessoas que mudaram de raça) | README:100 e :104 ("soma das trocas no painel, que não mede deslocamento da população"; "é um cenário"), com a regra de lint `troca_como_deslocamento` (`tests/frases_proibidas.toml:101`); resta a dificuldade para leigo (M9) |
| R1-7, Desvios 86/87 (Medicina 0,50 de definição de sensibilidade) | CINE 0912 virou principal; não reconferi o número, a R2 conferiu (0,503) |
| R1-10 (limites pontuais lidos como faixa) e R1-12 (topo 37→61 com o número não comparável primeiro) | README dá 57% primeiro e 61% como rateio; N12–N13 e a R2 reproduzem os pontos |
| R1-18 (130 marcas "a confirmar") | **Quase todo**: um `grep` nas fichas acha 8 marcas "[a confirmar]" ainda abertas; as outras ocorrências são registros de marcas retiradas. Não conferi quais são as 8 nem se tocam número publicado |
| R1-19 (legendas digitadas no deck) | As R2–R4 conferiram a troca por `legendas_*`; não conferi as 47 legendas nesta revisão |
| R2-4, R3-3 (renda indígena da PNADC publicada) | Decisão C5 aplicada (R3 e R4 conferiram as fichas T, T4, A, B1 e D1); nas seções do README que li não há renda indígena da PNADC |
| R3-1, R3-4, R3-10 (topo 10% ~33%, P77, "4 dos 6") | Corrigidos e recalculados pela R4 nos microdados; não refiz |
| R4-1, R4-2, R4-3 (LIMITACOES cotas, ANALISE_CAUSAL_COTAS, B6 §11) | `ANALISE_CAUSAL_COTAS.md:9` ("exploratório; o B4b não chegou a existir"); `B6/ficha.md:88` com "(entre 2079 e 2231)" |
| R4-6, Desvio 88 (D3 sensível ao sorteio) | Ficha D3 com 200 permutações; não refiz |
| R5 D1, I1, E3 (escolhas fora do registro) | Viraram Desvios 89–91, marcados como posteriores ao resultado; minha D1 (N4, N11) usou as faixas do código e reproduz |
| R5 A1–A4, A6, A11 (deck, títulos rasterizados, lint genérico) | Não conferi o deck nesta revisão; os títulos revogados não aparecem no README que li |

### 4.4 Nota separada: diferença em relação às notas anteriores

Não mudei a nota (7,2). Ela fica abaixo das notas da R4 (7,6) e da R5 (7,8). As notas não são comparáveis ponto a ponto:
cada revisão usou critérios e pesos próprios, e a R5 já dizia isso. Mas discordo em parte, por dois motivos:

1. **Peso da reprodução.** A R4 deu 9 em reprodutibilidade e testes, apoiada em testes que passam. Eu dei 6,0. A
   diferença está no que conta: hash dos insumos (2 de 58), caminhos fixos de uma máquina e nenhuma reprodução por
   outra pessoa. Para quem quer citar, isso pesa mais que a suíte verde. A própria R5 ("reprodução na mesma máquina e
   pelo mesmo agente") vai na mesma direção que eu, mas deu 7,8 no total.
2. **Independência.** A R4 e a R5 aplicaram correções na mesma sessão em que deram a nota, e a R5 contou como validação
   independente um código escrito pelo mesmo agente que já conhecia o projeto (ela declara isso). Esta revisão também
   não é independente de pessoa (Claude Code, como as cinco anteriores; seção 0 do diagnóstico), mas não corrigiu nada
   e não leu as revisões antes de dar a nota. Por isso acho que a sequência 6,5 → 7,8 mede em parte o quanto o projeto
   passou nas checagens do próprio agente, não só o quanto ficou mais confiável.

Onde as revisões anteriores foram mais duras e eu não: a R1 apontou erros de leitura no deck e no README que hoje não
existem, e a minha nota de verificação (9,0) concorda com as conferências numéricas da R2 a R5. Os 15 números que
sorteei reproduzem, como os 18 da R4 e os 17 da R2.

Contato involuntário: antes da Fase B, a memória do usuário (carregada pela ferramenta, sem eu pedir) mostrou as notas
6,5–7,8 e os rótulos D1/I1/E3 e "4/326" (diagnóstico, seção 0). Não sei medir quanto isso influenciou a nota; declaro
o contato.
