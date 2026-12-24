# Revisão 5, Fase C (item 16): validação independente do G1 e da EF7 — desenho

Escrito em 24/12/2026, **antes** de qualquer código de validação e antes de ler o microdado ou o código do Hub que
calcula estes números. Pedido do Felipe: "aprovado, pode escrever o desenho da Fase C". Nada abaixo foi executado.
O código só começa depois da aprovação deste desenho e das decisões da seção 9.

## 1. Pergunta e por que estes dois estudos

Um segundo cálculo, escrito só a partir das fichas e dos arquivos públicos originais, sem o código do Hub, chega aos
números que o G1 e a EF7 publicam e às mesmas decisões das regras fixadas antes?

- **G1** é o único desenho causal do Hub (Lei de Cotas). A manchete é a saída C da regra C3 (R8.4.1): o conjunto vai de
  −19 a +25 p.p. e não se afirma efeito.
- **EF7** liga a trilha educacional ao hiato de renda (47% acompanha a instrução, 53% fica dentro do nível; o ingresso
  no superior é o elo de maior peso).

**O que já foi conferido e o que falta.** Os dois têm verificações. Elas partem dos mesmos dados de entrada que o Hub
monta:

| Estudo | Verificação existente | Entrada compartilhada com o Hub | O que nunca teve segundo cálculo |
|---|---|---|---|
| G1 | `r8_f4_verif.csv` (statsmodels; 162 itens) e `faseR_g1_boot.py` (FWL, CR1, bootstrap com outra semente) | o painel instituição × ano de `bloco_g.painel_g1` (docstring do `faseR_g1_boot`) | a montagem do painel: leitura do INEP, seleção das instituições, tratadas e controles, Y1/Y1b/Y1c/Y2/Y3 |
| EF7 | `r8_f5_ef7_verif.csv` (61 itens: SQL × GLM × numpy) | o extrato v2 da PNADC, a população P1 do Hub e o mesmo deflator | os contrafactuais C1–C3 (elo a elo), o Shapley dos 4 elos, o IC da razão da trilha |

A validação proposta ataca exatamente a última coluna.

## 2. Regras de independência

- **Código novo,** dois arquivos (`src/auditoria/revisao5_faseC_g1.py` e `src/auditoria/revisao5_faseC_ef7.py`), rodados
  como arquivo (`python -I -X utf8`), **sem importar nada de `src/`** e sem DuckDB. Bibliotecas: numpy, pandas, pyarrow,
  scipy. O statsmodels só entra como segundo motor de uma conta que já fiz em numpy, nunca como único caminho.
- **Definições** tiradas das fichas (G1 §3–5 e R8.4.1 §3–5; EF7 §3–5) e dos dicionários do INEP e do IBGE, não do
  código do Hub.
- **Ambiguidades da ficha:** listo as que achar (seção 3.3 e 4.3) e fixo a minha leitura **antes** de rodar,
  num commit próprio. Não troco uma leitura depois de ver a comparação. Se trocar, a troca e o motivo vão para o
  relatório e a comparação é apresentada nas duas leituras.
- **Declaração de contaminação.** Para escrever este desenho, li a ficha G1 (§1–10) e partes da R8.4.1, a docstring de
  `faseR_g1_boot.py`, a ficha EF7 (§3–6), os itens de `r8_f5_ef7_verif.csv` e os valores de `r8_f4_g1_decisao.json` e
  `r8_f5_ef7_decisao.json`. **Não li** `bloco_g.py`, `r8_f4_g1.py`, `r8_f5_ef7.py`, `populacao.py`,
  `ingestion/externos_educacao.py` nem o extrator da PNADC. Conheço os números publicados: **não é cego**.
- **Independência de código, não de pessoa.** Quem escreve este segundo cálculo (Claude Code) também executou os
  estudos no Rumo ao 8. Isso não substitui o revisor humano (`docs/ROTEIRO_REVISOR.md`) nem a reprodução em outra
  máquina (`docs/ROTEIRO_OUTRA_MAQUINA.md`).
- Só dado público. Nenhum pedido de dado restrito.

## 3. G1

### 3.1 Entrada

Os zips originais do Censo da Educação Superior, 2009–2023 (`data/raw/externos/inep/microdados_censo_da_educacao_superior_<ano>.zip`), com o
SHA-256 conferido contra o `data/raw/MANIFEST.md` **antes** de abrir. Leio o arquivo de cursos de cada zip pelo
dicionário que vem no próprio zip; o layout e os nomes de coluna mudam entre anos, e o mapeamento por ano fica numa
tabela escrita antes de rodar. **Não** uso os parquets de `data/raw/externos/parquet/`, que são saída da ingestão do Hub.

### 3.2 Alvos

Números de comparação lidos só na etapa de comparação, depois de o meu código rodar.

| # | Alvo | Publicado (fonte) |
|---|---|---|
| G1-1 | Painel: instituições no painel balanceado, federais, tratadas, controles e federais fora por reserva própria | 157, 92, 73, 40, 19 (G1 §4) e 113 no desenho (G1 §10) |
| G1-2 | Médias de Y1, Y1b, Y1c, Y2 e Y3 por grupo (tratada × controle) e ano, 2009–2023, ponderadas | `data/processed/g1_series_grupos.parquet` |
| G1-3 | δ_k do event study (base 2012) e θ = média dos δ em 2016–2019 menos a média em 2009–2011, para Y1b e Y1c | θ_Y1b −3,4 e θ_Y1c +14,6 (`r8_f4_g1_decisao.json`, `principal`) |
| G1-4 | Identidade θ_Y1b − θ_Y1c = θ_Y3 | ≤ 1e-9 (R8.4.1 §3) |
| G1-5 | EP CR1 por instituição, limites do C3 e saída | −19,1 e +24,9; saída C (`principal`: `li_Y1b`, `ls_Y1c`, `saida`) |
| G1-6 | EMD de Y1, Y1c e Y1b na janela 2016–2019 | 9, 15 e 22 p.p. (`faseR_g1_boot.csv`) |
| G1-7 | Bootstrap por instituição (999 reamostragens, estratificado, semente minha) e EP = max(CR1, bootstrap) | `faseR_g1_boot.csv` |
| G1-8 | As outras 5 combinações de base e janela do C3 (média 2009–2011 e 2012 × 2013–15, 2016–19, 2020–23) | `outras_bases_e_janelas` |

### 3.3 Ambiguidades que preciso fixar antes de rodar (leitura proposta)

1. "≥ 30 ingressantes em todos os anos" (G1 §4): uso o total de ingressantes (`QT_ING`) dos cursos presenciais de
   graduação, não só os de cor declarada.
2. "Sem reserva étnica": `QT_ING_RVETNICO` < 5% do `QT_ING` em **cada** ano de 2009 a 2012, com o ano faltante contando
   como falha.
3. Peso: `QT_ING` da instituição em 2012, fixo em todos os anos.
4. Regra de amostra (< 30 declarados → ausente): vale para Y1. Para Y1b, Y1c e Y3, que usam todos os ingressantes no
   denominador, a célula fica.
5. Instituição que muda de `CO_IES` (desmembramento): não emendo códigos. Ela sai do painel balanceado, como a ficha
   prevê na §9.

Se o G1-1 não reproduzir a contagem de instituições, paro e comparo a lista de `CO_IES` antes de seguir. Uma diferença
no painel invalida a comparação dos alvos seguintes.

## 4. EF7

### 4.1 Entrada (decisão da seção 9, item 1)

- **Opção A (recomendada):** baixo de novo, do FTP do IBGE, os 8 zips trimestrais das duas janelas (2016T1–T4 e
  2025T3–2026T2), com o dicionário e o input do SAS que vêm com eles, e leio o arquivo de largura fixa com código meu.
  O nome de cada zip é conferido contra `data/raw/pnadc_zips.csv` e, onde houver, o SHA-256. Um zip republicado pelo
  IBGE é achado: registro e comparo também no extrato do Hub. O deflator entra do arquivo versionado (é insumo, não
  código), declarado.
- **Opção B:** leio o extrato v2 do Hub (`data/raw/pnadc_extraido_v2`), como o item 8 fez. É independente do
  processamento, mas não da extração.

### 4.2 Alvos (janela 2025T3–2026T2; 2016 repete só os alvos EF7-1 a EF7-4)

| # | Alvo | Publicado (fonte) |
|---|---|---|
| EF7-1 | Hiato observado h(C0), PPML (razão de médias − 1) e log | 67,6% e 0,446 (`r8_f5_ef7_decisao.json`, Negra) |
| EF7-2 | h(C4): negros com a distribuição de instrução dos brancos dentro de faixas de idade de 5 anos (DFL) | 35,9% |
| EF7-3 | Razão da trilha R = [h(C0) − h(C4)] ÷ h(C0), IC por Rao–Wu (200 réplicas) e classe pela regra | 0,469 (IC 0,455–0,484): "a maior parte fica dentro do nível" |
| EF7-4 | C1, C2, C3 sequenciais e Shapley dos 4 elos (24 ordens); elo de maior parcela e IC da diferença para o segundo | τ3 16,1 e τ1 9,4 (diferença 6,7); elo identificado τ3 |
| EF7-5 | Hiato por nível de `VD3004`, nas duas escalas; P90 no superior completo; % de sobrequalificação | `r8_f5_ef7_niveis.csv`, `_quantis.csv`, `_sobrequalificacao.csv` |
| EF7-6 | Mesma leitura em 2016: "cerca de metade" e o encolhimento da parte associada ao fundamental | `r8_f5_ef7_decisao.json`, 2016 |

### 4.3 Ambiguidades que preciso fixar antes de rodar (leitura proposta)

1. P1 = `VD4002` = 1 (ocupado) e `VD4016` > 0, com `V2009` de 25 a 64. Raça por `V2010`: 1 Branca; 2 Preta e 4 Parda =
   Negra.
2. Janela = os 4 trimestres empilhados, com o peso `V1028` de cada trimestre sem reescala, e renda real pelo deflator
   habitual do trimestre (a preços de 2026T2).
3. Os elos τ1–τ4 sobre os 7 níveis de `VD3004`: τ1 = ter o fundamental completo; τ2 = médio completo entre quem tem
   fundamental; τ3 = ingressar no superior (superior incompleto ou completo) entre quem tem médio; τ4 = superior
   completo entre quem ingressou. Os níveis abaixo do fundamental completo ficam com a distribuição observada dos
   negros até o C4.
4. Faixas de idade: 25–29, …, 60–64. Célula sem brancos ou sem negros: registro e mantenho a regra de supressão da
   ficha (n_kish ≥ 30, CV ≤ 30%).
5. Rao–Wu: reamostro UPAs dentro do estrato, com m = n − 1 e semente minha. Estrato com uma UPA: fica fixo e eu
   registro.

## 5. Tolerâncias (fixadas antes)

| Quantidade | Reproduz | Investigar |
|---|---|---|
| Contagens (instituições, células) | igual | qualquer diferença |
| Médias, proporções, δ_k, θ, hiatos, h(C_k), contribuições | erro relativo ≤ 1e-6 | acima disso |
| EP CR1 (G1) e EP por linearização | erro relativo ≤ 1e-3 | acima disso |
| EP e IC por bootstrap ou Rao–Wu (outra semente) | dentro de ±10% do EP publicado | fora disso |
| Classe ou saída de uma regra (C3; trilha; elo) | a mesma | qualquer troca |

O ±10% vem do erro de Monte Carlo do EP estimado. Com 200 réplicas, o desvio-padrão relativo do EP é ≈ 1/√(2·199) ≈
5%, e 10% é cerca de dois desvios. Com 999 réplicas, ≈ 2%. Uma regra cuja decisão mude dentro dessa faixa é achado
("decisão sensível à semente"), não reprovação.

## 6. O que acontece numa divergência

É defeito até prova em contrário, de um lado ou do outro. Registro com a causa provável: ficha ambígua, defeito do Hub
ou defeito meu. **Nenhum resultado do Hub é alterado nesta fase.** Correção do Hub exige um Desvio novo e a sua
aprovação. Não ajusto o código para "bater".

## 7. Fora do escopo

- G1: Callaway–Sant'Anna (R8.4.4, já com segundo cálculo em statsmodels), HonestDiD (R8.4.5), dose-resposta (R8.4.6),
  sensibilidades (a)–(d) da §4 (R8.4.7) e retrodesign. As sensibilidades entram só se você pedir (seção 9, item 3).
- EF7: decomposição por Preta e Parda separadas, quantis além do P90 do superior completo, Shapley de 2016.
- Qualquer leitura causal: a EF7 é descritiva por regra e o G1 não identifica o efeito.

## 8. Saídas

- Código: os dois arquivos da seção 2.
- Comparação item a item: `docs/auditoria/revisao5_faseC.csv` (alvo, publicado, independente, diferença, tolerância,
  veredito, nota).
- Relatório `docs/auditoria/revisao5_faseC.md`, gerado pelo código, com a declaração de contaminação, as leituras
  fixadas na seção 3.3 e 4.3, e cada divergência com a causa provável.
- Teste que confere o relatório contra o CSV, sem rodar o cálculo (o CI não tem o microdado).
- Se G1 ou EF7 reproduzirem, o inventário de documentos passa a contá-los como "validado por implementação
  independente". O README só muda com aprovação sua, e nenhum número publicado muda.

## 9. Decisões que são suas

1. **Entrada da EF7:** opção A (baixar de novo os 8 zips da PNAD, ~1,7 GB; independente também da extração) ou B
   (extrato do Hub, como no item 8). Recomendo A.
2. **Incerteza:** incluir os EPs por reamostragem (G1-7, IC da EF7-3 e EF7-4) ou só os pontos e o CR1. Com eles, a
   rodada fica mais longa. Sem eles, a decisão da regra da EF7 (que depende do IC) não é conferida. Recomendo incluir.
3. **Sensibilidades do G1** (a)–(d): fora (recomendado; a R8.4.7 já as tem) ou dentro.
4. **Leituras propostas** nas seções 3.3 e 4.3: aprovar como estão ou corrigir antes de eu rodar.
5. **Ordem:** G1 primeiro (entrada menor, 15 zips com ~220 MB, todos com SHA-256 no MANIFEST; uma diferença no painel aparece cedo),
   depois EF7.

## 10. Aprovação e leituras fixadas antes de rodar (24/12/2026)

Felipe, 24/12/2026: "aprovado, pode seguir com as recomendações, começando pelo G1". Valem, portanto: EF7 pela opção A
(baixar de novo), com reamostragem, sem as sensibilidades (a)–(d) do G1, com as leituras das seções 3.3 e 4.3 e com o
G1 primeiro.

Conferido antes de qualquer conta: os 15 zips do INEP batem com o SHA-256 do MANIFEST, e o arquivo
`MICRODADOS_CADASTRO_CURSOS_<ano>.CSV` tem as mesmas colunas da §6 do G1 em todos os anos (latin-1, separador `;`).

Leituras do G1 que a ficha não fixa, decididas aqui, antes de ver qualquer resultado:

6. Denominador de Y1b, Y1c e Y3: `QT_ING`. A diferença entre `QT_ING` e a soma das 6 categorias de cor é registrada
   na saída, sem trocar o denominador.
7. Y1: denominador = Branca + Preta + Parda + Amarela + Indígena. Y2: `QT_ING_PROCESCPUBLICA` ÷ (pública + privada),
   ausente se a soma for 0.
8. Categoria da instituição: a do ano de 2012. Instituição com categoria diferente em outro ano fica e é listada.
9. CR1 "completo": fator G/(G−1)·(n−1)/(n−k), com k contando os efeitos fixos (como a regressão com dummies).
10. EP do bootstrap: desvio-padrão das 999 réplicas, estratificado por grupo (tratada × controle), com semente
    20261224. O IC percentil sai ao lado. EP usado = maior entre CR1 e bootstrap. IC = θ ± 1,96 × EP.
11. EMD = (z₀,₉₇₅ + z₀,₈₀) × EP usado de θ_pre na janela 2016–2019.
12. Séries por grupo e ano (G1-2): média ponderada pelo peso fixo de 2012 (leitura principal) e razão de somas
    (segunda leitura, fixada agora). As duas são comparadas.

### 10.1 G1: resultado e causa do Y2 (24/12/2026)

Com ok do Felipe ("confirmo ambos", 24/12/2026), li o trecho do Hub que monta o Y2 depois de registrar a divergência.
Causas: regra de ≥ 30 informados que a ficha não escreve, e δ_2009 do Y2 (não estimável) tratado como 0 no segundo
cálculo (defeito meu, corrigido). Detalhe em [revisao5_faseC.md](revisao5_faseC.md).

### 10.2 EF7: leituras fixadas antes de rodar (24/12/2026)

Entrada pela opção A: os 8 zips (2016T1–T4; 2025T3–2026T2), `Dicionario_e_input_20221031.zip` e `Deflatores.zip`
baixados do FTP do IBGE em 24/12/2026 para `data/raw/faseC_pnadc/` (fora do git). Os nomes batem com
`data/raw/pnadc_zips.csv`; o SHA-256 é conferido pelo script onde o CSV tem um. O layout de largura fixa vem do
`input_PNADC_trimestral.txt` desse zip; o script confere ano, trimestre e tamanho da linha.

13. **Correção da seção 4.3, item 3 (vale a ficha).** O elo k troca a probabilidade de passar do nó k **e** a
    distribuição dentro do trecho que para no nó k: τ1 junto com a divisão 1 × 2 de `VD3004` entre quem não tem o
    fundamental completo; τ2 junto com 3 × 4; τ3 e τ4 não têm divisão. Assim o C4 é a distribuição completa dos
    brancos, como a §3 da ficha define. A frase anterior ("os níveis abaixo do fundamental completo ficam com a
    distribuição dos negros até o C4") contradiz a ficha e não é usada.
14. **Deflator:** coluna `Habitual` do `deflator_PNADC_2026_trimestral_070809.xls`; trimestre 1 = "01-02-03", …,
    4 = "10-11-12"; renda real = `VD4016` × Hab(ano, trimestre, UF) ÷ Hab(2026, 2, UF). Vale para as duas janelas.
15. **Rao–Wu:** a UPA é a unidade nos 4 trimestres da janela (mesmo código, mesma UPA); estrato = `Estrato`;
    m_h = n_h − 1; peso da réplica = `V1028` × n_h ÷ (n_h − 1) × vezes sorteada; 200 réplicas, semente 20261224;
    EP = desvio-padrão das réplicas; IC = ponto ± 1,96 × EP (percentil ao lado). Os pesos DFL são reestimados em cada
    réplica. Elo identificado: IC da diferença entre o maior e o segundo exclui 0.
16. **Hiato por nível:** PPML = 100 × (M_B ÷ M_N − 1); log = média de ln(renda) dos brancos − dos negros; mesmos
    pesos; renda real.
17. **Quantis:** quantil ponderado pela inversa da distribuição acumulada (menor renda com peso acumulado ≥ p);
    razão = 100 × (Q_B ÷ Q_N − 1).
18. **Sobrequalificação (D2.4):** entre os de superior completo em P1, % com `VD4011` de 04 a 09, por raça.
19. **Faixa × nível sem negros e com brancos:** não dá para reponderar; a massa dos brancos ali fica fora do suporte,
    é registrada e a faixa é renormalizada nos níveis com negros.
