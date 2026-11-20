# Fase 6 — inventário de fontes (antes de qualquer ficha ou resultado)

20/11/2026, branch `rumo8/fase6` (a partir de `rumo8/fase5` @ ba6c1d0). Nenhum número por raça foi calculado. Só listagens de
arquivos, dicionários e layouts.

## O que já está no disco

| Fonte | Local | Cobertura | Uso na Fase 6 | Situação |
|---|---|---|---|---|
| SIM (DOBR, óbitos de residentes) | `data/raw/externos/datasus/sim/{dbc,parquet}` | 2015–2024, Brasil | SA1, SA2 (infantil, materna), VI1 | parquet tem `DTOBITO IDADE SEXO RACACOR CAUSABAS CODMUNRES ESC ESTCIV LOCOCOR TIPOBITO`; os 10 `.dbc` estão guardados, então colunas novas não exigem novo download [VERIFICADO: `datasus_f5.py`; 10 arquivos em `dbc/`] |
| SINASC (DNBR) | `data/raw/externos/datasus/sinasc/{dbc,parquet}` | 2015–2024 | SA2 (denominador, pré-natal) | parquet **não** tem pré-natal (`CONSULTAS`, `CONSPRENAT`, `MESPRENAT` a confirmar no dicionário); reextração dos `.dbc` guardados |
| Censo 2022, microdados públicos da amostra | `data/raw/externos/censo_2022/microdados/<UF>.zip` + `doc/layout_publico.xlsx` | 27 UFs; geografia só até UF | HB2; denominador por raça só se a tabela do universo faltar | Registro DOMI tem `D0190` (condição de ocupação), `D0210` (paredes), `D0230`/`D0240` (dormitórios, moradores por dormitório), `D0250` (esgoto), `D0260`/`D0290`/`D0300` (água), `D0270`/`D0280` (banheiro), `D0310` (lixo), peso `D0110`, `D0140` (urbano/rural), `D0120` (tipo de setor) e marcas de imputação `MD0xxx`; PESS tem `P0210` (cor/raça), `P0170` (condição no domicílio; 01 = responsável) [VERIFICADO: `layout_publico.xlsx`]. O registro MORT do Censo **não** tem raça do falecido |
| Censo 2022, agregados por setor | `Agregados_por_setores_{basico,cor_ou_raca,renda_responsavel}` | setor censitário | HB2 (pergunta "entre ou dentro das regiões", ecológico) | o arquivo de **características do domicílio** por setor não foi baixado |
| Censo 2022, SIDRA 9606 | `sidra_9606_..._15a29.json` | UF × cor × sexo, só 15–29 e mulheres 15–19 | VI2 (mesmo denominador do EF5 R2) | para SA1/VI1 falta a consulta com todas as idades (mesma tabela, outra seleção) |
| PNADC anual, Visita 1 (habitação) | `data/raw/pnadc_anual_visita1/` | anos do `agregacoes_habitacao.py` | HB1 | código existente usa `V1032`, Welch e `tabela_hiatos_significancia` |
| POF 2017–18 | `data/raw/externos/pof_2017_18/` | — | HB3 (H3.4, riqueza imobiliária) | já usada na R8.3.6 |
| PNADC trimestral | `pnadc_extraido_v2` | 2012–2026T2 | denominador alternativo por ano (Desvio 53) | — |

## O que falta (todas de fonte oficial)

| Fonte | Para quê | Achado |
|---|---|---|
| PNS (IBGE, FTP `ftp.ibge.gov.br/PNS/`) | SA3 | Edições no FTP: **2013 e 2019**, sem 2024 [VERIFICADO: listagem do FTP, 20/11/2026]; 2019 = `PNS_2019_20220525.zip` (28 MB) |
| Projeções de população por cor/raça | SA1, VI1 fora de 2022 | **Não existem** na revisão 2024 das projeções do IBGE: as tabelas são por idade simples, grupo quinquenal, grupos específicos, indicadores e tábuas de mortalidade, sem cor/raça [VERIFICADO: listagem de `Projecao_da_Populacao_2024/`]. Ver Desvio 53 |
| SIDRA, Censo 2022 por cor/raça × sexo × idade × UF (todas as idades) | denominadores de SA1, VI1 | tabela 9606, nova seleção [a confirmar a granularidade de idade] |
| SIDRA, Censo 2022, características do domicílio por cor/raça do responsável | verificação independente do HB2 (universo × amostra pública) | [tabela a confirmar] |
| Letalidade policial com raça | VI1 | Única fonte governamental com raça localizada até aqui: SIM, CID-10 `Y35` (intervenção legal). Ver Desvio 56 |

## Pontos de desenho que dependem do Felipe

Desvios 53–57 em `docs/rumo8/ESTADO.md`. As fichas SA1–SA3, HB1–HB3 e VI1–VI2 (seções 1–9 e 12) e a ficha de qualidade do
campo raça só são escritas depois dessas decisões, como na Fase 5 (Desvios 38–40 decididos antes do pré-registro d056ab8).
