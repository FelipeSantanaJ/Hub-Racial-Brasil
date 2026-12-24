# Ficha de pesquisa — `VI2` · Homicídio de jovens 15–29 e a trilha educacional (ligação descritiva com EF5 R2)

| Campo | Valor |
|---|---|
| ID no plano | `VI2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Violência) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). A tarefa pede ligação com o EF5 R2 "com ressalva de que a
> ligação é descritiva". Nada aqui é causal nem de mecanismo. Depende de VI0 (`ESC`) e VI1.

## 1. Pergunta

Entre jovens de 15 a 29 anos, a razão Negra ÷ Branca da taxa de homicídio continua acima de 1 dentro do mesmo nível de
escolaridade, e como ela se alinha, por UF, ao mapa do funil escolar (EF5 R2, EF8)?

## 2. Tipo

`D`. Ligação descritiva; escolaridade é mediadora e também pode ser consequência da exposição à violência.

## 3. Estimando

- **Âncora:** taxa de homicídio 15–29 por raça, Brasil e UF, 2022 = EF5 R2 (reprodução, sem estimar de novo).
- **Por escolaridade:** taxa de homicídio 15–29 por 100 mil por raça × nível (até fundamental incompleto; fundamental
  completo/médio incompleto; médio completo ou mais), Brasil, 2022–2024 agregados. Numerador: SIM (`ESC`, `ESC2010` [a
  confirmar qual está preenchida]). Denominador: população 15–29 por raça × nível do Censo 2022 (amostra pública,
  `P0760`/`P0770`, peso `P0110`), Brasil.
- **Razão Negra ÷ Branca** dentro de cada nível e bruta (15–29).
- **Descritivo por UF:** nenhuma correlação nova; a tabela por UF do EF5 R2 é repetida ao lado da VI1 (R_asu da UF).

## 4. População

Óbitos por homicídio (definição VI1) de residentes de 15–29 anos; população 15–29 do Censo 2022.

## 5. Método

- **Incerteza:** Poisson no numerador; EP do denominador amostral (bootstrap como HB2, piso) combinado pelo delta.
- **Regra (descritiva, pré-fixada):** "**acima de 1 dentro de cada nível**" se a razão tiver IC 95% acima de 1 nos três
  níveis; "**não acima de 1 em algum nível**" se algum IC incluir 1 ou ficar abaixo; sem FDR (descritivo).
  Se a VI0 bloquear `ESC`, a parte por escolaridade fica "Bloqueado (por dado)".
- **Família de testes (FDR):** nenhuma (descritivo).
- **Supressão:** < 20 óbitos por célula.
- **Verificação independente:** ≥ 5 números (as três razões por nível; taxa Negra e Branca no nível "médio completo ou
  mais") em DuckDB SQL (1e-9); âncora do EF5 R2 (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `CAUSABAS`, `IDADE`, `RACACOR`, `ESC`/`ESC2010` (reextrair se preciso) | 2022–2024 | `datasus/sim` | público |
| Censo 2022, amostra pública | `P0210`, idade (`P0180` categoria), nível de instrução, `P0110` | 2022 | `censo_2022/microdados` | público |
| EF5 R2, EF8 | tabelas da Fase 5 | — | `docs/auditoria/r8_f5_*` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | A diferença de homicídio entre jovens não se resume à escolaridade | razão acima de 1 em todos os níveis |
| H2 | Entre jovens de mesma escolaridade a diferença some em algum nível | algum nível sem razão acima de 1 |

## 8. O que refutaria

H1 por algum nível com IC incluindo 1. As duas saídas são possíveis; nenhuma é causal.

## 9. Armadilhas

- **Escolaridade no óbito** informada por terceiros, com ignorados altos [a medir na VI0].
- **Censo (2022) × SIM (2022–24)**; amostra pública no denominador.
- **Causalidade reversa e seleção:** quem é exposto à violência pode sair da escola; quem sai pode ficar mais exposto.
- **Escolaridade é mediadora** (regra 4).

## 10. Resultados

<!-- r8f6:vi2:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_vi2.py`; leituras da §13 em b9579dd; código e verificação em
d03cdde, antes de rodar). Homicídios de residentes de 15–29 anos, 2022–2024 somados (taxa anual = ÷ 3), Censo 2022
(amostra pública, peso `P0110`) no denominador; Negra = pretos + pardos. Níveis do Desvio 69 (a); ignorados do
Desvio 68 (a). UFs fora pela VI0 no triênio: nenhuma.

**Universo:** 64.521 homicídios 15–29; 6 sem UF válida ou sexo;
1.016 com cor ignorada ou amarela/indígena (fora); 63.499
na análise. `ESC` ignorada: 13,7% no triênio (Negra 13,4%, Branca
15,0%; 15,2% em 2022 e 11,9%
em 2024) → abaixo de 30%: **não bloqueado** [VERIFICADO]. Nenhuma célula raça × UF × idade sem óbito de escolaridade
conhecida (repartição sem recurso ao Brasil). Denominador: 4.674.136 pessoas na amostra;
`P0760` fora de 1–7: 0. Bootstrap: 500 réplicas,
7.689.914 domicílios em 54 estratos UF × situação (piso).

**Taxas e razão por nível (principal)** [VERIFICADO: 2º cálculo]:

| Nível | Óbitos N (2022–24) | Óbitos B | Taxa N /100 mil/ano [IC] | Taxa B [IC] | Razão N÷B [IC 95%] |
|---|---|---|---|---|---|
| até fundamental incompleto | 32.518 | 5.090 | 225,2 [222,7; 227,8] | 85,6 [83,2; 88,0] | **2,63** [2,55; 2,71] |
| fundamental completo a médio completo | 19.494 | 5.522 | 35,5 [35,0; 36,0] | 17,0 [16,5; 17,4] | **2,09** [2,03; 2,16] |
| superior incompleto ou completo | 555 | 320 | 4,8 [4,4; 5,2] | 2,2 [1,9; 2,4] | **2,22** [1,94; 2,55] |
| 15–29, todos os níveis (bruta) | 52.567 | 10.932 | 65,0 [64,4; 65,5] | 20,5 [20,1; 20,9] | **3,17** [3,10; 3,24] |

**Regra pré-fixada (§5), principal e os dois limites:**

| Nível | Principal (repartidos) | Limite: ignorados em L1 | Limite: ignorados em L3 | Padronizada por idade (descritiva) |
|---|---|---|---|---|
| até fundamental incompleto | 2,63 [2,55; 2,71] | 2,42 [2,35; 2,49] | 2,67 [2,58; 2,75] | 2,53 |
| fundamental completo a médio completo | 2,09 [2,03; 2,16] | 2,15 [2,08; 2,22] | 2,15 [2,08; 2,22] | 2,01 |
| superior incompleto ou completo | 2,22 [1,94; 2,55] | 2,26 [1,94; 2,62] | 5,03 [4,78; 5,29] | 2,23 |

**Resultado da regra: "acima de 1 dentro de cada nível" → H1 não refutada; H2 refutada.** O IC 95% da razão fica acima
de 1 nos três níveis, no principal e nos dois limites [VERIFICADO]. Nenhuma célula com < 20 óbitos. Descritivo; sem
FDR (§5).

Leituras [INFERIDO], todas descritivas:
- A taxa cai muito com o nível nas duas raças (Negra 225 → 35 → 4,8;
  Branca 86 → 17 → 2,2 por 100 mil/ano), e a razão N÷B dentro do
  nível (2,09 a 2,63) é menor que a bruta (3,17): parte da diferença bruta **está associada** à
  distribuição por nível (jovens negros mais concentrados em L1). Escolaridade é mediadora (regra 4): isso não "explica"
  nem "controla" a diferença, e a parte dentro do nível não é discriminação medida nem ausência dela.
- O limite alto de L3 (5,03) é alto porque os ignorados somados ao nível superior pesam muito sobre uma
  base pequena (555 e 320 óbitos); a regra exige os três cenários e passa nos três.
- A padronização pelos 3 grupos quinquenais dentro do nível muda pouco as razões (descritiva, fora da regra).

**Âncora EF5 R2 (2022, universo do EF5):** taxa 15–29 Negra 68,8 e Branca
22,1 por 100 mil, iguais às publicadas no EF5 (68,8 e
22,1) [VERIFICADO: SQL, diferença 0]. A razão bruta acima (3,17) não é a
do EF5: é o triênio 2022–2024 e o denominador é a amostra do Censo, não a SIDRA.

**Por UF (descritivo; nenhuma correlação calculada; §3):** a tabela do EF5 R2 ao lado da R_as da VI1. Não é mapa de
mecanismo; nenhuma UF é comparada a outra como efeito do lugar.

| UF | EF5 R2 taxa N 15–29 (2022) | EF5 R2 taxa B | EF5 R2 razão bruta [IC] | VI1 R_as todas as idades [IC] |
|---|---|---|---|---|
| RO | 63,5 | 43,8 | 1,45 [1,05; 2,01] | 1,39 [1,15; 1,69] |
| AC | 56,7 | 23,5 | 2,41 [1,29; 4,50] (não publicável) | 2,36 [1,50; 3,71] |
| AM | 109,1 | 34,5 | 3,16 [2,45; 4,06] | 2,70 [2,25; 3,24] |
| RR | 66,2 | 15,2 | 4,35 [1,76; 10,75] (não publicável) | 3,17 [1,85; 5,43] (não publicável) |
| PA | 78,6 | 26,4 | 2,98 [2,44; 3,64] | 2,73 [2,37; 3,15] |
| AP | 140,4 | 11,9 | 11,78 [4,85; 28,58] (não publicável) | 14,94 [6,53; 34,18] (não publicável) |
| TO | 64,2 | 25,5 | 2,52 [1,59; 4,00] | 1,72 [1,31; 2,24] |
| MA | 57,9 | 19,7 | 2,94 [2,28; 3,79] | 2,37 [2,02; 2,77] |
| PI | 57,7 | 22,0 | 2,62 [1,87; 3,68] | 2,24 [1,78; 2,82] |
| CE | 101,0 | 20,2 | 5,01 [4,13; 6,07] | 4,25 [3,72; 4,86] |
| RN | 113,9 | 17,8 | 6,40 [4,80; 8,53] | 5,16 [4,26; 6,24] |
| PB | 72,6 | 17,5 | 4,14 [3,11; 5,51] | 3,45 [2,88; 4,14] |
| PE | 101,2 | 45,2 | 2,24 [1,97; 2,54] | 2,43 [2,22; 2,67] |
| AL | 120,7 | 3,3 | 36,09 [17,14; 76,00] (não publicável) | 55,54 [27,62; 111,68] (não publicável) |
| SE | 106,1 | 12,8 | 8,26 [5,02; 13,61] (não publicável) | 5,51 [4,01; 7,58] |
| BA | 145,5 | 41,5 | 3,50 [3,07; 3,99] | 3,44 [3,11; 3,80] |
| MG | 35,1 | 14,4 | 2,44 [2,12; 2,82] | 1,82 [1,67; 1,99] |
| ES | 92,0 | 25,4 | 3,63 [2,82; 4,66] | 2,97 [2,52; 3,51] |
| RJ | 78,8 | 30,1 | 2,62 [2,34; 2,93] | 2,01 [1,87; 2,17] |
| SP | 14,5 | 9,2 | 1,58 [1,40; 1,78] | 1,25 [1,16; 1,34] |
| PR | 52,0 | 41,5 | 1,25 [1,11; 1,41] | 1,14 [1,06; 1,24] |
| SC | 12,3 | 13,3 | 0,92 [0,68; 1,24] | 0,86 [0,71; 1,03] |
| RS | 45,9 | 34,7 | 1,32 [1,14; 1,53] | 1,09 [0,98; 1,21] |
| MS | 36,7 | 19,8 | 1,85 [1,33; 2,58] | 1,49 [1,24; 1,80] |
| MT | 65,7 | 35,5 | 1,85 [1,47; 2,33] | 1,58 [1,36; 1,82] |
| GO | 57,5 | 29,2 | 1,97 [1,65; 2,35] | 1,93 [1,71; 2,17] |
| DF | 29,1 | 11,0 | 2,65 [1,74; 4,05] | 2,29 [1,75; 2,99] |

**Limites que ficam:** (i) escolaridade no óbito informada por terceiros; `ESC2010` = 2 sem série cai em L1 no SIM
(pode subcontar L2) [Desvio 69]; (ii) numerador 2022–2024 × denominador do Censo 2022; (iii) cor no óbito × cor
autodeclarada no Censo (a VI1 mediu o lado da causa, não o da cor); (iv) causalidade reversa e seleção: a violência
pode tirar da escola e a saída da escola pode expor à violência — os dados não separam; (v) o EP do denominador é piso
(bootstrap sem conglomerado).

**Cadeia de porquês (regra 10):**
1. Por que a taxa negra de 15–29 é maior? Hipótese: escolaridade (negros jovens com menos anos de estudo, e a taxa
   cai com o nível). Dado: SIM `ESC` × Censo `P0760`. Refutaria: razões ≈ 1 dentro do nível. Refutada como descrição
   suficiente: a razão fica entre 2,1 e 2,6 dentro dos três níveis.
2. Por que persiste dentro do nível? [HIPÓTESE] Território (UF, município, bairro), renda, exposição a conflito armado e
   a ação policial, sexo e idade dentro da faixa, cor registrada no óbito. Dado: o SIM tem município, mas o denominador
   raça × nível × município não entrou nesta ficha (amostra pública só até UF para cruzamentos finos). **Ponto de
   parada: limite do dado desta ficha**, não "fim da explicação".

Verificação independente (`r8_f6_verif_vi2.csv`): **15 de 15** dentro da tolerância (maior diferença 3.7e-14). Inclui as 3 razões por nível, as taxas de L3, os dois limites em L1 e L3, a razão
bruta, o EP de ln R dos 3 níveis e a taxa 15–29 de 2022 do EF5 R2 refeita em SQL.
<!-- r8f6:vi2:fim -->

## 11. Afirmações permitidas

<!-- r8f6:vi2:s11:inicio -->
Aprovada pelo Felipe em 21/11/2026 ("versões aprovadas, pode seguir"; ver seção 14). Texto público só na Fase 8.

1. "Entre jovens de 15 a 29 anos com a mesma escolaridade, a taxa de homicídio de negros foi maior que a de brancos em
   todos os níveis, em 2022–2024: 2,6 vezes até o fundamental incompleto, 2,1 vezes do
   fundamental completo ao médio completo e 2,2 vezes no superior. Sem separar por escolaridade, 3,2
   vezes." (as quatro razões juntas; com "14% dos óbitos sem escolaridade informada; o resultado
   vale também nos dois casos extremos de repartição")
2. "A taxa cai muito com a escolaridade nas duas raças: de 225 para 4,8 por 100 mil
   por ano entre jovens negros e de 86 para 2,2 entre brancos." (descritivo; sem
   "a escola protege")
3. "Parte da diferença entre negros e brancos está associada à escolaridade; a diferença dentro de cada nível continua."
   (nunca "explicada por"; escolaridade é mediadora; a parte que fica não é discriminação medida)
4. Por UF: só a tabela lado a lado (EF5 R2 e VI1), com a nota de que é descritiva e não mostra mecanismo.
<!-- r8f6:vi2:s11:fim -->

## 12. Afirmações proibidas

- "A evasão escolar causa homicídio" ou "o homicídio causa evasão".
- "Com a mesma escolaridade, a diferença é explicada" (ou "é discriminação").
- Qualquer ligação UF a UF apresentada como mecanismo.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (Desvios 67, 68 e 69 (a); nenhuma taxa por raça calculada; vistos só formatos sem raça). **SIM** (`parquet_f6`, 2022–2024): ano, UF de residência, raça, sexo e idade como a §13 da SA1/VI1 (UF fora das 27, sexo ∉ {1, 2} e idade ignorada → excluídos); homicídio = X85–X99, Y00–Y09, Y35, Y36 (função `hom` da VI1); 15–29 = grupos quinquenais 3–5 (`IDADE` 415–429); Negra = `RACACOR` 2 ou 4, Branca = 1; cor ignorada fica fora (como a R_as da VI1). **Níveis (Desvio 69 (a))**: L1 até fundamental incompleto = `ESC` 1–3 × `P0760` 1–2; L2 fundamental completo a médio completo = `ESC` 4 × `P0760` 3–5; L3 superior incompleto ou completo = `ESC` 5 × `P0760` 6–7. `ESC` 9, vazio, nulo ou outro código = ignorado. **Ignorados (Desvio 68 (a))**: principal = repartidos na proporção dos conhecidos dentro de raça × UF × grupo quinquenal (2022–2024 somados); célula sem nenhum conhecido → reparte dentro de raça × grupo quinquenal no Brasil (contado); limite baixo = todos em L1; limite alto = todos em L3. **Exclusão (VI0)**: UF com `uf_acima_10` no recorte `homicidio 15-29` em qualquer de 2022–2024 sai do numerador e do denominador (como a sensibilidade de triênio da VI1); a regra de `ESC` da VI0 é nacional (> 30% bloqueia) e é conferida no agregado 2022–2024; UF-anos com `ESC` > 30% ficam (cobertos pelos limites). **Denominador**: Censo 2022 amostra pública (`Pessoas_*` dos 27 zips), `P0180` ∈ {04, 05, 06}, `P0210` 1 / 2 ou 4, peso `P0110`; `P0760` fora de 1–7 → excluído e contado. **Taxa** = 10⁵ × (óbitos 2022–2024 ÷ 3) ÷ população. **Bruta 15–29** = todos os óbitos com cor conhecida (qualquer `ESC`) ÷ população 15–29 da amostra. **Incerteza**: var ln taxa = 1/D (Poisson; D repartido, não inteiro) + var bootstrap de ln P; var ln R = 1/D_N + 1/D_B + var bootstrap de (ln P_N − ln P_B); bootstrap = 500 réplicas de domicílios (`P0100`) com reposição dentro de UF × `D0140` (situação, lida do arquivo de domicílios), semente 20261120, piso (sem conglomerado), como a HB2; IC de Wald no log. **Regra** (§5): "acima de 1 dentro de cada nível" se IC inf > 1 nos três níveis no principal **e** nos dois limites; senão "não acima de 1 em algum nível". Célula raça × nível com < 20 óbitos no principal → nível "não avaliável" e regra "indeterminado (célula suprimida)". H1 ↔ "acima"; H2 ↔ "não acima". **Descritivo fora da regra**: razão padronizada pelos 3 grupos quinquenais dentro do nível (pesos = população Negra + Branca do nível); tabela por UF = `r8_f5_ef5_r2_uf.csv` (taxas e razão do EF5 R2) ao lado de `r8_f6_vi1_por_uf.csv` (R_as da VI1), sem correlação. **Âncora EF5 R2**: lida de `r8_f6_vi1_ancora_ef5.json` (já igual ao EF5 em 1e-9) e refeita em SQL na verificação. **Verificação** (DuckDB SQL, script à parte): 3 razões por nível (principal), taxas Negra e Branca em L3, razões dos dois limites em L1 e L3, razão bruta, taxa 15–29 do EF5 R2 (1e-9); EP de ln R dos 3 níveis recalculado das réplicas salvas (1e-6). |

## 14. Decisões do Felipe

- 20/11/2026, antes de rodar: "tudo aprovado" (resposta ao pedido de decisão sobre os Desvios 67 e 68, com as recomendações) → **Desvio 67 (a):** níveis por anos de estudo, 0–7 / 8–11 / 12+ (`ESC` do SIM × `P0790` do Censo 2022); **Desvio 68 (a):** `ESC` ignorado repartido na proporção dos conhecidos dentro de raça × UF × faixa quinquenal, mais dois limites (todos no nível mais baixo; todos no mais alto); "acima de 1 dentro de cada nível" só se passar no principal e nos dois limites.
- 20/11/2026, antes de rodar: "aprovado" (resposta ao pedido de decisão sobre o Desvio 69, com a recomendação (a)) → **Desvio 69 (a)**, que substitui o corte do Desvio 67 (a): níveis por etapa concluída, L1 `ESC` 1–3 × `P0760` 1–2; L2 `ESC` 4 × `P0760` 3–5; L3 `ESC` 5 × `P0760` 6–7. O Desvio 68 (a) continua valendo.
- 21/11/2026, depois dos resultados: "versões aprovadas, pode seguir" (resposta ao pedido de decisão sobre a §11 do VI2) → **§11 aprovada como redigida** (77cd83f). Não é aprovação da Fase 6.
