# Revisão 6, Fase B: verificação por amostra

*24/12/2026. Branch `revisao6/diagnostico`. Os scripts estão em `src/auditoria/revisao6_*.py` e não importam nada de
`src/`.*

## 1. Critério de inclusão e sorteio (escrito antes de ver a permutação)

**Moldura.** São os 434 números de `docs/proveniencia/numeros_readme.csv` (coluna `numeros`), um por posição. Anos e
marcadores já ficaram fora no próprio registro.

**Sorteio.** A moldura inteira é embaralhada com `random.Random(20261224).shuffle`, em
`src/auditoria/revisao6_amostra.py`. A permutação é lida em ordem e cada número é aceito ou recusado pelo critério
abaixo, até completar 15 aceitos. Toda recusa fica registrada na seção 2, com o motivo.

**Entra** um número que seja um **resultado estatístico tirado dos dados**: estimativa, limite de IC, razão,
proporção, diferença, contagem de pessoas ou óbitos, correlação ou percentil.

**Sai:**
1. **Números sobre o repositório:** imagens, slides, passos, testes, GB, versão do Python, número de trimestres com
   hash.
2. **Definições e entradas fixadas pelo autor:**
   - idades e faixas etárias;
   - cortes como P10, P90, "10% mais ricos", "50%", "95%", "80% de chance";
   - cenários de entrada, como "5% imputado", "troca de 3 p.p." e "0 a 3 p.p.";
   - limiares de critério, como 0,6;
   - linhas de pobreza e valores de corte em R$ quando são escolha (US$ 8,30, R$ 50 mil, meio salário mínimo);
   - códigos, como CINE 0912;
   - número de simulações ou de réplicas;
   - número de Onda ou de fase.
3. **Contagens de objetos do método:** quantidade de estudos, de UFs ("27 UFs"), de grupos ("3 ou 4 grupos"), de
   especificações e de percentis ("5 dos 6").
4. **Números que repetem outro da mesma linha** só por formato, como "~66%" e "60%" derivados de 65,7. O número
   repetido sai; o primeiro vale.

**Caso de dúvida.** Um valor em R$ que o texto apresenta como resultado entra, por exemplo "R$ 3.000 é a renda
mediana" ou "R$ 766". O mesmo valor usado como corte sai.

**Recálculo.** Cada número aceito é recalculado da fonte mais próxima do microdado que existir no repositório: primeiro
`data/raw` (microdado ou extrato) e, se não houver, a tabela de origem em `data/processed` ou `docs/auditoria`. A seção 3
registra o nível usado. Recalcular da tabela de origem só confere o passo tabela → README. Isso fica dito por número.

## 2. Amostra sorteada

Saída de `.venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_amostra.py 45` (posição na permutação; id#posição
na linha do registro). Foram lidas 23 posições: 15 entraram e 8 saíram.

| Ordem | id#pos | Número | README | Decisão |
|---|---|---|---|---|
| 1 | L049#0 | 2,9 | 197 | **N1**: queda do hiato na PNADC entre formais, 2019T4→2022T4 (FR3) |
| 2 | L141#5 | 0,25 | 615 | **N2**: EP por réplicas do Theil (% entre raças), o menor dos 4 trimestres |
| 3 | L109#2 | 48 | 375 | **N3**: mediana do hiato no setor público, 2012–2026 |
| 4 | L067#1 | 7 | 229 | **N4**: diferença entre a % associada em log e em PPML (D1) |
| 5 | L032#0 | 17,5 | 162 | **N5**: aumento médio do hiato entre mulheres ao passar de P1 para P4 (S1) |
| 6 | L162#0 | 25 | 299 | sai: idade (25–29 anos), regra 2 |
| 7 | L163#3 | 1,35 | 328 | **N6**: razão Branca ÷ Negra dos bens duráveis sem veículos, POF (R8.3.6) |
| 8 | L148#0 | 58 | 632 | sai: número de trimestres, regra 3 |
| 9 | L050#0 | 2,4 | 198 | **N7**: alta do hiato na RAIS, 2019→2022 (FR3) |
| 10 | L196#0 | 25 | 493 | **N8**: % de intenção indeterminada em homicídio + indeterminada, 2022 (VI1) |
| 11 | L162#1 | 29 | 299 | sai: idade, regra 2 |
| 12 | L044#1 | 75 | 185 | **N9**: hiato de ~75% no fim de 2020 (2020T4) (B1) |
| 13 | L062#0 | 8 | 220 | **N10**: % de domésticas entre as brancas ocupadas com renda (C5) |
| 14 | L066#0 | 16 | 228 | **N11**: parte não associada em E8, em % da renda média (D1, PPML) |
| 15 | L093#0 | 5 | 339 | sai: número da Onda, regra 2 |
| 16 | L141#9 | 8 | 615 | sai: "3 de 8 casos" é contagem de casos, regra 3 |
| 17 | L079#2 | 15,4 | 267 | **N12**: diferença de superior completo aos 25–29 anos, 2012 (E1) |
| 18 | L079#3 | 18,5 | 267 | **N13**: idem, 2025T3–2026T2 (E1) |
| 19 | L118#0 | 10 | 391 | sai: corte "10% mais pobres", regra 2 |
| 20 | L161#3 | 17 | 296 | sai: idade (15–17 anos), regra 2 |
| 21 | L139#0 | 58 | 608 | sai: número de trimestres, regra 1 |
| 22 | L008#0 | 74,2 | 88 | **N14**: hiato em 2012T1 (R8.2.0) |
| 23 | L056#1 | 2,4 | 206 | **N15**: limite superior do IC do coeficiente do desemprego, P4 (B5) |

Sete dos 15 (N3, N5, N9, N10, N12, N13, N15) estão "pendentes" no registro de proveniência, isto é, sem tabela
apontada. Dois (N2 e N3) não têm ficha própria: a leitura sai do README e do documento de auditoria que ele cita.

## 3. Leitura de cada número e tolerância (escrita antes de rodar)

A leitura sai só da ficha ou, quando não há ficha, do texto citado.

**Convenções comuns (fichas F, S1 e R8.2.0).**
- Hiato H = 100 × (M_B/M_N − 1), com M a média ponderada por `V1028`. Negra = Preta + Parda (`V2010` 2 e 4); Branca =
  `V2010` 1.
- P1 = ocupados (`VD4002` = 1) de 18 anos ou mais (`V2009`) com `VD4016` > 0.
- Renda real = `VD4016` × deflator habitual do IBGE por UF e trimestre, a preços de 2026T2. A fonte é a planilha
  oficial em `data/raw/pnadc_extraido/_tmp/deflatores/deflator_PNADC_2026_trimestral_040506.xls`, lida por script.
  Como o deflator varia por UF, ele muda a razão mesmo dentro de um trimestre.

**Tolerância geral.**
- O número **reproduz** se o meu valor, arredondado como o README arredonda, dá o número publicado.
- Em "cerca de" ou "~", aceito até meia unidade da casa publicada.
- Se o meu valor cair a menos de 1% de uma fronteira de arredondamento, comparo também com o valor não arredondado
  da ficha, quando ela o traz.
- Uma diferença fora da tolerância é investigada até achar a causa, ou até eu declarar que não a achei.

| N | Número | Fonte do recálculo | Leitura (universo; peso; recorte; arredondamento) | Tolerância |
|---|---|---|---|---|
| N1 | 2,9 | extrato PNADC v2 (`data/raw`) | FR3 §3: H com `VD4016` **nominal**, entre ocupados de 18+ com `VD4009` ∈ {01, 03, 05, 07}; exijo `VD4016` > 0 (suposição minha: a ficha não diz, e uma razão de médias com zeros não seria a da série); peso `V1028`; Δ = H(2019T4) − H(2022T4); 1 casa | arredonda a 2,9 |
| N2 | 0,25 | extrato PNADC v2 + pesos replicados (`data/raw`) | Sem ficha; leitura de `faseR_passo3.md` (§3 e cabeçalho): Theil T com parcela entre os grupos {Branca, Negra, Indígena, Amarela}, P1, renda real; EP = √(Σ_r (θ_r − θ)² / (R−1)), com R = 200 réplicas (`V1028001`–`200`), centrado no ponto; trimestres 2012T1, 2019T4, 2025T2 e 2026T2. O README cita o menor dos quatro (0,25, empatado em 2012T1 e 2026T2); 2 casas, em p.p. | o menor EP dos 4 arredonda a 0,25 |
| N3 | 48 | extrato PNADC v2 | Sem ficha; leitura só do README:375: hiato Branca × Negra entre ocupados do **setor público**, P1, renda real, por trimestre (58 trimestres), e a mediana dos 58. Setor público = `VD4009` ∈ {05 empregado público com carteira, 06 sem carteira, 07 militar ou estatutário} (suposição minha); inteiro | a mediana arredonda a 48 |
| N4 | 7 | extrato PNADC v2 | D1 §3 e §10B. Janela 2025T3–2026T2 (4 trimestres empilhados, cada um com seu `V1028`), P1, Branca × Negra; Indígena entra como dummy à parte; Amarela e Ignorado ficam fora; quem não tem horas sai. E0 = só raça. E8 = E0 + faixas de idade (18–24, 25–29, …, 60–64, 65+), sexo, `VD3004`, UF, `V1022`, `V1023`, ln `V4039`, `VD4009`, `VD4012`, `VD4011` e `VD4010` (todas categóricas, menos ln horas). % associada = 100 × (1 − β_E8/β_E0), com β = −(coeficiente de Negra). Log-OLS em ln da renda real; PPML = Poisson ponderado na renda real. O número é % log − % PPML (77,9 − 70,6 = 7,3), dito "cerca de 7". A ficha não diz se há efeito fixo de trimestre: rodo sem ele (principal) e com ele (sensibilidade) | diferença em [6,5; 7,5] |
| N5 | 17,5 | extrato PNADC v2 | S1 §3–4: mulheres de 18+. P4 = todas as mulheres de 18+, com renda = `VD4016` real se ocupada com `VD4016` > 0, e 0 nos outros casos. P1 como acima. Δ_q = H_P4 − H_P1 em cada trimestre; o número é a média simples dos 58 Δ_q; 1 casa | arredonda a 17,5 |
| N6 | 1,35 | zips da POF 2017–18 (`data/raw/externos/pof_2017_18`) e a tabela de correspondência da ficha (`r8_f3_pof_correspondencia.csv`), usada como **insumo**: é uma escolha registrada antes de rodar, não um resultado | R8.3.6 §3–5 e §14. Preço de cada bem = mediana ponderada (`PESO_FINAL`) de `V8000_DEFLA` das aquisições como novo dos códigos correspondentes, nos quadros 15–18 de `DESPESA_COLETIVA`; `V8000` = 9999999,99 sai. Valor da UC = Σ `V9005` × preço, **sem** automóvel, motocicleta e bicicleta (regra literal). Por pessoa = valor da UC ÷ moradores da UC. Média por raça (`V0405`: Branca 1; Negra 2 e 4) com `PESO_FINAL`, entre todos os moradores; razão; 2 casas | arredonda a 1,35 |
| N7 | 2,4 | RAIS 2019 e 2022 (`data/raw/externos/rais`, parquet extraído dos .7z oficiais) | FR3 §3–4: vínculos ativos em 31/12, idade ≥ 18, remuneração de dezembro nominal > 0, raça Branca, Preta ou Parda; média simples por vínculo; H_RAIS(2022) − H_RAIS(2019); 1 casa | arredonda a 2,4 |
| N8 | 25 | SIM 2022 (`data/raw/externos/datasus/sim`) | VI0 §3 e VI1 §10: óbitos de residentes no Brasil em 2022. Homicídio = `CAUSABAS` X85–Y09, Y35–Y36; indeterminada = Y10–Y34. % = indeterminada ÷ (homicídio + indeterminada), sem recorte de raça. A VI1 publica 24,9; inteiro | arredonda a 25 (e a 24,9 com 1 casa) |
| N9 | 75 | extrato PNADC v2 | B1 §11 (adendo): H de P1 em 2020T4, renda real; "~75%" | \|H − 75\| ≤ 0,5 |
| N10 | 8 | extrato PNADC v2 | C5 §3 e §10: mulheres de 18+ em P1, Branca, 2026T2; % com `VD4009` ∈ {03, 04}; peso `V1028`. A ficha publica 7,9; inteiro | arredonda a 8 (e a 7,9 com 1 casa) |
| N11 | 16 | extrato PNADC v2 | D1 §10B: exp(β_E8 PPML) − 1, janela 2025T3–2026T2, mesma especificação do N4. A ficha publica 16,2%; o README diz "cerca de 16%" | arredonda a 16 |
| N12 | 15,4 | extrato PNADC v2 | E1 §3–4 e §10: todas as pessoas de 25–29 anos (não só P1); % com `VD3004` = 7; peso `V1028`, com os 4 trimestres de 2012 empilhados; Branca − Negra, em p.p.; 1 casa | arredonda a 15,4 |
| N13 | 18,5 | idem | idem, janela 2025T3–2026T2 | arredonda a 18,5 |
| N14 | 74,2 | extrato PNADC v2 | R8.2.0 §3: H de P1 em 2012T1, renda real. A ficha dá 74,245; 1 casa | arredonda a 74,2 |
| N15 | 2,4 | extrato PNADC v2 (58 trimestres) | B5 §3 e §10 (T3). OLS de H_P4 (todos os adultos de 18+, Branca × Negra, renda real) em t + desocupação + dummy de pandemia + dummies de trimestre. Desocupação = desocupados ÷ força de trabalho, 14+, peso `V1028`. EP de desenho por linearização conjunta entre trimestres: a influência de H_P4 e da desocupação de cada trimestre é somada por Estrato × UPA ao longo de toda a série, o que inclui o erro na desocupação. IC = c ± 1,96 EP; o número é o limite superior (publicado: 2,39). Ambiguidade: a ficha não diz quais trimestres a dummy "2020–21" cobre; uso 2020T1–2021T4 e, como sensibilidade, 2020T2–2021T4 | o limite superior arredonda a 2,4; como checagem, meu EP ÷ EP publicado (0,41) fica em [0,9; 1,1] |

**Classificação final.**
- **Reproduz:** dentro da tolerância.
- **Diverge com causa achada:** a diferença tem explicação verificada (leitura diferente da ficha, insumo diferente
  ou erro de um dos lados).
- **Diverge sem causa:** a diferença não foi explicada.

## 4. Resultados

Rodado em 24/12/2026 com os scripts abaixo (commit `aad4669`). Os valores não arredondados estão nos JSON de cada
script, em `docs/auditoria/revisao6_*.json`.

| Script | Números | Fonte lida |
|---|---|---|
| `src/auditoria/revisao6_pnadc.py` | N1, N2, N3, N5, N9, N10, N12–N15 | extrato v2 (58 trimestres), pesos replicados, planilha do deflator do IBGE |
| `src/auditoria/revisao6_d1.py` | N4, N11 | extrato v2, janela 2025T3–2026T2 (875.899 pessoas; nenhuma sai por covariável faltante) |
| `src/auditoria/revisao6_pof.py` | N6 | `.txt` da POF dentro do zip oficial, com as larguras do programa de leitura do IBGE |
| `src/auditoria/revisao6_rais.py` | N7 | `.7z` oficiais do PDET, descompactados em fluxo (os parquet derivados pelo Hub não foram usados) |
| `src/auditoria/revisao6_sim.py` | N8 | `DOBR2022.dbc` oficial, no venv com pyreaddbc (o parquet derivado pelo Hub não foi usado) |

| N | Publicado | Recalculado | Nível da fonte | Resultado |
|---|---|---|---|---|
| N1 | 2,9 | 2,904 (48,196 − 45,293; a ficha publica 48,2 e 45,3) | microdado | **reproduz** |
| N2 | 0,25 | 0,248 (2026T2; 2012T1: 0,251; 2019T4: 0,378; 2025T2: 0,258, os 4 iguais aos de `faseR_passo3.md`) | microdado + réplicas do IBGE | **reproduz** |
| N3 | 48 | 48,12 (mínimo 41,7 e máximo 58,5; o README diz "de 42% a 59%") | microdado | **reproduz** (com a minha definição de setor público, que o texto não fixa) |
| N4 | 7 | 7,31 (77,91 − 70,61; com efeito fixo de trimestre, 7,31) | microdado | **reproduz** |
| N5 | 17,5 | 17,545 (mínimo 11,39 e máximo 28,72; a ficha dá 11,4 a 28,7) | microdado | **reproduz** |
| N6 | 1,35 | 1,348 (R$ 5.860 × R$ 4.346, iguais à ficha; os 29 preços e as contagens de aquisições idênticos aos da correspondência) | microdado + tabela de correspondência da ficha | **reproduz** |
| N7 | 2,4 | 2,366 (47,160 − 44,794; % sem raça 29,1 e 33,4, contra "29% a 33%") | microdado | **reproduz** |
| N8 | 25 | 25,08 (todas as mortes); 24,89 só com idade e sexo conhecidos, que é o 24,9 da VI1 | microdado | **reproduz** |
| N9 | 75 | 75,23 | microdado | **reproduz** |
| N10 | 8 | 7,89 (negras: 14,32, contra os 14,3 da ficha) | microdado | **reproduz** |
| N11 | 16 | 16,22 (com efeito fixo de trimestre, 16,23) | microdado | **reproduz** |
| N12 | 15,4 | 15,44 (23,08 − 7,64) | microdado | **reproduz** |
| N13 | 18,5 | 18,50 (34,80 − 16,31) | microdado | **reproduz** |
| N14 | 74,2 | 74,2450 (a ficha dá 74,245) | microdado | **reproduz** |
| N15 | 2,4 | 2,388 (c = 1,584; EP de desenho 0,411, contra 0,41 publicado; 54.172 UPAs, nenhum estrato com UPA única) | microdado | **reproduz** com a minha leitura da dummy (2020T1–2021T4); com 2020T2–2021T4, o limite seria 2,50 e não reproduziria |

**Resumo: 15 de 15 reproduzem dentro da tolerância fixada antes; 0 divergem.** Em 14 dos 15 o recálculo partiu do
microdado público. No N6, a tabela de correspondência entre códigos é da ficha; os preços e as médias foram refeitos
dos `.txt`.

### O que a verificação acrescenta ao diagnóstico

1. **Os números saem do microdado com a leitura das fichas.** Isso vale também para os 7 que o registro de
   proveniência marca como "pendentes" (N3, N5, N9, N10, N12, N13, N15). Para estes, o problema do M4 é de registro,
   não de valor.
2. **Duas leituras dependeram de escolhas que a ficha não fixa:**
   - **N3:** não há ficha nem definição escrita de "setor público"; acertei com `VD4009` 05–07, mas um terceiro teria
     de adivinhar (reforça o M2).
   - **N15:** a ficha B5 não diz quais trimestres a dummy de pandemia cobre. A leitura natural (2020–2021 inteiros)
     reproduz; começar em 2020T2 muda o limite publicado de 2,4 para 2,5. Novo achado menor para a Fase C.
3. **Uma colinearidade exata na especificação E8 da D1** (domésticas em `VD4009` = atividade "serviços domésticos" em
   `VD4010`) exige tirar uma coluna. Não muda o coeficiente de raça, mas a ficha não a menciona. Quem refizer com um
   Poisson sem esse cuidado pode não ter convergência (foi o que aconteceu aqui na primeira tentativa).
4. **O achado m4 da Fase A tem causa.** O 1,4% (VI0) e o 1,1% (VI1) de homicídios sem cor diferem pelo universo:
   1,44% entre todos os homicídios de 2022 e 1,09% entre os que têm idade e sexo conhecidos. Os dois estão certos.
   O problema é o README não dizer a diferença.

### Limites desta verificação

- **Não foram conferidos:** IC e EP, exceto em N2 e N15; números de saúde de outras fichas; números de texto
  derivados por arredondamento duplo.
- **Amostra:** 15 números de 434 dão uma estimativa grosseira. Com 15 de 15 iguais, a proporção de números certos entre
  os elegíveis fica acima de cerca de 80% (IC 95% unilateral de Clopper–Pearson: 0,82).
- **Independência:** a verificação é independente de código (nenhum import de `src/`, outras rotas de leitura para RAIS
  e SIM), mas não de pessoa nem de ferramenta. Foi feita pelo mesmo tipo de agente que escreveu o Hub, lendo as mesmas
  fichas. Um erro de leitura que esteja na própria ficha passaria pelos dois.
