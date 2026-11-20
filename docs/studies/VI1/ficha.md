# Ficha de pesquisa — `VI1` · Homicídio por raça, idade e UF (SIM × Censo 2022); óbitos por intervenção legal

| Campo | Valor |
|---|---|
| ID no plano | `VI1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Violência) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Mesma regra de denominador da SA1 (Desvio 53 b). Intervenção
> legal pelo SIM (Y35), com o rótulo do registro (Desvio 56 a). Definição de homicídio igual à do EF5 R2. Depende de VI0.

## 1. Pergunta

A taxa de homicídio de pessoas negras é maior que a de brancas depois de padronizar por idade, sexo e UF, e quanto pesam
a idade, a UF e a reclassificação de causa nessa diferença?

## 2. Tipo

`D`/`C`. Nenhuma afirmação causal.

## 3. Estimando

- **Homicídio** = `CAUSABAS` X85–Y09, Y35–Y36 (EF5 R2). Taxa por 100 mil, por raça g ∈ {Branca, Preta, Parda, Negra,
  Indígena}, idade (0–14, 15–29, 30–49, 50+; quinquenal na padronização), sexo, UF, 2022 (denominador Censo 2022).
- **Razões Negra ÷ Branca, 2022, Brasil:** bruta (R_b), padronizada por idade × sexo (R_as), padronizada por idade ×
  sexo × UF (R_asu), como na SA1.
- **Reclassificação:** R_asu com 100% dos Y10–Y34 (intenção indeterminada) somados aos homicídios (limite).
- **Óbitos registrados no SIM como intervenção legal (Y35)**: contagem e taxa por 100 mil por raça, Brasil e grande
  região, 2022–2024 agregados; série 2015–2024 em contagem.
- **Sensibilidades:** óbitos médios 2022–2024 ÷ Censo 2022; série 2015–2024 da R_as nacional com denominador PNADC
  (Desvio 53 b).

## 4. População

Óbitos de residentes (SIM), UF de residência; idade e sexo conhecidos. Denominador: Censo 2022 (SIDRA 9606, mesma
seleção da SA1). Exclusões: Amarela; UF-ano fora pela VI0.

## 5. Método

- **Incerteza:** Poisson com denominador fixo; TP por gama; razões pelo delta do log (como SA1).
- **Regra (pré-fixada):** "**persiste**" se o IC 95% de R_asu excluir 1 **e** o limite de reclassificação (100% dos
  Y10–Y34) também tiver IC excluindo 1 do mesmo lado; "**acompanha a composição**" se o IC de R_asu estiver dentro de
  [0,95; 1,05]; senão "indeterminado".
- **Intervenção legal (Y35):** descritivo, sem regra; sempre com o rótulo "registrado no SIM como intervenção legal" e a
  ressalva de subnotificação.
- **Família de testes (FDR):** 2 regras (homicídio todas as idades; homicídio 15–29), BH a 5%.
- **EMD:** 2,80 × EP realizado da ln R_asu.
- **Supressão:** < 20 óbitos por célula não publica taxa; Indígena só nacional.
- **Verificação independente:** ≥ 5 números (taxa Negra e Branca 2022 todas as idades; R_as; R_asu; taxa Y35 Negra
  2022–24) em DuckDB SQL (1e-9); taxa 15–29 Negra e Branca 2022 tem de reproduzir o EF5 R2 (Negra 68,8 e a Branca do mesmo
  CSV do EF5; 1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `CAUSABAS`, `IDADE`, `SEXO`, `RACACOR`, `CODMUNRES`, `DTOBITO` | 2015–2024 | `datasus/sim/parquet` | público |
| Censo 2022 (SIDRA 9606) | população por cor/raça × sexo × idade × UF | 2022 | API SIDRA (seleção da SA1) | público |
| PNADC trimestral | população por raça (sensibilidade) | 2015–2024 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Homicídio maior entre negros além de idade, sexo e UF | "persiste" com R_asu > 1 |
| H2 | A diferença é de composição (jovem, homem, UF violenta) | "acompanha a composição" |
| H3 | A diferença depende de como a causa é classificada | R_asu e o limite de reclassificação em lados diferentes de 1 → "indeterminado" |

## 8. O que refutaria

H1 por "acompanha a composição" ou R_asu < 1; H2 por "persiste". As saídas são possíveis.

## 9. Armadilhas

- **Numerador × denominador** de fontes diferentes (como SA1).
- **Intenção indeterminada** pode esconder homicídios de forma desigual entre UFs e raças.
- **Y35** subnotificado; não é "letalidade policial" completa.
- **UF como padronização** não é controle; território é mediadora.
- **Homicídio por UF de residência**, não de ocorrência.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "Letalidade policial" a partir do SIM (o rótulo é "registrado no SIM como intervenção legal").
- "Negros são mortos **porque** são negros" ou "a diferença é só regional" (nenhuma causa identificada).
- Taxa por raça sem a % de raça ignorada e o peso da intenção indeterminada da UF ao lado.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa por raça calculada; vistos só o código da SA1/EF5 e as saídas da VI0). **SIM** (`parquet_f6`): ano, UF de residência, raça, sexo e idade exatamente como a §13 da SA1 (UF fora das 27, sexo ∉ {1, 2} e idade ignorada → excluídos e contados por ano). **Causa** = 3 primeiros caracteres de `CAUSABAS`: homicídio = X85–X99, Y00–Y09, Y35, Y36 (a mesma expressão do EF5 R2; X85–X99 cobre X85–Y09 da CID-10); intenção indeterminada = Y10–Y34; intervenção legal = Y35 sozinho. **Faixas:** padronização em 17 grupos quinquenais (0–4 … 80+), como a SA1; 15–29 = grupos 3–5; faixas descritivas 0–14 (0–2), 15–29 (3–5), 30–49 (6–9), 50+ (10–16). **Denominador:** `sidra_9606_censo2022_uf_cor_sexo_quinquenal.json`, função `censo()` da SA1; peso da R_as = estrutura idade × sexo do Brasil (todas as cores); peso da R_asu = população total da UF × idade × sexo. **Exclusão (VI0):** UF-ano com `uf_acima_10` no recorte `homicidio` (2022: nenhuma; recorte `homicidio 15-29` para a regra 15–29); limite de reclassificação usa as mesmas UFs do homicídio (a exclusão do recorte Y10–Y34 não se aplica, porque o limite soma os dois numeradores; listada ao lado); Y35 usa o recorte `intervencao legal Y35` e, no agregado 2022–2024, sai a UF excluída em **qualquer** dos três anos (MA, PI). **Âncora EF5 R2:** o EF5 conta `IDADE` 415–429 sem filtrar sexo; a comparação de 1e-9 é feita no mesmo universo (taxa bruta 15–29 sem filtro de sexo, denominador 15–29 da SIDRA); a diferença para o universo com sexo conhecido é publicada à parte. **Y35:** taxa bruta anual média (Σ 2022–2024 ÷ 3 ÷ pop Censo × 10⁵), IC de Poisson exato; grandes regiões pelo 1º dígito da UF (1 N, 2 NE, 3 SE, 4 S, 5 CO); célula < 20 óbitos no triênio não publica taxa. **Por UF:** R_as Negra ÷ Branca de homicídio com % de cor ignorada e o peso da indeterminada (`r8_f6_q_vi0_peso_indeterminada.csv`) ao lado e o limite com 100% dos Y10–Y34; UF com peso > 20% só com os dois limites. **Regra:** q de BH sobre os p de ln R_asu das 2 regras; "persiste" exige também q < 0,05. Série (iii) PNADC = função `serie_pnadc` da SA1 com o filtro de homicídio. |

## 14. Decisões do Felipe

_(só com o que ele disser)_
