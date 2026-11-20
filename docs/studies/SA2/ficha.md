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
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma taxa ou proporção por raça calculada; vistos só códigos e contagens gerais sem raça do SINASC 2023–24 e do SIM 2024: `CONSULTAS` ∈ {1, 2, 3, 4, 9, vazio}; `MESPRENAT` 01–09, 99, vazio; `CONSPRENAT` 0–99; `ESCMAE2010` 0–5, 9, vazio; `IDADEMAE` 8–99; `IDADE` < 1 ano com dias até 29 e meses até 11; `OBITOGRAV` 1/2/9/vazio; `OBITOPUERP` 1/2/3/9/vazio; O96 e O97 existem, A34/M830 ausentes em 2022–24, F53 = 1 — e as saídas da SA0). **Desvio 60 (a):** a regra da TMI passa de 2022–24 para **2023 + 2024**; 2015–2022 "não avaliável" no nacional (SA0); série nacional só 2023 e 2024; 2015–2022 só por UF, UF-anos ≤ 10%, descritivo. **Comuns** (como SA0/SA1): UF = 2 primeiros dígitos de `CODMUNRES` (fora das 27 → excluído e contado); raça aparada 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2, 4}, 3 fora, ignorada ∉ {1,…,5} (fora, contada); grande região = 1º dígito da UF. **SIM:** ano = `substr(DTOBITO,5,4)`; < 1 ano = `IDADE` 1º dígito 0–3; **neonatal** = 1º dígito 0 ou 1, ou 2 com dias (dígitos 2–3) < 28; **pós-neonatal** = 2 com dias ≥ 28 ou 3; dias não numéricos → excluído e contado. **Materno (principal)** = `CAUSABAS` 3 primeiros em O00–O95 ou O98–O99, `SEXO` '2', `IDADE` 410–449 (= SA0); O96/O97 fora. **Materno (sensibilidade)** = principal + A34, F53, M830 e, se `OBITOGRAV` = '1' ou `OBITOPUERP` = '1', B20–B24, D392, E230. **SINASC:** ano = `substr(DTNASC,5,4)`; raça do RN = `RACACOR`, da mãe = `RACACORMAE`. **Exclusão de UF (SA0):** na TMI, UF-ano sai do numerador e do denominador se `uf_acima_10` no SIM "< 1 ano" **ou** no SINASC do campo usado no denominador ("recem-nascido" no principal, "mae" na sensibilidade); na RMM, se fora no SIM "materno" ou no SINASC "mae"; no pré-natal, se fora no SINASC "mae"; contagens de UF-anos excluídos relatadas. **TMI:** óbitos < 1 ano da raça g ÷ nascidos vivos com `RACACOR` = g (× 1.000), mesmo conjunto de UF-anos; neonatal e pós-neonatal ao lado, sem regra; por UF com 2023 + 2024 somados, só UFs dentro nos dois anos. **RMM:** óbitos maternos da raça g ÷ nascidos vivos com `RACACORMAE` = g (× 100.000); períodos 2015–17, 2018–19, 2020–21 (covid, à parte), 2022–24 (regra); Brasil e grande região. **Pré-natal (raça da mãe, 2024 na regra; 2015–2024 descritivo):** 7+ consultas = `CONSULTAS` '4' ÷ `CONSULTAS` ∈ {1,…,4} (9/vazio fora, contados); sensibilidade `CONSPRENAT` ≥ 7 ÷ `CONSPRENAT` 0–98. 1º trimestre = `MESPRENAT` ∈ {01, 02, 03} ÷ (`MESPRENAT` 01–09 **ou** `CONSULTAS` '1', sem pré-natal contado como não iniciado no 1º trimestre); sensibilidade só com `MESPRENAT` 01–09. Idade da mãe: `IDADEMAE` < 20, 20–34, 35+ (99/nulo fora, contado). Escolaridade: `ESCMAE2010` 0–5 e "ignorada" (9/vazio) como 7ª categoria. **Padronização direta:** estratos UF × faixa de idade; peso w_s = nascidos vivos de 2024 no estrato (todas as raças, inclusive ignorada) ÷ total; estrato sem N ou sem B sai e os pesos são renormalizados (contados). pad = Σ w_s (p_N,s − p_B,s); bruta = p_N − p_B. **Incerteza:** TMI/RMM: óbitos Poisson, nascidos vivos fixos; IC da taxa exato (gama); Var(ln R) = 1/D_N + 1/D_B, IC Wald no log, p de z = ln R ÷ EP. Pré-natal: Wilson para p; células binomiais independentes; Var(pad) = Σ w_s² [p_N,s(1 − p_N,s)/n_N,s + p_B,s(1 − p_B,s)/n_B,s]; K = (pad − 0,5 × bruta) × sinal(bruta), com a variância do contraste linear célula a célula (as duas quantidades vêm das mesmas células). **Regras:** TMI e RMM "maior"/"menor" se o IC excluir 1 **e** q_BH < 0,05 (IC exclui 1 com q ≥ 0,05 → "indeterminado (FDR)"); senão "não detectada". Pré-natal: se o IC da bruta incluir 0 → "indeterminado"; "persiste" se o IC de pad excluir 0, q_BH < 0,05 e pad ÷ bruta ≥ 0,5; "acompanha a composição" se pad ÷ bruta < 0,5 e o IC de K ficar abaixo de 0; senão "indeterminado". **FDR:** BH nos 4 p (ln R TMI, ln R RMM, pad 7+, pad 1º trimestre). Padronização com escolaridade (UF × idade × escolaridade) e `CONSPRENAT` relatadas fora da regra. **Verificação:** TMI Negra e Branca 2023–24 e razão; RMM N ÷ B 2022–24; % 7+ Negra e Branca 2024; pad 7+ 2024 e seu EP, em DuckDB SQL escrito à parte direto dos parquets (1e-9; EP 1e-6); TabNet (nascidos vivos 2023 por cor do RN e óbitos < 1 ano 2023 por cor, Brasil, tolerância 0): tentado; se inacessível, registrado como não verificado. |

## 14. Decisões do Felipe

- 20/11/2026 — Desvio 60 (TMI 2022–24 × SA0 "não avaliável" até 2022): "(a) 2023–24" → regra da TMI em
  2023 + 2024, UF-anos > 10% fora; série nacional só 2023–2024; 2015–2022 só por UF, descritivo. Decidido antes de rodar.
