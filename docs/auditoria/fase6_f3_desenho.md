# Fase 6 no README, F3: validação independente dos números de saúde, moradia e violência — desenho

Escrito em 24/12/2026, **antes** de qualquer código de validação e antes de ler o microdado ou o código do Hub que
calcula estes números. Pedido do Felipe: "pode escrever o desenho da F3 da fase 6". Nada abaixo foi executado. O
código só começa depois da aprovação deste desenho e das decisões da seção 9.

## 1. Pergunta e por que agora

Um segundo cálculo, escrito só a partir das fichas e dos arquivos públicos originais, sem o código do Hub, chega aos
números que a seção "Saúde, moradia e violência" do README cita e às mesmas leituras qualitativas que a acompanham?

A própria seção diz que esses números "ainda **não** passaram por reprodução independente". Hoje, cada número das 39
linhas da seção (L166–L204 em `docs/proveniencia/numeros_readme.csv`) tem origem identificada (ficha, tabela, chave,
gerador) e teste que liga a tabela à ficha (F2). Falta um cálculo que não dependa do Hub.

**O que já foi conferido e o que falta.** Os 11 estudos têm uma verificação da própria Fase 6 ("regra 3"):

| Estudo | Verificação existente | Entrada compartilhada com o Hub | O que nunca teve segundo cálculo |
|---|---|---|---|
| SA0, VI0 | `r8_f6_qualidade_verif.py` (DuckDB) | parquets do SIM/SINASC extraídos pelo Hub | a leitura dos `.dbc` e a seleção de colunas |
| SA1, VI1 | `r8_f6_sa1_verif.py`, `r8_f6_vi1_verif.py` (DuckDB) | parquets do SIM; JSON do SIDRA 9606 guardado | leitura dos `.dbc`; consulta ao SIDRA |
| SA2 | `r8_f6_sa2_verif.py` (DuckDB) | parquets `parquet_f6` do SIM/SINASC | leitura dos `.dbc` |
| SA3 | `r8_f6_sa3_verif.py` (DuckDB sobre o `.txt`) | o `.txt` da PNS (lido de outro jeito) | um motor fora do DuckDB |
| HB0 | `r8_f6_hb0_verif.py` (DuckDB) | CSVs do Censo extraídos; parquet da PNADC Visita 1 | leitura dos zips da Visita 1 |
| HB1 | `r8_f6_hb1_verif.py` (DuckDB) | parquet da PNADC Visita 1 do Hub | leitura dos zips da Visita 1 |
| HB2 | `r8_f6_hb2_verif.py` (DuckDB, numpy) | CSVs do Censo extraídos | um motor fora do DuckDB |
| HB3 | `r8_f6_hb3_verif.py` (DuckDB, statsmodels) | os `.txt` da POF | um motor fora do DuckDB e do statsmodels |
| VI2 | `r8_f6_vi2_verif.py` (DuckDB) | parquets do SIM; réplicas salvas pelo principal | leitura dos `.dbc`; as réplicas |

Três limites comuns:
- todas usam o DuckDB;
- foram escritas na mesma fase e pela mesma pessoa que escreveu o principal, já conhecendo os números;
- nos estudos com SIM, SINASC e PNADC, partem do extrato que o próprio Hub montou.

Com esses limites, conferem a conta, mas não a leitura dos arquivos nem o motor.

## 2. Regras de independência

As regras são as mesmas da Fase C da revisão 5 (`docs/auditoria/revisao5_faseC_desenho.md`, §2).

- **Código novo:** um arquivo por bloco (seção 4), rodado como arquivo (`python -I -X utf8`).
  - Não importa nada de `src/` e não usa DuckDB.
  - Bibliotecas: numpy, pandas, pyarrow e scipy.
  - O statsmodels só entra como segundo motor de uma conta que já fiz em numpy, nunca como único caminho.
- **Entrada:** os arquivos públicos originais, com o SHA-256 conferido contra o registro sempre que houver um. Nunca
  os parquets, CSVs extraídos ou réplicas do Hub.
- **Definições:** tiradas das fichas (§3–§5 e §13) e dos dicionários do DATASUS e do IBGE, não do código do Hub.
- **Ambiguidades da ficha:** fixo a minha leitura **antes** de rodar, por bloco, num commit próprio (como a §10.2 da
  Fase C). Não troco uma leitura depois de ver a comparação. Se trocar, a troca e o motivo vão para o relatório, e a
  comparação aparece nas duas leituras.
- **Ordem dos commits:** o código de cada bloco é commitado antes de eu abrir os valores-alvo (as tabelas
  `docs/auditoria/r8_f6_*.csv` e `*.json`) em precisão completa. Até lá, conheço só os números arredondados do
  README.
- **Declaração de contaminação.** Para escrever este desenho, li:
  - a seção do README;
  - as 39 linhas do registro de proveniência;
  - a tabela de dados (§6) de cada uma das 11 fichas;
  - as docstrings dos 9 scripts `*_verif`;
  - o MANIFEST e o `_downloads.csv` do DATASUS (só nomes, tamanhos e SHA).

  **Não li** o código do principal (`r8_f6_*.py`), o corpo dos `*_verif`, `agregacoes_habitacao.py`,
  `ingestion/datasus_f5.py` e `datasus_f6.py`, nem os valores das tabelas-alvo. Conheço os números do README, então
  **não é cego**.
- **Independência de código, não de pessoa.** Quem escreve este segundo cálculo (Claude Code) também executou a Fase 6.
  Isso não substitui o revisor humano nem a reprodução em outra máquina.
- Só dado público. Nenhum pedido de dado restrito.

## 3. Alvos

Os alvos são os números das 39 linhas da seção, comparados com as tabelas de onde saem, em precisão completa, e não
com o texto arredondado. Também confiro se o meu número, arredondado como o README faz, dá o mesmo texto. As frases
qualitativas que dependem de uma conta também são alvos. Nos itens marcados *regra*, o alvo é a leitura pela regra da
ficha, e não só o número.

| # | Estudo | Alvo (linhas do registro) | Tabela de origem |
|---|---|---|---|
| A1 | SA0 | % sem cor em 2022: máximo nos grupos de causa e nos nascidos vivos (2,6), menores de 1 ano (6,1); recorte 15–29 (L166–L168) | `r8_f6_q_regras.csv` |
| A2 | VI0 | % de homicídios sem cor, 2022, Brasil (1,4) (L171) | `r8_f6_q_completude.csv` |
| A3 | SA1 | Causas externas 2022: taxa padronizada 30% maior (27% também por UF); Parda 44%; por UF de 0,54 a 1,66; *regra*: abaixo de 1 em todas as UFs do Sul e do Sudeste e acima em todas as do Nordeste (L172–L174) | `r8_f6_sa1_*.csv` |
| A4 | SA2 | Pré-natal 2024: 7+ consultas 77 × 85, diferença bruta 8,3 e padronizada 4,3, 2015 18; 1º trimestre 83 × 89, padronizada 4,0. RMM 2022–24: Negra 16% e Preta 78% maior; *regra*: Norte e Nordeste abaixo (L175–L180) | `r8_f6_sa2_*.csv` |
| A5 | SA3 | PNS 2019: saúde ruim 7 × 5; plano 19 × 37, ajustada 14; consulta 5,5 → 1,9; *regra*: a diferença da autoavaliação se mantém no ajuste (L181–L184) | `r8_f6_sa3_resultados.csv` |
| A6 | HB0 | Censo: cor ignorada ou imputada < 0,02%; PNADC 2016–2025: máximo < 0,05%; ≈ 1 em 4 domicílios com morador de outro grupo (L169–L170) | `r8_f6_hb0_*.csv` |
| A7 | HB1 | Esgoto adequado 2025 por pessoa: 63 × 77 (L185–L186) | `r8_f6_hb1_antes_depois.csv` |
| A8 | HB2 | Censo, responsável: esgoto 59 × 73; 72% entre áreas e 28% dentro; universo 76–77% entre municípios; próprio 70 × 73; adensado 14 × 7 (L187–L190) | `r8_f6_hb2_*.csv`, `_decisao.json` |
| A9 | HB3 | POF: razão do aluguel estimado 1,8 (PPML) e 66% associada às características (1 − R) (L191–L192) | `r8_f6_hb3_resultados.csv` |
| A10 | VI1 | Homicídio 2022: R_as 2,5, R_asu 2,18 com IC 2,13–2,23; limite com indeterminadas 1,9; sem cor 1,1%; indeterminadas 25%; 15–29: 3,0, 2,6, 2,5, sem cor 1,0%; Parda 2,8, Preta 1,4; intervenção legal 1,75 × 0,53, razão 3,3 (L193–L200) | `r8_f6_vi1_*.csv` |
| A11 | VI2 | 15–29 por escolaridade 2022–24: 2,6, 2,1, 2,2; bruta 3,2; 14% sem escolaridade; taxas 225 → 4,8 e 86 → 2,2; *regra*: a diferença vale nos dois extremos de repartição (L201–L204) | `r8_f6_vi2_*.csv`, `_decisao.json` |

**Incerteza.** O único intervalo que o README cita na seção é o da VI1 (2,13–2,23). Refaço esse intervalo pelo método
da ficha. Os outros EPs das fichas ficam fora (seção 7).

## 4. Blocos de entrada

| Bloco | Estudos | Arquivos originais | Registro de integridade |
|---|---|---|---|
| 1. DATASUS | SA0, VI0, SA1, SA2, VI1 e a parte SIM da VI2 | `.dbc` do SIM 2022, 2023 e 2024; do SINASC 2015, 2022, 2023 e 2024 (só os anos citados no README; a série 2015–2024 fica fora, seção 7) | SHA-256 em `datasus/_downloads.csv` |
| 1b. População | SA1, VI1 | SIDRA 9606 (Censo 2022, cor × sexo × idade × UF) | ver decisão 3 |
| 2. Censo 2022 | HB0, HB2 e a população por instrução da VI2 | 27 zips de microdados (1,09 GB) e 6 zips de agregados por setor | SHA-256 no MANIFEST |
| 3. PNADC Visita 1 | HB0 (2016–2019 e 2022–2025) e HB1 (2025) | zips anuais da Visita 1 (FTP do IBGE) | **sem SHA registrado** (o MANIFEST guarda só a URL); conferência pelo nome versionado do arquivo |
| 4. PNS 2019 | SA3 | `PNS_2019_20220525.zip` e o dicionário | SHA-256 no MANIFEST |
| 5. POF 2017–18 | HB3 | `Dados_20230713.zip` e a documentação | SHA-256 no MANIFEST |

## 5. Tolerâncias (fixadas antes)

| Quantidade | Reproduz | Investigar |
|---|---|---|
| Contagens (óbitos, nascidos vivos, pessoas e domicílios na amostra) | igual | qualquer diferença |
| Proporções, taxas, razões, diferenças e parcelas de decomposição | erro relativo ≤ 1e-6 | acima disso |
| EP e IC analíticos (Poisson ou linearização) | erro relativo ≤ 1e-3 | acima disso |
| Texto do README (meu número arredondado como o README) | mesmo texto | outro texto |
| Leitura por regra (as marcadas *regra* na seção 3) | a mesma | qualquer troca |

A tolerância de 1e-6 vale quando a entrada é o mesmo arquivo. Na PNADC Visita 1, se o arquivo baixado de novo tiver
outra versão no nome, a comparação é apresentada à parte e a diferença vai para o relatório como mudança da fonte, e
não como defeito.

## 6. O que acontece numa divergência

É defeito até prova em contrário, de um lado ou do outro. Registro cada uma com a causa provável: ficha ambígua,
defeito do Hub ou defeito meu.
- **Hub intocado:** nenhum resultado do Hub muda nesta fase.
- **Correção do Hub:** exige um Desvio novo e a sua aprovação.
- **Sem ajuste para bater:** não ajusto o código para "bater".
- **Leitura do código do Hub:** só leio o código de um estudo depois de registrar a divergência, com o seu ok, como no
  Y2 do G1.

## 7. Fora do escopo

- Números que estão só nas fichas, e não no README:
  - EPs e ICs que o README não cita;
  - séries anuais;
  - sensibilidades;
  - âncoras com o TabNet e o SIDRA já feitas na Fase 6.
- A frase de tendência da SA0. Ela diz que **não** se afirma tendência; conferir isso exigiria a série 2015–2024 inteira
  do SIM e do SINASC (20 arquivos), para sustentar uma não afirmação.
- A comparação da VI2 com o EF5 R2 e o EF8 (tabelas da Fase 5, e não arquivo público).
- Qualquer leitura causal: todos os 11 estudos são descritivos ou de associação por regra.
- Mudar o README. A frase "ainda **não** passaram por reprodução independente" é gerada por `readme_fase6.py` e tem
  teste. Ela só muda com a sua aprovação, depois do resultado, e nenhum número publicado muda.

## 8. Saídas

- **Código:** um arquivo por bloco, `src/auditoria/fase6_f3_<bloco>.py`. Cada um grava
  `docs/auditoria/fase6_f3_<bloco>_calculo.csv` (alvo, chave, valor).
- **Comparação:** `src/auditoria/fase6_f3_comparar.py` grava `docs/auditoria/fase6_f3.csv`, item a item (alvo,
  publicado, independente, diferença, tolerância, veredito, nota). O mesmo script gera o relatório
  `docs/auditoria/fase6_f3.md`, com:
  - a declaração de contaminação;
  - as leituras fixadas;
  - cada divergência, com a causa provável;
  - a conferência do texto do README.
- **Teste:** `tests/test_fase6_f3.py` confere o relatório contra o CSV, sem rodar o cálculo (o CI não tem o microdado),
  e confere que os scripts não importam `src`, DuckDB nem statsmodels.
- **Roteiro:** passos novos em `src/reproduzir.py`. Depois regero o grafo, o inventário e os roteiros do revisor, e
  atualizo o ESTADO.

## 9. Decisões que são suas

1. **Leitura dos `.dbc` (bloco 1).** O formato é um DBF comprimido pelo algoritmo "implode" da PKWare.
   - **(A)** Uso do `pyreaddbc` só a descompressão (`.dbc` → `.dbf`), no venv separado `~/.venvs/r8_datasus`, e escrevo
     o meu próprio leitor de DBF. A seleção de colunas e a decodificação dos campos ficam independentes, e só o passo
     de descompressão, que é determinístico, é compartilhado com o Hub.
   - **(B)** Escrevo um descompressor próprio em Python puro. É independente até o byte, mas deve levar horas nos 7
     arquivos (cerca de 1 GB comprimido), e é código novo com risco próprio.
   - **(C)** Uso os parquets do Hub, como os `*_verif`. Não confere a extração.

   Recomendo A, e confiro o número de linhas de cada arquivo contra o `_downloads.csv`.
2. **PNADC Visita 1 (bloco 3).**
   - **(A)** Baixar de novo os 8 zips anuais (HB0 e HB1). O tamanho é conferido no FTP antes de baixar e informado a
     você.
   - **(B)** Baixar só o de 2025: o HB1 é conferido, e o máximo da HB0 na PNADC fica como não conferido.
   - **(C)** Usar o parquet do Hub (não independente).

   Recomendo A. Os arquivos não têm SHA registrado, então a conferência de integridade fica mais fraca que nos outros
   blocos (seção 4).
3. **População do SIDRA 9606 (bloco 1b).** Faço uma consulta nova à API do SIDRA e comparo com o JSON guardado. Se
   forem iguais, uso a minha. Recomendo assim. A alternativa é usar o JSON guardado (não confere a consulta).
4. **Escopo.** Os 11 estudos, como na seção 3 (recomendado), ou só os blocos 1 e 2, que cobrem 8 dos 11 estudos e as
   manchetes de saúde e violência. A POF (HB3) é o bloco mais trabalhoso: decomposição PPML com covariáveis.
5. **Leituras e ordem.** Proponho fixar as leituras de cada bloco, lendo as §3–§5 e §13 das fichas, num commit antes de
   codar esse bloco. A ordem seria:
   1. bloco 1 (o maior, com mais números);
   2. bloco 1b;
   3. bloco 2;
   4. bloco 4;
   5. bloco 5;
   6. bloco 3 (que depende de download).

   Paro ao fim do bloco 1 para você ver a primeira comparação e paro de novo no fim. Se preferir, as leituras de todos
   os blocos podem ser fixadas de uma vez, antes de qualquer código.

## 10. Aprovação e leituras do bloco 1 fixadas antes de rodar (24/12/2026)

Felipe: "aprovado com as recomendações, pode começar pelo bloco do DATASUS". Decisões: 1 (A) `pyreaddbc` só para
descomprimir, leitor de DBF meu; 2 (A) 8 zips da Visita 1, quando chegar o bloco 3; 3 consulta nova ao SIDRA 9606; 4
os 11 estudos; 5 leituras por bloco antes do código, parada ao fim do bloco 1.

O bloco 1 roda junto com o 1b (população), porque as taxas da SA1 e da VI1 precisam do denominador. A VI2 entra aqui só
com o número que depende apenas do SIM (14%); as taxas por escolaridade ficam no bloco 2 (Censo).

Leituras (lidas nas §3–§5 e §13 de SA0, VI0, SA1, SA2, VI1 e VI2 e nas chaves do registro; sem abrir as tabelas-alvo):

1. **Convenções comuns.** Adoto as da §13 da SA0, SA1 e VI1 como estão: ano = caracteres 5–8 de `DTOBITO`/`DTNASC`;
   UF = 2 primeiros dígitos de `CODMUNRES` (fora das 27: só no nacional da completude, excluído das taxas e contado);
   raça = `RACACOR` aparado, 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2, 4}, 3 fora, ignorada ∉ {1,…,5};
   sexo ∈ {1, 2}; idade em anos pelo código `IDADE` (0 se 1º dígito 0–3; −400 se 400–499; 100 + (−500) se 500–599);
   causa pelos 3 primeiros caracteres de `CAUSABAS`.
2. **Leitura dos arquivos.** SHA-256 de cada `.dbc` contra `datasus/_downloads.csv`; descompressão por
   `pyreaddbc.dbc2dbf` no venv `~/.venvs/r8_datasus` (só isso); DBF lido por código meu (cabeçalho, descritores de
   campo, registros de largura fixa, registro apagado `*` fora); número de registros conferido com a coluna `linhas`
   do `_downloads.csv`.
3. **Completude (SA0, VI0).** % ignorada = ignorados ÷ todos os registros do recorte, sem filtro de sexo, idade ou UF.
   Recortes do SIM: todas; < 1 ano; materno (O00–O95, O98–O99, `SEXO` 2, `IDADE` 410–449); os 7 grupos da SA1
   (circulatórias, neoplasias, externas, infecciosas, respiratórias, endócrinas, mal definidas); homicídio (X85–Y09,
   Y35–Y36); homicídio 15–29 (`IDADE` 415–429); Y35; Y10–Y34. SINASC: `RACACORMAE` e `RACACOR`. **L166, 2,6** = máximo,
   no Brasil em 2022, da % ignorada nos 7 grupos de causa e nos dois campos do SINASC (todas e materno ficam ao lado,
   como informação). **6,1** = < 1 ano, 2022. **VI0 1,4** = homicídio, 2022, Brasil.
4. **Exclusão de UF.** Calculada por mim: UF-ano-recorte com mais de 10% ignorado sai do recorte (regra da SA0/VI0).
   Uso a minha lista, não a tabela do Hub; a lista entra no relatório.
5. **População.** Consulta nova à URL do MANIFEST (`t/9606 … c287/93070,…,6653`). Comparo cada valor com o JSON
   guardado; se forem iguais, sigo com a minha; se não, sigo com a minha e relato. 17 grupos de idade, 80+ = soma de
   80–84 a 100+; pesos como na §13 da SA1 (população Total do Brasil por idade × sexo; na R_asu, Total da UF × idade ×
   sexo ÷ Brasil; estrato com população zero numa das raças comparadas sai, pesos renormalizados).
6. **SA1.** Causas externas, 2022: R_as e R_asu Negra ÷ Branca (**30%** e **27%**); R_as Parda ÷ Branca (**44%**). Por UF,
   todas as causas: R_as da UF com os pesos do Brasil; publicável se a UF não sai pela regra do item 4 no recorte
   "todas" e tem pelo menos 20 óbitos em cada raça comparada; **0,54** e **1,66** = mínimo e máximo das publicáveis.
   *Regra:* R_as < 1 em todas as publicáveis do Sul (4) e do Sudeste (3), e > 1 em todas as do Nordeste (2).
7. **SA2.** Como a §13 da SA2. Pré-natal pela raça da mãe, UF-ano fora pelo SINASC "mãe". 2024: % 7+ consultas
   (`CONSULTAS` 4 ÷ 1–4) Negra e Branca (**77**, **85**), bruta (**8,3**) e padronizada por UF × idade da mãe (**4,3**;
   pesos = nascidos vivos de 2024 do estrato, todas as raças); 2015: bruta (**18**). 1º trimestre 2024 (`MESPRENAT`
   01–03 ÷ (`MESPRENAT` 01–09 ou `CONSULTAS` 1)): Negra e Branca (**83**, **89**), padronizada (**4,0**). RMM 2022–24,
   Brasil: Negra ÷ Branca (**16%**) e Preta ÷ Branca (**78%**), UF-ano fora pelo SIM "materno" ou pelo SINASC "mãe".
   *Regra:* RMM Negra ÷ Branca abaixo de 1 (estimativa pontual) no Norte (1) e no Nordeste (2). As diferenças em p.p.
   são p_B − p_N.
8. **VI1.** Como a §13 da VI1, 2022. Homicídio, todas as idades: R_as (**2,5**), R_asu (**2,18**) com IC 95% (Var(TP) =
   Σ w² D ÷ P²; delta do log; Wald) (**2,13**; **2,23**); limite R_asu com os Y10–Y34 somados (**1,9**). 15–29 (grupos
   3–5, pesos restritos a esses grupos): R_as (**3,0**), R_asu (**2,6**), limite (**2,5**). Parda e Preta ÷ Branca, R_as
   (**2,8**; **1,4**): leio pela chave do registro (recorte "homicídio", todas as idades); a frase do README está no
   item de 15–29, então calculo também em 15–29 e relato as duas. Peso da indeterminada no Brasil (**25%**) = Y10–Y34 ÷
   (homicídio + Y10–Y34), todos os registros. Y35 2022–2024: taxa bruta anual média por 100 mil, Negra e Branca
   (**1,75**; **0,53**), razão (**3,3**); UF fora em qualquer dos três anos no recorte Y35 sai.
9. **"Sem cor registrada" na VI1 (1,1% e 1,0%) × VI0 (1,4%).** A VI0 conta todos os registros. Leitura principal da
   VI1: % ignorada no universo das taxas (UF válida, sexo e idade conhecidos, UFs fora excluídas), com Amarela no
   denominador. Calculo também sem o filtro e relato as duas.
10. **VI2, 14%.** % de `ESC` ignorada (∉ {1,…,5}) nos homicídios 15–29 de 2022–2024 somados, Negra e Branca, sexo
    conhecido, UFs fora excluídas (o universo da VI2). Ao lado: todos os registros.
11. **Constantes do texto.** 15, 29, 1 (menores de 1 ano; abaixo de 1; 1º trimestre), 95 (IC 95%) e 100 (por 100 mil) não
    são calculados: o comparador só confere que estão no texto.
12. **Arredondamento.** O meu número, arredondado com as casas que o README usa, tem de dar o mesmo texto.

### 10.1 Bloco 1: resultado (24/12/2026)

35 de 38 itens reproduzem; o texto do README sai igual nos 35 números. Os 3 de fora têm causa achada, todos de universo
que a ficha não escreve: o peso da indeterminada (a VI0 define em todos os registros, e o Hub publica no universo das
taxas da VI1) e a diferença bruta de 7+ consultas em 2015 e 2024 (o Hub tira as mães com `IDADEMAE` 99, como na
padronização). Os dois diagnósticos foram feitos depois da comparação, o segundo com o ok do Felipe para ler o
`parquet_f6`. Relatório: `fase6_f3.md`.

### 10.2 Bloco 2 (Censo 2022): leituras fixadas antes de rodar (24/12/2026)

Felipe: "pode ler o parquet_f6 e depois fixar as leituras do bloco 2". Lidas as §3–§5 e §13 de HB0, HB2 e VI2, as
chaves do registro e os Desvios 57, 58, 62, 65, 66 e 69 no ESTADO, sem abrir tabelas-alvo. Uma espiada no formato dos
zips (cabeçalho e 5 linhas do AC) foi barrada pelo modo automático (regra que nega a leitura de `.zip`); as leituras
abaixo seguem o formato que as fichas registram, e o código confere o formato com `assert`.

1. **Entrada.** 27 zips de microdados e o zip "Características do Domicílio – Parte 2" dos agregados por setor, com
   SHA-256 contra o MANIFEST. CSV com `;`, lido em fluxo do zip (codificação latin-1 se UTF-8 falhar), só as colunas
   usadas. Ligação pessoa–domicílio por `P0100` = `D0100` dentro da UF.
2. **Universo da amostra.** Domicílios particulares permanentes ocupados (`D0130` = 01), peso `D0110`; pessoas com peso
   `P0110`; responsável `P0170` = 01; raça `P0210` (1 Branca, 2 Preta, 3 Amarela, 4 Parda, 5 Indígena, 9 ignorado;
   Negra = 2 + 4); domicílio com responsável de cor ignorada fica fora (contado).
3. **HB2, amostra, Brasil, pela raça do responsável.** I2 = `D0250` ∈ {1, 2} ÷ domicílios com `D0250` preenchido (9 =
   "sem banheiro nem sanitário" conta como não adequado; branco fora). I6 = `D0240` > 2 (número com 2 casas, vírgula ou
   ponto); branco fora. I7 = `D0190` ∈ {1, 2} (próprio); branco fora. Alvos: **59** e **73** (I2), **14** e **7** (I6),
   **70** e **73** (I7), em %.
4. **HB2, entre × dentro (I2).** Células = UF × `D0140` × `D0120`. s_g,c = parcela dos domicílios (pesados) do grupo g
   no denominador de I2 que estão na célula c; p_g,c = I2 na célula; barras = média simples de N e B. Célula com um só
   grupo: p do ausente = p do presente. Δ = p_N − p_B; W = Σ_c s̄_c (p_N,c − p_B,c) ÷ Δ. Alvos: **28** = 100 · W e **72** =
   100 · (1 − W).
5. **HB2, universo (agregados por setor).** Esgoto pela cor do responsável: 8 categorias × 5 raças, `V00341`–`V00380`
   (bloco k em 341 + 5k; dentro do bloco, branca, preta, amarela, parda e indígena). Numerador de I2 = blocos 1 e 2 (rede
   geral ou pluvial; fossa ligada à rede); denominador = soma dos 8 blocos. "X" (sigilo) = 1 numa rodada e 2 na outra
   (Desvio 66 (a)); outro valor não numérico interrompe a conta. Município = 7 primeiros dígitos do código do setor.
   Entre municípios = Σ_m (s_N,m − s_B,m) · p̄_m, com a mesma regra da célula de um só grupo. Alvos: **76** e **77** =
   100 · (entre municípios ÷ Δ), menor e maior das duas rodadas.
6. **HB0, Censo.** % ponderada por `P0110`, entre moradores de domicílios particulares permanentes ocupados, com
   `P0210` = 9 ou `MP0210` = 1. *Regra:* abaixo de **0,02**. Concordância: % dos domicílios (peso `D0110`, responsável com
   cor declarada) em que todos os moradores com cor declarada estão no grupo do responsável (Branca, Negra, Amarela,
   Indígena); a frase "cerca de um em cada quatro" é conferida com 100 − concordância (sem número no README).
7. **VI2, taxas por escolaridade, 15–29, 2022–2024.** Numerador: os homicídios 15–29 do bloco 1 (mesmas convenções e
   UFs), por raça (Negra, Branca) × UF × grupo de 5 anos × `ESC` (L1 = 1–3, L2 = 4, L3 = 5; ignorado = fora de 1–5),
   gravados pelo script do bloco 1 num arquivo intermediário em `data/raw/fase6_f3/` (fora do git). Ignorados repartidos
   na proporção dos conhecidos dentro de raça × UF × grupo de 5 anos, ou de raça × grupo no Brasil se a célula não tiver
   conhecidos; limites com todos em L1 e todos em L3. Denominador: pessoas da amostra (`Pessoas`, todas), `P0180` ∈ {04,
   05, 06}, `P0210` 1 ou 2/4, peso `P0110`, níveis `P0760` 1–2 / 3–5 / 6–7 (fora de 1–7: excluído e contado). Taxa = 10⁵
   · (óbitos ÷ 3) ÷ população. Alvos: razões **2,6**, **2,1**, **2,2**; bruta (todos os óbitos com cor Negra ou Branca ÷
   população 15–29) **3,2**; taxas de L1 e L3, Negra **225** e **4,8**, Branca **86** e **2,2**.
8. **VI2, regra.** Var(ln R) = 1/D_N + 1/D_B + Var(ln P_N − ln P_B), com a variância da população por bootstrap
   **Poisson** (peso de cada domicílio, `P0100`, multiplicado por Poisson(1); 200 réplicas; semente 20261224). É outro
   método que o do Hub (500 reamostragens dentro de UF × situação): o alvo é a classe da regra, não o EP. *Regra:* IC
   inferior > 1 nos três níveis, no principal e nos dois limites; célula com menos de 20 óbitos no principal → "não
   avaliável".
9. **Bloqueio.** Se o modo automático barrar a leitura dos zips pelo script de validação, paro e peço o ok.

**Resultado do bloco 2 (24/12/2026).** 26 de 26 itens reproduzem e o texto do README sai igual nos 19 números
(`fase6_f3.md`); nenhuma segunda leitura. O IC da VI2, com bootstrap de semente própria, ficou a 2e-4 do Hub.

### 10.3 Bloco 4 (PNS 2019): leituras fixadas antes de rodar (24/12/2026)

Felipe: "pode fixar as leituras do bloco 4". Lidas as §3–§5, §9 e §13 da SA3 e as linhas L181–L184 do registro, sem
abrir a tabela-alvo (`r8_f6_sa3_resultados.csv`) nem o código do Hub (`r8_f6_sa3.py`, `r8_f6_sa3_verif.py`,
`variancia`). Só 2019: 2013, as versões com escolaridade e renda e as âncoras do SIDRA não têm número no README (§7).

1. **Entrada.** `PNS_2019_20220525.zip` (microdados, um `.txt` de largura fixa) e `Dicionario_e_input_20220530.zip`
   (um `input_PNS_2019.sas`), com SHA-256 contra o MANIFEST. Posições, larguras e informats lidos do `.sas` por código
   próprio (linhas `@posição VARIÁVEL [$]largura[.decimais]`); informat `w.d` sem ponto no campo → divide por 10^d, como
   o SAS. O código confere com `assert` que cada variável usada está no `.sas` e que o `.txt` é o único membro de dados.
2. **Comuns (§13).** UF `V0001`; estrato `V0024`; UPA `UPA_PNS`; sexo `C006` (1, 2); idade `C008` ≥ 18, faixas 18–29,
   30–39, 40–49, 50–59, 60–69, 70+; raça `C009`: 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2, 4}; 3 e 9 ficam no
   universo e no padrão, fora dos domínios.
3. **A1 (autoavaliação ruim ou muito ruim).** `N001` ∈ {4, 5} ÷ `N001` ∈ {1, …, 5}; universo = morador selecionado
   (`M001` = 1, `V00291` não nulo), 18+; peso `V00291`; `N001` 9 ou vazio fora (contado). Contagem de linhas válidas
   conferida com a §10 da ficha (88.531).
4. **A2 (consultou médico em 12 meses).** `J01101` = 1 ÷ `J01101` ∈ {1, …, 5}; universo = moradores 18+ com `V00281`
   não nulo; peso `V00281`. **A3 (plano de saúde médico).** `I00102` = 1 ÷ `I00102` ∈ {1, 2}; mesmo universo e peso.
   Linhas válidas conferidas com a §10 (207.845).
5. **Proporções e diferenças.** p_g = Σ W y ÷ Σ W no domínio g. Δ_b = p_N − p_B. Δ_p = Σ_s w_s (p_N,s − p_B,s), estratos
   s = faixa × sexo × UF; w_s = soma dos pesos do universo da A (todas as cores, resposta válida) no estrato ÷ total;
   estrato sem N ou sem B sai e os w_s são renormalizados (contado). R = Δ_p ÷ Δ_b.
6. **Incerteza (minha implementação da §13).** z_i = W_i (y_i − p_g,s) ÷ X_g,s (X = soma dos pesos na célula); z de Δ_p
   = Σ_s w_s (z_N,s − z_B,s) com w_s fixos; z de Δ_b com uma célula por raça; z_R = (z_p − R z_b) ÷ Δ_b. Variância do
   total de z pela fórmula de conglomerado com reposição: Σ_h n_h ÷ (n_h − 1) Σ_i (t_hi − t̄_h)², com t_hi = soma de z na
   UPA i do estrato h (todas as linhas do universo entram, z = 0 fora do domínio). Estrato com uma só UPA: contado e,
   se houver algum, paro e registro (a §10 diz que não há; a política do Hub para esse caso não está na ficha). IC 95% =
   ± 1,96 EP; p bilateral de Δ_p ÷ EP; BH nos 3 p (A1–A3); EMD = 2,80 · EP(Δ_b).
7. **Regra (§13).** "sem diferença bruta detectada" se o IC de Δ_b incluir 0; "persiste" se o IC de Δ_p excluir 0,
   q < 0,05 e R ≥ 0,5; "acompanha a composição" se R < 0,5 e o IC de R ficar abaixo de 0,5; senão "indeterminado".
   Comparada a saída de cada A com a do Hub (igual).
8. **Alvos do README.** L181: **7** e **5** (A1, p_N e p_B, %); L182: **19** e **37** (A3, p_N e p_B); L183: **14** (−Δ_p
   de A3, p.p.); L184: **5,5** (−Δ_b de A2) e **1,9** (−Δ_p de A2); o **12** de "12 meses" é constante do texto. Fora do
   README, comparados com a tabela do Hub: p_N, p_B, Δ_b, Δ_p e R das três A (pontual, 1e-6); EP, IC, q e EMD
   (analítico, 1e-3).
9. **Bloqueio.** Como no bloco 2: se o modo automático barrar a leitura dos zips pelo script, paro e peço o ok.

**Resultado do bloco 4 (24/12/2026).** 33 de 33 itens reproduzem, texto do README igual nos 7 números e as 3 saídas
da regra iguais (`fase6_f3.md`); nenhuma segunda leitura.

### 10.4 Bloco 5 (POF 2017–18): leituras fixadas antes de rodar (24/12/2026)

Felipe: "pode fixar as leituras do bloco 5". Lidas as §3–§5, §10 (só as contagens da base) e §13 da HB3 e as linhas
L191–L192 do registro, sem abrir a tabela-alvo (`r8_f6_hb3_resultados.csv`) nem o código do Hub (`r8_f6_hb3.py`,
`r8_f6_hb3_verif.py`, `bloco_integracao.py`). Só a especificação principal (própria já paga): a sensibilidade, o
bootstrap Rao–Wu, as médias descritivas e Indígena não têm número no README (§7).

1. **Entrada.** `Dados_20230713.zip` (`DOMICILIO.txt`, `MORADOR.txt`, `ALUGUEL_ESTIMADO.txt`) e
   `Documentacao_20230713.zip` (dicionário `.xls`), com SHA-256 contra o MANIFEST; se o `Programas_de_Leitura` tiver um
   programa SAS, também conferido. **Diferença da §13:** a §13 tira as larguras do `DOMICILIO.txt` do código da H3.4
   (Hub). Aqui posições e tamanhos saem do dicionário do IBGE (abas de domicílio, morador e aluguel estimado; colunas de
   posição inicial, tamanho, código e decimais, lidas pelo xlrd), e, se houver programa SAS no zip de leitura, as posições
   têm de bater com ele (`assert`). Campo numérico sem ponto e com decimais no dicionário → divide por 10^d.
2. **Chaves.** Domicílio = `COD_UPA` + `NUM_DOM`; unidade de consumo = + `NUM_UC`.
3. **Valor.** Σ `V8000_DEFLA` de `ALUGUEL_ESTIMADO.txt` por domicílio (todas as UCs). População principal: `V0217` = 1
   no registro de domicílio e valor > 0.
4. **Raça.** Pessoa de referência da UC 1 (`MORADOR`, `NUM_UC` = 1 e `V0306` = 1) como a do domicílio; `V0405` 1
   Branca, 2 Preta, 4 Parda (Negra = 2 + 4); 3 Amarela, 5 Indígena e outros códigos fora da decomposição. Contagens
   conferidas com a §10: 57.920 domicílios, 112 com mais de uma UC, 301 com referência Amarela, nenhum sem referência na
   UC 1.
5. **Peso e desenho.** `PESO_FINAL`, `ESTRATO_POF`, `COD_UPA` do registro de domicílio.
6. **X (§13).** Intercepto; água de rede `V0207` = 1; esgoto adequado `V0212` = 1 sobre todos (branco = 0); banheiro
   exclusivo `V02111` ≥ 1; parede `V0202` = 1; cômodos `V0205` e dormitórios `V0206` lineares; dummies de UF ×
   `TIPO_SITUACAO_REG`, com referência = célula com mais domicílios brancos na população (contagem sem peso; empate → a
   menor no código). Célula sem domicílio branco → paro e registro. X faltante → paro.
7. **PPML (média aritmética).** Poisson ponderado nos brancos, Newton–Raphson próprio até variação relativa < 1e-13.
   m_B e m_N = médias ponderadas do valor; m_c = média ponderada de exp(xβ_B) nos negros; G_a = ln(m_B ÷ m_N); **R_a =
   ln(m_c ÷ m_N) ÷ G_a**.
8. **log-OLS (média geométrica).** OLS ponderado de ln(valor) nos brancos (equações normais); G_g = ȳ_B − ȳ_N; **R_g =
   (x̄_N · β_B − ȳ_N) ÷ G_g**.
9. **EP (Taylor, derivação própria).** Função de influência de β: H⁻¹ · w_i x_i (v_i − exp(x_iβ)) no PPML, com H =
   Σ w exp(xβ) x x'; (X'WX)⁻¹ · w_i x_i (y_i − x_iβ) no OLS (só brancos). Médias de domínio: w_i (v_i − m) ÷ W. m_c e
   x̄_N β: termo próprio nos negros mais o gradiente em β vezes a influência de β. Método delta para R e G. Variância
   pela mesma fórmula do bloco 4 (conglomerado com reposição por estrato e UPA, n_h ÷ (n_h − 1)); estrato de UPA
   única → paro e registro. IC = ± 1,96 EP.
10. **Regra (§13).** IC de R abaixo de 0,5 → "a maior parte acompanha as condições e a localização"; acima → "a maior
    parte fica entre domicílios de condições iguais"; se o IC excluir 0,5 mas p_BH (BH nos 2 testes de R = 0,5, PPML e
    log) > 0,05 → "indeterminado". EMD = 2,80 · EP(R).
11. **Alvos do README.** L191: **1,8** = m_B ÷ m_N (o "18" de "2017–18" é constante); L192: **66** = 100 · (1 − R_a). Fora
    do README: m_B, m_N, m_c, G_a, R_a, G_g e R_g (pontual, 1e-6); EP de G_a, R_a, G_g e R_g, EMD e p_BH (analítico,
    1e-3); saída da regra nas duas escalas (igual).
12. **Bloqueio.** Como nos blocos 2 e 4: se o modo automático barrar a leitura dos zips pelo script, paro e peço o ok.
13. **Estrato de UPA única (decidido depois da parada, antes de abrir os alvos; 24/12/2026).** A leitura 9 parou a conta:
    1 dos 575 estratos da população principal tem uma só UPA (9 de 39.104 domicílios). Felipe: "pode usar contribuição
    zero e rodar o bloco 5". O estrato entra com contribuição zero na variância; o número de estratos assim é registrado.
    Se o EP ficar fora da tolerância analítica (1e-3), volto a pedir antes de qualquer segunda leitura.

**Resultado do bloco 5 (24/12/2026).** 22 de 22 itens reproduzem, texto do README igual nos 2 números e as 2 saídas da
regra iguais (`fase6_f3.md`), com o estrato de UPA única com contribuição zero (leitura 13); nenhuma segunda leitura.

### 10.5 Bloco 3 (PNADC Visita 1): leituras fixadas antes de rodar (24/12/2026)

Felipe: "pode fixar as leituras do bloco 3". Lidas as §3–§5 e §13 da HB0 e da HB1, o §14 da HB1 (Desvio 62 (b)), as
linhas L170 e L185–L186 do registro e, no MANIFEST, os `input_*.txt` e dicionários da Visita 1 e o `_resumo_extracao.csv`
(linhas por ano) da extração do Hub, sem abrir as tabelas-alvo (`r8_f6_hb0_pnadc.csv`, `r8_f6_hb1_antes_depois.csv`)
nem o código do Hub (`agregacoes_habitacao.py`, `pnadc_core`, `r8_f6_hb0*.py`, `r8_f6_hb1*.py`, extração da Visita 1).
Decisão 2 (A) da §10: baixar de novo os 8 zips.

1. **Download.** Script próprio lista a pasta `.../Anual/Microdados/Visita/Visita_1/Dados/` do FTP do IBGE (HTTPS),
   escolhe o único `PNADC_<ano>_visita1_<versão>.zip` de cada ano (2016–2019, 2022–2025), informa nome e tamanho antes
   de baixar e grava em `data/raw/fase6_f3/visita1/` (fora do git). Nome, tamanho e SHA-256 de cada zip vão para
   `docs/auditoria/fase6_f3_visita1_downloads.csv` (versionado), que passa a ser o registro de integridade desses
   arquivos (o MANIFEST não tem SHA dos dados da Visita 1).
2. **Versão.** Se a versão no nome do zip de 2019 não for `20250822` (a que a §13 da HB1 registra) ou a do layout que
   casa com ela não estiver no MANIFEST, o ano é comparado à parte, como mudança da fonte (§5). Em 2025 a extração do
   Hub usou o input `20260508` (§13 da HB1); se o FTP tiver outra versão, a comparação de 2025 também sai à parte.
   **Contagem de linhas** de cada ano conferida com o `_resumo_extracao.csv` do Hub (igual).
3. **Leitura.** Largura fixa pelas posições do `input_PNADC_<ano>_visita1_<versão>.txt` do IBGE da mesma versão do zip
   (do disco, com SHA-256 do MANIFEST; se não houver, baixado da pasta `Documentacao` e o SHA vai para o mesmo CSV), lido
   por código próprio (linhas `@posição VARIÁVEL [$]largura[.decimais]`).
4. **HB0, PNADC (L170).** Por ano: % ponderada por `V1032`, entre todas as pessoas da Visita 1, com `V2010` ∉ {1, …, 5}
   ou vazio, no Brasil. **Alvo:** o máximo dos 8 anos, abaixo de **0,05** (o README dá um limite, como o 0,02 do Censo).
   Por UF × ano, o máximo vai como informação. Se o Hub publicar o máximo por UF e não o nacional, isso vira 2ª leitura
   posterior.
5. **HB1, 2025 (L185).** Pessoas da Visita 1 de 2025, cada uma pela própria cor (`V2010` 1 Branca; 2 e 4 Negra), peso
   `V1032`. Esgoto adequado (Desvio 62 (b), universo = todos): `S01012A` ∈ {1, 2} = 1; `S01012A` ∈ {3, …, 7} = 0;
   `S01012A` vazio (não aplicável) com `S01011A` = 0, `S01011B` = 0 ou vazio e `S01011C` ≠ 1 = 0; vazio com banheiro
   ou sanitário declarado = fora (contado). **Alvos:** **63** e **77** (%, sem casa decimal). O "1" de "Visita 1" é
   constante do texto.
6. **HB1, incerteza (fora do README).** EP de p_N, p_B e do hiato por linearização própria (estrato `Estrato`, UPA
   `UPA`; mesma fórmula do bloco 4; estrato de UPA única com contribuição zero e contado, como a leitura 13 do bloco 5),
   comparados com a tolerância analítica se a tabela do Hub os tiver.
7. **Bloqueio.** Se o download falhar (rede, proxy) ou o modo automático barrar o download ou a leitura dos zips pelo
   script, paro e peço o ok.
8. **Correção da leitura 3 (24/12/2026, depois de listar o FTP e antes de ler qualquer dado).** A data no nome do zip
   não é a do layout: o IBGE regravou os zips (`20250822` em 2016–2019 e 2022–2023; `20251119` em 2024; `20260923` em
   2025) e mantém um único `input_PNADC_<ano>_visita1_<data>.txt` por ano na pasta `Documentacao`. Uso esse input do ano
   (do disco, se o nome for o mesmo; senão, baixado e registrado no CSV). A leitura 2 segue: 2019 é `20250822`, como na
   §13 da HB1; 2025 é `20260923`, diferente do input `20260508` da extração do Hub, e vai à parte.

**Resultado do bloco 3 (24/12/2026).** 13 de 13 itens reproduzem e o texto do README sai igual nos 3 números (0,05; 63;
77); linhas dos 8 anos iguais às da extração do Hub; 2025 é outra versão da fonte (`20260923` × input `20260508`) e os
números saem iguais; nenhuma segunda leitura. Com isso, todos os blocos do desenho estão feitos (`fase6_f3.md`).
