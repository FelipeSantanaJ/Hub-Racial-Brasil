# Revisão 6 — Fase A: diagnóstico (só leitura)

*24/12/2026. Branch `revisao6/diagnostico`, a partir da main `90b1cfe`. Nada do conteúdo (README, fichas, código,
tabelas) foi editado; este arquivo é a única escrita da fase.*

## 0. Independência e o que foi lido

**Quem revisa.** Esta revisão foi feita pelo Claude Code (modelo Opus 5.5). O projeto também foi feito em grande parte
com o Claude Code, como registram as fichas ("execução: Claude Code"). A independência é **de código e de leitura, não
de pessoa nem de ferramenta**: o mesmo tipo de agente que escreveu o código e as fichas agora os revisa. Esta revisão
não substitui um revisor humano.

**Contato involuntário com revisões anteriores.** O índice de memórias do usuário (`MEMORY.md`) entra sozinho no
contexto do agente no início de cada sessão. Por isso vi um resumo de uma linha do Hub-Racial, com as notas das
revisões anteriores (6,5 a 7,8) e rótulos de achados (D1 faixas de idade, I1 18+→20+, E3 amostra INSE, "4/326
reproduzidos"). Não abri nenhum arquivo de memória nem os documentos que o roteiro proíbe. Os achados abaixo saíram
da leitura feita nesta fase; onde coincidem com um desses rótulos, isso fica dito.

**Lido por inteiro:** `README.md` (667 linhas); `docs/PROVENIENCIA_README.md` (até a tabela por linha);
`docs/ROTEIRO_OUTRA_MAQUINA.md`; `docs/REPRODUCAO_GRAFO.md`; `src/inference/variancia.py`; `src/utils/populacao.py`;
as fichas `R8.2.0`, `E1`, `D2`.

**Lido em parte** (seções 1–5 e 10–12, ou trechos por grep): fichas `D1`, `B4`, `G1`, `I1` (§11), `D4.4`, `VI0`,
`VI1`, `VI2`, `SA3` (§5), `HB3` (§3–5), `T` (§10–11), `R8.3.1` (§10), `EF5`, `R8.3.7`, `R8.4.7` (§1–3);
`docs/LIMITACOES_E_METODOLOGIA.md` (seções Recorte racial, Indígena, Renda, Moradia, Welch, Múltiplas comparações);
`data/raw/MANIFEST.md` (cabeçalho, Censo, SIM/SINASC, RAIS); `src/utils/pnadc_core.py`
(`tabela_hiatos_significancia`); `src/inference/saida.py` (`salvar_com_inferencia`); `src/processing/graficos_arvore.py`
(uso de p-valor); `src/ingestion/baixar_deflator.py` (junção); `src/reproduzir.py` (grep); os testes
`test_golden_pipeline.py` e `test_numeros_centrais.py` (cabeçalho e primeiros casos); `.github/workflows/ci.yml`.

**Perfilado por script** (pandas, sem abrir inteiro): `docs/proveniencia/numeros_readme.csv`,
`data/raw/pnadc_zips.csv`, `data/raw/insumos_externos.csv` (nomes e contagens). Também por script: o mapa de quais
módulos de `src/` são importados pelos testes.

**Não lido** (por regra do roteiro até fechar a Fase B): `docs/auditoria/revisao*`,
`docs/auditoria/revisao_independente*`, `docs/rumo8/ESTADO.md`, `docs/DESVIOS.md` e as memórias. **Não lido por falta de
tempo ou por estar fora da amostra:** as outras 85 fichas, `docs/PLANO*.md`, `docs/ANALISE_*.md`, os relatórios
`docs/auditoria/faseR*` e `r25_reproducao.md` (citados pelo README, mas só seguidos quando um achado dependia deles), os
decks, as imagens e a maior parte de `src/processing` e `src/auditoria`. Nenhum microdado foi aberto.

### Critério de amostragem usado

- **Fichas (18 de 102).** (a) As mais citadas no README e as da manchete: R8.2.0, D1, S1/T, R8.2.4, EF8 (lida só via
  README e E1). (b) Pelo menos uma por fonte: PNADC (R8.2.0, D1, D2, E1, B4, T), Censo (I1, D4.4), INEP (G1), POF (HB3),
  PNS (SA3), DATASUS (VI0, VI1, VI2). (c) Risco de método: tendência (E1, T, D1), coorte (B4), desenho causal (G1),
  medida ecológica (D4.4), numerador e denominador de fontes diferentes (VI1, VI2). (d) Três fichas **não citadas** no
  README, sorteadas entre as 35 que não aparecem lá, com `random.seed(20261224)`: **EF5, R8.3.7, R8.4.7**.
- **Código.** Inteiros: os módulos comuns de variância e população. Por trecho: o caminho da manchete (deflator,
  população, hiato e p-valor), a gravação com FDR e o uso de p-valor nos gráficos da árvore. Cobertura de testes: por
  script, para todos os módulos.

## 1. Resumo

O Hub é um projeto cuidadoso, com mais autocrítica escrita do que a maioria dos trabalhos publicados sobre o tema.
Cada resultado tem ficha com estimando, população, hipóteses rivais e afirmações proibidas. O erro-padrão segue o
desenho da PNAD (estrato e UPA, domínio sem recorte). A manchete vem com cenários de sensibilidade que podem
inverter o sinal. **Não achei erro que mude a leitura principal** e, por isso, nenhum achado é crítico.

Os problemas que ficam são de **consistência e de alcance**:

- o rigor da manchete não se estende ao resto do README (tendências sem erro amostral, seções antigas sem ficha);
- a proveniência e a reprodução cobrem menos do que o README faz parecer;
- toda a validação foi feita pelo mesmo autor e pela mesma ferramenta, numa só máquina.

| Classe | Achados |
|---|---|
| Crítico | 0 |
| Maior | 9 |
| Menor | 12 |

Escala usada. **Crítico:** um número publicado provavelmente errado, ou uma afirmação central que os dados não
sustentam. **Maior:** muda a confiança num bloco de resultados, ou impede um terceiro de conferir. **Menor:** é
inconsistência, texto desatualizado ou clareza, sem efeito na conclusão.

## 2. Achados maiores

### M1. Fora da manchete, as tendências aparecem sem erro amostral e sem a ressalva de reclassificação

**Evidência.**
- A manchete (README:87–106) traz IC, cenários de troca de cor declarada e renda ausente.
- Outras mudanças no tempo aparecem só como dois pontos:
  - "a diferença de frequência à escola cresceu de 6,9 para 11,8 p.p." (README:265–266). A ficha dá o IC de 11,8, mas
    não o da mudança (E1/ficha.md:95).
  - "o hiato era de 99% em 2012 e de 82% em 2025" (README:163). O IC de 82% existe na ficha (77–86,
    T/ficha.md:111, 166), mas sai do README, e o da mudança não é calculado.
  - "a parte associada à instrução caiu de 27% para 22% do hiato" (README:231). Na ficha não há IC dessa mudança, só
    os pontos (D1/ficha.md:258, 268).
  - "subiu de 37% para 57%" no topo 10% (README:352–353).
- A reclassificação racial (mais gente se declarando preta ou parda ao longo da série, B2) muda a composição do
  grupo negro em **todas** essas comparações. A ressalva aparece só na manchete. A ficha E1 registra o risco (§9:
  "a composição de quem se declara negro muda entre as janelas"), mas o README não o repete.

**Por que importa.** Um leitor aprende que a queda do hiato de renda "pode virar aumento" conforme a troca de cor e,
logo abaixo, lê outras tendências sem nenhuma dessas ressalvas. A diferença de tratamento sugere que essas tendências
são mais firmes que a manchete, quando ninguém mediu isso. Algumas dessas mudanças são grandes e têm IC (E1:
superior +3,1 p.p., IC 1,5 a 4,6). Outras não têm IC (D1 instrução 27→22).

### M2. Seções antigas do README fora do regime de fichas, sem IC e com generalização

**Evidência.** As seções "O topo 10% dos negros…", "O hiato educacional se abre conforme sobe o quartil", "O hiato
racial é menor no setor público" e "R$3.000 é uma renda do meio" (README:347–395) diferem do resto do README:
- não ligam ficha (com exceção de A e de `faseR_passo3`);
- não trazem IC das comparações;
- usam linguagem coloquial ("pra", "DENTRO");
- fazem generalizações como "Quanto mais alto na distribuição de renda, maior o hiato educacional entre as raças"
  (README:369) e "menor no setor público … em todos os trimestres" (README:375–376).

No registro de proveniência, todas as 23 linhas dessas seções (L098–L120) estão "pendentes" (sem tabela nem gerador).
Os quartis são calculados **dentro de cada raça** (README:366–367): o Q4 dos negros e o Q4 dos brancos são faixas de
renda diferentes. A diferença de escolaridade "no mesmo quartil" mistura raça com nível de renda.

**Por que importa.** Essas seções estão no corpo do README com o mesmo peso visual das que passaram por ficha,
pré-registro e verificação. Para um terceiro, não há como saber que são exploratórias de outubro.

### M3. A D2 é lida no README como se fosse a "parte não associada" da D1, mas controla bem menos

**Evidência.** O README diz que a sobra (parte não associada às oito características da D1) "é o dobro entre pessoas
com diploma superior ([D2])" (README:242–243). Também diz que "a parte não associada às características observáveis é o
dobro nesse grupo" (README:129–130). A D2 estima o hiato por nível com controles só de **idade, sexo e território**
(D2/ficha.md:28). Ficam de fora horas, vínculo, ocupação e atividade, que estão na D1.

**Por que importa.** "Parte não associada às características observáveis" é o termo do README para o resíduo da D1
(16% da renda média). Aplicado à D2, o leitor entende que o resíduo de oito blocos dobra entre diplomados. O que a D2
mostra é que o hiato condicionado a três blocos dobra. Talvez a conclusão qualitativa se mantenha, mas o número e o
rótulo não correspondem ao que foi estimado.

### M4. A proveniência cobre menos do que o README sugere, e a própria manchete não está "reproduzida de ponta a ponta"

**Evidência.**
- Segundo `docs/PROVENIENCIA_README.md:9–15`, de 434 números do README:
  - 163 (38%) têm proveniência identificada;
  - 113 (26%) foram "reproduzidos de ponta a ponta".
- Desses 113, **83 são da seção de saúde, moradia e violência**; fora dela, só 30 (conta por script sobre
  `numeros_readme.csv`).
- Das 206 linhas do registro, 131 estão "pendentes". Entre elas estão E1, T, B1–B6, C1, C5, D2, D3, H1–H3, E3 e E6.
- As linhas da manchete (L008, L009: 74,2 → 65,7, queda de 8,6, IC 2,7 a 14,5) estão "identificadas", mas **não**
  constam da lista de reproduzidas (PROVENIENCIA_README.md:15).
- O README diz isso, mas de modo vago: "a maior parte ainda aparece como pendente e só uma minoria dos números citados
  está reproduzida" (README:77–80).

**Por que importa.** Quem quiser citar um número do README fora da seção de saúde não tem, na maioria dos casos, um
caminho registrado da tabela ao texto. A frase do README é correta, mas não diz que a manchete está entre os números
não reproduzidos.

### M5. A integridade da fonte principal depende de inferência: só 2 dos 58 zips da PNADC têm hash

**Evidência.**
- Em `data/raw/pnadc_zips.csv`, só 2 linhas têm SHA-256. As outras 56 trazem "INFERIDO pela data (… zip apagado após
  a extração)" (conferido por script).
- O MANIFEST diz que a versão dos zips foi "INFERIDA para os demais pela data" e que o inventário foi "Gerado … por um
  script que não foi versionado" (MANIFEST.md:3, 7).
- Os nomes dos zips (`PNADC_012012_20250815.zip`) mostram que o IBGE já republicou toda a série uma vez, em 2025.
- O README admite o ponto (README:552–553), e o extrator falha se um zip com hash mudar. Os extratos (parquet) têm hash
  no MANIFEST.
- Para comparar, os insumos do DATASUS, do Censo, da POF, da PNS e da RAIS têm SHA-256 registrado.

**Por que importa.** Se o IBGE repesar a série de novo, um terceiro baixa zips diferentes dos que geraram os números e
só percebe em 2 trimestres. Os extratos com hash garantem a consistência interna, mas não ligam o resultado à fonte
pública.

### M6. Reprodução só nesta máquina, com caminho do Windows no roteiro

**Evidência.**
- "Até 24/12/2026 o roteiro inteiro rodou só na máquina do autor" (ROTEIRO_OUTRA_MAQUINA.md:5).
- O passo do DATASUS chama `~/.venvs/r8_datasus/Scripts/python.exe` (ROTEIRO_OUTRA_MAQUINA.md:11;
  `src/reproduzir.py:18`). O 7-Zip é procurado em `C:\Program Files\7-Zip` (`src/reproduzir.py:17`).
- O grafo estático não acha gerador para 1054 dos 1471 arquivos versionados (REPRODUCAO_GRAFO.md:52), 48 deles na
  camada "tabela".

**Por que importa.** Um terceiro em Linux ou Mac já para na Etapa 2. A falta de gerador identificado quer dizer que,
para muitas tabelas e documentos, não há como saber qual passo os grava sem rodar tudo.

### M7. Os geradores da maior parte dos números do README não têm teste de unidade, e os testes de texto conferem consistência, não acerto

**Evidência.**
- Por script: dos 151 módulos de `src/auditoria`, 35 são importados por algum teste. Os geradores que o registro cita
  para os números identificados são quase todos de `src/auditoria` (`r8_f6_vi1`, `r8_f6_sa2`, `faseR_d1_shapley`,
  `r8_f3_i1`, `r8_f2_painel`…).
- Sem nenhum teste, em `src/processing`:
  - os 9 módulos de gráficos;
  - os 2 de apresentação;
  - `analise_causal_cotas` e `checagem_robustez_hiato`.
- Sem nenhum teste, em `src/ingestion`: os módulos de Censo, DATASUS, INEP, IRPF, deflator e Visita anual.
- Os testes que tocam o README (`test_readme_faseR.py`, 481 linhas) comparam o texto com as tabelas versionadas. O
  README diz que eles "não recalculam essas tabelas a partir do microdado" (README:618).
- O golden da pipeline (`tests/test_golden_pipeline.py`) compara a saída com uma saída anterior do mesmo código: pega
  mudança, não erro.
- Há testes que checam acerto: valores calculados à mão em `test_numeros_centrais.py` e propriedades da variância em
  `test_variancia.py`.

**Por que importa.** Hoje a garantia de que um número está certo vem de um segundo cálculo feito pelo mesmo autor (as
"verificações independentes" das fichas e a F3 da fase 6), não de testes do gerador. Um erro comum às duas
implementações (a mesma leitura errada da ficha, por exemplo) passa pelos dois.

### M8. Saúde e violência: a diferença entre quem informa o numerador e o denominador só é dita para a SA1

**Evidência.**
- O README avisa, na SA1, que "a cor no óbito é informada por terceiros e a do Censo pelo morador; essa diferença pode
  puxar a razão para baixo" (README:453–455).
- Nas razões de homicídio (VI1, README:490–499) não há essa ressalva.
- Nas taxas por escolaridade (VI2, README:500–506), a escolaridade do numerador vem do SIM, informada por terceiros
  (VI2/ficha.md:70). A do denominador vem da amostra do Censo, declarada pelo morador (VI2/ficha.md:29). O README cita
  só os 14% de ignorados.
- O gradiente publicado é muito íngreme: de 225 para 4,8 por 100 mil entre jovens negros.

**Por que importa.** Se a escolaridade de jovens mortos é registrada mais baixa do que eles declarariam, a taxa do
nível mais baixo fica inflada e a do mais alto, reduzida. Isso atinge as duas raças, mas não necessariamente por igual.
É a ressalva clássica desse tipo de taxa, e ela não está na tela. As fichas a declaram, mas o README não.

### M9. Para um leigo, a parte principal do README é difícil de seguir

**Evidência.**
- O mesmo número de cenário volta três vezes com suposições diferentes:
  - troca de 6,1 p.p. na tabela (README:100–101);
  - "troca de 3 p.p." (README:143);
  - "0 a 3 p.p. de troca" (README:209–211).
- A frase de README:197–200 tem cerca de 90 palavras e mistura PNADC, RAIS, três especificações e uma rival em aberto.
- Termos como Imbens–Manski, PPML, log-pontos, Gelbach e EWC aparecem sem explicação no ponto de uso.
- O aviso "Leitura principal em revisão" (README:3) não diz o que está em revisão.

**Por que importa.** O sumário "Como ler estes números" (README:37–81) é bom, mas o corpo logo abaixo exige um leitor
técnico. Um jornalista ou gestor pode tirar a frase errada justamente porque as ressalvas estão lá, mas enterradas.

## 3. Achados menores

| # | Achado | Evidência | Por que importa |
|---|---|---|---|
| m1 | Os gráficos e o deck da árvore marcam asterisco pelo p-valor **nominal**; a coluna `significativo` das tabelas também é a nominal | `graficos_arvore.py:179, 238–321` (usa `p_valor`); `saida.py:170–172` (`significativo = significativo_nominal`) | O README diz "`significativo_fdr` em toda tabela com p-valor" (README:616), o que é verdade, mas o que o leitor vê nos 565 slides é o nominal |
| m2 | `LIMITACOES_E_METODOLOGIA.md` contradiz o README: diz que nenhum teste usa correção de múltiplas comparações (L489–513, texto de 12/10), que moradia "não está disponível nesta base" (L302–310; a HB1 usa a Visita 1) e que o Censo é a "Etapa 2" (L33–35) | linhas citadas | É o documento que o README indica para "Detalhes" (README:639) |
| m3 | README:638 diz "sem o microdado do Censo", mas I1, R8.2.9 e HB2 usam a amostra do Censo 2022 (MANIFEST: `censo_2022/microdados/*.zip`); o roadmap ainda põe Censo e Saúde como "planejados para 2027" (README:653–658), e o status fala de auditoria "em andamento (out/2026)" (README:28) | linhas citadas | Informação desatualizada na porta de entrada |
| m4 | Homicídios sem cor em 2022: 1,4% (VI0, README:446) e 1,1% (VI1, README:493), sem dizer por que diferem (provável diferença de universo: a VI1 exige idade e sexo conhecidos) | VI0/ficha.md:161; VI1/ficha.md:279 | Dois números diferentes para a "mesma" coisa, a poucas linhas um do outro |
| m5 | "Queda de 2021" em duas janelas: ~12 p.p. de 2020T4 a 2021T4 (README:185) e 13,9 p.p. de 2020T3 a 2021T4 (README:148, 201) | linhas citadas | O leitor acha que os números se contradizem |
| m6 | 74,2 − 65,7 = 8,5, e o texto diz 8,6 (README:88; D = 8,58, R8.2.0/ficha.md:135) | linhas citadas | Arredondamento correto, mas parece erro; uma nota de rodapé resolve |
| m7 | "+17,5 p.p. em média" (README:162) não diz média de quê (trimestres? grupos?) | README:162 | Número sem estimando |
| m8 | B4: "quem nasceu depois de 1990 tem hiato menor na mesma idade" (README:212–213). A mesma queda aparece entre os de 45–54 anos, nascidos em 1971–80 (B4/ficha.md:80), o que é compatível com efeito de período. A ficha permite a frase só para 25–34 e com a ressalva | B4/ficha.md:78–80, §11–12 | A frase do README sugere efeito de geração |
| m9 | D4.4: (a) a renda do setor inclui a renda dos próprios domicílios do grupo; (b) a R8.3.7 mostra que os 30% viram 6% na escala do distrito e manda dizer sempre a escala; o README diz "setores", mas não que o número depende da escala | README:320–321; R8.3.7/ficha.md:88–90, 125 | Lê-se como "efeito do bairro", e o número muda muito com a unidade |
| m10 | O EP das regressões (D1, D2, B5, H) usa função de influência linearizada e não foi conferido com os pesos replicados (README:615: "Não vale para regressões") | README:615 | É o método usual, mas é a parte da inferência sem checagem externa |
| m11 | Os graus de liberdade de Welch com n efetivo podem passar dos graus do desenho e estreitar o IC em domínios com poucas UPAs; o código registra isso e não muda | `variancia.py:279–283` | Afeta células pequenas (Indígena, cortes finos), não as manchetes |
| m12 | O universo da variância de domínio é o DataFrame passado (ocupados com renda); UPAs sem nenhum ocupado com renda saem | `variancia.py:24–25` | Aproximação documentada, efeito provavelmente pequeno |

## 4. Avaliação por eixo (sem nota; a nota é da Fase C)

1. **Pergunta e afirmação.** Forte nas fichas e na manchete. A linguagem causal é evitada de modo sistemático, com
   afirmações proibidas explícitas. Os pontos fracos são as tendências sem erro amostral (M1), as seções antigas (M2),
   o rótulo errado da D2 (M3) e a frase de geração da B4 (m8). Não achei leitura causal escondida nas fichas da
   amostra. A frase "a diferença nacional vem de onde moram" (README:287–288, E7) é a mais perto disso.
2. **Método.** O desenho da PNAD está bem tratado: estrato, UPA, domínio, UPA solitária explícita, réplicas do IBGE
   como checagem e covariância entre trimestres nas tendências. G1 é um desenho cuidadoso e chega a uma conclusão
   honesta ("não é possível afirmar"). Pontos fracos: FDR fora dos gráficos (m1), regressões sem checagem externa
   (m10), numerador e denominador de fontes diferentes (M8).
3. **Dados.** Origem e URL registradas para quase todos os insumos, com SHA-256, exceto os zips da PNADC (M5).
   Universos e exclusões explícitos nas fichas lidas (VI2, por exemplo, conta cada exclusão).
4. **Reprodutibilidade.** Há roteiro único, grafo e comparação arquivo a arquivo, mas numa só máquina e com caminhos
   do Windows (M6). A proveniência por número é parcial (M4).
5. **Código e testes.** O núcleo de variância está correto, e os testes dele checam propriedades e valores à mão. Os
   geradores dos números publicados quase não têm teste (M7). Não achei bug na amostra lida.
6. **Clareza para leigo.** O sumário metodológico é bom, mas o corpo é denso e repetitivo (M9), e há textos
   desatualizados (m2, m3).

## 5. Estado da suíte de testes nesta máquina

Rodada em 24/12/2026, main `90b1cfe`, com `HUB_EXIGE_HISTORICO=1 .venv/Scripts/python.exe -X utf8 -m pytest -q -p
no:cacheprovider`: **674 passed, 0 falhas, 0 skipped, 2 avisos, em 13 min 09 s**. Um dos avisos é um
`RuntimeWarning: invalid value encountered in subtract` em `src/auditoria/revisao5_versoes.py:238`: uma subtração com
NaN numa ferramenta de comparação de versões, que pode esconder uma diferença se NaN for tratado como "igual". Não
investiguei. A suíte passar confirma consistência interna (texto = tabelas, funções = casos sintéticos). Pelo M7, isso
não confirma que os números estejam certos.

## 6. O que a Fase B deve olhar

A amostra de 15 números sai do registro com semente. Ainda assim, os achados acima pedem atenção a: números
"pendentes" (M4), seções antigas (M2) e números de saúde e violência (M8). A Fase B vai dizer, para cada número
sorteado, de que tabela ele foi recalculado e se a leitura da ficha basta para refazê-lo.
