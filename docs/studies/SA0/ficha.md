# Ficha de pesquisa — `SA0` · Qualidade do campo raça nas fontes de saúde (SIM, SINASC, PNS)

| Campo | Valor |
|---|---|
| ID no plano | `SA0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de qualquer leitura de microdado na Fase 6 (20/11/2026). A completude do SIM
> (todas as causas e 15–29) e do SINASC (raça da mãe, mães 15–19) já foi medida na Fase 5 (`r8_f5_qualidade_raca.md`,
> f09b3e0); aqui ela é estendida aos recortes de SA1–SA3. Nenhuma taxa por raça é calculada nesta ficha.

## 1. Pergunta

Em que recortes (fonte × ano × UF × grupo de causa ou de idade) o campo cor/raça do SIM, do SINASC e da PNS é completo o
bastante para SA1–SA3, e a melhora do preenchimento no tempo pode, sozinha, produzir tendência nas razões por raça?

## 2. Tipo

`D` (qualidade de dado). Não mede diferença entre grupos; decide o que entra e o que fica "Bloqueado (por dado)".

## 3. Estimando

- **Completude:** % de registros com cor/raça ignorada ou em branco (`RACACOR` ∉ {1,…,5}) por fonte × ano × UF de
  residência, nos recortes:
  - SIM: todas as causas; óbitos < 1 ano; óbitos maternos (`CAUSABAS` O00–O95, O98–O99, mulheres 10–49); por grupo de
    causa de SA1 (ver SA1 §3).
  - SINASC: raça da mãe (`RACACORMAE`) e raça do recém-nascido (`RACACOR`), todos os nascidos vivos.
  - PNS 2013 e 2019: cor/raça do morador selecionado [variável a confirmar no dicionário, provavelmente `C009`],
    % ignorado ponderado.
- **Mudança no tempo:** variação 2015 → 2024 da % ignorada (p.p.), nacional e por UF.
- **Limite de tendência espúria:** para a razão Negra ÷ Branca de óbitos (contagem), o intervalo entre as duas
  alocações extremas dos ignorados (todos para Negra; todos para Branca), por ano. Só contagens, sem denominador.

## 4. População

SIM: óbitos de residentes no Brasil (UF de residência), 2015–2024. SINASC: nascidos vivos de mães residentes, 2015–2024.
PNS: moradores selecionados, 2013 e 2019.

## 5. Método

- **Regras (pré-fixadas, iguais às do EF5 Passo 0 para manter a coerência):**
  - UF-ano-recorte com **> 10%** ignorado sai das taxas por UF daquele recorte (lista publicada).
  - Se **> 1/3 das UFs** saírem num ano-recorte, o resultado nacional daquele ano-recorte fica "não avaliável por
    qualidade do campo raça".
  - Recorte nacional com **> 10%** ignorado: o estudo correspondente (SA1, SA2, SA3) fica "Bloqueado (por dado)" nesse
    recorte.
  - **Tendência espúria possível** se, na série 2015–2024, o sinal da variação da razão de contagens Negra ÷ Branca
    trocar entre as duas alocações extremas dos ignorados; **robusta à completude** se não trocar.
  - PNS: % ignorado ponderado > 1% → a ficha SA3 relata limites com os ignorados alocados aos dois extremos.
- **Família de testes:** nenhuma (descritivo).
- **Supressão:** não se aplica (só completude).
- **Verificação independente:** ≥ 5 números (completude nacional de 2022 em cada recorte do SIM e do SINASC) recalculados
  em DuckDB SQL direto dos parquets, separado do script pandas; tolerância 1e-9. Os números de 2015–2024 que coincidem
  com a Fase 5 (todas as causas, 15–29, mães 15–19) têm de reproduzir `r8_f5_qualidade_raca_*.csv` (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `RACACOR`, `CAUSABAS`, `IDADE`, `SEXO`, `CODMUNRES`, `DTOBITO` | 2015–2024 | `data/raw/externos/datasus/sim/parquet` | público |
| SINASC | `RACACORMAE`, `RACACOR`, `CODMUNRES`, `DTNASC` | 2015–2024 | `data/raw/externos/datasus/sinasc/parquet` | público |
| PNS | cor/raça [a confirmar], peso, estrato, UPA | 2013, 2019 | FTP `ftp.ibge.gov.br/PNS/` (Desvio 55; baixar, MANIFEST) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | O campo é utilizável em todos os recortes | nenhum recorte nacional > 10%; ≤ 1/3 das UFs fora |
| H2 | Há recortes inutilizáveis (ex.: óbitos infantis, raça do RN) | algum recorte nacional > 10% ou > 1/3 das UFs fora |
| H3 | A melhora do preenchimento pode criar tendência | troca de sinal entre as alocações extremas |

## 8. O que refutaria

H1 é refutada por qualquer recorte nacional > 10% ou > 1/3 das UFs fora; H3 é refutada se nenhuma série trocar de sinal
entre as alocações extremas. As duas saídas são possíveis com as regras acima.

## 9. Armadilhas

- Ignorado ≠ erro de classificação: um campo completo pode estar errado (raça atribuída por terceiros no óbito, pela
  equipe no RN). A completude é condição necessária, não suficiente.
- Óbitos infantis: a raça da criança é declarada por terceiros e pode seguir a da mãe ou a do médico [HIPÓTESE].
- `RACACOR` do recém-nascido no SINASC [a confirmar desde que ano é preenchido].
- Mudança no tempo pode ser de UF específica (ex.: UF 23 acima de 10% no SINASC em 2015–2023, Fase 5).

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "O campo raça do SIM/SINASC é confiável" (completude não mede acerto).
- Qualquer taxa ou razão por raça a partir desta ficha.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma completude nova por raça calculada; vistos: colunas dos parquets `parquet_f6`, contagem de `CAUSABAS` B34*/U* no SIM 2022 sem raça — covid = `B342`, 65.764; nenhum U*; dicionários da PNS). **Comuns:** ano = `substr(DTOBITO/DTNASC, 5, 4)`; UF = 2 primeiros dígitos de `CODMUNRES` (como na Fase 5); **ignorado** = valor aparado ∉ {1,…,5} (inclui '9' e vazio; a Fase 5 usou ∈ {'', '9'} — se houver outro código, a diferença é relatada); UF fora das 27 válidas conta só no nacional. **SIM, recortes:** todas; < 1 ano (`IDADE` 1º dígito 0–3); materno (`CAUSABAS` O00–O95 ou O98–O99, `SEXO` 2, `IDADE` 410–449); grupos da SA1 pelos 3 primeiros caracteres: circulatórias I00–I99, neoplasias C00–D48, externas V01–Y98, infecciosas A00–B99 (contém covid `B342`), respiratórias J00–J99, endócrinas E00–E90, mal definidas R00–R99. **SINASC:** `RACACORMAE` e `RACACOR` (RN), todos os nascidos vivos. **Regras de UF:** > 10% na UF-ano-recorte; > 1/3 = mais de 9 das 27 UFs. **Tendência espúria:** razão de contagens N ÷ B, N = Preta + Parda (2, 4), B = Branca (1); extremos (N + I) ÷ B e N ÷ (B + I), I = ignorados; "variação" = **inclinação de MQO da razão no ano, 2015–2024** (principal); pontas 2024 − 2015 e MQO sem 2020–21 como sensibilidade; "troca de sinal" = os dois extremos com inclinações de sinais opostos; o mesmo para SINASC (mãe e RN, razão de nascidos). **PNS:** microdado de largura fixa lido pelas posições do `input_PNS_<ano>.sas`; cor/raça = `C009` (1 Branca, 2 Preta, 3 Amarela, 4 Parda, 5 Indígena, 9 Ignorado); morador selecionado = `M001` = 1 (entrevista realizada) com `V00291` não nulo, peso `V00291`; todos os moradores com peso `V00281` (ao lado); ignorado = `C009` ∉ {1,…,5}. **Verificação:** completude nacional 2022 de cada recorte SIM/SINASC (11 números) em DuckDB SQL escrito à parte (1e-9); "todas" e "15–29" do SIM e "todas"/"mãe 15–19" do SINASC reproduzem `r8_f5_qualidade_raca_{sim,sinasc}.csv` (1e-9); PNS 2019 % ignorado ponderado recalculado com leitor independente (pandas `read_fwf` × fatiamento de bytes, 1e-9). |

## 14. Decisões do Felipe

_(só com o que ele disser)_
