# Ficha de pesquisa — `SA2` · Mortalidade infantil, materna e pré-natal por raça (SIM e SINASC)

| Campo | Valor |
|---|---|
| ID no plano | `SA2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Infantil: raça do recém-nascido no denominador, raça da mãe
> como sensibilidade (Desvio 54 (a)). Pré-natal exige reextrair colunas dos `.dbc` do SINASC já guardados. Depende de SA0.

## 1. Pergunta

A mortalidade infantil, a mortalidade materna e o acesso ao pré-natal diferem entre negros e brancos, e a diferença do
pré-natal persiste entre mães da mesma UF e idade?

## 2. Tipo

`D`/`C`. Registro administrativo; nenhuma afirmação causal.

## 3. Estimando

- **TMI** (óbitos < 1 ano por 1.000 nascidos vivos), neonatal (0–27 dias) e pós-neonatal (28–364 dias), por raça g ∈
  {Branca, Preta, Parda, Negra, Indígena}, Brasil, 2015–2024 (série inteira é registro ÷ registro; sem Censo).
  Numerador: SIM, `RACACOR` da criança; denominador: SINASC, `RACACOR` do recém-nascido (principal) ou `RACACORMAE`
  (sensibilidade). Por UF: 2022–2024 agregados (contagens pequenas).
- **RMM** (óbitos maternos por 100 mil nascidos vivos): `CAUSABAS` O00–O95 e O98–O99, mulheres 10–49 [a confirmar uso
  de `OBITOGRAV`/`OBITOPUERP` só como sensibilidade]; numerador = raça da mulher (SIM), denominador = raça da mãe
  (SINASC). Brasil e grande região; triênios 2015–17, 2018–19 (biênio), 2020–21 (covid, à parte), 2022–24.
- **Pré-natal** (SINASC, por raça da mãe): % de nascidos vivos com 7+ consultas [variável `CONSULTAS` categoria 4 ou
  `CONSPRENAT` ≥ 7; a confirmar no dicionário] e % com início no 1º trimestre (`MESPRENAT` ≤ 3 [a confirmar]), 2015–2024.
- **Razões Negra ÷ Branca** (TMI, RMM) e **diferenças Negra − Branca** (pré-natal, p.p.).
- **Persistência (pré-natal):** diferença Negra − Branca padronizada por UF × faixa de idade da mãe (< 20, 20–34, 35+)
  e, à parte, também por escolaridade da mãe (`ESCMAE2010`; mediadora: só "associado a").

## 4. População

Nascidos vivos de mães residentes (SINASC) e óbitos de residentes (SIM), 2015–2024, UF de residência. Exclusões: raça
ignorada (contada pela SA0); Amarela fora.

## 5. Método

- **Incerteza:** Poisson para as contagens de óbitos com denominador de nascidos vivos tratado como fixo; IC da razão pelo
  delta do log; pré-natal como proporção binomial (Wilson) e diferença por delta.
- **Regras (pré-fixadas):**
  - **TMI e RMM, 2022–24:** "maior entre negros" se o IC 95% da razão N ÷ B ficar acima de 1; "menor" se abaixo; senão
    "não detectada".
  - **Pré-natal 7+ consultas e início no 1º trimestre, 2024:** "persiste" se a diferença padronizada por UF × idade da mãe
    tiver IC excluindo 0 e for ≥ 50% da bruta; "acompanha a composição" se < 50% da bruta com IC excluindo 50%;
    senão "indeterminado". A padronização com escolaridade é relatada como "associado a", fora da regra.
- **Família de testes (FDR):** 4 regras (TMI, RMM, 2 de pré-natal), BH a 5%.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** < 20 óbitos na célula não publica taxa; Indígena só nacional.
- **Verificação independente:** ≥ 5 números (TMI Negra e Branca 2022–24; RMM N ÷ B 2022–24; % 7+ consultas Negra e
  Branca 2024) em DuckDB SQL direto dos parquets (1e-9); nascidos vivos e óbitos infantis nacionais por raça de 2022
  contra o TabNet quando acessível (tolerância 0).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| SIM | `IDADE`, `SEXO`, `RACACOR`, `CAUSABAS`, `CODMUNRES`, `DTOBITO` (+ `OBITOGRAV`, `OBITOPUERP` a reextrair) | 2015–2024 | `datasus/sim` | público |
| SINASC | `RACACOR`, `RACACORMAE`, `IDADEMAE`, `ESCMAE2010`, `CODMUNRES` (+ `CONSULTAS`, `CONSPRENAT`, `MESPRENAT` a reextrair) | 2015–2024 | `datasus/sinasc` (`.dbc` guardados) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Desvantagem negra em TMI, RMM e pré-natal | razões > 1; diferenças de pré-natal negativas para negras |
| H2 | Diferença de pré-natal acompanha onde e com que idade as mães têm filhos | "acompanha a composição" |
| H3 | Diferença infantil é artefato da raça atribuída à criança | razão com raça do RN muito diferente da razão com raça da mãe (relatado, sem regra) |

## 8. O que refutaria

H1 em cada desfecho: razão "não detectada" ou "menor". H2: "persiste". Ambas as saídas são possíveis.

## 9. Armadilhas

- **Raça da criança no óbito** atribuída por terceiros; **raça do RN** no SINASC atribuída pela equipe ou pela mãe [a
  confirmar instrução de preenchimento]. Sem linkage SIM–SINASC (não público).
- **Sub-registro de óbitos infantis** maior no Norte/Nordeste; a TMI do registro não é a estimada pelo IBGE.
- **Mortalidade materna**: sub-declaração da causa; covid 2020–21 muda o nível.
- **Escolaridade da mãe é mediadora** (regra 4).
- Pré-natal registrado ≠ qualidade do pré-natal.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "Bebês negros morrem mais por causa de X" (nenhuma causa é identificada).
- "A diferença de pré-natal é explicada pela escolaridade da mãe".
- TMI do registro apresentada como TMI estimada oficial.
- Razão infantil sem dizer qual raça entrou no denominador (RN ou mãe).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |

## 14. Decisões do Felipe

_(só com o que ele disser)_
