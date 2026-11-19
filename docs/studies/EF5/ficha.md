# Ficha de pesquisa — `EF5` · Hipóteses rivais e complementares da diferença de escolaridade (R1–R6)

| Campo | Valor |
|---|---|
| ID no plano | `EF5` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). SIM e SINASC lidos em venv separado (Desvio 39, "Venv
> separado"). Nada de SIM/SINASC foi baixado; só vi a listagem do FTP (DO/DN 2022–2024 existem).

## 1. Pergunta

Quais fatores rivais ou complementares acompanham a diferença Branca × Negra na trilha escolar — gravidez e cuidado (R1),
violência e território (R2), distância e infraestrutura (R3), renda familiar (R4), qualidade da escola (R5) — e o que
estes dados não deixam ver (R6)?

## 2. Tipo

`D`/`C`. Cada rival é testada por uma implicação observável com regra de "relevante / não relevante / não testável".
Nenhuma rival é testada causalmente; "relevante" quer dizer que a implicação aparece no dado e na direção prevista.

## 3. Estimando

**Passo 0 — qualidade do campo raça (antes de qualquer taxa):** % de registros com raça/cor ignorada ou em branco no SIM
(óbitos 15–29) e no SINASC (raça da mãe), por UF × ano, 2015–2024. UF-ano com > 10% ignorado sai das taxas (lista
publicada).

**R1 — gravidez, cuidado, afazeres:**
- SINASC: % de nascidos vivos de mães de 15–19 sobre mulheres de 15–19 da mesma raça (taxa de fecundidade adolescente
  aproximada), por raça da mãe e UF, 2022; denominador = população feminina 15–19 por cor/raça do Censo 2022 (SIDRA
  [tabela a confirmar]); série 2015–2024 só em contagem (sem denominador anual por raça).
- PNADC Trimestre 2: entre mulheres de 15–29 fora da escola sem médio, % com motivo "gravidez" ou "afazeres/cuidado"
  (EF2.4), Negra − Branca.
- PNADC Visita 5 (outras formas de trabalho): horas de afazeres domésticos/cuidado de 14–17 por raça × sexo [variáveis
  a confirmar].

**R2 — violência e território (descritivo):** taxa de homicídio de 15–29 por 100 mil (CID-10 X85–Y09 e Y35–Y36) por
raça e UF, 2022 (denominador Censo 2022), e razão Negra ÷ Branca; correlação entre UFs (27 pontos) da razão de homicídio
com a diferença de EM completo aos 19 (EF1, por UF) e com a segregação residencial (D4.4 por UF).

**R3 — distância e infraestrutura:** diferença Negra − Branca na transição EF → EM (EF3) e no EM completo aos 19 dentro
de área urbana e rural (`V1022`); infraestrutura do E7 (exposição) ao lado.

**R4 — renda familiar:** τ1–τ3 do EF1 dentro de terços da renda domiciliar per capita (T4) aos 15–24 (domicílio
atual); diferença média dentro dos terços × bruta. G5 (transferências) segue Bloqueado (por dado).

**R5 — qualidade da escola:** reuso do E3/R8.3.3 (r_d com INSE médio da escola) e do E7; sem nova estimação.

**R6 — discriminação na escola** (disciplina, suspensão, expectativa docente, livro didático): não observada em nenhuma
base disponível. Registrada como lacuna, com o dado que seria preciso.

## 4. População

Por rival, conforme acima. SIM: óbitos de residentes por UF de residência; SINASC: nascidos vivos por UF de residência
da mãe.

## 5. Método

- **Incerteza:** PNADC por linearização; SIM/SINASC são registros (sem amostra): IC de Poisson para taxas (como
  variação aleatória da contagem); correlação entre UFs com IC por Fisher z e ponderação pela população negra 15–29.
- **Regras (pré-fixadas):**
  - **R1 relevante** se (a) a razão Negra ÷ Branca da fecundidade adolescente for ≥ 1,2 com IC excluindo 1 **e** (b) a
    diferença em motivo gravidez/cuidado entre mulheres fora da escola for > 0 com IC excluindo 0; **não relevante** se
    (b) tiver IC dentro de ±2 p.p.; **parcial** se só (a) ou só (b).
  - **R2:** descritivo; "co-variam entre UFs" se a correlação tiver IC excluindo 0; nunca "relevante" (não há regra
    capaz de ligar homicídio a escolaridade com 27 pontos ecológicos).
  - **R3 relevante** se a diferença rural (Negra − Branca) exceder a urbana em ≥ 3 p.p. com IC da diferença excluindo
    0; **não relevante** se o IC da diferença estiver dentro de ±3 p.p.; senão indeterminado.
  - **R4 relevante** se a diferença média dentro dos terços for ≤ 50% da bruta (IC); **não suficiente** se ≥ 50%
    (IC); senão indeterminado. (É redundante com EF4; aqui no domicílio atual, lá na origem.)
  - **R5:** a classificação vem da R8.3.3 (H2'/H3' aprovadas na Fase 3); nada novo.
  - **R6:** "não testável".
- **Família de testes (FDR):** R1 (a, b) + R3 + R4 × 2 desfechos = 6 testes confirmatórios, BH. R2 descritivo, fora.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** taxas com < 20 eventos na célula não publicam (Poisson instável); PNADC n_kish ≥ 30, CV ≤ 30%.
- **Verificação independente:** contagens de óbitos e nascidos por raça × UF de 2022 contra o TabNet (consulta manual
  do Felipe ou exportação CSV do TabNet; tolerância 0); taxa de homicídio Negra e Branca nacional recalculada em DuckDB
  (1e-9); R3/R4 em SQL (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM (DATASUS) | `DTOBITO`, `IDADE`, `RACACOR`, `CAUSABAS`, `CODMUNRES` | 2015–2024 | FTP `dissemin/publicos/SIM/CID10/DORES/DO<UF><ANO>.dbc` (baixar; MANIFEST; leitura em venv separado) | público |
| SINASC (DATASUS) | `IDADEMAE`, `RACACORMAE`, `ESCMAE`, `CODMUNRES` | 2015–2024 | FTP `SINASC/1996_/Dados/DNRES/DN<UF><ANO>.dbc` | público |
| Censo 2022 (SIDRA) | população por cor/raça, sexo e idade, UF | 2022 | API SIDRA [tabela a confirmar] | público |
| PNADC trimestral, Trimestre 2, Visita 5 | ver EF1–EF3 | — | — | público |
| E3/R8.3.3, E7, D4.4 | tabelas publicadas | — | `data/processed` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| R1 | Gravidez e cuidado pesam mais para meninas negras | regra R1 "relevante" |
| R2 | Violência e território co-variam com a diferença escolar entre UFs | correlação com IC excluindo 0 (descritivo) |
| R3 | Distância e infraestrutura (rural) ampliam a diferença | regra R3 "relevante" |
| R4 | Renda do domicílio acompanha a maior parte | regra R4 "relevante" |
| R5 | Qualidade da escola | classificação da R8.3.3 |
| R6 | Discriminação na escola | não testável |

## 8. O que refutaria

Cada regra acima produz "relevante" ou "não relevante"; a refutação de cada rival é o resultado "não relevante" pela
regra. R2 e R6 não têm refutação possível com estes dados, e isso é dito. Se o Passo 0 excluir mais de 1/3 das UFs em
2022, R1(a) e R2 ficam "não avaliáveis por qualidade do campo raça".

## 9. Armadilhas

- **Numerador e denominador de fontes diferentes** (registro × Censo): raça declarada por terceiros no óbito e na
  declaração de nascido vivo; no Censo, autodeclarada ou pelo morador. A razão pode estar enviesada [HIPÓTESE: subregistro
  de "parda" no SIM em algumas UFs].
- **Fecundidade adolescente** inclui mães que já tinham saído da escola: não é causa do abandono.
- **Ecológico entre UFs** (R2) com 27 pontos.
- **R4 no domicílio atual** é renda depois da trajetória (pode ser consequência).
- **Múltiplas rivais**: um "relevante" não exclui outros; não se somam.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "A violência causa o abandono" ou "a gravidez causa o abandono".
- "Não há discriminação na escola" (R6 é lacuna).
- "A diferença é explicada por [rival]".
- Taxa de homicídio por raça sem a % de raça ignorada da UF ao lado.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
