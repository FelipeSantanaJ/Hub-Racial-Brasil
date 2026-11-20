# Ficha de pesquisa — `VI0` · Qualidade do campo raça nos óbitos por violência (SIM)

| Campo | Valor |
|---|---|
| ID no plano | `VI0` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, regra de entrada) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- Qualquer taxa por raça a partir desta ficha.
- "Os homicídios estão bem registrados" (completude ≠ classificação correta da causa).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nada por raça calculado). Convenções de ano, UF e ignorado iguais às da SA0 §13. Causas pelos 3 primeiros caracteres de `CAUSABAS`: homicídio = X85–Y09 ou Y35–Y36 (como o EF5 R2); intervenção legal = Y35; indeterminada = Y10–Y34. `ESC` ignorada = `ESC` ∉ {1,…,5}; 15–29 = `IDADE` 415–429. Peso da indeterminada por ano × UF = Y10–Y34 ÷ (homicídio + Y10–Y34), sem raça. Limite de reclassificação: razão de contagens N ÷ B (N = 2 + 4, B = 1) de homicídios com 0% e com 100% dos Y10–Y34 da mesma raça somados, por ano, Brasil. Regra de 20%: UF-ano listada. Y35: contagem nacional por raça (Branca, Preta, Parda, Negra, Indígena) por ano; célula < 20 → triênios 2016–18, 2019–21, 2022–24 (2015 sozinho fica fora). **Verificação:** completude nacional 2022 em homicídio, Y35 e Y10–Y34, peso da indeterminada 2022 e `ESC` ignorada 2022 em DuckDB SQL escrito à parte (1e-9); % ignorada dos homicídios 15–29 por UF em 2022 reproduz a coluna do EF5 R2 (1e-9). |

## 14. Decisões do Felipe

_(só com o que ele disser)_
