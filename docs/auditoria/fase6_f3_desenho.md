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
