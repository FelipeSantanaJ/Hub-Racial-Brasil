# Datahub de Análise Racial no Brasil

> **Em revisão.** Nenhum estatístico de fora do projeto revisou estes números ainda; todas as revisões até agora foram
> feitas pelo autor com ajuda de um agente de IA. Os pontos em aberto estão em
> [docs/auditoria/revisao6_relatorio.md](docs/auditoria/revisao6_relatorio.md) (seção 3).

Datahub aberto que compara historicamente as populações **negra** (preta + parda) e **branca** no
Brasil, e a **indígena** onde a fonte permite (a renda indígena vem só do Censo 2022, por UF) — renda,
escolaridade, mercado de trabalho, saúde, moradia e violência, de forma agregada e segmentada por
gênero — a partir de dados públicos (IBGE, INEP, DataSUS e outras fontes). Saúde, moradia e violência têm
seção própria, com uma ressalva: esses números foram refeitos por um segundo cálculo, sem o código do Hub, mas
ainda não por outra pessoa. Amarela e cor ignorada ficam fora das comparações principais e entram nas medidas de
desigualdade total (Theil e Gini).

Projeto pessoal. Plano de projeto e status em [docs/PLANO.md](docs/PLANO.md).

O projeto tem **duas árvores**:

- **A. Análises** — dados públicos → pipeline → análises → deck → dashboard
  ([docs/PLANO.md](docs/PLANO.md))
- **B. Conteúdo** — *superseded*: a produção de conteúdo (Instagram/TikTok) foi adiada para 2027
  e é gerida fora deste repositório; `conteudo/` fica só como histórico

## Status

✅ **Etapa 1 (PNAD Contínua) concluída** — pipeline completo (extração da PNAD Contínua,
deflator oficial do IBGE, agregações por raça/gênero/faixa etária/geografia), análises
descritivas, decomposições, distribuição, um primeiro desenho causal (Lei de Cotas, inconclusivo) e testes
automatizados.
🔧 **Auditoria científica: revisões internas feitas (out–dez/2026), revisão humana pendente.** A Rodada 1 encontrou um erro no
erro-padrão (corrigido: ver "O que é validado" abaixo e [docs/auditoria/](docs/auditoria/)). Ondas 1 a 4 do
[plano de análise](docs/PLANO_DE_ANALISE.md) concluídas (Onda 4: educação, origem e patrimônio, com PNAD Contínua,
INEP e POF), com fichas em [docs/studies](docs/studies/INDICE.md); Onda 5 (políticas: Lei de Cotas e poder estatístico)
concluída; Onda 6 (integração com o Censo 2022, riqueza imobiliária e transições no emprego) concluída. O que
ficou fora do plano está em [docs/PROXIMOS_PASSOS.md](docs/PROXIMOS_PASSOS.md).
⏳ **Etapas 2 a 6: não concluídas** como etapas completas; as Ondas 4 a 6 e a Fase R já usam Censo 2022, INEP, POF
e RAIS em análises pontuais. Ver [docs/PLANO.md](docs/PLANO.md).

## Como ler estes números

*Sumário metodológico de 22/12/2026. Detalhes nas fichas ligadas e em
[docs/LIMITACOES_E_METODOLOGIA.md](docs/LIMITACOES_E_METODOLOGIA.md).*

- **O que se mede.** A renda habitual do trabalho principal, deflacionada, de pessoas brancas e negras (pretas e pardas)
  na PNAD Contínua trimestral ([F](docs/studies/F/ficha.md)).
- **Quem entra.** Por padrão, pessoas ocupadas de dezoito anos ou mais com renda positiva. Com todos os adultos (quem
  não trabalha entra com zero) ou com a renda domiciliar per capita, o hiato muda de tamanho; cada número diz a sua
  população ([S1](docs/studies/S1/ficha.md)).
- **Como o hiato é calculado.** Renda média das pessoas brancas dividida pela das pessoas negras, menos um: quanto a
  média branca supera a negra, em porcentagem da média negra. Médias ponderadas pelos pesos do IBGE.
- **O que o intervalo de confiança quer dizer.** O IC95% vem de um procedimento que, em amostras
  repetidas do mesmo desenho, cobre o valor verdadeiro na grande maioria delas; não é a probabilidade de o valor
  estar dentro de um intervalo já calculado. Ele mede o erro de amostragem, com estratos e conglomerados da
  PNAD ([R8.1.1](docs/studies/R8.1.1/ficha.md)). Não mede erro de declaração, renda não informada nem mudança de cor
  declarada: isso entra nos cenários da Leitura principal ([R8.2.0](docs/studies/R8.2.0/ficha.md)).
- **Por que não há causalidade.** Os estudos comparam grupos e descrevem associações. Uma diferença que persiste
  entre pessoas com as mesmas características observáveis não identifica a causa: pode refletir discriminação,
  qualidade da educação, variáveis omitidas como a origem social, ou erro de medida ([D8](docs/studies/D8/ficha.md)).
  O único desenho causal, sobre a Lei de Cotas, mede a presença de estudantes negros nas federais (não a renda) e não
  permite afirmar que ela aumentou nem que não aumentou ([G1](docs/studies/G1/ficha.md)).
- **O que as decomposições fazem e não fazem.** Elas dividem o hiato entre a parte associada às diferenças de
  características (instrução, ocupação, lugar…) e a parte que sobra. Associada não quer dizer justificada: várias
  dessas características podem ser, elas mesmas, resultado das mesmas desigualdades (mediadoras); a sobra não é
  medida de discriminação nem de sua ausência ([D1](docs/studies/D1/ficha.md)).
- **Limites da PNAD.** Pesquisa amostral por domicílio, com renda declarada, coleta por telefone na pandemia, mudança
  de cor declarada ao longo do tempo e pouca amostra para grupos pequenos; por isso não é usada para renda indígena
  ([R8.2.9](docs/studies/R8.2.9/ficha.md)). Na renda indígena, a PNAD e o Censo 2022 dão resultados muito
  diferentes; a decisão de deixar a PNAD de fora seguiu a ordem de ajustes fixada antes, e na ordem inversa a PNAD
  passaria no critério. Trimestres seguidos repetem domicílios e não são evidências independentes.
- **Censo × PNAD.** Os microdados públicos do Censo 2022 vêm da amostra do questionário ampliado, muito maior que a PNAD,
  com outro questionário de renda e detalhamento só por UF; são instrumentos diferentes, e a comparação não diz qual
  está certo. No
  Brasil, os dois não diferem de forma detectável no hiato; pelo critério fixado antes, a comparação por UF falhou
  ([I1](docs/studies/I1/ficha.md)).
- **O que foi reproduzido.** As estatísticas centrais da série foram recalculadas por uma implementação independente,
  em outro motor ([R8.1.6](docs/studies/R8.1.6/ficha.md)). O roteiro inteiro rodou num clone limpo, na mesma máquina,
  e a comparação arquivo a arquivo, com as diferenças achadas e o que foi corrigido, está em
  [r25_reproducao](docs/auditoria/r25_reproducao.md); outra máquina não foi testada. A ligação de cada número do
  README à tabela que o gera está em [docs/PROVENIENCIA_README.md](docs/PROVENIENCIA_README.md), onde a maior parte
  ainda aparece como pendente e só uma minoria dos números citados está reproduzida de ponta a ponta (a contagem
  está lá): rodar o roteiro inteiro não equivale a reproduzir
  cada número do texto. Análises que dependem de dados de acesso restrito não foram feitas
  ([FASE_P2](docs/rumo8/FASE_P2_pedidos_restritos.md)).

## Leitura principal

*Revista em 06/12/2026 (R2.4).*

1. Entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas supera a de pessoas negras, medido na PNAD
   Contínua, caiu de 74,2% (2012T1) para 65,7% (2026T2): 8,6 p.p. a menos (IC95% 2,7 a 14,5). A queda é calculada
   com os valores sem arredondar, por isso não bate exatamente com a subtração dos dois números arredondados.
2. Não dá para afirmar quanto dessa queda é mudança real de renda. Parte das pessoas mudou de cor declarada e parte da
   renda não é observada; conforme a suposição sobre elas, a queda é maior, menor ou vira aumento. Num cenário de
   troca de 6,1 p.p. de branca para negra, a queda vai a 10,7 p.p. se quem troca ganha como quem foi observado
   trocando, ou a −5,9 p.p. (o hiato aumenta) se ganha como a média das pessoas brancas (tabela abaixo).
3. A série tem uma mudança de patamar, com data mais provável em 2021T2 (IC de 2016T1 a 2021T4); uma queda gradual
   desde cerca de 2016 não é excluída, e a causa não está identificada.

| O que se supõe | Queda do hiato, 2012T1 a 2026T2 |
|---|---|
| Nada: a diferença medida | 8,6 p.p. (IC95% 2,7 a 14,5) |
| Faixa principal: renda ausente entre valores baixos e altos (P10 e P90) e quem muda de cor declarada com a renda observada no painel | 8,1 a 12,5 p.p. (IC95% 3,1 a 17,4) |
| Troca de 6,1 p.p. de branca para negra (soma das trocas no painel, que não mede deslocamento da população), com quem troca ganhando como quem foi observado trocando | 10,7 p.p. |
| A mesma troca de 6,1 p.p., com quem troca ganhando como a média das pessoas brancas | −5,9 p.p. (o hiato aumenta) |
| 5% da renda imputada nos extremos (pior caso, não estimativa) | −16,5 a 35,4 p.p. |

A soma de 6,1 p.p. é um cenário, não a medida de quantas pessoas mudaram de cor declarada na população. Mais abaixo
aparecem também trocas de 0 a 3 p.p.: é a faixa de cenários da [R8.2.4](docs/studies/R8.2.4/ficha.md), menor que a
soma do painel. As duas regras de leitura valem para todas: quanto maior a troca suposta, e quanto mais quem troca
ganha como a média das pessoas brancas, menor a queda. A faixa principal
tem limite inferior do IC maior que o da diferença medida por causa do método (Imbens–Manski, que dá um IC para uma
faixa de valores possíveis, e não para um só número), não por haver mais evidência. Fontes: [R8.2.0](docs/studies/R8.2.0/ficha.md) e [R8.2.4](docs/studies/R8.2.4/ficha.md).

Sobre 2021, não dá para distinguir uma queda gradual de uma mudança de patamar
([faseR2_r21](docs/auditoria/faseR2_r21.md)). Antes e depois de 2021 não há tendência detectada
([B1](docs/studies/B1/ficha.md), [R8.1.3](docs/studies/R8.1.3/ficha.md)).

> **Período:** todos os números vão de 2012T1 a 2026T2. O IBGE já publicou 2026T3, que **não foi incorporado**
> (decisão de 28/11/2026): incorporá-lo troca a base de preços do deflator e muda o hiato de cada trimestre em ~0,16
> p.p. ([faseR_f2](docs/auditoria/faseR_f2.md)).

### Renda habitual do trabalho, por raça (2012–2026)

![Renda habitual do trabalho por raça, Brasil, 2012-2026](docs/img/renda_por_raca.png)

Valores reais (deflacionados pelo deflator oficial do IBGE, a preços do trimestre mais
recente). A PNAD Contínua não é usada para renda indígena; o Censo 2022 é a referência, com detalhamento só por UF
([R8.2.9](docs/studies/R8.2.9/ficha.md); ver [docs/LIMITACOES_E_METODOLOGIA.md](docs/LIMITACOES_E_METODOLOGIA.md)).

### O hiato racial persiste dentro do mesmo nível de instrução

![Renda por raça e nível de instrução, Brasil](docs/img/renda_por_raca_escolaridade.png)

O hiato de renda entre pessoas brancas e negras não desaparece entre pessoas com o mesmo nível de
instrução: é maior entre quem tem Superior completo. Comparando pessoas de mesma idade, sexo e território, o hiato
nesse grupo é o dobro do hiato dos outros níveis ([D2](docs/studies/D2/ficha.md)). A D2 controla só esses três
fatores; não é a parte não associada da [D1](docs/studies/D1/ficha.md), que controla também horas, vínculo, ocupação
e atividade.

### Hiato Branca vs. Negra, com significância estatística

![Hiato percentual Branca vs. Negra](docs/img/hiato_racial_percentual.png)

Testado trimestre a trimestre a partir dos microdados, com erro-padrão que respeita o desenho
amostral da PNAD Contínua (Estrato e UPA): os 58 trimestres da série são estatisticamente
significativos (z entre 19,5 e 37,2). Entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas
supera a de pessoas negras caiu de 74,2% (2012T1) para 65,7% (2026T2). Considerando renda ausente e mudança de
classificação, a queda fica entre 8,1 e 12,5 p.p. (IC95% 3,1 a 17,4); o resultado depende de suposições sobre quem
muda de classificação e sobre a renda imputada pelo IBGE ([R8.2.0](docs/studies/R8.2.0/ficha.md)). Em cenários mais
adversos, a queda deixa de ser afirmável: se quem muda de classificação ganha como a média das pessoas brancas (troca
de 3 p.p., com a renda ausente entre P10 e P90, como na faixa principal), o limite inferior com IC é −3,6 p.p. (pontual 1,7); sem nenhuma suposição sobre a renda ausente, o limite
pontual já é −1,6 p.p. Com a taxa de
troca medida no painel (6,1 p.p., a mesma usada na faixa principal), o primeiro desses cenários dá −5,9 p.p.; se 5% da
renda fosse imputada nos extremos, a faixa iria de −16,5 a 35,4 p.p. (pior caso, não estimativa;
[R8.2.4](docs/studies/R8.2.4/ficha.md), [R8.2.0](docs/studies/R8.2.0/ficha.md)). Com um deflator
nacional no lugar do deflator por UF, a queda de ponta a ponta é 8,1 p.p. (8,6 com o deflator por UF) e a de 2021 (2020T3 a
2021T4) é 13,4 p.p. (13,9) ([faseR_f1](docs/auditoria/faseR_f1.md)). O hiato % é **relativo à renda média Negra** (Branca ganha ~66% a mais; Negra ganha ~60% da
renda Branca). **População:** ocupados de 18+ com renda habitual do trabalho principal > 0 (desde a
Onda 1, 13/10/2026); com todos os adultos (não ocupados = 0) o hiato fica maior, sobretudo entre
mulheres — ver [`docs/studies/S1/ficha.md`](docs/studies/S1/ficha.md). A banda de IC do hiato % usa o método
delta (desde as pendências da Onda 1). Os gráficos de série marcam a recessão de 2015–16, a pandemia (coleta por
telefone, 2020–21) e a mudança do questionário de educação no 4º trimestre de 2015.

### O hiato depende de quem você olha (Onda 1)

![Hiato por população](docs/img/onda1_s1_hiato_por_populacao.png)

Entre quem trabalha e tem renda, o hiato Branca × Negra é de 65,7% (2026 T2): pessoas negras ganham 60% do que
ganham pessoas brancas. Contando **todos os adultos** (quem não está ocupado entra com zero), o hiato sobe, e muito
mais entre mulheres (+17,5 p.p. em média nos trimestres de 2012 a 2026). Pela **renda do domicílio por pessoa**, todas as idades, o hiato era de
99% em 2012 e de 82% em 2025 (17,0 p.p. a menos; IC95% 9,4 a 24,6,
[revisao6_f2_mudancas](docs/auditoria/revisao6_f2_mudancas.csv); parte da queda pode vir de quem passou a se declarar
preto ou pardo, [B2](docs/studies/B2/ficha.md)), e 29% das pessoas negras viviam abaixo de meio salário mínimo por pessoa (15% das
brancas). Com a linha internacional de US$ 8,30 por dia (PPC de 2021, convertida para reais), são 32% das pessoas
negras e 16% das brancas: o mesmo ~2× ([T](docs/studies/T/ficha.md); cálculo do Hub com a renda da PNAD Contínua, não
a taxa oficial do Banco Mundial). Uma pessoa negra ocupada tem um terço da chance de uma pessoa branca de estar entre os 10% que mais
ganham. Fichas: [`docs/studies`](docs/studies/INDICE.md) (F, S0, S1, T, A, e S0.3, S1.3–S1.5, T4).

Quase 9 de cada 10 partes do hiato de renda do trabalho por adulto vêm da **renda por hora**; entre mulheres, 15%
vêm de estar menos ocupadas com renda ([S1.4](docs/studies/S1.4/ficha.md)). Essa desvantagem de ocupação cresceu na
recessão de 2015–16, foi máxima em 2017–19 e voltou ao nível de 2012–14 depois de 2022 ([S1.5](docs/studies/S1.5/ficha.md)).
Sem nenhuma suposição sobre quem não trabalha, nem o sinal do hiato "potencial" é identificado; supondo que essas
pessoas ganhariam entre o P10 e a média do próprio grupo, ele fica entre 24% e 136% ([S1.3](docs/studies/S1.3/ficha.md)).
A faixa depende desses dois limites, o piso (P10) e o teto (a média), e não foi feito teste de sensibilidade a eles.
Na renda domiciliar per capita, a probabilidade de uma pessoa negra estar entre os 10% mais ricos é cerca de 31% da
de uma pessoa branca (5,1% contra 16,3% em 2025; razão de chances 0,27). A razão de chances era 0,25 em 2012, e a
mudança não é detectada (razão 2025/2012 de 0,99 a 1,17; [T4](docs/studies/T4/ficha.md)).

![Pobreza por raça](docs/img/onda1_t2_pobreza_meio_sm.png)

### No tempo e por raça × gênero (Onda 2)

![Hiato no tempo](docs/img/onda2_b1_rampa_hiato.png)

O hiato caiu cerca de 12 p.p. (de ~75% no fim de 2020 para ~63% no fim de 2021; 2020T4 a 2021T4). Contada a partir
de 2020T3, a janela usada no resto desta seção, a queda é de 13,9 p.p. (IC95% 5,1 a 22,6;
[R8.2.10](docs/studies/R8.2.10/ficha.md)); as duas janelas medem a mesma queda, com início diferente. A mudança de composição observada
(sexo, idade, instrução e região de quem trabalha) corresponde a ~18% da queda de 2020T3 a 2021T4, com IC de −16% a 36%; acompanhando
as mesmas pessoas entre visitas, a queda aparece bem menor, mas esse caminho é afetado por quem volta a responder e
não confirma nem refuta a queda ([R8.2.3](docs/studies/R8.2.3/ficha.md)). A mudança de patamar resiste
ao erro amostral, que se repete entre trimestres, mas a forma não: uma queda gradual ao longo de 2021 e uma mudança
de patamar num único trimestre não se distinguem. A data mais provável é 2021T2, com IC de 2016T1 a 2021T4 (envelope de
10 simulações); 2022T1 fica fora, mas perto do limite ([faseR2_r21](docs/auditoria/faseR2_r21.md),
[faseR2_d80](docs/auditoria/faseR2_d80.md)). Antes e depois de 2021 não há tendência detectada: contando o erro
amostral, que se repete entre trimestres porque as mesmas áreas de amostra ficam na pesquisa por anos, o dado não
detectaria mudanças menores que ~1 p.p.
por ano de 2012 a 2020 e ~1,7 p.p. por ano depois de 2021 ([B1](docs/studies/B1/ficha.md),
[R8.1.3](docs/studies/R8.1.3/ficha.md), [faseR_f1](docs/auditoria/faseR_f1.md)). Entre os empregados formais, a
PNADC mostra só 2,9 p.p. de queda de 2019 para 2022 (IC −2,6 a 8,4), e a RAIS, registro administrativo que não
depende de entrevista, mostra o hiato dos vínculos subindo 2,4 p.p. (de 44,8% para 47,2%; 29% a 33% dos vínculos sem
raça). Na RAIS, ele sobe nas 3 especificações (de 2,4 a 7,2 p.p.). Ou seja, entre os formais a queda não aparece
com precisão. A RAIS também não responde à explicação rival de que a queda veio da mudança de coleta e de quem
responde à pesquisa, que segue em aberto ([FR3](docs/studies/FR3/ficha.md)). Na
queda de 2021 (2020T3 a 2021T4), pessoas pretas e pardas caem quase igual (14,1 e 13,9 p.p.). De ponta a ponta
(2012T1 a 2026T2), a queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2) e não foi detectada entre pessoas
pretas (−0,2 p.p.; IC −8,0 a 7,5): a diferença se forma fora de 2021, e a composição dos dois grupos mudou no período
([R8.2.10](docs/studies/R8.2.10/ficha.md)). Sem tendência detectada antes ou depois de 2021, não há "data da igualdade" no
ritmo recente ([B6](docs/studies/B6/ficha.md)). Entre todos os adultos, o hiato sobe com o desemprego (+1,6 p.p. por
ponto de desocupação, IC 0,8 a 2,4, descontada a tendência, com o erro amostral entre trimestres incluído;
[B5](docs/studies/B5/ficha.md)). Na decomposição em log, cerca de 60% dessa associação vem da diferença de ocupação entre os grupos, e o resto
da renda de quem segue ocupado. A reclassificação racial existiu (mais pessoas se declaram
pretas dentro das mesmas gerações, [B2](docs/studies/B2/ficha.md)). Com 0 a 3 p.p. de troca de classificação, a queda
fica entre 8,6 e 9,9 p.p. se quem troca ganha como quem foi observado trocando, e entre 2,1 e 8,6 p.p. se ganha como a
média da população branca ([R8.2.4](docs/studies/R8.2.4/ficha.md)); na base da
distribuição o hiato até aumentou ([B3](docs/studies/B3/ficha.md)). Aos 25–34 anos, quem nasceu em 1991–2000 tem
hiato menor do que tinha, na mesma idade, quem nasceu em 1978–87; uma queda parecida aparece aos 45–54 anos, entre
nascidos em 1971–80, o que é compatível com uma mudança do período, e não só da geração ([B4](docs/studies/B4/ficha.md)).

![Raça e gênero](docs/img/onda2_c3_shapley_raca_genero.png)

Entre ocupados, mulheres negras ganham 47% do que ganham homens brancos; cerca de dois terços dessa distância se
associam à raça e um terço ao gênero; contando todos os adultos, gênero e raça pesam quase o mesmo
([C1](docs/studies/C1/ficha.md), [C3](docs/studies/C3/ficha.md)). 14% das mulheres negras ocupadas com renda são
trabalhadoras domésticas, contra 8% das brancas ([C5](docs/studies/C5/ficha.md)).

### O que se associa à diferença? (Onda 3)

![Contribuições ao hiato](docs/img/onda3_d1_contribuicoes.png)

Na escala da manchete (razão de médias), cerca de 71% do hiato de renda entre brancos e negros ocupados está
**associado** a idade, sexo, instrução, território, horas, vínculo, ocupação e atividade (2025–26). Os 29% restantes
equivalem a cerca de 16% de renda média e não são medida de discriminação nem de sua ausência. Em médias geométricas
(log), a parte associada é 78%; a escala muda a leitura em cerca de 7 p.p. Na escala da manchete, instrução, ocupação
e vínculo são os blocos com maior parte associada ([D1](docs/studies/D1/ficha.md), [R8.3.1](docs/studies/R8.3.1/ficha.md)). Segundo a literatura, parte
dessas características resulta de desigualdades anteriores (premissa, não estudada aqui) — "associado" não quer dizer
"explicado" no sentido de justificado.

![Hiato aninhado no tempo](docs/img/onda3_d1_serie_aninhada.png)

Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de 16% na renda média (10%
em médias geométricas) que não está associada a essas características. Várias delas (instrução, ocupação, vínculo,
lugar) são, segundo a literatura, em parte consequência de processos ligados à raça. A sobra pode refletir discriminação, qualidade da
educação, origem social ou erro de medida; os dados da PNAD não separam essas causas, e ela não é medida de
discriminação nem de sua ausência ([D8](docs/studies/D8/ficha.md)). Ela não mudou de forma detectável desde 2012, existe nas 27 UFs e
dentro da mesma ocupação detalhada (CBO de 4 dígitos, [D3](docs/studies/D3/ficha.md)). Entre pessoas com diploma
superior, o hiato com controles só de idade, sexo e território é o dobro do dos outros níveis
([D2](docs/studies/D2/ficha.md)); essa conta controla menos coisas que a sobra acima e não é a mesma medida. Idade, sexo e coorte não reduzem o hiato bruto; para anular esse hiato (não a sobra), uma
característica omitida teria de explicar cerca de 23% da variância residual da cor e da renda
([D1](docs/studies/D1/ficha.md), [R8.3.2](docs/studies/R8.3.2/ficha.md)). Pessoas brancas e negras
seguem quase tão separadas entre ocupações quanto em 2012 (se a separação caiu, foi pouco, no limite do que a amostra
distingue; [D3](docs/studies/D3/ficha.md)); com a mesma instrução e o mesmo lugar, pessoas negras não têm
menos carteira assinada, mas são empregadoras 2,4 p.p. menos ([D5](docs/studies/D5/ficha.md)); para indígenas, a
diferença condicional na carteira assinada e na previdência persiste com os controles. Numa análise exploratória,
acrescentada depois do registro prévio e controlando também UF, área urbana e tipo de área, o hiato, medido em
log-pontos (diferenças no logaritmo da renda; quando pequenas, equivalem a cerca de diferenças em %), é maior na
capital que no resto da UF (+0,072 log-pontos; IC 0,054 a 0,090); na especificação pré-registrada (idade, sexo e instrução),
a diferença é −0,008 (IC −0,027 a 0,011) e não se distingue de zero ([D4](docs/studies/D4/ficha.md)). O hiato cresce
até os 35 anos e fica estável depois ([D6](docs/studies/D6/ficha.md)).

As tabelas antigas (`decomposicao_oaxaca_blinder*`, `decomposicao_hiato_ocupacional` e o gráfico de RIF por quantil)
continuam publicadas para comparação, mas a referência do Hub passa a ser o D1. A forma em "U" do resíduo por quantil
(maior na base e no topo que na mediana) aparece na janela recente, mas qual extremo é maior depende da banda do
kernel — o Hub não afirma nem "teto de vidro" nem "piso pegajoso" ([D1](docs/studies/D1/ficha.md), D1.3).

### Educação, origem e patrimônio (Onda 4)

![Conclusão por idade](docs/img/onda4_e1_conclusao_por_idade.png)

Até os 14 anos, crianças brancas e negras frequentam a escola na mesma proporção; aos 15, a proporção na etapa adequada é 10 p.p. maior entre as brancas; o indicador só conta o
atraso a partir dos 15, então a diferença pode começar antes. Aos 18–24, a diferença de frequência à escola cresceu de
6,9 para 11,8 p.p. (+4,9 p.p.; IC95% 3,7 a 6,2). Desde 2012, a diferença de ensino médio completo aos 19 anos caiu de
20,5 para 12,8 pontos (−7,7; IC95% −10,3 a −5,2), mas a de diploma superior aos 25–29 **aumentou**, de 15,4 para 18,5
pontos (+3,1; IC95% 1,5 a 4,6) ([E1](docs/studies/E1/ficha.md)). Como na manchete, parte dessas mudanças pode vir de pessoas que passaram a se declarar pretas ou pardas ([B2](docs/studies/B2/ficha.md)); o IC mede só o erro de amostragem, não isso. Entre jovens que
moram com os pais, cerca de metade da diferença em ter diploma está associada à escolaridade dos pais — e entre filhos
de pais com diploma, 65% dos brancos e 49% dos negros têm diploma ([H1](docs/studies/H1/ficha.md)). Comparar filhos de
pais com a mesma escolaridade e renda reduz em cerca de 40% a parte do hiato de renda não associada às características
observáveis ([H2](docs/studies/H2/ficha.md)). Com a mesma renda e no mesmo lugar, pessoas negras moram menos em casa
própria quitada e recebem menos aluguel e rendimentos de aplicações ([H3](docs/studies/H3/ficha.md)). Tudo o que usa
a origem vale só para quem mora com os pais (viés de corresidência medido nas fichas).

![Diploma por origem](docs/img/onda4_h1_superior_por_origem.png)

![Parte não associada com e sem origem](docs/img/onda4_h2_residuo_com_origem.png)

![SAEB](docs/img/onda4_e3_saeb_inse_escola.png)

Com dados do INEP e da POF: no 9º ano, estudantes negros têm proficiência 0,4 desvio-padrão abaixo dos brancos no SAEB,
e entre um terço e metade disso persiste com o mesmo nível socioeconômico e na mesma escola ([E3](docs/studies/E3/ficha.md));
metade dos ingressantes das federais é negra ([E6](docs/studies/E6/ficha.md)), mas, entre os ingressantes do ensino
superior com cor declarada, a proporção dos negros que entram em Medicina é cerca da metade da dos brancos (0,8% ×
1,6% em 2023, razão 0,50, Medicina pela CINE 0912; pelo nome do curso, que inclui Biomedicina, a razão é 0,68;
[EF6](docs/studies/EF6/ficha.md)); na rede pública
do mesmo município, alunos brancos e negros estudam em escolas com a mesma infraestrutura — a diferença nacional
aparece entre municípios, não dentro deles ([E7](docs/studies/E7/ficha.md)); e, com a mesma renda, pessoas negras têm menos carro e computador em casa
([H3.2](docs/studies/H3.2/ficha.md)).

![Infraestrutura das escolas](docs/img/onda4_e7_infraestrutura_municipio.png)

![Patrimônio com a mesma renda](docs/img/onda4_h3_patrimonio_condicional.png)

**Trilha educacional ([EF1](docs/studies/EF1/ficha.md) a [EF8](docs/studies/EF8/ficha.md)).** O acesso à escola aos
6–14 anos e a frequência aos 15–17 de quem está entre o fundamental e o médio são praticamente iguais entre brancos e
negros; a diferença aparece na conclusão e no ingresso, e em cada transição observada, do fundamental à conclusão do
superior, a proporção de quem passa é maior entre brancos ([EF1](docs/studies/EF1/ficha.md)). Na diferença de superior
completo aos 25–29 anos, o ingresso no superior entre quem terminou o médio é o elo de maior peso; no hiato de renda,
a educação básica pesa tanto ou mais, em log ([EF8](docs/studies/EF8/ficha.md), [EF7](docs/studies/EF7/ficha.md)).
Cada etapa é medida entre quem chegou a ela, em escalas diferentes: as etapas **não se somam** nem formam uma só
porcentagem. Nenhum elo tem evidência quase-causal, e cada um para num limite do dado, não no fim da explicação; o mapa
completo, com a classe da evidência, o ponto de parada e o dado que faltaria em cada elo, está na
[EF8](docs/studies/EF8/ficha.md).

### Censo 2022, riqueza e trabalho (Onda 6)

![Censo × PNADC](docs/img/onda6_i1_censo_pnadc.png)

No Brasil, o Censo 2022 e a PNAD Contínua ficam a 3,3 p.p. uma da outra no hiato de renda do trabalho entre brancos e
negros (sem diferença detectada; menor diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância
cai para no máximo 1,1 p.p. Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a
correlação entre os estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria
0,78, o que não muda o resultado do critério ([I1](docs/studies/I1/ficha.md), [R8.3.4](docs/studies/R8.3.4/ficha.md)).
A PNADC não é usada para renda indígena;
o Censo 2022 é a referência, com detalhamento só por UF ([R8.2.9](docs/studies/R8.2.9/ficha.md)).

![Segregação e renda do setor](docs/img/onda6_d44_segregacao_renda_setor.png)

Dentro da mesma cidade, a renda média dos responsáveis nos setores censitários onde moram pessoas brancas é 30% maior
que nos setores onde moram pessoas negras; nas capitais, 70% maior ([D4.4](docs/studies/D4.4/ficha.md)). O número
depende da unidade usada: no mesmo conjunto de municípios, a diferença é de 28% no setor e de 6% no distrito, unidade
de milhares de pessoas ([R8.3.7](docs/studies/R8.3.7/ficha.md)). Setor censitário não é bairro, e a renda do setor
inclui a dos próprios domicílios das pessoas comparadas.

![Riqueza imobiliária](docs/img/onda6_h34_riqueza_imobiliaria.png)

Pessoas brancas e negras moram em casa própria quitada na mesma proporção, mas o valor estimado da moradia por pessoa é
cerca de duas vezes maior entre brancos — diferença maior que a de renda ([H3.4](docs/studies/H3.4/ficha.md)). A
segunda medida, o valor dos bens duráveis do domicílio na POF 2017–2018 (a preço de novo), dá uma razão menor: o de
pessoas brancas é 1,63 vez o de pessoas negras (IC 1,59 a 1,66); sem veículos, 1,35. Pelo critério fixado antes da
conta, os bens duráveis não confirmam a razão de cerca de 2 da moradia ([R8.3.6](docs/studies/R8.3.6/ficha.md)).
Nenhuma das duas medidas é a riqueza total.

![Transições na carteira](docs/img/onda6_h42_transicoes.png)

De um trimestre para o outro, trabalhadores negros sem carteira conseguem carteira assinada menos vezes e perdem a
carteira um pouco mais; com as mesmas características, essas diferenças quase somem ([H4.2](docs/studies/H4.2/ficha.md)).
Cerca de 17% das pessoas não são reencontradas na visita seguinte; sem supor que essa perda é aleatória, os dados não
identificam nem o sinal da diferença ([R8.3.5](docs/studies/R8.3.5/ficha.md)).

Lei de Cotas (Onda 5, [G1](docs/studies/G1/ficha.md)): contra a média de 2009–2011, a parcela de negros entre os
ingressantes das federais tratadas mudou entre −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor
como negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei
aumentou nem que não aumentou a presença negra nas federais. Antes da lei, mais da metade dos ingressantes das
federais não tinha cor registrada; a lei mudou o registro ao mesmo tempo que as vagas, e este desenho não separa as
duas coisas. Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre declarados
e de 15 a 22 p.p. nos limites.

### Desigualdade total: entre e dentro das raças

Uma decomposição do índice de Theil atribui 7,0% da desigualdade total de renda à diferença entre as médias das raças
(7,9% pelo Theil L) e o restante à desigualdade dentro de cada raça. A parcela entre grupos é baixa por construção
quando a partição tem só 3 ou 4 grupos ([A](docs/studies/A/ficha.md)). Isso não
diminui o hiato racial (que segue grande e estatisticamente significativo); quer dizer que a maior parte da
desigualdade total de renda está dentro de cada raça.

### Imagens e deck

**621 imagens em `docs/img`** (417 da árvore `arv_*`; regeneradas na Fase 8 do Rumo ao 8, com os pontos sem precisão
suficiente suprimidos e sem renda indígena da PNADC; a galeria narrada em `docs/ANALISE_FASE1.md` usa 85 delas).
Contagens conferidas por `python -m src.auditoria.faseR_numeros_readme`. O deck em PPTX
([docs/Datahub_Racial_Brasil_Fase1.pptx](docs/Datahub_Racial_Brasil_Fase1.pptx), 565
slides) é organizado como uma **árvore cruzada** de renda por raça (Branca /
Negra=Preta+Parda; a renda indígena da PNADC saiu na Fase 8, ver [R8.2.9](docs/studies/R8.2.9/ficha.md)): 11 itens —
Raça; ×Gênero; ×Faixa Etária; ×Geração; ×Escolaridade; e os cruzamentos até
Raça×Gênero×[Faixa|Geração]×Escolaridade. Cada folha de renda traz a série histórica (2012-2026); cada folha de hiato
compara Branca vs. Negra, com teste de Welch. **Cada imagem aparece em exatamente um slide**, e em todos os slides com
gráfico o título, o subtítulo, a legenda e a fonte são caixas de texto editáveis; na imagem ficam o gráfico, os eixos, os
rótulos dos dados e a legenda das séries. Nas 61 figuras da leitura principal e de "Outras análises", o deck usa uma
versão sem título (`docs/img/deck/`, com os textos em `textos.json`); o README mostra a versão com título, gerada pelo
mesmo código (conferido por `tests/test_deck_editavel.py`; até 22/12/2026 essas 61 traziam título e fonte na imagem).
Depois da árvore: topo 10% / base 10% / quartis com limiares em 3 escopos (Brasil inteiro /
dentro de cada gênero / dentro de raça×gênero), um ponteiro para a tabela de crescimento da
renda ([docs/tabela_crescimento_renda.xlsx](docs/tabela_crescimento_renda.xlsx), 181
linhas), Aprofundamentos e "Outras análises" — hiato por região, segregação
ocupacional/setorial (Duncan), quebra estrutural, novas variáveis (informalidade,
renda/hora, alfabetização, desalento, sobre-qualificação), Gini/Theil, hiato setor
público×privado, decomposição Oaxaca-Blinder/RIF e a função quantil da renda em R$. A
galeria narrada em [docs/ANALISE_FASE1.md](docs/ANALISE_FASE1.md) (histórica, de outubro de 2026; as leituras
vigentes estão neste README e nas fichas) traz a leitura de cada gráfico exploratório, incluindo Preta vs. Parda
separadas.

### Saúde, moradia e violência

<!-- fase6:inicio -->
Resultados da fase de saúde, habitação e violência (fichas SA, HB e VI), aprovada em 21/11/2026 e incluída neste texto
em 24/12/2026 por decisão do autor. As frases são as aprovadas em cada ficha, copiadas por script
(`src/auditoria/readme_fase6.py`); são descritivas ou de associação, nenhuma é causal. Estes números passaram, em
24/12/2026, por uma reprodução independente do código: um segundo cálculo, escrito só a partir das fichas e dos
arquivos públicos originais, sem o código do Hub, chega aos mesmos valores em 129 de 132 itens conferidos, e os 66
números do texto que não são constantes saem iguais ([docs/auditoria/fase6_f3.md](docs/auditoria/fase6_f3.md)). Os 3
itens de fora são do DATASUS e têm causa achada: a ficha não diz sobre qual universo a conta é feita. Nenhum deles
muda o texto. A independência é de código, não de pessoa: o segundo cálculo foi feito na mesma máquina, pelo mesmo
autor da fase, já conhecendo os números. Por isso ele não substitui o revisor humano nem a reprodução em outra
máquina. Antes disso, os números já tinham sido recalculados por outro caminho na própria fase e, em parte, conferidos
com o TabNet e o SIDRA.

**Qualidade do campo raça (lida antes de qualquer resultado).**

- Em 2022, o SIM e o SINASC tinham no máximo 2,6% de registros sem cor nos grupos de causa e nos nascidos vivos; nos
  óbitos de menores de 1 ano, 6,1%. [SA0](docs/studies/SA0/ficha.md)
- A tendência da razão de óbitos entre negros e brancos por causas externas, mal definidas, endócrinas e entre 15 e 29
  anos pode ser efeito da melhora do preenchimento; não se afirma tendência nessas séries.
  [SA0](docs/studies/SA0/ficha.md)
- No Censo 2022, a cor ficou sem resposta ou foi imputada pelo IBGE em menos de 0,02% dos moradores; na PNADC, em
  menos de 0,05%. Em cerca de um em cada quatro domicílios há moradores de grupo de cor diferente do responsável; por
  isso os indicadores por domicílio vêm acompanhados da versão por pessoa. [HB0](docs/studies/HB0/ficha.md)
- Em 2022, 1,4% dos homicídios no SIM não tinham cor registrada. [VI0](docs/studies/VI0/ficha.md)

**Saúde.**

- Por causas externas, a taxa padronizada de pessoas negras foi 30% maior que a de brancas em 2022 (27% padronizando
  também por UF); entre pardos, 44% maior. Sem leitura de causa. [SA1](docs/studies/SA1/ficha.md)
- A razão padronizada Negra ÷ Branca varia entre UFs, de 0,54 a 1,66: abaixo de 1 em todas as UFs do Sul e do Sudeste
  e acima em todas as do Nordeste. É descrição, não efeito da região. A cor no óbito é informada por terceiros e a do
  Censo pelo morador; essa diferença pode puxar a razão para baixo. Por isso a razão de todas as causas no país fica
  só na ficha. [SA1](docs/studies/SA1/ficha.md)
- Em 2024, 77% das mães negras e 85% das brancas fizeram 7 ou mais consultas de pré-natal. Comparando mães da mesma UF
  e da mesma faixa de idade, a diferença cai de 8,3 para 4,3 pontos; em 2015, era de 18 pontos. É registro de
  consultas, não qualidade do pré-natal. Começar o pré-natal no 1º trimestre: 83% das mães negras e 89% das brancas em
  2024; entre mães da mesma UF e idade, a diferença é de 4,0 pontos. [SA2](docs/studies/SA2/ficha.md)
- Em 2022–2024, a mortalidade materna registrada de mulheres negras foi 16% maior que a de brancas; a de mulheres
  pretas, 78% maior. No Norte e no Nordeste, a registrada de negras ficou abaixo da de brancas. A mortalidade infantil
  por raça não entra: a cor no óbito e no nascimento é informada por pessoas diferentes, sem ligação pública entre os
  registros. [SA2](docs/studies/SA2/ficha.md)
- Na PNS 2019, 7% dos adultos negros e 5% dos brancos avaliavam a própria saúde como ruim ou muito ruim; a diferença
  se mantém entre pessoas de mesma idade, sexo e UF. 19% dos adultos negros e 37% dos brancos tinham plano de saúde
  médico em 2019; entre pessoas de mesma idade, sexo e UF, a diferença ainda é de 14 pontos. A diferença na consulta
  ao médico nos últimos 12 meses (5,5 pontos) cai para 1,9 entre pessoas de mesma idade, sexo e UF. Escolaridade e
  renda aparecem só como associadas, nunca como explicação. [SA3](docs/studies/SA3/ficha.md)

**Moradia.**

- Em 2025, 63% das pessoas negras e 77% das brancas viviam em domicílio com esgoto ligado à rede geral ou a fossa
  ligada à rede (PNAD Contínua, Visita 1; cada morador pela própria cor). [HB1](docs/studies/HB1/ficha.md)
- No Censo 2022, 59% dos domicílios com responsável negro e 73% dos com responsável branco tinham esgoto ligado à rede
  geral ou a fossa ligada à rede (domicílio sem banheiro conta como não adequado; amostra do Censo; cor do
  responsável). Cerca de 72% dessa diferença acompanha onde os domicílios estão (UF, urbano/rural e tipo de setor) e
  cerca de 28% aparece dentro dessas áreas; com os dados de todos os setores, entre 76% e 77% fica entre municípios.
  Onde se mora também está ligado à raça; isso não separa o que é racial do que é regional. Domicílios com responsável
  negro são menos próprios (70% × 73%) e mais adensados (14% × 7% com mais de 2 moradores por dormitório).
  [HB2](docs/studies/HB2/ficha.md)
- Na POF 2017–18, entre moradias próprias já pagas, o aluguel que os moradores estimam para a casa é em média 1,8
  vezes maior quando a pessoa de referência é branca (média aritmética). Valor declarado pelo morador. Na média
  aritmética, cerca de 66% dessa diferença acompanha tamanho, saneamento, paredes e UF/urbano-rural; o restante
  aparece entre casas com essas características iguais. Lidas juntas, a precariedade e o valor falam do mesmo ativo: a
  moradia menor e com pior saneamento é também a que vale menos; não são duas desvantagens independentes.
  [HB3](docs/studies/HB3/ficha.md)

**Violência.**

- Em 2022, a taxa de homicídio de pessoas negras foi 2,5 vezes a de pessoas brancas, comparando pessoas de mesma idade
  e sexo; comparando também dentro da mesma UF, 2,18 vezes (IC 95% [2,13; 2,23]). Mesmo se todas as mortes de intenção
  indeterminada fossem homicídios, a razão seria 1,9. 1,1% dos homicídios não têm cor registrada e as mortes de
  intenção indeterminada são 25% de homicídios + indeterminadas no Brasil. Esse percentual sem cor conta só os
  homicídios com idade e sexo conhecidos, que entram na razão; o da VI0, acima, conta todos. A cor no óbito é
  informada por terceiros (família, médico ou quem preenche a declaração) e a do Censo, usada no denominador, pelo
  morador; essa diferença pode mudar a razão, para mais ou para menos. [VI1](docs/studies/VI1/ficha.md)
- Entre 15 e 29 anos, a razão foi 3,0 (idade e sexo) e 2,6 (também por UF); com todas as mortes de intenção
  indeterminada, 2,5. Sem cor registrada: 1,0%. A diferença é maior entre pardos (razão 2,8) que entre pretos (1,4). É
  descrição, não efeito da cor. [VI1](docs/studies/VI1/ficha.md)
- Óbitos registrados no SIM como intervenção legal: 1,75 por 100 mil pessoas negras por ano em 2022–2024, contra 0,53
  entre brancas (razão bruta 3,3). O registro pode ser incompleto (subnotificação) e não equivale a letalidade
  policial. [VI1](docs/studies/VI1/ficha.md)
- Entre jovens de 15 a 29 anos com a mesma escolaridade, a taxa de homicídio de negros foi maior que a de brancos em
  todos os níveis, em 2022–2024: 2,6 vezes até o fundamental incompleto, 2,1 vezes do fundamental completo ao médio
  completo e 2,2 vezes no superior. Sem separar por escolaridade, 3,2 vezes. Ressalva: 14% dos óbitos sem escolaridade
  informada; o resultado vale também nos dois casos extremos de repartição. A taxa cai muito com a escolaridade nas
  duas raças: de 225 para 4,8 por 100 mil por ano entre jovens negros e de 86 para 2,2 entre brancos. A escolaridade
  no óbito também é informada por terceiros, e a do Censo, no denominador, pelo morador: se a dos jovens mortos for
  registrada mais baixa do que eles declarariam, a taxa dos níveis mais baixos fica maior e a dos mais altos, menor,
  não necessariamente na mesma medida nas duas raças. Parte da diferença entre negros e brancos está associada à
  escolaridade; a diferença dentro de cada nível continua. A parte que fica dentro de cada nível não é discriminação
  medida. [VI2](docs/studies/VI2/ficha.md)
<!-- fase6:fim -->

## Explorações de outubro de 2026 (sem ficha)

*Análises exploratórias anteriores ao regime de fichas: sem estimando escrito antes, sem registro prévio e, salvo onde
dito, sem IC das comparações. Servem para levantar perguntas; para citar, prefira os resultados com ficha acima.*

### Escolaridade no topo 10% de cada raça

![Topo 10% por escolaridade](docs/img/topo10_escolaridade.png)

Olhando só para quem está entre os 10% de maior renda dentro de cada raça (não um corte único para o
Brasil), a % com Superior completo entre os negros do topo subiu de 37% (2012 T1) para 57%
(2026 T2), contando os empatados do mesmo jeito nos dois anos (+20 p.p.; sem IC da mudança, e quem se
declara negro também mudou no período, [B2](docs/studies/B2/ficha.md)), e ainda fica atrás do topo dos brancos (84%).
Com o peso empatado repartido, como no resto do Hub, seriam 61%. Em 2026 T2 o limiar do topo dos negros é R$ 5.000, um
valor redondo com muita gente exatamente nele: o Hub reparte o peso empatado para o topo ter 10% exatos; se todos os
empatados entrassem, seriam 57,3% (a diferença, 3,4 p.p., é maior que o erro amostral, EP 0,76 p.p.;
[faseR_passo3](docs/auditoria/faseR_passo3.md)). E "faixa etária" não acompanha as
mesmas pessoas ao longo do tempo (é um corte transversal repetido) — por isso também
seguimos **gerações** (coortes de nascimento) para ver o hiato dentro do mesmo grupo
envelhecendo, não misturado entre gerações diferentes.

### Escolaridade por quartil de renda de cada raça

![Quartis por escolaridade](docs/img/quartis_escolaridade.png)

Repetindo a conta para os 4 quartis de renda (Q1 = 25% mais pobres, Q4 = 25% mais ricos), calculados dentro de cada
raça, a diferença de escolaridade entre Negra e Branca é de ~6 p.p. no quartil mais pobre e de ~30 p.p. no mais rico
(2026 T2). Como os quartis são os de cada raça, o Q4 das pessoas negras e o das brancas são faixas de renda
diferentes: a comparação mistura raça e nível de renda, e não mostra que o hiato educacional cresce com a renda.

### Hiato no setor público e no privado

![Hiato setor público vs. privado](docs/img/hiato_setor_publico_privado.png)

Nas estimativas pontuais, o hiato racial fica menor no setor público (de 42% a 59% entre 2012 e 2026; mediana 48%)
do que no privado, que inclui o trabalho doméstico (de 54% a 67%; mediana 60%). A diferença entre os dois setores não
foi testada trimestre a trimestre, e a definição de setor público usada não está escrita numa ficha.

### Onde fica R$ 3.000 na renda de cada raça

![Percentil de um valor de renda, por raça](docs/img/percentil_de_valor_racial.png)

A mesma quantia em R$ representa posições bem diferentes conforme a raça: R$3.000 é a renda mediana das pessoas
brancas, e ganham até esse valor 58% delas e 76% das pessoas negras (2026 T2). A conta inclui quem ganha exatamente
R$3.000, um valor redondo com muita gente nele; por isso os 58% ficam acima de 50% mesmo com R$3.000 sendo a mediana.
Na direção oposta — quanto ganha quem está em cada percentil —, os 10% mais pobres entre os brancos ganham R$1.500,
contra R$766 entre os 10% mais pobres dos negros (2026 T2). Em 2026 T2, 5 dos 6 percentis P10/P50/P90 de brancos e
negros caem em valores redondos (R$ 1.500, 2.000, 3.000, 5.000, 10.000), e em 4 dos 6 percentis P10/P50/P90 todas as
réplicas do IBGE dão o mesmo valor: o erro-padrão do percentil é zero por construção, e a incerteza fica na fração de
pessoas abaixo do valor.

## Escopo da Etapa 1

Fonte: PNAD Contínua Trimestral (IBGE), série histórica completa via FTP do IBGE.

- Renda, escolaridade, condição de ocupação e taxa de desocupação
- Cruzamento: Raça/Cor × Gênero × Faixa etária
- Geografia: Brasil, Grandes Regiões, UFs, Município de São Paulo, Região Metropolitana de
  São Paulo (municípios individuais do ABC Paulista não são identificáveis na PNAD Contínua
  pública — ver limitação em docs/PLANO.md; fica para a Etapa 2/Censo)

## Estrutura

```
data/
├── raw/            # microdados brutos (não versionado)
└── processed/      # datasets agregados e tratados
src/
├── ingestion/       # download e extração via FTP do IBGE
├── processing/      # limpeza, filtros, agregações (DuckDB/PyArrow)
└── utils/           # dicionários de variáveis, mapeamento de códigos
notebooks/pnad/      # exploração e validação
docs/                # árvore de análises: plano, análises, limitações, decks
tests/               # testes automatizados (pytest) das funções estatísticas
src/inference/       # variância design-based, multiplicidade, gravação com proveniência
src/auditoria/       # inventário e relatórios antes × depois
docs/auditoria/      # auditoria científica (rodadas, linha de base, antes × depois)
conteudo/            # SUPERSEDED (histórico): conteúdo é gerido fora do repositório
```

## Como reproduzir

Requisitos: Python 3.12, ~15 GB de download do FTP do IBGE e ~2 GB livres depois da extração. Fora do
`requirements.lock`: 7-Zip (RAIS), `curl` (INEP), um venv separado com `pyreaddbc` (DATASUS, Desvio 39) e, só para a
reimplementação independente R8.1.6, um venv com `requirements-reimpl.txt` (Polars).

**Roteiro completo** (ingestão, tabelas, blocos, gráficos, decks e todas as auditorias, na ordem e com as flags):
`python -m src.reproduzir` lista o plano; `python -m src.reproduzir --executar [--etapas N ...]` roda e para no
primeiro erro. A ordem é a das fases em que cada passo foi rodado; em dezembro de 2026 o roteiro rodou inteiro num clone limpo, na
mesma máquina, com os achados e correções em [r25_reproducao](docs/auditoria/r25_reproducao.md). O grafo de
dependências (estimado pelo código) e a cobertura daquela rodada por camada estão em
[docs/REPRODUCAO_GRAFO.md](docs/REPRODUCAO_GRAFO.md). Ele mostrou passos de gráficos que liam arquivos que o roteiro
só gerava depois (usavam a versão versionada); a ordem foi corrigida em 23/12/2026 e um teste a confere.
`--rastrear` registra o que cada passo grava. O extrator
confere o nome de cada zip contra `data/raw/pnadc_zips.csv` e, nos 58 de 58 trimestres com SHA-256 registrado, também o
hash (zip republicado pelo IBGE → falha, salvo `--aceitar-nova-versao`; o hash dos que faltavam foi gravado em 30/12/2026, depois de baixar o zip de novo e conferir que o extrato é idêntico a ele, [revisao6_f3_zips.csv](docs/auditoria/revisao6_f3_zips.csv)); um trimestre novo, sem hash, grava o hash no primeiro download, e sai com código ≠ 0 se algum trimestre falhar; `python -m src.ingestion.manifest verificar`
confere `data/raw` contra o MANIFEST. Os comandos principais:

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate
pip install -r requirements.lock   # versões exatas testadas (requirements.txt traz os mínimos)

# 1. Microdados (baixa do FTP do IBGE; idempotente, retoma de onde parou)
python -m src.ingestion.extrator_pnadc                        # trimestral 2012T1–2026T2 (teto da série publicada; --ate muda)
python -m src.ingestion.extrator_pnadc_visita_anual           # anual, Visita 1
python -m src.ingestion.extrator_pnadc_visita_anual --visita 5 --anos 2020 2021
python -m src.ingestion.baixar_deflator   # mantém o deflator versionado (base 2026T2); --atualizar troca e rebaseia tudo

# 2. Tabelas agregadas (data/processed/*.parquet + _meta.json); ~1h30
python -m src.processing.agregacoes_pnadc
python -m src.processing.analise_causal_cotas
python -m src.processing.agregacoes_habitacao
python -m src.processing.checagem_robustez_hiato

# 3. Gráficos e decks
python -m src.processing.graficos_fase1
python -m src.processing.graficos_arvore
python -m src.processing.graficos_extremos
python -m src.processing.graficos_aprofundamentos
python -m src.processing.graficos_causal_cotas
python -m src.processing.apresentacao_arvore      # docs/Datahub_Racial_Brasil_ARVORE.pptx (só a árvore)
python -m src.processing.apresentacao_final --publicar   # deck publicado docs/Datahub_Racial_Brasil_Fase1.pptx
                                                  # (sem --publicar grava a revisão _v7, sem sobrescrever)
# (apresentacao_fase1 gera um deck antigo, em outro formato; NÃO sobrescreve o publicado à toa)
python -m src.processing.sensibilidade_populacao  # Onda 1: Blocos S e F (sensibilidade P1–P5, composição, heaping)
python -m src.processing.bloco_t                  # Onda 1: Bloco T (T1–T4, PNAD anual)
python -m src.processing.bloco_a                  # Onda 1: Bloco A (A2–A7)
python -m src.processing.bloco_s                  # Onda 1, pendências: S0.3, S1.3, S1.4, S1.5
python -m src.processing.graficos_onda1           # gráficos dos estudos da Onda 1 (docs/img/onda1_*)
python -m src.processing.bloco_b                  # Onda 2: Bloco B (B1–B6)
python -m src.processing.bloco_c                  # Onda 2: Bloco C (C1–C5)
python -m src.processing.graficos_onda2           # gráficos dos estudos da Onda 2 (docs/img/onda2_*)
```

Testes (rodam sem microdados, com dados sintéticos; também no CI a cada push):

```bash
python -m pytest -q
```

Para conferir que uma regeneração não mudou estimativas pontuais:
`python -m src.auditoria.antes_depois --legado <pasta em data/processed/_legado>`.

> Nota: o pipeline de produção lê o extrato trimestral v2 (`data/raw/pnadc_extraido_v2`).
> Reprodução limpa de 1 trimestre (Fase R, 27/11/2026; clone e venv novos, `pip install --no-cache-dir -r
> requirements.lock`): o extrato de 2026T1–T2 sai byte a byte igual (8 de 8 arquivos; hash do MANIFEST) e 72 tabelas
> de `agregacoes_pnadc` batem a 2e-13 com o deflator versionado ([faseR_f2](docs/auditoria/faseR_f2.md)). Baixar o
> deflator hoje traz 2026T3 e rebaseia os preços: o hiato de cada trimestre sobe ~0,16 p.p. (a queda, 0,04); por isso o deflator versionado e o teto 2026T2 do
> extrator são o padrão desde 27/11/2026. NÃO
> VERIFICADO: os 58 trimestres, os scripts de blocos e fichas, gráficos e decks, e outra máquina.

## O que é validado

| Item | Estado | Evidência |
|---|---|---|
| Estimativas pontuais do hiato, Theil, Gini, quantis, topo/base 10% | Conferidas na auditoria Rodada 1 e idênticas após a correção de 12/10/2026. As 15 estatísticas centrais foram recalculadas do microdado por uma segunda implementação independente (Polars, sem o SQL do Hub) e coincidem em todos os 58 trimestres (diferença relativa ≤ 1e-9) | `docs/auditoria/rodada1.md`, `docs/auditoria/antes_depois.md`, [R8.1.6](docs/studies/R8.1.6/ficha.md) |
| Erro-padrão, IC e p-valores das tabelas de hiato | **Corrigidos em 12/10/2026** (linearização com Estrato/UPA). Conferidos contra os 200 pesos replicados do IBGE em 2012T1, 2019T4 e 2026T2: nas médias e razões de médias por raça (P1 e P4) a diferença ficou entre −9% e +5%. Na Fase R, a queda 2012T1→2026T2 (Negra, Preta, Parda) também foi conferida por réplicas: EP 5% a 6% acima do Rao–Wu publicado (Rao–Wu: reamostragem das áreas de amostra dentro de cada estrato). Theil (% entre raças): EP por réplicas de 0,25 a 0,38 p.p., antes sem inferência. Quantis: EP de bootstrap × réplicas fora de ±10% em 3 de 8 casos, e EP zero quando o quantil cai num valor redondo. Regressões: conferidas só na D1, num trimestre (2026T2): o EP por réplicas fica 3,5% acima do linearizado no hiato bruto e 0,7% abaixo no condicional (E8) ([revisao6_f2_m10](docs/auditoria/revisao6_f2_m10_replicados.csv)); Gelbach, Shapley, PPML e as outras regressões (D2, B5, H) não foram conferidos. Tendências (Fase R, F1): as réplicas do IBGE são sorteadas de forma independente a cada trimestre e não medem a covariância entre trimestres; o erro amostral da inclinação foi medido por dois métodos de desenho (Taylor e Rao–Wu conjuntos, razão 0,99 a 1,03) e é 4,2 vezes (2012–2020) e 3,4 vezes (depois de 2021) o EP da série sozinha. IC da queda (3,1 a 17,4): refeito por réplicas do IBGE (EP 2% a 6% abaixo do Rao–Wu); o README cita o mais conservador | `docs/LIMITACOES_E_METODOLOGIA.md`, [R8.1.1](docs/studies/R8.1.1/ficha.md), [faseR_passo3](docs/auditoria/faseR_passo3.md), [faseR_f1](docs/auditoria/faseR_f1.md) |
| Multiplicidade | `significativo_fdr` (Benjamini-Hochberg por família) em toda tabela com p-valor | `src/inference/multiplicidade.py` |
| Funções estatísticas | Testes automatizados, inclusive golden-file da pipeline e guarda contra a fórmula antiga | `tests/`, CI |
| Números citados no texto | Testes conferem que o README e as fichas trazem exatamente os números das tabelas e CSVs versionados; **não recalculam** essas tabelas a partir do microdado (o CI não tem o microdado). O que é recalculado no CI: funções estatísticas com dados sintéticos e o benchmark do HonestDiD. Por número: [docs/PROVENIENCIA_README.md](docs/PROVENIENCIA_README.md) diz, separadamente, quais têm proveniência identificada (ficha, tabela, chave, gerador) e quais algum teste pega; a maioria ainda está pendente, e só uma minoria está reproduzida de ponta a ponta (microdado → tabela → README, num clone limpo na mesma máquina; a contagem está no mesmo arquivo) | `tests/test_readme_faseR.py`, `tests/test_proveniencia_readme.py`, `tests/test_honestdid.py` |
| Critério fixado antes do resultado | **Verificável no git** nas fichas R8, EF, G1, G2, G3, G5 e I1: entraram com a seção de resultados vazia (G2, G3 e G5 não foram rodadas). **Sem essa prova** em F1, F2, F3 (RAIS), R2.1, R2.2, Desvio 80, A, S0, T, IR2, IR3 e IR4: o desenho foi escrito antes, segundo o registro do projeto, mas entrou no mesmo commit do resultado. D8 (síntese) e F (definições) não têm seções 1–9. Cada ficha traz a declaração no cabeçalho | [faseR2_r24](docs/auditoria/faseR2_r24.md), `git log` |
| Desvios do plano | Índice gerado por script, com teste: id, data, decisão do Felipe, fichas que citam e onde está registrado | [docs/DESVIOS.md](docs/DESVIOS.md) |
| Desenhos causais (cotas) | **Não validados**: resultados exploratórios; nenhum teste do Desenho B sobrevive à correção de multiplicidade | `docs/auditoria/rodada1.md` (R2, R3) |
| Decomposição do hiato | Refeita na Onda 3 ([D1](docs/studies/D1/ficha.md)): 8 blocos, Gelbach/Shapley (dois jeitos de dividir o hiato entre blocos de características; o de Shapley não depende da ordem em que os blocos entram), sensibilidade a omitidas; o OB antigo (3 controles) fica só para comparação | R5 da auditoria; D1, D8 |
| Gráficos com IC/asterisco | Regenerados na Fase 8 do Rumo ao 8 (25/11/2026); pontos com n_kish < 30 ou CV acima do limite suprimidos | `docs/auditoria/relatorio_fase8.md` |

## Limitações conhecidas

- **População e renda:** desde a Onda 1 (13/10/2026) a referência é ocupados de **18+** com
  rendimento habitual do **trabalho principal** (`VD4016`) > 0
  ([docs/PLANO_DE_ANALISE.md](docs/PLANO_DE_ANALISE.md), Bloco F); quem tem renda ausente ou imputada entra
  nos limites da queda ([R8.2.8](docs/studies/R8.2.8/ficha.md)).
- PNAD Contínua é corte transversal repetido (com rotação de domicílios), não painel; 58
  trimestres não são 58 evidências independentes.
- Amostra pequena de Indígena e de células finas: a PNAD Contínua não é usada para renda indígena (o Censo 2022 é a
  referência, só por UF). Theil e Gini incluem Amarela (P1); a inclusão soma ~0,1 p.p. ao % entre raças.
- Resíduo de decomposição ≠ discriminação; nenhuma conclusão causal sai das decomposições.
- Origem social só para quem mora com os pais ([H1](docs/studies/H1/ficha.md), [H2](docs/studies/H2/ficha.md));
  qualidade da escola só pelo SAEB ([E3](docs/studies/E3/ficha.md)); território fino só pelos agregados por setor do
  Censo 2022 ([D4.4](docs/studies/D4.4/ficha.md)). A amostra do Censo 2022 (microdados) é usada na
  [I1](docs/studies/I1/ficha.md), na [R8.2.9](docs/studies/R8.2.9/ficha.md) e na [HB2](docs/studies/HB2/ficha.md),
  mas não identifica o setor.
- Detalhes: [docs/LIMITACOES_E_METODOLOGIA.md](docs/LIMITACOES_E_METODOLOGIA.md) e
  [docs/auditoria/](docs/auditoria/).

## Como citar

Cite pelo [CITATION.cff](CITATION.cff) (no GitHub, "Cite this repository") e informe sempre o commit ou a tag usada:
os números mudam entre versões, e vale o do commit citado. Ainda não há release nem DOI; a proposta está em
[docs/PROPOSTA_RELEASE.md](docs/PROPOSTA_RELEASE.md). Exemplo:

> Santana, Felipe. *Datahub de Análise Racial no Brasil (Hub-Racial-Brasil)*. Repositório de
> código e dados derivados, commit `<hash>`. <https://github.com/FelipeSantanaJ/Hub-Racial-Brasil>.

Cite também a fonte dos microdados (IBGE, PNAD Contínua; as demais estão em `data/raw/insumos_externos.csv`). Ao citar
um número, aponte a ficha e a tabela dele e diga se ele ainda aparece como pendente em
[docs/PROVENIENCIA_README.md](docs/PROVENIENCIA_README.md). O que ainda não foi conferido (reprodução por outra pessoa
ou em outra máquina, revisão humana) está em [docs/RESUMO_REVISOR_HUMANO.md](docs/RESUMO_REVISOR_HUMANO.md).

## Licença

Código sob [MIT](LICENSE). Tabelas derivadas, gráficos e textos sob
[CC BY 4.0](LICENSE-DATA.md). Os microdados são do IBGE, não são redistribuídos aqui e seguem os
termos do IBGE.

## Roadmap

**A. Árvore de Análises**

1. ✅ **Etapa 1 — PNAD Contínua**: renda, escolaridade, mercado de trabalho (2012-2026)
2. 🔶 **Etapa 2 — Censo Demográfico 2022**: já usado em análises pontuais (agregados por setor na D4.4; amostra na
   I1, R8.2.9 e HB2). Como etapa completa (recorte abaixo do município, moradia, recorte indígena), planejada para 2027
3. 🔶 **Etapa 3 — Módulos anuais da PNAD Contínua**: já usados em análises pontuais (renda domiciliar e pobreza na T;
   moradia na HB1). Como etapa completa (habitação, trabalho infantil, TIC, outras fontes de renda), planejada para 2027
4. 🔶 **Etapa 4 — Saúde (DataSUS/SIM/SINASC/PNS)**: fichas SA0–SA3 feitas (seção "Saúde, moradia e violência").
   Como etapa completa (natalidade, mortalidade, acesso a serviços), planejada para 2027
5. 🔶 **Etapa 5 — Outras fontes**: SIM para violência (VI0–VI2), RAIS (FR3) e INEP (E3, E6, G1) já usados em
   análises pontuais. Atlas da Violência, INFOPEN, CAGED e TSE: planejados para 2027
6. ⏳ **Etapa 6 — Dashboard**: publicação via Observable Framework — planejada para 2027

**B. Árvore de Conteúdo (Instagram/TikTok)** — *superseded*: adiada para 2027 e gerida fora
deste repositório. `conteudo/` é mantido só como histórico.

Detalhes, prazos e marcos em [docs/PLANO.md](docs/PLANO.md).
