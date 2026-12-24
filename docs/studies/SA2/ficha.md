# Ficha de pesquisa — `SA2` · Mortalidade infantil, materna e pré-natal por raça (SIM e SINASC)

| Campo | Valor |
|---|---|
| ID no plano | `SA2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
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
- **RMM** (óbitos maternos por 100 mil nascidos vivos): `CAUSABAS` O00–O95 e O98–O99, mulheres 10–49 [uso
  de `OBITOGRAV`/`OBITOPUERP` só como sensibilidade, fixado na §13]; numerador = raça da mulher (SIM), denominador = raça da mãe
  (SINASC). Brasil e grande região; triênios 2015–17, 2018–19 (biênio), 2020–21 (covid, à parte), 2022–24.
- **Pré-natal** (SINASC, por raça da mãe): % de nascidos vivos com 7+ consultas [variável `CONSULTAS` categoria 4 ou
  `CONSPRENAT` ≥ 7; fixado na §13] e % com início no 1º trimestre (`MESPRENAT` ≤ 3; fixado na §13), 2015–2024.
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

<!-- r8f6:sa2:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa2.py`; leituras da §13 e Desvio 60 (a) em ee3af42; código em
484de3d). Nascidos vivos 2015–2024: 27.489.150; óbitos < 1 ano: 338.787; óbitos maternos
(principal): 17.252. Nenhum registro com UF ou idade < 1 ano inválida.

**Regras pré-fixadas (família de 4, BH a 5%)** [VERIFICADO]:

| regra | estimativa | IC 95% | q (BH, 4 testes) | saída |
|---|---|---|---|---|
| TMI N/B 2023+24 (RN) | 0,743 | [0,729; 0,756] | 6.1e-218 | **menor entre negros** |
| RMM N/B 2022-24 | 1,156 | [1,079; 1,239] | 4.2e-05 | **maior entre negros** |
| Pre-natal 7+ consultas 2024 (pad UF x idade) | −4,29 p.p. | [−4,43; −4,14] | 0.0e+00 | **persiste** |
| Pre-natal 1o trimestre 2024 (pad UF x idade) | −4,04 p.p. | [−4,16; −3,91] | 0.0e+00 | **persiste** |

**TMI, 2023 + 2024, Brasil sem as UF-anos > 10%** (denominador pela raça do RN: fora 2023: RR, MA, PI, CE, RN, AL, BA, ES, GO; 2024: RR, AP, TO, MA, PI, RN, ES, GO; pela raça da mãe, as
mesmas e o CE em 2024). Óbitos < 1 ano por mil nascidos vivos; células "razão" = N÷B, Preta÷B etc. [VERIFICADO]:

| denominador | componente | TMI Branca | Negra · IC razão · razão | Preta | Parda | Indígena |
|---|---|---|---|---|---|---|
| raça do RN | infantil | 14,11 | 10,48 · [0,73; 0,76] 0,743 | 5,56 · [0,38; 0,41] 0,394 | 11,23 · [0,78; 0,81] 0,796 | 24,43 · [1,63; 1,84] 1,732 |
| raça do RN | neonatal | 9,14 | 7,27 · [0,78; 0,81] 0,796 | 3,71 · [0,38; 0,43] 0,406 | 7,82 · [0,84; 0,88] 0,856 | 12,10 · [1,22; 1,44] 1,324 |
| raça do RN | posneonatal | 4,96 | 3,20 · [0,62; 0,67] 0,645 | 1,85 · [0,34; 0,41] 0,373 | 3,41 · [0,66; 0,71] 0,687 | 12,32 · [2,28; 2,70] 2,482 |
| raça da mãe | infantil | 14,11 | 10,51 · [0,73; 0,76] 0,744 | 5,55 · [0,37; 0,41] 0,394 | 11,30 · [0,79; 0,82] 0,801 | 24,75 · [1,65; 1,86] 1,753 |
| raça da mãe | neonatal | 9,16 | 7,30 · [0,78; 0,82] 0,797 | 3,71 · [0,38; 0,43] 0,405 | 7,87 · [0,84; 0,88] 0,859 | 12,26 · [1,23; 1,46] 1,339 |
| raça da mãe | posneonatal | 4,95 | 3,21 · [0,63; 0,67] 0,648 | 1,84 · [0,34; 0,40] 0,372 | 3,43 · [0,67; 0,72] 0,692 | 12,48 · [2,31; 2,75] 2,520 |

- A TMI **registrada** de crianças negras é **menor** que a de brancas: razão 0,743 [0,729; 0,756]
  → H1 refutada na TMI. Com a raça da mãe no denominador, 0,744: **H3, na forma pré-registrada (razão RN ≠
  razão mãe), não aparece**. Pretos (0,39) abaixo de pardos
  (0,80); Indígena 1,73, maior que Branca,
  sobretudo no pós-neonatal. [VERIFICADO]
- **Por UF (2023 + 2024, UFs dentro nos dois anos; 16 UFs):** razão N÷B abaixo de 1 em **todas**, de
  0,33 (AC) a 0,91
  (RJ). A razão nacional abaixo de 1 **não** é composição entre UFs. [VERIFICADO]
- **Série:** Brasil 2023 0,747, 2024 0,737. 2015–2022 só por UF (UF-anos
  ≤ 10%, ≥ 20 óbitos nos dois grupos): 119 UF-anos, 0 com razão > 1. Descritivo; sem teste de tendência.
- **Exploratória (acrescentada depois de ver o resultado; fora do FDR):** com todos os 1.903
  óbitos < 1 ano sem cor alocados a Negra (e os 51.019 nascidos vivos sem cor a Branca),
  a razão sobe só a 0,829; no extremo oposto, 0,666. **Os ignorados não invertem o
  sinal.** [VERIFICADO]
- **Cadeia de porquês.** Por que a TMI registrada de crianças negras é menor? (1) Composição entre UFs? Refutada: < 1 em
  todas as UFs avaliáveis. (2) Óbitos sem cor? Refutada como explicação única: o extremo não inverte. (3) A cor da criança
  no óbito (informada por terceiros, muitas vezes por quem preenche a DO) e a do recém-nascido no SINASC (informada no
  parto) podem divergir de forma sistemática — por exemplo, criança registrada parda no nascimento e branca no óbito
  [HIPÓTESE]; a razão RN × mãe não testa isso, porque o viés estaria no numerador. Testar exige linkage SIM–SINASC, que
  não é público → **ponto de parada: limite do dado**. (4) Sub-registro de óbitos infantis maior entre negros dentro da UF
  [HIPÓTESE; sem dado para medir]. Nenhuma dessas leituras é "crianças negras morrem menos".

**RMM (óbitos maternos por 100 mil nascidos vivos), Brasil** (UF-anos fora pela SA0 materno ∪ SINASC mãe) [VERIFICADO]:

| período | RMM Branca | Negra (N÷B; IC) | Preta | Parda | Indígena | N÷B c/ A34, F53, M830, HIV… |
|---|---|---|---|---|---|---|
| 2015-17 | 50,9 | 62,5 (1,23; [1,15; 1,31]) | 110,8 (2,18; [1,96; 2,41]) | 57,2 (1,12; [1,05; 1,20]) | 118,5 (2,33; [1,85; 2,93]) | 1,230 |
| 2018-19 | 48,1 | 59,4 (1,23; [1,14; 1,33]) | 101,9 (2,12; [1,87; 2,40]) | 54,3 (1,13; [1,04; 1,22]) | 95,4 (1,98; [1,48; 2,65]) | 1,233 |
| 2020-21 (covid) | 89,9 | 92,2 (1,02; [0,96; 1,09]) | 156,2 (1,74; [1,57; 1,92]) | 83,9 (0,93; [0,87; 1,00]) | 124,1 (1,38; [1,07; 1,77]) | 1,024 |
| 2022-24 | 48,5 | 56,1 (1,16; [1,08; 1,24]) | 86,5 (1,78; [1,60; 1,98]) | 51,7 (1,07; [0,99; 1,15]) | 122,8 (2,53; [2,06; 3,11]) | 1,155 |

- 2022–24: N÷B 1,156 [1,079; 1,239] → **"maior entre negros"**; o excesso
  vem de **pretas** (1,78); pardas
  1,07 [0,99; 1,15]
  (IC inclui 1). A definição ampliada não muda nada relevante.
- **Por região, 2022–24** (descritivo, sem regra) [VERIFICADO]:

| região, 2022–24 | N÷B | IC | Preta÷B | Parda÷B |
|---|---|---|---|---|
| Norte | 0,54 | [0,42; 0,68] | 1,14 | 0,51 |
| Nordeste | 0,70 | [0,60; 0,82] | 1,08 | 0,66 |
| Sudeste | 1,18 | [1,05; 1,31] | 1,86 | 1,02 |
| Sul | 1,32 | [1,07; 1,61] | 2,15 | 1,10 |
| Centro-Oeste | 0,99 | [0,78; 1,25] | 1,40 | 0,95 |

  No Norte e no Nordeste a RMM registrada de mulheres negras fica **abaixo** da de brancas, e acima no Sudeste e no Sul:
  o resultado nacional > 1 não vale em todas as regiões. O mesmo viés numerador × denominador da TMI pode atuar aqui
  [HIPÓTESE].

**Pré-natal, 2024, raça da mãe** (UF-anos fora pela SA0 "mãe": CE em 2024). Diferença Negra − Branca em p.p.;
K = (pad − 0,5 × bruta) × sinal(bruta) [VERIFICADO]:

| indicador | padronização | % Negra | % Branca | bruta (p.p.) | padronizada [IC] (p.p.) | pad ÷ bruta | IC de K (p.p.) | estratos fora |
|---|---|---|---|---|---|---|---|---|
| 7+ consultas | UF x idade | 76,6 | 85,0 | −8,34 | −4,29 [−4,43; −4,14] | 0,514 | 0,006; 0,223 | 0 |
| 7+ consultas | UF x idade x escolaridade | 76,6 | 85,0 | −8,34 | −2,16 [−2,32; −2,00] | 0,259 | −2,139; −1,877 | 28 |
| 7+ consultas (CONSPRENAT) | UF x idade | 77,3 | 85,3 | −8,04 | −4,19 [−4,33; −4,04] | 0,521 | 0,058; 0,273 | 0 |
| 7+ consultas (CONSPRENAT) | UF x idade x escolaridade | 77,3 | 85,3 | −8,04 | −2,07 [−2,23; −1,91] | 0,257 | −2,084; −1,822 | 27 |
| 1o trimestre | UF x idade | 83,4 | 89,5 | −6,03 | −4,04 [−4,16; −3,91] | 0,669 | 0,924; 1,114 | 0 |
| 1o trimestre | UF x idade x escolaridade | 83,4 | 89,5 | −6,03 | −2,17 [−2,31; −2,02] | 0,359 | −0,967; −0,732 | 28 |
| 1o trimestre (so MESPRENAT) | UF x idade | 84,6 | 90,0 | −5,46 | −3,67 [−3,79; −3,55] | 0,673 | 0,848; 1,035 | 0 |
| 1o trimestre (so MESPRENAT) | UF x idade x escolaridade | 84,6 | 90,0 | −5,46 | −1,93 [−2,07; −1,79] | 0,354 | −0,914; −0,682 | 27 |

- **7+ consultas:** bruta −8,3 p.p.; padronizada por UF × idade −4,3 p.p.
  → **"persiste"**, mas **no limite**: pad ÷ bruta = 0,514, e o IC de K
  [0,006; 0,223] mal exclui 0 — a parcela que fica é indistinguível de metade.
- **1º trimestre:** bruta −6,0 p.p.; padronizada −4,0 p.p. (razão 0,67)
  → **"persiste"** com folga → H2 refutada nos dois indicadores.
- **Com escolaridade da mãe (fora da regra; mediadora):** a diferença padronizada cai para −2,2 p.p. (7+) e
  −2,2 p.p. (1º trimestre), 0,26 e 0,36 da bruta: a
  diferença está **associada a** escolaridade; o que sobra não é discriminação medida nem ausência dela.
- `CONSPRENAT` e "1º trimestre só com `MESPRENAT`" dão o mesmo quadro.
- **Série 2015–2024 (UF × idade, p.p.; descritiva)** — a diferença encolhe à metade em dez anos:

| ano | 7+ bruta | 7+ pad | 1º tri bruta | 1º tri pad |
|---|---|---|---|---|
| 2015 | −17,8 | −9,7 | −11,2 | −7,5 |
| 2016 | −17,4 | −9,3 | −11,2 | −7,4 |
| 2017 | −16,7 | −8,6 | −11,0 | −7,2 |
| 2018 | −15,4 | −8,0 | −10,3 | −6,8 |
| 2019 | −14,1 | −7,3 | −9,6 | −6,2 |
| 2020 | −14,9 | −7,4 | −9,6 | −6,2 |
| 2021 | −12,4 | −6,6 | −8,5 | −5,5 |
| 2022 | −11,0 | −6,0 | −7,8 | −5,2 |
| 2023 | −9,7 | −5,0 | −6,9 | −4,6 |
| 2024 | −8,3 | −4,3 | −6,0 | −4,0 |

**Hipóteses:** H1 refutada na TMI (registrada), não refutada na RMM e no pré-natal; H2 refutada (pré-natal "persiste");
H3 (forma pré-registrada) não aparece; a forma que importa (viés no numerador) não é testável sem linkage.

**EMD** (2,80 × EP): TMI, razão detectável ≈ 1,027; RMM, razão detectável ≈ 1,10; pré-natal, 0,20 p.p. (7+).

Verificação independente (`r8_f6_verif_sa2.csv`): **36 de 38** dentro da tolerância (maior diferença 1.0e+00). Inclui nascidos vivos e óbitos < 1 ano de 2023 e 2024 por cor conferidos com o
TabNet/DATASUS (tolerância 0; cópia em `docs/auditoria/r8_f6_sa2_tabnet.txt`): 36 de 38 ok; **divergem**
Óbitos < 1 ano 2023, ignorada (parquet × TabNet): 1.956 × 1.957; Óbitos < 1 ano 2023, total (parquet × TabNet): 32.016 × 32.017 — 1 óbito a mais no
TabNet só na categoria sem cor de 2023 (há registros com `IDADE` 999, idade ignorada, em 2023; o TabNet deve classificar
um deles como < 1 ano por outro campo [HIPÓTESE]). As cinco cores batem exatamente; nenhuma taxa por cor usa esse registro
(Desvio 61).
<!-- r8f6:sa2:fim -->

## 11. Afirmações permitidas

<!-- r8f6:sa2:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "Em 2024, 77% das mães negras e 85% das brancas fizeram 7 ou mais consultas de
   pré-natal. Comparando mães da mesma UF e da mesma faixa de idade, a diferença cai de 8,3 para
   4,3 pontos; em 2015, era de 18
   pontos." (registro de consultas, não qualidade do pré-natal; nunca "explicado pela escolaridade")
2. "Começar o pré-natal no 1º trimestre: 83% das mães negras e 89% das brancas em 2024;
   entre mães da mesma UF e idade, a diferença é de 4,0 pontos."
3. "Em 2022–2024, a mortalidade materna registrada de mulheres negras foi 16% maior que a
   de brancas; a de mulheres pretas, 78% maior. No Norte e
   no Nordeste, a registrada de negras ficou abaixo da de brancas." (sempre com a frase regional e "registrada")
4. TMI por raça: **nenhuma frase pública** proposta. Se o Felipe quiser uma, só esta: "No registro, a mortalidade infantil
   de crianças negras aparece menor que a de brancas em todas as UFs avaliáveis; como a cor no óbito e no nascimento é
   informada por pessoas diferentes e não há ligação pública entre os dois registros, esse número não permite dizer que
   crianças negras morrem menos." (com a TMI registrada ≠ TMI estimada pelo IBGE)
<!-- r8f6:sa2:s11:fim -->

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
| 2026-11-20 | Claude Code | Rodada (484de3d + commit desta data). **Exploratória acrescentada depois de ver a TMI N ÷ B < 1:** limites com os óbitos < 1 ano e os nascidos vivos sem cor alocados aos extremos (`r8_f6_sa2_exploratoria_ignorados.csv`), fora do FDR e da regra. Conferência TabNet de 2023–2024 acrescentada à verificação (Desvio 61). |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): uso de `OBITOGRAV`/`OBITOPUERP`, `CONSULTAS`/`CONSPRENAT` e `MESPRENAT` já fixados na §13 |

## 14. Decisões do Felipe

- 20/11/2026 — Desvio 60 (TMI 2022–24 × SA0 "não avaliável" até 2022): "(a) 2023–24" → regra da TMI em
  2023 + 2024, UF-anos > 10% fora; série nacional só 2023–2024; 2015–2022 só por UF, descritivo. Decidido antes de rodar.
- 20/11/2026 — Desvio 61 (1 óbito sem cor em 2023, parquet × TabNet): "siga com suas recomendações" → (a) diferença de
  definição registrada, nada regerado. §11 segue como proposta (sem aprovação explícita).
- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["SA2"]`). Texto público só na Fase 8.
