# Ficha de pesquisa — `SA0` · Qualidade do campo raça nas fontes de saúde (SIM, SINASC, PNS)

| Campo | Valor |
|---|---|
| ID no plano | `SA0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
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
  - PNS 2013 e 2019: cor/raça do morador selecionado [`C009`, fixado na §13],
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
| PNS | cor/raça (`C009`; §13), peso, estrato, UPA | 2013, 2019 | FTP `ftp.ibge.gov.br/PNS/` (Desvio 55; baixar, MANIFEST) | público |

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
- `RACACOR` do recém-nascido no SINASC [preenchido em todos os anos do disco, 2015–2024, conferido em 19/12/2026; antes de 2015 não conferido].
- Mudança no tempo pode ser de UF específica (ex.: UF 23 acima de 10% no SINASC em 2015–2023, Fase 5).

## 10. Resultados

<!-- r8f6:sa0:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_qualidade.py`; leituras da §13 fixadas em f3306d5). Só completude e
contagens; nenhuma taxa por raça. Códigos de cor fora de {1–5, '', '9'}: nenhum (o critério "∉ 1–5" coincide com o da
Fase 5).

**Completude por recorte** (Brasil; UF = residência; regra: UF > 10% sai; > 9 das 27 UFs fora → nacional "não avaliável"):

| Fonte · recorte | % ign. 2015 | % ign. 2022 | % ign. 2024 | máx. UFs > 10% num ano | UFs > 10% em 2022 | anos fora (> 10% nacional ou > 9 UFs) |
|---|---|---|---|---|---|---|
| SIM · todas | 4,50 | 1,87 | 1,33 | 2 | ES | nenhum |
| SIM · <1 ano | 9,39 | 6,08 | 5,48 | 12 | AC, RR, AP, TO, MA, PI, RN, PB, BA, ES, GO, DF | 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022 |
| SIM · materno | 3,57 | 1,68 | 0,75 | 3 | AC, RR, ES | nenhum |
| SIM · circulatorias | 3,92 | 1,68 | 1,18 | 2 | ES | nenhum |
| SIM · neoplasias | 4,08 | 1,78 | 1,24 | 3 | ES | nenhum |
| SIM · externas | 4,47 | 1,43 | 1,13 | 1 | — | nenhum |
| SIM · infecciosas | 4,63 | 2,06 | 1,35 | 4 | ES | nenhum |
| SIM · respiratorias | 4,39 | 1,83 | 1,25 | 4 | ES | nenhum |
| SIM · endocrinas | 4,58 | 1,87 | 1,43 | 4 | ES | nenhum |
| SIM · mal definidas | 6,98 | 2,35 | 1,78 | 3 | ES | nenhum |
| SINASC · mae | 5,13 | 2,60 | 1,91 | 4 | CE | nenhum |
| SINASC · recem-nascido | 4,45 | 2,20 | 1,50 | 4 | CE | nenhum |

- **Óbitos < 1 ano:** nacional entre 5,48% e 9,39% ignorado, mas
  12 UFs acima de 10% em 2022 → **nacional "não avaliável por qualidade do campo raça"
  em 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022**; 2023 (9 UFs, no limite de 1/3) e 2024
  (8) passam. [VERIFICADO]
- Nenhum recorte nacional passa de 10% em ano algum (maior: 9,39%).
- A completude melhora em todos os recortes de 2015 a 2024 (ver colunas).

**Tendência espúria** (razão de contagens Negra ÷ Branca com os ignorados todos num grupo ou noutro; só contagens):

| Série (razão de contagens N ÷ B) | inclinação observada/ano | ign. → Negra | ign. → Branca | troca (MQO) | troca (pontas) | troca (sem 2020–21) | classe (MQO, principal) |
|---|---|---|---|---|---|---|---|
| SIM · 15-29 | 0,0056 | −0,0045 | 0,0245 | sim | não | sim | tendência espúria possível |
| SIM · <1 ano | 0,0255 | 0,0179 | 0,0286 | não | não | não | robusta à completude |
| SIM · circulatorias | 0,0140 | 0,0088 | 0,0175 | não | não | não | robusta à completude |
| SIM · endocrinas | 0,0028 | −0,0043 | 0,0087 | sim | sim | sim | tendência espúria possível |
| SIM · externas | −0,0060 | −0,0145 | 0,0063 | sim | sim | sim | tendência espúria possível |
| SIM · infecciosas | −0,0189 | −0,0273 | −0,0101 | não | sim | não | robusta à completude |
| SIM · mal definidas | 0,0021 | −0,0107 | 0,0150 | sim | sim | sim | tendência espúria possível |
| SIM · materno | 0,0140 | 0,0057 | 0,0279 | não | sim | não | robusta à completude |
| SIM · neoplasias | 0,0141 | 0,0090 | 0,0168 | não | não | não | robusta à completude |
| SIM · respiratorias | 0,0162 | 0,0108 | 0,0189 | não | não | não | robusta à completude |
| SIM · todas | 0,0071 | 0,0008 | 0,0118 | não | não | não | robusta à completude |
| SINASC · mae | 0,0333 | 0,0241 | 0,0440 | não | não | não | robusta à completude |
| SINASC · mae 15-19 | 0,0776 | 0,0665 | 0,0934 | não | não | não | robusta à completude |
| SINASC · recem-nascido | 0,0331 | 0,0244 | 0,0439 | não | não | não | robusta à completude |

**PNS** (`C009`; morador selecionado com peso `V00291`; todos os moradores com `V00281`):

| PNS | universo | registros | ignorados | % ignorado ponderado |
|---|---|---|---|---|
| 2013 | morador selecionado | 60.202 | 3 | 0,0024 |
| 2013 | todos os moradores | 205.546 | 5 | 0,0018 |
| 2019 | morador selecionado | 90.846 | 10 | 0,0087 |
| 2019 | todos os moradores | 279.382 | 24 | 0,0068 |

Nenhuma edição passa de 1% → a SA3 não precisa de limites por ignorado.

**Hipóteses (§7–8):** H1 (campo utilizável em todos os recortes) **refutada**
(óbitos < 1 ano); H2 **não refutada** no mesmo recorte; H3 (melhora do preenchimento pode criar tendência) **não refutada**
em 4 séries: 15-29, endocrinas, externas, mal definidas; refutada nas demais (SIM · <1 ano, SIM · circulatorias, SIM · infecciosas, SIM · materno, SIM · neoplasias, SIM · respiratorias, SIM · todas, SINASC · mae, SINASC · mae 15-19, SINASC · recem-nascido). Homicídio, Y35 e
intenção indeterminada estão na VI0. [VERIFICADO]

**Consequências para as outras fichas** (pela regra, não por escolha): SA2 mortalidade infantil por raça, Brasil, 2022 →
"não avaliável por qualidade do campo raça"; 2023–2024 avaliáveis, com as UFs > 10% fora. SA1 e VI1: as séries por grupo
de causa marcadas "tendência espúria possível" não podem ter tendência afirmada sem os dois extremos.

Verificação independente (`r8_f6_verif_qualidade.csv`): **16 de 16** dentro da tolerância (maior diferença 3.2e-16). Completude "todas"/"15–29" do SIM e "todas"/"mãe 15–19" do SINASC reproduz
`r8_f5_qualidade_raca_*.csv` (4 × 280 células, diferença ≤ 1e-14).
<!-- r8f6:sa0:fim -->

## 11. Afirmações permitidas

<!-- r8f6:sa0:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "Em 2022, o SIM e o SINASC tinham no máximo 2,6% de registros sem cor nos grupos de causa e nos nascidos
   vivos; nos óbitos de menores de 1 ano, 6,1%." (dizer "completude", nunca "confiável")
2. "Nos óbitos de menores de 1 ano, mais de um terço das UFs teve mais de 10% de óbitos sem cor até 2022; por isso a
   mortalidade infantil por raça não é avaliada no nível nacional nesses anos."
3. "A tendência da razão de óbitos entre negros e brancos por causas externas, mal definidas, endócrinas e entre 15 e
   29 anos pode ser efeito da melhora do preenchimento; não se afirma tendência nessas séries."
4. "Na PNS, a cor ficou sem resposta em menos de 0,01% dos entrevistados."
<!-- r8f6:sa0:s11:fim -->

## 12. Afirmações proibidas

- "O campo raça do SIM/SINASC é confiável" (completude não mede acerto).
- Qualquer taxa ou razão por raça a partir desta ficha.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma completude nova por raça calculada; vistos: colunas dos parquets `parquet_f6`, contagem de `CAUSABAS` B34*/U* no SIM 2022 sem raça — covid = `B342`, 65.764; nenhum U*; dicionários da PNS). **Comuns:** ano = `substr(DTOBITO/DTNASC, 5, 4)`; UF = 2 primeiros dígitos de `CODMUNRES` (como na Fase 5); **ignorado** = valor aparado ∉ {1,…,5} (inclui '9' e vazio; a Fase 5 usou ∈ {'', '9'} — se houver outro código, a diferença é relatada); UF fora das 27 válidas conta só no nacional. **SIM, recortes:** todas; < 1 ano (`IDADE` 1º dígito 0–3); materno (`CAUSABAS` O00–O95 ou O98–O99, `SEXO` 2, `IDADE` 410–449); grupos da SA1 pelos 3 primeiros caracteres: circulatórias I00–I99, neoplasias C00–D48, externas V01–Y98, infecciosas A00–B99 (contém covid `B342`), respiratórias J00–J99, endócrinas E00–E90, mal definidas R00–R99. **SINASC:** `RACACORMAE` e `RACACOR` (RN), todos os nascidos vivos. **Regras de UF:** > 10% na UF-ano-recorte; > 1/3 = mais de 9 das 27 UFs. **Tendência espúria:** razão de contagens N ÷ B, N = Preta + Parda (2, 4), B = Branca (1); extremos (N + I) ÷ B e N ÷ (B + I), I = ignorados; "variação" = **inclinação de MQO da razão no ano, 2015–2024** (principal); pontas 2024 − 2015 e MQO sem 2020–21 como sensibilidade; "troca de sinal" = os dois extremos com inclinações de sinais opostos; o mesmo para SINASC (mãe e RN, razão de nascidos). **PNS:** microdado de largura fixa lido pelas posições do `input_PNS_<ano>.sas`; cor/raça = `C009` (1 Branca, 2 Preta, 3 Amarela, 4 Parda, 5 Indígena, 9 Ignorado); morador selecionado = `M001` = 1 (entrevista realizada) com `V00291` não nulo, peso `V00291`; todos os moradores com peso `V00281` (ao lado); ignorado = `C009` ∉ {1,…,5}. **Verificação:** completude nacional 2022 de cada recorte SIM/SINASC (11 números) em DuckDB SQL escrito à parte (1e-9); "todas" e "15–29" do SIM e "todas"/"mãe 15–19" do SINASC reproduzem `r8_f5_qualidade_raca_{sim,sinasc}.csv` (1e-9); PNS 2019 % ignorado ponderado recalculado com leitor independente (pandas `read_fwf` × fatiamento de bytes, 1e-9). |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): `C009` já fixado na §13; `RACACOR` do SINASC conferido no disco (preenchido em 2015–2024) |

## 14. Decisões do Felipe

- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["SA0"]`). Texto público só na Fase 8.
