# Ficha de pesquisa — `VI0` · Qualidade do campo raça nos óbitos por violência (SIM)

| Campo | Valor |
|---|---|
| ID no plano | `VI0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). A Fase 5 mediu a completude do SIM em todas as causas e em
> 15–29 (não por causa); aqui, por causa violenta.

## 1. Pergunta

O campo cor/raça e o campo escolaridade do SIM são completos nos óbitos por homicídio, por intervenção legal (Y35) e
por intenção indeterminada, por ano e UF, e a reclassificação de causa (indeterminada ↔ homicídio) pode mudar as razões
por raça?

## 2. Tipo

`D` (qualidade de dado).

## 3. Estimando

- % com `RACACOR` ignorada/em branco por ano × UF em: homicídio (X85–Y09, Y35–Y36, definição do EF5 R2); intervenção
  legal (Y35); intenção indeterminada (Y10–Y34).
- % com `ESC` ignorada nos homicídios 15–29 (para VI2).
- **Peso da intenção indeterminada:** óbitos Y10–Y34 ÷ (homicídios + Y10–Y34), por ano × UF (sem raça; mede quanto
  homicídio pode estar escondido).
- **Limite de reclassificação** (só contagens): razão de contagens Negra ÷ Branca de homicídios com 0% e 100% dos Y10–Y34
  somados, por ano.

## 4. População

Óbitos de residentes (SIM), 2015–2024, UF de residência.

## 5. Método

- **Regras (pré-fixadas):**
  - UF-ano com > 10% de raça ignorada nos homicídios sai das taxas por UF (como EF5); > 1/3 das UFs fora → nacional
    "não avaliável" naquele ano.
  - UF-ano com intenção indeterminada > 20% de (homicídio + indeterminada) → taxa da UF publicada só com o limite
    (0% e 100% dos Y10–Y34).
  - `ESC` ignorada > 30% nos homicídios 15–29 → VI2 por escolaridade "Bloqueado (por dado)".
  - Y35: contagens nacionais por raça com < 20 óbitos num ano → só triênios.
- **Família de testes:** nenhuma.
- **Verificação independente:** ≥ 5 números (completude nacional 2022 em homicídio, Y35, Y10–Y34; peso da indeterminada
  2022; `ESC` ignorada 2022) em DuckDB SQL (1e-9); completude de homicídio 15–29 em 2022 deve reproduzir a coluna "%
  raça ignorada" do EF5 R2 (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `RACACOR`, `CAUSABAS`, `IDADE`, `ESC`, `CODMUNRES`, `DTOBITO` | 2015–2024 | `datasus/sim/parquet` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | Campo utilizável para homicídio em todas as UFs | nenhuma UF > 10% |
| H2 | Intenção indeterminada pesa em algumas UFs | regra de 20% dispara |

## 8. O que refutaria

H1 por qualquer UF-ano > 10%; H2 se nenhuma UF-ano passar de 20%.

## 9. Armadilhas

- Y35 subnotificado frente a registros policiais [HIPÓTESE; Desvio 56]: completude alta não corrige subnotificação.
- `ESC` no óbito é informada por terceiros.

## 10. Resultados

<!-- r8f6:vi0:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_qualidade.py`; leituras da §13 em f3306d5). Só contagens e completude.

**Completude da cor nos óbitos por violência:**

| Recorte | % ign. 2015 | % ign. 2022 | % ign. 2024 | UF-ano > 10% |
|---|---|---|---|---|
| homicidio | 5,23 | 1,44 | 1,26 | CE 2015; CE 2016; AL 2018; ES 2020; ES 2021 |
| intervencao legal Y35 | 1,27 | 0,98 | 0,72 | PE 2016; AL 2017; ES 2017; ES 2018; ES 2021; MA 2022; PI 2024 |
| indeterminada Y10-Y34 | 7,59 | 1,81 | 1,37 | PI 2015; CE 2015; AL 2015; AP 2016; CE 2016; ES 2016; PI 2017; AL 2017; AC 2018; PI 2018; AL 2018; ES 2018; AC 2019; AL 2019; AC 2020; AL 2020; ES 2020; AC 2021; ES 2021; ES 2023; DF 2023 |
| homicidio 15-29 | 5,21 | 0,98 | 0,88 | CE 2015; CE 2016; AL 2018; ES 2020 |

**Peso da intenção indeterminada** (sem raça):

| Ano | Y10–Y34 ÷ (homicídio + Y10–Y34), Brasil (%) | UFs > 20% |
|---|---|---|
| 2015 | 14,2 | BA, MG, SP |
| 2016 | 14,1 | MG, SP |
| 2017 | 13,0 | MG, SP |
| 2018 | 17,5 | PI, MG, SP |
| 2019 | 26,8 | RR, CE, PE, BA, MG, ES, RJ, SP |
| 2020 | 22,0 | RR, CE, PE, MG, ES, RJ, SP, PR, SC, MS |
| 2021 | 22,4 | PE, MG, RJ, SP, SC, MS |
| 2022 | 25,1 | CE, PE, MG, ES, RJ, SP, SC, MS |
| 2023 | 23,3 | CE, MG, RJ, SP, PR, SC |
| 2024 | 28,8 | RR, CE, MG, RJ, SP, SC |

Regra de 20%: **54 de 270 UF-anos** passam → taxa da UF publicada só com o
limite (0% e 100% dos Y10–Y34). Em todos os 10 anos: MG, SP; em 6 ou mais: RJ.

**Limite de reclassificação** (razão de contagens Negra ÷ Branca, Brasil; não é razão de taxas):

| Ano | N ÷ B, homicídio (0% dos Y10–Y34) | N ÷ B, + 100% dos Y10–Y34 |
|---|---|---|
| 2015 | 2,95 | 2,65 |
| 2016 | 3,12 | 2,78 |
| 2017 | 3,44 | 3,00 |
| 2018 | 3,54 | 2,91 |
| 2019 | 3,46 | 2,75 |
| 2020 | 3,70 | 2,88 |
| 2021 | 3,75 | 2,81 |
| 2022 | 3,58 | 2,76 |
| 2023 | 3,67 | 2,78 |
| 2024 | 3,69 | 2,72 |

Somar todas as mortes de intenção indeterminada aos homicídios reduz a razão de contagens em todos os anos (2022:
3,58 → 2,76); a VI1 publica os
dois limites.

**Escolaridade (`ESC`) nos homicídios 15–29:** ignorada em 23,1% (2015),
15,5% (2022) e 12,1% (2024) no Brasil → abaixo de 30%: VI2 por
escolaridade **não** fica bloqueada no nacional; 48 UF-anos passam de 30% (lista em `r8_f6_q_vi0_esc.csv`).

**Intervenção legal (Y35), contagens por cor** (rótulo do registro: "óbitos registrados no SIM como intervenção legal"):

| Ano | Branca | Preta | Parda | Negra | Indígena | Total (com ignorados e Amarela) |
|---|---|---|---|---|---|---|
| 2015 | 273 | 127 | 530 | 657 | 0 | 942 |
| 2016 | 331 | 213 | 803 | 1016 | 2 | 1374 |
| 2017 | 397 | 258 | 1176 | 1434 | 0 | 1854 |
| 2018 | 461 | 327 | 1206 | 1533 | 0 | 2042 |
| 2019 | 378 | 180 | 887 | 1067 | 0 | 1470 |
| 2020 | 440 | 335 | 1379 | 1714 | 1 | 2188 |
| 2021 | 464 | 335 | 1459 | 1794 | 0 | 2285 |
| 2022 | 439 | 278 | 1299 | 1577 | 1 | 2041 |
| 2023 | 419 | 308 | 1551 | 1859 | 0 | 2304 |
| 2024 | 525 | 385 | 1709 | 2094 | 3 | 2644 |

Branca e Negra têm ≥ 20 óbitos em todos os anos → série anual; Indígena < 20 em todos os anos e em todos os triênios
(máx. 4) → não publica.

**Hipóteses (§7–8):** H1 (campo utilizável para homicídio em todas as UFs) **refutada** (5 UF-anos > 10%:
CE 2015; CE 2016; AL 2018; ES 2020; ES 2021; nenhum de 2022 a 2024); H2 (indeterminada pesa em
algumas UFs) **não refutada**. [VERIFICADO]

Verificação independente (`r8_f6_verif_qualidade.csv`): **6 de 6** dentro da tolerância (maior diferença 2.2e-16). A % ignorada dos homicídios 15–29 por UF em 2022 reproduz a coluna do EF5 R2
nas 27 UFs (diferença 0).
<!-- r8f6:vi0:fim -->

## 11. Afirmações permitidas

<!-- r8f6:vi0:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "Em 2022, 1,4% dos
   homicídios no SIM não tinham cor registrada." (completude, não acerto da causa)
2. "Em 2022, 25% das mortes por homicídio ou intenção indeterminada foram registradas como de intenção indeterminada; somadas aos homicídios, a
   razão entre negros e brancos cai de 3,6 para
   2,8 (contagens)." (nunca "a razão real é")
3. "O SIM registrou 1.577 óbitos de pessoas negras e
   439 de pessoas brancas como intervenção legal em 2022; o registro pode
   subnotificar mortes por ação policial [HIPÓTESE]." (nunca "letalidade policial")
<!-- r8f6:vi0:s11:fim -->

## 12. Afirmações proibidas

- Qualquer taxa por raça a partir desta ficha.
- "Os homicídios estão bem registrados" (completude ≠ classificação correta da causa).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nada por raça calculado). Convenções de ano, UF e ignorado iguais às da SA0 §13. Causas pelos 3 primeiros caracteres de `CAUSABAS`: homicídio = X85–Y09 ou Y35–Y36 (como o EF5 R2); intervenção legal = Y35; indeterminada = Y10–Y34. `ESC` ignorada = `ESC` ∉ {1,…,5}; 15–29 = `IDADE` 415–429. Peso da indeterminada por ano × UF = Y10–Y34 ÷ (homicídio + Y10–Y34), sem raça. Limite de reclassificação: razão de contagens N ÷ B (N = 2 + 4, B = 1) de homicídios com 0% e com 100% dos Y10–Y34 da mesma raça somados, por ano, Brasil. Regra de 20%: UF-ano listada. Y35: contagem nacional por raça (Branca, Preta, Parda, Negra, Indígena) por ano; célula < 20 → triênios 2016–18, 2019–21, 2022–24 (2015 sozinho fica fora). **Verificação:** completude nacional 2022 em homicídio, Y35 e Y10–Y34, peso da indeterminada 2022 e `ESC` ignorada 2022 em DuckDB SQL escrito à parte (1e-9); % ignorada dos homicídios 15–29 por UF em 2022 reproduz a coluna do EF5 R2 (1e-9). |

## 14. Decisões do Felipe

- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["VI0"]`). Texto público só na Fase 8.
