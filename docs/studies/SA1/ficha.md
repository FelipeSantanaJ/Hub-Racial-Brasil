# Ficha de pesquisa — `SA1` · Mortalidade por raça, padronizada por idade e sexo (SIM × Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `SA1` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Denominador conforme Desvio 53 (b): principal em 2022 com o
> Censo; série 2015–2024 com denominador da PNADC só como sensibilidade. Depende de SA0 (qualidade do campo raça).

## 1. Pergunta

A mortalidade de pessoas negras é maior que a de pessoas brancas depois de padronizar por idade e sexo, e essa diferença
persiste dentro das UFs ou acompanha a composição etária e regional?

## 2. Tipo

`D`/`C`. Padronização é contabilidade de composição; não identifica causa da diferença.

## 3. Estimando

- **Taxa padronizada (método direto)** de mortalidade por 100 mil, por raça g ∈ {Branca, Preta, Parda, Negra = Preta +
  Parda, Indígena}: TP_g = Σ_a,s w_a,s · (D_g,a,s ÷ P_g,a,s), com a = 17 grupos quinquenais (0–4 … 75–79, 80+), s = sexo,
  w = estrutura da população total do Brasil no Censo 2022.
- **Três razões Negra ÷ Branca, 2022, Brasil:** bruta (R_b), padronizada por idade × sexo (R_as), padronizada por idade ×
  sexo × UF (R_asu: estrato = UF × a × s, peso = população total do Brasil por estrato).
- **Por grupo de causa** (capítulo da `CAUSABAS`): todas as causas; circulatórias (I00–I99); neoplasias (C00–D48);
  externas (V01–Y98); infecciosas e parasitárias (A00–B99, inclui covid B34.2 [a confirmar código usado pelo SIM em
  2022]); respiratórias (J00–J99); endócrinas e metabólicas (E00–E90). Mal definidas (R00–R99): só % por raça, ao lado.
- **Por UF:** TP_g por UF (Negra e Branca), 2022, com supressão.
- **Sensibilidades:** (i) óbitos médios 2022–2024 ÷ Censo 2022; (ii) ignorados redistribuídos proporcionalmente por UF ×
  idade × sexo; (iii) série 2015–2024 da R_as nacional com denominador da PNADC (população média anual de `V1028` por
  raça × idade × sexo; Desvio 53 b), marcada sensibilidade.

## 4. População

- **Numerador:** óbitos de residentes no Brasil (SIM), por UF de residência; idade conhecida (`IDADE` válida) e sexo
  conhecido; ignorados de idade/sexo relatados.
- **Denominador:** população residente do Censo 2022 por cor/raça × sexo × grupo de idade × UF (SIDRA 9606, nova seleção;
  universo, não amostra).
- **Exclusões:** Amarela (fora do recorte do projeto); cor/raça ignorada (sensibilidade (ii)); UF-ano fora pela SA0.

## 5. Método

- **Incerteza:** contagem de óbitos como Poisson com denominador fixo (Censo, universo); IC da TP pela aproximação gama
  (Fay–Feuer) [a confirmar referência]; IC da razão pelo delta do log. Na série (iii), EP = Poisson + EP da população
  PNADC por linearização (`linearizacao_taylor_estrato_upa`), combinados pelo delta.
- **Regra de composição × persistência (pré-fixada; todas as causas e cada grupo):** com L_b = ln R_b e L_asu = ln R_asu,
  - **"persiste"** se o IC 95% de R_asu excluir 1 **e** R_asu estiver do mesmo lado de 1 que R_as;
  - **"acompanha a composição"** se o IC 95% de R_asu estiver dentro de [0,95; 1,05];
  - **"indeterminado"** nos outros casos.
  - Relatado ao lado (sem regra): |L_asu| ÷ |L_b| e a troca de sinal entre R_b e R_as, se houver (a população negra é
    mais jovem; a bruta pode ficar abaixo de 1 com a padronizada acima [HIPÓTESE]).
- **Pergunta de tendência espúria:** responde a SA0 (troca de sinal entre alocações extremas) aplicada à série (iii); se
  a SA0 der "tendência espúria possível", a série (iii) não sustenta frase de tendência.
- **Família de testes (FDR):** 7 regras (todas as causas + 6 grupos), BH a 5%.
- **EMD:** 2,80 × EP realizado da ln R_asu (registrado ao lado).
- **Supressão:** célula raça × UF com < 20 óbitos não publica taxa; Indígena só nacional.
- **Verificação independente:** ≥ 5 números (TP Negra e Branca 2022 todas as causas; R_b, R_as, R_asu; R_asu
  circulatórias) recalculados em DuckDB SQL direto dos parquets e do JSON do SIDRA (1e-9); contagens nacionais de óbitos
  por raça 2022 conferidas com o TabNet/DATASUS quando acessível [a confirmar acesso] (tolerância 0).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `DTOBITO`, `IDADE`, `SEXO`, `RACACOR`, `CAUSABAS`, `CODMUNRES` | 2015–2024 | `data/raw/externos/datasus/sim/parquet` | público |
| Censo 2022 (SIDRA 9606) | população por cor/raça × sexo × idade × UF | 2022 | API SIDRA (nova seleção; MANIFEST) | público |
| PNADC trimestral | `V2010`, `V2009`, `V2007`, `UF`, `V1028`, `Estrato`, `UPA` | 2015–2024 | `data/raw/pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Mortalidade negra maior que a branca, além da composição | "persiste" com R_asu > 1 |
| H2 | A diferença é de composição etária/regional | "acompanha a composição" |
| H3 | Mortalidade negra menor depois de padronizar (sub-registro de raça no óbito ou composição) | "persiste" com R_asu < 1 |
| H4 | A tendência da série é artefato do preenchimento | SA0 "tendência espúria possível" |

## 8. O que refutaria

H1 é refutada por "acompanha a composição" ou por R_asu < 1 com IC excluindo 1; H2 por "persiste". As duas saídas são
possíveis pela regra do §5.

## 9. Armadilhas

- **Numerador × denominador de fontes diferentes:** raça no óbito declarada por terceiros (família, médico); no Censo,
  pelo morador. Se pardos forem registrados como brancos no óbito, a razão Negra ÷ Branca é subestimada [HIPÓTESE].
- **Ignorados** não aleatórios (podem se concentrar em grupos e UFs).
- **2022 é ano pós-covid**; 2020–2021 fora do principal por excesso de mortalidade.
- **Idade do SIM** em código composto (unidade + valor); conversão em anos testada.
- **Padronização com UF** não é controle de "região como causa"; território é mediadora em parte (regra 4 do mestre).
- **PNADC como denominador** (iii): a calibração dos pesos é por idade e sexo, não por raça; a população por raça é
  estimativa.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "A mortalidade negra é maior **por causa** do racismo" ou "não tem relação com racismo" (padronização não identifica).
- Taxa por raça sem a % de cor/raça ignorada ao lado.
- "A mortalidade negra caiu/subiu" a partir da série (iii) se a SA0 der "tendência espúria possível".
- Misturar taxa bruta e padronizada na mesma frase sem dizer qual é qual.
- "Controlando por UF" como "eliminando a confusão regional" (é padronização descritiva).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa por raça calculada; vistos só a estrutura do JSON do SIDRA 9606 quinquenal — 21 grupos 0–4 … 100+, `D4N` Total/Branca/Preta/Amarela/Parda/Indígena, `D5N` Homens/Mulheres, Brasil `NC`=1 e UF `NC`=3 — e as saídas da SA0 `r8_f6_q_completude.csv`/`r8_f6_q_regras.csv`/`r8_f6_q_tendencia.csv`). **SIM** (`parquet_f6`, como a SA0): ano = `substr(DTOBITO,5,4)`; UF = 2 primeiros dígitos de `CODMUNRES` (fora das 27 → excluído e contado); raça = `RACACOR` aparado: 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2,4}, 3 Amarela fora, ignorada = ∉ {1,…,5}; sexo = `SEXO` ∈ {'1' M, '2' F}, outro → excluído e contado; idade em anos = 0 se `IDADE` 1º dígito 0–3 (< 1 ano), `IDADE` − 400 se 400–499, 100 + (`IDADE` − 500) se 500–599, outro → excluído e contado. Grupos de causa pelos 3 primeiros caracteres de `CAUSABAS`, iguais aos da SA0 (covid = `B342`, dentro de infecciosas). **Idade:** 17 grupos, 80+ = soma de 80–84 … 100+ do SIDRA. **Pesos:** w_a,s = pop. Total (`D4N`=Total, inclui Amarela e sem declaração) Brasil 2022 ÷ soma; na R_asu, w_u,a,s = pop. Total da UF × a × s ÷ Brasil; estrato com P_g = 0 para alguma das raças comparadas sai das duas, pesos renormalizados, contagem relatada. **UF fora pela SA0:** UF-ano-recorte com `uf_acima_10` em `r8_f6_q_completude.csv` sai do numerador e do denominador do nacional e da R_asu (em 2022: ES em todas, circulatórias, endócrinas, infecciosas, neoplasias, respiratórias e mal definidas; externas sem exclusão); com ES como sensibilidade relatada. Óbitos < 1 ano (SA0: nacional não avaliável em 2015–2022) ficam no grupo 0–4 no principal; ao lado, sem regra, R_as e R_asu só com 5 anos ou mais. **Incerteza:** Var(TP) = Σ w² D ÷ P²; IC da TP por Fay–Feuer (gama com y²/v e, no superior, (y + w_max)²/(v + w_max²)); Var(ln R) = Var(TP_N)/TP_N² + Var(TP_B)/TP_B²; IC Wald no log; p de z = ln R_asu ÷ EP. **FDR:** BH nas 7 R_asu; "persiste" exige também q_BH < 0,05 (se o IC excluir 1 e q ≥ 0,05 → "indeterminado (FDR)"). **Preta, Parda, Indígena ÷ Branca:** R_b e R_as nacionais (Indígena sem R_asu e sem UF). **Sensibilidade (i):** soma dos óbitos 2022–2024 ÷ (3 × Censo 2022), UF fora se fora em qualquer dos três anos naquele recorte. **(ii):** ignorados repartidos pela distribuição das raças conhecidas (1–5) dentro de UF × a × s (UF × a × s sem conhecidos: ficam fora, contados). **(iii):** PNADC `pnadc_extraido_v2` (`V2010` mesmos códigos, `V2009` idade, `V2007` sexo 1/2, `UF`, `V1028`, `Estrato`, `UPA`): P̂ do ano = Σ dos 4 trimestres de `V1028` ÷ 4 por raça × a × s (Brasil, sem as UFs fora no ano para "todas"); pesos w do Censo 2022; Var(P̂) por linearização Estrato/UPA (z = `V1028`/4 empilhando os 4 trimestres, UPA como conglomerado) e Var(ln R_as) = Poisson + delta dos 68 totais (34 células × N, B); 2020–2021 marcadas covid; frase de tendência só se a SA0 "todas" = "robusta à completude" (é). **Verificação:** TP Negra e Branca 2022 (todas), R_b, R_as, R_asu (todas), R_asu circulatórias e EP de ln R_asu (todas) recalculados em DuckDB SQL escrito à parte, direto dos parquets e do JSON (1e-9; EP 1e-6); na (iii), R_as de 2019 por SQL (1e-9) e EP por implementação separada da linearização (somas por UPA em pandas, 1e-6). TabNet: tentado; se inacessível, registrado como não verificado. |

## 14. Decisões do Felipe

_(só com o que ele disser)_
