# Ficha de pesquisa — `EF8` · Síntese: mapa do funil educacional e pontos de parada

| Campo | Valor |
|---|---|
| ID no plano | `EF8` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Não estima nada novo: monta o mapa a partir das saídas
> de EF1–EF7 com regras fixadas aqui.

## 1. Pergunta

Em cada elo do funil (acesso → permanência → conclusão do EF → EM → ingresso no superior → conclusão → salário), qual é a
diferença Branca × Negra, com que incerteza, com que tipo de evidência, qual fator observado mais a acompanha, e onde a
cadeia de porquês para por falta de dado?

## 2. Tipo

`M`/síntese. Organiza resultados das fichas EF1–EF7; não acrescenta estimação.

## 3. Estimando

Uma tabela (e um diagrama gerado por script a partir dela) com uma linha por elo e as colunas:

| Coluna | Origem |
|---|---|
| Elo | EF1 (T0, P, T1–T4) e EF7 (salário) |
| Diferença Branca − Negra (p.p. ou %) e IC | EF1 / EF7 |
| ln-razão da transição e classificação ("difere/igual/indeterminado") | EF1 |
| Classe da evidência | regra abaixo |
| Fator mais associado | EF2–EF6 (o de maior redução da diferença pela regra da ficha de origem; "nenhum testado" se não houver) |
| Ponto de parada | a última pergunta "por quê?" com dado, e o dado que faltaria para a seguinte |
| Pendências de dado novo | lista (com o pedido que seria necessário) |

**Cadeia de porquês (regra 10)** para cada elo que "difere": nível 1 (o quê, EF1) → nível 2 (onde, EF3/EF6) → nível 3
(acompanhado de quê: EF2, EF4, EF5) → nível 4 (por que esse fator difere por raça) → … até o dado acabar. Cada nível com
pergunta, dado, hipótese, o que refutaria e resultado; o último nível registrado como **"limite do dado"**.

## 4. População

A de cada ficha de origem.

## 5. Método

- **Classe da evidência (regra pré-fixada):** **descritiva** (diferença sem condicionamento); **associacional**
  (diferença condicional ou reponderada com regra decidida); **quase-causal** (só se houver desenho com variação
  exógena e saída decidida — nesta fase só o G1, e com C3 = C ele é **não identificado**); **não identificada** (dado
  existe, mas a regra não decide ou o desenho não identifica).
- **Consistência (aceite):** cada número do mapa é lido por script do parquet/CSV da ficha de origem (nada digitado);
  conflitos entre fichas (p. ex. EF1 diz "igual" num elo e EF6 diz "evasão domina") são listados numa seção
  "Conflitos" com as duas leituras, sem resolver por escolha.
- **Verificação independente:** o mapa é regenerado duas vezes por caminhos distintos (script de síntese × leitura
  direta dos arquivos de origem em DuckDB) e comparado célula a célula (1e-9).
- Sem FDR próprio (herda das fichas).

## 6. Dados

Saídas de EF1–EF7 em `docs/auditoria/r8_f5_*` e `data/processed`.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Um elo concentra a diferença** | um elo dominante no EF1 com classe ≥ associacional |
| H2 | **A diferença é difusa** ao longo do funil | nenhum elo dominante; vários "difere" |

## 8. O que refutaria

H1 refutada se o EF1 der "empate" ou nenhum elo dominante; H2 refutada se der um elo dominante. Conflito não resolvido
entre fichas sobre o elo dominante impede decidir e é dito assim.

## 9. Armadilhas

- **Somar parcelas de fichas diferentes** (escalas e populações distintas): proibido; cada linha na escala da origem.
- **Dar "fator mais associado" como causa.**
- **Pontos de parada como fim da explicação** (regra 10).

## 10. Resultados

<!-- r8f5:ef8:inicio -->
Gerado por `src/auditoria/r8_f5_fichas.py` a partir de `r8_f5_ef8_*.csv/json` (que `r8_f5_ef8.py` monta dos
CSV/JSON de EF1–EF7, leituras L1–L10 da §13). Nada estimado de novo. Cada linha na escala da origem; **nenhuma soma
entre linhas**. "Fator mais associado" = menor R (diferença condicional ÷ bruta) entre as análises da L4 com classe
decidida; é associação, não causa (regra 4).

**Mapa do funil — janela principal 2025T3–2026T2** (S = salário, EF7, P1 da manchete, 25–64):

| Elo | Diferença Branca − Negra [IC 95%] | ln-razão [IC] · EF1 | Classe da diferença | Classe da evidência | Fator mais associado (R = condicional ÷ bruta) | Ponto de parada |
|---|---|---|---|---|---|---|
| T0 acesso: frequenta (6–14) | 0,0 p.p. [−0,1; 0,1] | 0,000 [−0,001; 0,001] · igual | descritiva | **descritiva** | nenhum testado | PP EF1 |
| P permanência: frequenta \| EF e EM incompleto (15–17) | 0,6 p.p. [−0,5; 1,6] | 0,006 [−0,005; 0,017] · igual | descritiva | **descritiva** | nenhum testado | PP EF1 |
| τ1 conclusão do EF aos 16 | 7,0 p.p. [5,6; 8,4] | 0,081 [0,065; 0,097] · difere | descritiva | **não identificada** | nenhum decidido | PP EF3, EF5 |
| τ2 EM \| EF, aos 19 | 10,8 p.p. [9,0; 12,6] | 0,138 [0,114; 0,161] · difere | descritiva | **associacional** | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4) — R 0,571, persiste (EF4; nível acumulado, 25–64, PNAD 2014) | PP EF3, EF4, EF5 |
| τ3 ingresso no superior \| EM, 18–24 | 17,8 p.p. [16,6; 19,0] | 0,430 [0,402; 0,459] · difere | descritiva | **associacional** | renda domiciliar per capita (terços de VD5008) — R 0,666, não suficiente (EF5 R4; o próprio elo) | PP EF5, EF6 |
| τ4 conclusão do superior \| ingresso, 25–29 | 11,8 p.p. [9,9; 13,6] | 0,180 [0,151; 0,209] · difere | descritiva | **associacional** | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4) — R 0,638, persiste (EF4; nível acumulado, 25–64, PNAD 2014) | PP EF6, EF4 |
| S salário: hiato de renda, P1 da manchete, 25–64 | 67,6% [64,6; 70,7] (PPML); 0,446 lp [0,434; 0,459] | R = 0,469 (PPML), 0,427 (log) | descritiva | **associacional** | instrução (trilha; maior elo Shapley τ3) — R 0,469, A maior parte fica dentro do nível (EF7; o próprio elo) | PP EF7 |

**Mapa — 2016:**

| Elo | Diferença Branca − Negra [IC 95%] | ln-razão [IC] · EF1 | Classe da diferença | Classe da evidência | Fator mais associado (R = condicional ÷ bruta) | Ponto de parada |
|---|---|---|---|---|---|---|
| T0 acesso: frequenta (6–14) | 0,4 p.p. [0,3; 0,6] | 0,004 [0,003; 0,006] · igual | descritiva | **descritiva** | nenhum testado | PP EF1 |
| P permanência: frequenta \| EF e EM incompleto (15–17) | 1,5 p.p. [1,1; 2,0] | 0,016 [0,011; 0,021] · igual | descritiva | **descritiva** | nenhum testado | PP EF1 |
| τ1 conclusão do EF aos 16 | 14,0 p.p. [12,5; 15,6] | 0,191 [0,169; 0,212] · difere | descritiva | **associacional** | rede × área × UF (dentro) — R 0,382, concentrado em rede/área (EF3; precursor (distorção idade-série)) | PP EF3, EF5 |
| τ2 EM \| EF, aos 19 | 13,5 p.p. [11,6; 15,4] | 0,202 [0,173; 0,231] · difere | descritiva | **associacional** | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4) — R 0,571, persiste (EF4; nível acumulado, 25–64, PNAD 2014) | PP EF3, EF4, EF5 |
| τ3 ingresso no superior \| EM, 18–24 | 17,5 p.p. [16,3; 18,7] | 0,450 [0,420; 0,481] · difere | descritiva | **associacional** | renda domiciliar per capita (terços de VD5008) — R 0,551, não suficiente (EF5 R4; o próprio elo) | PP EF5, EF6 |
| τ4 conclusão do superior \| ingresso, 25–29 | 12,5 p.p. [10,7; 14,3] | 0,201 [0,171; 0,232] · difere | descritiva | **associacional** | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4) — R 0,638, persiste (EF4; nível acumulado, 25–64, PNAD 2014) | PP EF6, EF4 |
| S salário: hiato de renda, P1 da manchete, 25–64 | 77,3% [71,4; 83,2] (PPML); 0,494 lp [0,475; 0,513] | R = 0,524 (PPML), 0,455 (log) | descritiva | **associacional** | instrução (trilha; maior elo Shapley τ1) — R 0,524, A maior parte acompanha a trilha (EF7; o próprio elo) | PP EF7 |

Leitura das colunas: a diferença de cada elo é **descritiva** (sem condicionamento). A classe da evidência é a da
linha (L6): associacional quando alguma análise ligada decidiu; não identificada quando as análises ligadas não
decidiram; descritiva sem análise ligada. Nenhuma linha é quase-causal: o único desenho com variação exógena da
fase (G1, cotas) tem saída C do C3 (não identificado) e fica em "outros testados" do τ3. EF4 (origem) entra em τ2 e
τ4 como **nível acumulado aos 25–64 na PNAD 2014** — não é a transição do elo nem a janela da linha; está dito na
coluna.

**Elo dominante e decisão (§7–§8, L3 e L7):**

| Janela | Elo dominante (ln N4, 25–29) | Decidido (IC da diferença ao 2º exclui 0) |
|---|---|---|
| 2012 | τ3 | sim |
| 2016 | τ3 | sim |
| 2025T3–2026T2 | τ3 | sim |

Na janela principal, τ3 supera o 2º elo em 0,323 da parcela [0,261; 0,385]: **H2 (difusa)
refutada**. A linha τ3 tem classe **associacional** (fator: renda domiciliar per capita (terços de VD5008)) →
**H1 não refutada**. Conflitos que bloqueiam pela L7 (mesma pergunta, janela principal): 0.
**Leitura alternativa da L7** (qualquer conflito c1–c2, em qualquer janela, bloqueia): não decidido (conflito em c1 2016, c2 2016, c2 2025T3-2026T2).
A diferença entre as duas leituras é toda do EF7: no hiato de **renda**, a educação básica (τ1 + τ2) pesa mais que o
superior em log nas duas janelas e em PPML em 2016, e o maior elo de 2016 é τ1. Na pergunta do EF1 (escolaridade), τ3
é dominante nas três janelas.

**Conflitos (L7; listados com as duas leituras, sem escolher):**

| Checagem | Janela | Leitura A | Leitura B | Situação | Bloqueia a decisão? |
|---|---|---|---|---|---|
| c1 | 2025T3–2026T2 | EF1: elo dominante de ln(N4_B/N4_N) = τ3 | EF7 PPML: maior Shapley do hiato de renda = τ3 | consistente | não |
| c2 | 2025T3–2026T2 | EF1: τ3 + τ4 ≥ 50% de ln(N4_B/N4_N): sim | EF7 PPML: (τ3 + τ4) − (τ1 + τ2) = 4,31 [3,43; 5,19] | consistente | não |
| c1 | 2025T3–2026T2 | EF1: elo dominante de ln(N4_B/N4_N) = τ3 | EF7 log: maior Shapley do hiato de renda = τ3 | consistente | não |
| c2 | 2025T3–2026T2 | EF1: τ3 + τ4 ≥ 50% de ln(N4_B/N4_N): sim | EF7 log: (τ3 + τ4) − (τ1 + τ2) = −0,0095 [−0,0140; −0,0050] | conflito | não |
| c1 | 2016 | EF1: elo dominante de ln(N4_B/N4_N) = τ3 | EF7 PPML: maior Shapley do hiato de renda = τ1 | conflito | não |
| c2 | 2016 | EF1: τ3 + τ4 ≥ 50% de ln(N4_B/N4_N): sim | EF7 PPML: (τ3 + τ4) − (τ1 + τ2) = −5,06 [−6,03; −4,09] | conflito | não |
| c1 | 2016 | EF1: elo dominante de ln(N4_B/N4_N) = τ3 | EF7 log: maior Shapley do hiato de renda = τ1 | conflito | não |
| c2 | 2016 | EF1: τ3 + τ4 ≥ 50% de ln(N4_B/N4_N): sim | EF7 log: (τ3 + τ4) − (τ1 + τ2) = −0,0756 [−0,0809; −0,0703] | conflito | não |
| c3 | 2025T3–2026T2 | EF1: dominante = τ3 | EF6: acesso domina | consistente | não |
| c3 | 2016 | EF1: dominante = τ3 | EF6: acesso domina | consistente | não |
| c4 | 2016 | EF1: τ1 difere | EF3: distorção aparece no 3º EF | consistente | não |
| c4 | 2025T3–2026T2 | EF1: τ1 difere | EF3: distorção aparece no 6º EF | consistente | não |
| c5 | 2025T3–2026T2 | EF1: P igual | EF2,30: não refutada: b1 − b0 > 0 (IC excluindo 0) nas duas raças em 2 de 2 janelas | perguntas diferentes | não |
| c5 | 2016 | EF1: P igual | EF2,30: não refutada: b1 − b0 > 0 (IC excluindo 0) nas duas raças em 2 de 2 janelas | perguntas diferentes | não |

**Cadeia de porquês (regra 10), janela principal, elos que diferem:**

| Elo | Nível | Pergunta | Dado | Hipótese | O que refutaria | Resultado |
|---|---|---|---|---|---|---|
| τ1 | 1 | O elo τ1 difere entre Branca e Negra? | EF1 | difere | IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7) | difere: 7,00 p.p. [5,59; 8,41] |
| τ1 | 2 | Onde, na trajetória, a diferença do elo se forma? | EF3 parte A | regras das fichas de origem | ver ficha de origem | distorção aparece no 6º EF (nos anos finais) |
| τ1 | 3 | Com que fator observado a diferença diminui mais? | EF2–EF6 | algum fator reduz a diferença a menos da metade | R da origem com classe 'persiste'/'não suficiente' | nenhum decidido — candidatas: EF3 distorção 2+, anos iniciais: R 0,4550 (indeterminado); EF3 distorção 2+, anos finais: R 0,3690 (indeterminado); EF5 R4 τ1 EF completo aos 16 (Visita 5 2025): R 0,6010 (indeterminado) |
| τ1 | 4 | Por que esse fator (ou o resto) difere por raça? | nenhum nesta trilha | — | — | limite do dado: EF3+EF5 |
| τ2 | 1 | O elo τ2 difere entre Branca e Negra? | EF1 | difere | IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7) | difere: 10,80 p.p. [8,97; 12,63] |
| τ2 | 2 | Onde, na trajetória, a diferença do elo se forma? | EF3 parte A | regras das fichas de origem | ver ficha de origem | distorção aparece no 6º EF; dentro de rede × área × UF no médio: indeterminado |
| τ2 | 3 | Com que fator observado a diferença diminui mais? | EF4 | algum fator reduz a diferença a menos da metade | R da origem com classe 'persiste'/'não suficiente' | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4): R 0,5710 (persiste; nível acumulado, 25–64, PNAD 2014) |
| τ2 | 4 | Por que esse fator (ou o resto) difere por raça? | nenhum nesta trilha | — | — | limite do dado: EF3+EF4+EF5 |
| τ3 | 1 | O elo τ3 difere entre Branca e Negra? | EF1 | difere | IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7) | difere: 17,77 p.p. [16,56; 18,98] |
| τ3 | 2 | Onde, na trajetória, a diferença do elo se forma? | EF6 | regras das fichas de origem | ver ficha de origem | acesso domina (s3 = 0,7020); segmentação baixa |
| τ3 | 3 | Com que fator observado a diferença diminui mais? | EF5 R4 | algum fator reduz a diferença a menos da metade | R da origem com classe 'persiste'/'não suficiente' | renda domiciliar per capita (terços de VD5008): R 0,6660 (não suficiente; o próprio elo) |
| τ3 | 4 | Por que esse fator (ou o resto) difere por raça? | nenhum nesta trilha | — | — | limite do dado: EF5+EF6 |
| τ4 | 1 | O elo τ4 difere entre Branca e Negra? | EF1 | difere | IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7) | difere: 11,78 p.p. [9,92; 13,65] |
| τ4 | 2 | Onde, na trajetória, a diferença do elo se forma? | EF6 | regras das fichas de origem | ver ficha de origem | evasão: não identificado pela declaração |
| τ4 | 3 | Com que fator observado a diferença diminui mais? | EF4 | algum fator reduz a diferença a menos da metade | R da origem com classe 'persiste'/'não suficiente' | origem (escolaridade e ocupação dos pais, UF e área aos 15; S4): R 0,6380 (persiste; nível acumulado, 25–64, PNAD 2014) |
| τ4 | 4 | Por que esse fator (ou o resto) difere por raça? | nenhum nesta trilha | — | — | limite do dado: EF6+EF4 |
| S | 1 | O elo S difere entre Branca e Negra? | EF7 | difere | IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7) | difere (EF7: hiato > 0): 67,62% [64,55; 70,69] (PPML); 0,4462 lp |
| S | 2 | Onde, na trajetória, a diferença do elo se forma? | EF7.1 | regras das fichas de origem | ver ficha de origem | hiato dentro do nível maior no superior completo (ver EF7 §10) |
| S | 3 | Com que fator observado a diferença diminui mais? | EF7 | algum fator reduz a diferença a menos da metade | R da origem com classe 'persiste'/'não suficiente' | instrução (trilha; maior elo Shapley τ3): R 0,4690 (A maior parte fica dentro do nível; o próprio elo) |
| S | 4 | Por que esse fator (ou o resto) difere por raça? | nenhum nesta trilha | — | — | limite do dado: EF7 |

**Pontos de parada** (copiados da §11 aprovada de cada ficha; o de EF1 fixado na L8):

- **PP EF1** (T0, P): a PNADC não vê o que vem antes do fundamental (pré-escola, alfabetização) nem a frequência efetiva; para T0/P seria preciso registro escolar com frequência por aluno
- **PP EF3** (τ1, τ2): o fluxo individual por raça (reprovação, abandono, transição série a série do mesmo aluno) e a comparação dentro da mesma escola e série não existem no dado público (Desvio 38). O que seria preciso: microdado de matrícula com cor/raça e identificador de aluno (INEP, acesso restrito/SEDAP [a confirmar]). Disciplina, expectativa de professores e discriminação na escola não são observadas: lacuna, não ausência (EF5-R6).
- **PP EF5** (τ1, τ2, τ3): nenhuma rival é testada causalmente; um "relevante" não exclui os outros nem se soma a eles; faltam registro escolar de disciplina por cor/raça, gravidez com data relativa ao abandono (painel) e homicídio no entorno da escola (lacuna, não fim da explicação).
- **PP EF4** (τ2, τ4): a PNAD 2014 não observa qualidade da escola, rede, renda dos pais aos 15 nem discriminação; o suplemento só existe em 2014. O que seria preciso: um suplemento de mobilidade recente ou painel longitudinal com origem e trajetória escolar (lacuna, não fim da explicação).
- **PP EF6** (τ3, τ4): o Censo Superior não acompanha o aluno (sem trajetória individual nem cor estável entre ingresso e conclusão); a PNADC não separa abandono de transferência nem diz o curso. Seria preciso o painel de alunos do INEP (trajetória por aluno, acesso restrito [a confirmar]) com a cor do ingresso fixada.
- **PP EF7** (S): dentro do nível, a PNADC não vê qualidade da escola, curso, instituição, rede de contatos nem o tratamento no mercado de trabalho; "dentro do nível" não é "mesma educação". Seria preciso ligar, por pessoa, a trajetória escolar (Censo Escolar/Censo Superior: escola, curso, IES) ao vínculo e salário (RAIS) — acesso restrito [a confirmar].

**O que exige dado novo** (união dos itens acima; pedidos [a confirmar]):

| Fonte | Dado que falta | Pedido |
|---|---|---|
| EF1 | registro escolar com frequência por aluno (pré-escola e EF) | INEP: microdado de matrícula identificado [a confirmar] |
| EF3 | microdado de matrícula com cor/raça e identificador de aluno (fluxo individual, mesma escola e série) | INEP, acesso restrito/SEDAP [a confirmar] |
| EF4 | suplemento de mobilidade recente ou painel longitudinal com origem e trajetória escolar | IBGE (novo suplemento) [a confirmar] |
| EF5 | registro escolar de disciplina por cor/raça | INEP/redes estaduais [a confirmar] |
| EF5 | gravidez com data relativa ao abandono (painel) | ligação SINASC × matrícula [a confirmar] |
| EF5 | homicídio no entorno da escola | SIM georreferenciado × Censo Escolar [a confirmar] |
| EF6 | painel de alunos do Censo Superior com a cor do ingresso fixada | INEP, acesso restrito [a confirmar] |
| EF7 | trajetória escolar (escola, curso, IES) ligada por pessoa a vínculo e salário (RAIS) | INEP + MTE, acesso restrito [a confirmar] |

**Diagrama** (gerado do `r8_f5_ef8_mapa.csv`, janela principal):

```mermaid
flowchart LR
  N0["T0 acesso: frequenta (6–14)<br/>B − N: 0,0 p.p.<br/>descritiva · nenhum testado<br/>parada: EF1"]
  N1["P permanência: frequenta | EF e EM incompleto (15–17)<br/>B − N: 0,6 p.p.<br/>descritiva · nenhum testado<br/>parada: EF1"]
  N2["τ1 conclusão do EF aos 16<br/>B − N: 7,0 p.p.<br/>não identificada · nenhum decidido<br/>parada: EF3, EF5"]
  N3["τ2 EM | EF, aos 19<br/>B − N: 10,8 p.p.<br/>associacional · origem R 0,57<br/>parada: EF3, EF4, EF5"]
  N4["τ3 ingresso no superior | EM, 18–24<br/>B − N: 17,8 p.p.<br/>associacional · renda domiciliar per capita R 0,67<br/>parada: EF5, EF6"]
  N5["τ4 conclusão do superior | ingresso, 25–29<br/>B − N: 11,8 p.p.<br/>associacional · origem R 0,64<br/>parada: EF6, EF4"]
  N6["S salário: hiato de renda, P1 da manchete, 25–64<br/>B − N: 67,6%<br/>associacional · instrução R 0,47<br/>parada: EF7"]
  N0 --> N1
  N1 --> N2
  N2 --> N3
  N3 --> N4
  N4 --> N5
  N5 --> N6
```

**Verificação (regra 3, L10):** 135 de 135 células refeitas em DuckDB SQL direto das fontes (sem importar o
script de síntese): números a 1e-9, textos idênticos (`r8_f5_ef8_verif.csv`). A verificação refaz as diferenças,
IC, ln-razões e classes do EF1, as células de S, a seleção do fator (EF3, EF5 R4, EF4) e o elo dominante. Os números
de origem já tinham segundo cálculo nas fichas EF1–EF7.
<!-- r8f5:ef8:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef8:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("seção 11 do EF8 aprovada; vale a leitura principal"; ver seção 14). Texto público só na Fase 8.

- Mapa: "Na trajetória escolar (PNAD Contínua, 2025T3–2026T2), o acesso à escola aos 6–14 anos e a frequência aos
  15–17 de quem está entre o fundamental e o médio são praticamente iguais entre brancos e negros. A diferença aparece
  na conclusão e no ingresso: 7,0 p.p. na conclusão do fundamental aos 16, 10,8 p.p. na
  conclusão do médio aos 19 (entre quem terminou o fundamental), 17,8 p.p. no ingresso no superior aos
  18–24 (entre quem terminou o médio) e 11,8 p.p. na conclusão do superior aos 25–29 (entre quem
  ingressou)." Cada número é a diferença na proporção que passa **naquele** elo; não se somam. [VERIFICADO]
- Elo dominante: "Na diferença de superior completo aos 25–29, o ingresso no superior entre quem terminou o médio é o
  elo de maior peso, em 2012, 2016 e 2025–26." Sempre com o par: "no hiato de renda, a educação básica pesa tanto ou
  mais (em log; e em 2016 nas duas escalas)". [VERIFICADO; conflito c1/c2 dito]
- Fatores: "Entre os fatores observados com regra decidida, nenhum deixa menos de
  57% da diferença do elo na janela recente: renda domiciliar per capita no ingresso no
  superior (67%) e origem familiar nos níveis médio e superior de adultos em 2014
  (57% e 64%). No fundamental, nenhum fator decidiu em
  2025–26 (em 2016, rede × área × UF deixava 38%
  da diferença de distorção)." "Deixa X%" = diferença condicional ÷ bruta, associação no dado disponível, não "o que
  aconteceria se". [INFERIDO; covariáveis ligadas à raça, regra 4]
- Classe: "Nenhum elo tem evidência quase-causal nesta trilha; o efeito das cotas no ingresso segue não identificado
  (Fase 4, C3 = C)." [VERIFICADO]
- Pontos de parada: cada elo tem o seu (tabela da §10), sempre como "limite do dado, não fim da explicação";
  a lista do que exige dado novo vai junto em qualquer versão pública do mapa (§12).
- Proibido (§12): "o funil explica o hiato de renda"; somar elos de escalas diferentes; omitir as colunas de classe ou
  de ponto de parada; fechar qualquer ramo com "isso é/não é racismo"; "fator mais associado" como causa.
<!-- r8f5:ef8:s11:fim -->

## 12. Afirmações proibidas

- "Isso é racismo" ou "isso não é racismo" como fecho de qualquer ramo (regra 10).
- "O funil explica o hiato de renda".
- Juntar elos de escalas diferentes numa só porcentagem.
- Omitir a coluna de ponto de parada ou a de classe da evidência em qualquer versão pública do mapa.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de gerar o mapa** (L1–L10 abaixo). Não é pré-registro cego: EF1–EF7 já rodaram e têm a §11 aprovada; os números de origem são conhecidos. Por isso a L7 manda mostrar ao lado o resultado da leitura alternativa. |

**Leituras fixadas em 20/11/2026 (antes de gerar o mapa; nada estimado de novo):**

- **L1 · Linhas e janelas.** Sete linhas, nesta ordem: T0 acesso (frequenta, 6–14), P permanência (frequenta \| EF
  completo e EM incompleto, 15–17), τ1 conclusão do EF aos 16, τ2 EM \| EF aos 19, τ3 ingresso \| EM aos 18–24, τ4
  conclusão \| ingresso aos 25–29 (as seis do EF1, `tipo` = "elo no tempo", `comparacao` = "Branca / Negra") e S salário
  (EF7, P1 da manchete, 25–64). Janela principal 2025T3–2026T2; 2016 em linhas próprias (mesmas colunas). Sem 2012 (o
  EF7 não roda 2012).
- **L2 · Colunas numéricas, sempre na escala da origem.** Elos do EF1: diferença Branca − Negra em p.p. (`dif_pp`,
  IC = ± 1,959964 × `ep_dif_pp`), ln-razão (`estimativa`, IC da origem) e a classe "difere/igual/indeterminado" da
  origem. S: hiato PPML em % (`h0`, IC de `Negra|PPML|h|0` em `r8_f5_ef7_caminhos.csv`) e em log (lp, idem), razão da
  trilha R nas duas escalas. Nenhuma soma entre linhas.
- **L3 · Elo dominante.** Do EF1 (`particao_principal`, 25–29, ingresso c3, rival Negra): `dominante`, e
  `dif_maior_segunda` ± 1,959964 × `ep_dif`. Dominante "decidido" se esse IC exclui 0; senão "empate". Lido nas três
  janelas; a decisão usa a principal; as outras vão como consistência.
- **L4 · Análises ligadas a cada elo (fixo).** Tipo de desfecho entre parênteses.
  - T0, P: nenhuma (EF1 "igual").
  - τ1: EF3 "dentro de rede × área × UF" anos iniciais e anos finais (distorção, precursor); EF5 R4 τ1 (o próprio elo).
  - τ2: EF3 "dentro" médio (precursor); EF5 R4 τ2 (o próprio elo); EF5 R3 transição EF→EM e N2 aos 19 (rural ×
    urbano; o próprio elo); EF4 médio (nível acumulado, 25–64, PNAD 2014).
  - τ3: EF5 R4 τ3 (o próprio elo); EF6 acesso × evasão e segmentação por tipo (onde, não fator).
  - τ4: EF6 pseudo-coorte (evasão; o próprio elo); EF4 superior (nível acumulado, 25–64, PNAD 2014).
  - S: EF7 regra §5 (R) e Shapley.
  - Fora da seleção de fator, listadas em "outros testados" da linha: EF2 (trabalho 14–19 → linhas P e τ2), EF3 regra B
    (ecológica → τ1 e τ2), EF5 R1 (gravidez/cuidado → τ2), EF5 R2 (homicídio → τ2, descritivo), EF4.3 (território por
    UF → τ2 e τ4, sem regra), G1 (cotas → τ3, saída C, não identificado).
- **L5 · Fator mais associado.** Entre as análises da L4 com **classe decidida** pela regra da origem (não
  "indeterminado", "não identificado…" nem "sem diferença bruta detectada") **e** que dão uma razão R = diferença
  condicional (ou reponderada) ÷ bruta, a de menor R na janela principal (EF5 R4 usa 2025 = principal; EF4 = 2014,
  única; EF4 com o menor R entre as versões A e B). Sem nenhuma: "nenhum decidido" e as candidatas listadas. Classe
  "não relevante" (R3) é decidida mas não dá R: vai em "outros testados". O fator é "associado a", nunca causa.
- **L6 · Classe da evidência da linha.** A diferença em si é sempre descritiva (coluna própria). Classe da linha:
  **associacional** se a L5 achou fator decidido; **não identificada** se há análise ligada na L4 e nenhuma decidiu;
  **descritiva** se não há análise ligada; **quase-causal** nunca nesta fase (G1 com C3 = C fica como "não
  identificado" em "outros testados").
- **L7 · Conflitos e decisão H1/H2.** Conflito = duas fichas que, na mesma janela, apontam elos ou sentidos diferentes
  para a mesma pergunta. Checagens fixas: (c1) dominante do EF1 × maior Shapley do EF7 PPML e log (2016 e 2025T3–2026T2);
  (c2) EF1 H3 (τ3 + τ4 ≥ 50% de ln N4) × EF7 log (τ1 + τ2 > τ3 + τ4); (c3) EF1 τ3 dominante × EF6 "acesso domina";
  (c4) EF1 τ1 "difere" × EF3 série de aparecimento; (c5) EF1 P "igual" × EF2 trabalho precede saída. Todas listadas
  com as duas leituras, sem escolher. **Decisão (§8):** H2 refutada se o dominante da janela principal é decidido; H1
  não refutada se, além disso, a linha dele tem classe ≥ associacional; dominante decidido com classe abaixo → "H1 não
  decidida pela classe". "Conflito sobre o elo dominante" que impede decidir = outra ficha aponta, **na janela
  principal e para a pergunta do EF1 (diferença de escolaridade)**, outro elo dominante; a pergunta do EF7 (renda) é
  outra, então c1/c2 entram em Conflitos mas não bloqueiam. **Leitura alternativa** (qualquer conflito de c1–c2 em
  qualquer janela bloqueia) calculada e mostrada ao lado.
- **L8 · Ponto de parada e dado novo.** O texto do ponto de parada de cada linha é o item "Ponto de parada" da §11
  aprovada das fichas de origem, copiado por script: τ1 ← EF3 + EF5; τ2 ← EF3 + EF4 + EF5; τ3 ← EF5 + EF6; τ4 ← EF6 + EF4; S ← EF7. T0 e P (EF1 não tem o item): "a PNADC não vê o que vem antes do fundamental
  (pré-escola, alfabetização) nem a frequência efetiva; para T0/P seria preciso registro escolar com frequência por
  aluno". A lista "dado novo" é a união dos "seria preciso/faltam" desses itens, cada um com o pedido.
- **L9 · Cadeia de porquês (regra 10).** Para τ1–τ4 e S (as que "diferem"): nível 1 o quê (EF1/EF7), nível 2 onde
  (EF3/EF6), nível 3 acompanhado de quê (EF2/EF4/EF5), nível 4 por que o fator difere por raça (sem dado nesta trilha →
  "limite do dado"). Cada nível: pergunta, dado, hipótese, o que refutaria, resultado (resultado lido dos JSON/CSV).
- **L10 · Verificação (regra 3) e diagrama.** O mapa sai de `src/auditoria/r8_f5_ef8.py` (pandas sobre os JSON/CSV)
  e é refeito por `r8_f5_ef8_verif.py` lendo os mesmos arquivos em DuckDB SQL (`read_csv_auto`, `read_json`), sem
  importar o primeiro; comparação célula a célula: números a 1e-9, textos idênticos. Diagrama = Mermaid na §10, gerado
  do CSV do mapa, com classe e ponto de parada em cada nó (§12).

## 14. Decisões do Felipe

- 20/11/2026 — "seção 11 do EF8 aprovada; vale a leitura principal". A §11 vale como redigida (a13b496). Para a
  decisão H1/H2 vale a leitura principal da L7: conflitos com o EF7 (pergunta sobre renda) ficam listados, mas não
  bloqueiam. Resultado: H2 refutada, H1 não refutada (τ3 dominante, classe associacional). A leitura alternativa
  ("não decidido") continua registrada na §10.
