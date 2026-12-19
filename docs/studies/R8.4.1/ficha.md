# Ficha de pesquisa — `R8.4.1` · G1 por identificação parcial: média pré-lei, limites [Y1b, Y1c], curva de poder da regra e retrodesign

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.1` (`docs/rumo8/FASE_4_causal_g1.md`, tarefas 4.1, 4.2 e 4.3; Anexo A, problemas 2 e 3; critério C3 do Anexo C; reescreve as seções 5 e 8 do `G1`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego.** Já publicados (G1, seção 10;
> base 2012, janela 2016–2019): Y1 +9,0 (EP 3,25), Y1b −5,0, Y1c +17,5, Y3 −22,5; δ de 2009, 2010 e 2011 = +5,0,
> +4,6, +2,9. Contra a média de 2009–2011, a Passada B obteve +4,9 (IC −1,4 a 11,1) [VERIFICADO pela Passada B;
> conta: 9,04 − 4,15]. EMD da G6 = 8,5 p.p. (simulação só com 2009–2012). O que esta ficha muda é **a regra**, não os
> dados: o G1 tinha uma regra que não podia afirmar efeito (Passada B); passa a valer o C3, fixado pelo Felipe antes
> da Fase 2.

## 1. Pergunta

Contra a média pré-lei, quanto a Lei 12.711 mudou a % de negros entre os ingressantes das federais tratadas, e o que
o conjunto identificado pelos dois tratamentos dos não declarados permite concluir? Se o efeito verdadeiro fosse 0, 5
ou 9 p.p., com que probabilidade a regra concluiria cada uma das três saídas?

## 2. Tipo

`Q` (DiD com identificação parcial). Não permite concluir efeito no sistema (deslocamento, H4 do G1) nem separar a
subcota racial da reserva por escola pública.

## 3. Estimando

- **Desfechos:** Y1, Y1b, Y1c, Y2, Y3 do G1 (definições inalteradas; `bloco_g.painel_g1`).
- **Contraste principal (base "média pré-lei"):** θ_pre(y, J) = média_{k∈J} δ_k − média_{k∈{2009, 2010, 2011}} δ_k,
  com δ_k do event study do G1 (base 2012, ponderado pelos ingressantes de 2012). É o efeito contra a média de
  2009–2011, como pede a tarefa 4.2; 2012 fica fora da média por ser o ano que a Passada B apontou como atípico no
  controle e por ser o ano da lei.
- **Alternativas reportadas ao lado (fora da decisão):** base 2012 (θ = média_J δ_k, o número publicado) e base 2011
  (θ = média_J δ_k − δ_2011).
- **Janelas:** 2013–2015, **2016–2019 (principal)**, 2020–2023.
- **Conjunto identificado.** Seja u = Y3/100 a parcela sem cor e q a parcela de negros entre os não declarados. A %
  negra verdadeira é T = Y1c + q·u. **Hipótese de identificação (declarada):** q constante entre instituições e anos.
  Então θ_T = θ_Y1c + q·θ_Y3 ∈ [mín(θ_Y1b, θ_Y1c); máx(θ_Y1b, θ_Y1c)], e θ_Y1b − θ_Y1c = θ_Y3 (identidade exata,
  mesma amostra e pesos; conferida no código). Com θ_Y3 < 0, Y1b é o limite inferior e Y1c o superior, como no C3.
- **Limites de pior caso (só reportados):** q livre por célula (Manski): no limite inferior, Y1c nas células com peso
  positivo no contraste e Y1b nas de peso negativo; no superior, o inverso. Não entram na decisão (o C3 fala de Y1b e
  Y1c); mostram quanto a hipótese de q constante pesa.

## 4. População

A do G1: painel balanceado 2009–2023; 73 federais tratadas (sem reserva étnica ≥ 5% em 2009–2012) e 40 estaduais e
municipais de controle. Coortes de adoção conferidas nesta sessão só na variável de tratamento (sem desfecho):
tratadas 2013 (30), 2014 (16), 2015 (12), 2016–2020 (13), nunca (2); 15 dos 40 controles adotam depois de 2012
[VERIFICADO: `painel_g1`, 14/11/2026; bate com a Passada B].

## 5. Método

- **EP:** CR1 completo por instituição (`bloco_g.fator_cr1`, Fase 1) e bootstrap por instituição estratificado (999,
  semente do G1). A decisão usa o **maior** dos dois (regra do G1, mantida).
- **Regra de decisão (C3, Anexo C, sem alteração), na base média pré-lei, janela 2016–2019:**
  - **A — "aumentaram"** se o limite inferior do IC 95% de θ_Y1b for > 0;
  - **B — "não aumentaram de forma relevante"** se o limite superior do IC 95% de θ_Y1c for < 2 p.p.;
  - **C — "não identificado: o conjunto identificado inclui 0 e +X p.p."** nos demais casos, X = limite superior do
    IC 95% de θ_Y1c. Se A e B ocorrerem juntas (só possível com θ_Y3 > 0), vale C.
  - IC bilateral de 95% em cada limite, como o C3 escreve. O IC de Imbens–Manski para o conjunto (usado no C1 pelo
    Desvio 18) é reportado ao lado, sem decidir.
  - A conclusão da manchete exige que o co-principal Callaway–Sant'Anna (R8.4.4) chegue à mesma saída; se divergirem,
    vale C.
- **Curva de poder da regra (tarefa 4.1, aceite):** (θ̂_Y1b, θ̂_Y1c) ~ normal bivariada com covariância da
  distribuição bootstrap conjunta (mesmas reamostragens para os dois desfechos) e médias θ_Y1c = τ − q·θ_u,
  θ_Y1b = τ + (1 − q)·θ_u, onde τ é o efeito verdadeiro em T. Grade: τ ∈ {0, 2, 5, 9}; q ∈ {0,25; 0,5; 0,75};
  θ_u ∈ {0; −10; θ̂_Y3 observado}. Para cada ponto, P(A), P(B), P(C) com a regra acima e os EPs realizados fixos.
  Cálculo pela CDF normal bivariada (`scipy`) e conferido por simulação (10⁶ sorteios, tolerância 0,005 absoluta).
  **"Pode ocorrer"** = probabilidade ≥ 5% em pelo menos um ponto da grade. Se alguma saída não puder ocorrer em
  nenhum ponto, ou só puder com θ_u = 0, a ficha diz isso e eu registro como desvio para o Felipe: o C3 está
  congelado e a regra 1 do mestre manda reescrever regra que não decide; quem resolve o conflito é ele.
- **EMD pelo EP realizado (tarefa 4.3):** EMD = (z₀,₉₇₅ + z₀,₈₀) × EP de θ_pre(Y1, 2016–2019); também para Y1b e Y1c.
  Substitui o 8,5 da G6 (simulação com 4 anos).
- **Retrodesign (Gelman–Carlin):** com s = EP realizado, para D ∈ {0, 2, 3, …, 10} p.p.: poder =
  Φ(−1,96 − D/s) + 1 − Φ(1,96 − D/s); erro de sinal = Φ(−1,96 − D/s) / poder; exagero esperado se significativo
  M = E[|θ̂| | |θ̂| > 1,96 s] / D (integral numérica; conferida por simulação de 10⁶ sorteios, tolerância 1% relativa).
  Para Y1 (principal) e para Y1b e Y1c.
- **Pré-tendência:** Wald de δ_2009 = δ_2010 = δ_2011 = 0 (como no G1) e Wald de "δ_2009, δ_2010, δ_2011 iguais à sua
  média" (2 g.l., a hipótese relevante para a base média pré-lei); δ_2012 contra a média pré-lei reportado.
- **Família de testes (FDR):** base média pré-lei × {Y1, Y1b, Y1c, Y2, Y3} × {2013–2015, 2016–2019, 2020–2023}
  = 15 testes, BH. Bases 2012 e 2011 ficam fora (alternativas). A família do G1 (12 testes, sem Y1c) é substituída
  por esta; a decisão C3 usa IC 95% sem ajuste, como o C3 escreve.
- **Verificação independente (regra 3):** δ_k e EP CR1 reestimados com `statsmodels` (WLS com dummies, `cov_type =
  "cluster"`, que aplica G/(G−1)·(n−1)/(n−k)) — tolerância 1e-9 no ponto e 1e-6 no EP; contrastes θ_pre recalculados
  a partir dos δ da implementação independente; identidade θ_Y1b − θ_Y1c = θ_Y3 (1e-9); curva de poder e retrodesign
  por simulação (tolerâncias acima).

## 6. Dados

`data/raw/externos/parquet/censo_superior_ies_2009_2023.parquet` (INEP, Censo da Educação Superior; o do G1). Nada
novo a baixar.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A lei aumentou o ingresso negro mesmo no pior tratamento dos não declarados** | saída A |
| H2 | **Sem aumento relevante** (o salto de Y1 é declaração) | saída B |
| H3 | **Não identificado** (os dados não separam efeito de declaração) | saída C |
| H4 | **Base 2012 atípica** (o +9,0 vem do ano-base) | θ_pre(Y1) ≤ θ_2012(Y1) − 3 p.p. e Wald de igualdade pré-lei não rejeitado |

## 8. O que refutaria

- As saídas A, B e C são exaustivas e mutuamente exclusivas pela regra da seção 5; a que ocorrer é registrada sem
  reinterpretação.
- H4 refutada se θ_pre(Y1) > θ_2012(Y1) − 3 p.p. (limiar escolhido agora: perto de 1 EP).
- A curva de poder não testa hipótese; ela qualifica a regra. Se a regra não puder produzir alguma saída (seção 5),
  isso vai para o relatório e para o Felipe, sem mudança no C3.

## 9. Armadilhas

- **q constante** é hipótese forte (quem não declara pode ter mudado com a lei: antes, mais da metade; depois, os que
  restam). Por isso os limites de pior caso ao lado.
- **Base média pré-lei** troca o viés do ano atípico por mais variância (média de 3 coeficientes com EP próprio); a
  troca está medida, não presumida.
- **EP de 2016–2019** é de 113 conglomerados; o bootstrap pode ser maior que o CR1 (regra do maior).
- **Retrodesign** usa o EP realizado como verdadeiro (subestima a incerteza do próprio EP).
- **Adoção gradual** (25% ao ano até 2016; Lei 12.711, art. 8º, conferido na [R8.4.4](../R8.4.4/ficha.md) §10.1) — 2013–2015 mistura implantação; por isso
  2016–2019 é a principal.

## 10. Resultados

Rodado em 14/11/2026 (código c478409, antes de rodar; base média com anos estimados em 0b2f754, Desvio 36;
`src/auditoria/r8_f4_g1.py`; saídas `docs/auditoria/r8_f4_g1_*`; tabela `g1_cotas_federais` regenerada).

**10.1 Contrastes, janela 2016–2019** (EP = maior entre CR1 e bootstrap; IC 95%):

| Desfecho | Base média 2009–2011 (principal) | Base 2012 | Base 2011 |
|---|---|---|---|
| Y1 | **4,89** (−1,37 a 11,14) | 9,04 (2,67 a 15,41) | 6,19 (0,02 a 12,35) |
| Y1b (limite inferior) | **−3,44** (−19,10 a 12,22) | −5,02 (−21,35 a 11,31) | −1,17 (−16,87 a 14,53) |
| Y1c (limite superior) | **14,63** (4,40 a 24,86) | 17,46 (9,25 a 25,68) | 16,20 (5,07 a 27,33) |
| Y2 | 21,79 (−0,24 a 43,81) | 17,09 (−4,82 a 39,01) | 12,83 (−12,91 a 38,57) |
| Y3 | −18,07 (−38,94 a 2,80) | −22,48 (−40,64 a −4,32) | −17,37 (−40,44 a 5,70) |

A base 2012 reproduz o G1 publicado (Y1 9,0; Y1b −5,0; Y1c +17,5; Y3 −22,5) e a média pré-lei reproduz a Passada B
(Y1 +4,9, IC −1,4 a 11,1) [VERIFICADO]. Identidade θ_Y1b − θ_Y1c = θ_Y3 em todas as bases e janelas (máx. 4e-13).
EP de Y1 na base média: CR1 3,19, bootstrap 3,00 (vale o CR1).

**10.2 Regra C3 (base média, 2016–2019): saída C — "não identificado: o conjunto identificado inclui 0 e +24,9 p.p."**
LI95(Y1b) = −19,10 (não > 0); LS95(Y1c) = 24,86 (não < 2). Conjunto em ponto: [−3,4; 14,6]; IC de Imbens–Manski
[−16,6; 23,2] (c = 1,65), ao lado. **Todas as 9 combinações base × janela dão C.** O co-principal escalonado (R8.4.4)
também dá C → **manchete C** [VERIFICADO].

**10.3 Limites de pior caso (q livre por célula; só reportados):** [−68,3; 79,5] na base média, 2016–2019. Sem a
hipótese de q constante, o dado não diz quase nada sobre T [VERIFICADO: pesos lineares conferidos, a'y = θ̂ a 1e-9].

**10.4 Curva de poder da regra** (`r8_f4_g1_poder.csv`; covariância bootstrap conjunta: DP 7,28 e 5,05, correlação
−0,25; EPs da regra 7,99 e 5,22). P(A) / P(B) / P(C), q = 0,5 (com θ_u = 0, q não importa):

| θ_u | τ = 0 | τ = 2 | τ = 5 | τ = 9 |
|---|---|---|---|---|
| 0 | 0,013 / 0,049 / 0,938 | 0,028 / 0,019 / 0,952 | 0,071 / 0,003 / 0,926 | 0,180 / 0,000 / 0,820 |
| −10 | 0,002 / 0,004 / 0,993 | 0,005 / 0,001 / 0,994 | 0,016 / 0,000 / 0,984 | 0,055 / 0,000 / 0,945 |
| θ̂_Y3 = −18,1 | 0,000 / 0,000 / 0,999 | 0,001 / 0,000 / 0,999 | 0,003 / 0,000 / 0,997 | 0,016 / 0,000 / 0,984 |

Na grade inteira (36 pontos): máximo de P(A) 0,180 (τ = 9, θ_u = 0); com θ_u = θ̂_Y3, máximo 0,062 (τ = 9, q = 0,75).
**Máximo de P(B) = 0,049 (τ = 0, θ_u = 0): a saída B não chega a 5% em nenhum ponto → pelo critério da §5, "B não pode
ocorrer"** [VERIFICADO; CDF bivariada × simulação de 10⁶, máx. |dif| ≤ 0,005]. Motivo: com EP(Y1c) = 5,2, LS95 < 2 exige
θ̂_Y1c < −8,2; mesmo com efeito nulo e sem mudança de declaração isso acontece em ~5% das amostras. Registrado como
**Desvio 35** para o Felipe; o C3 não foi alterado. A também é rara (≤ 18%) mesmo com τ = 9: na prática, com estes
dados, a regra quase sempre dá C.

**10.5 EMD pelo EP realizado** (80% de poder, 5% bilateral): Y1 **8,9** p.p.; Y1b 22,4; Y1c 14,6. Substitui o 8,5 da
G6 (simulação com 2009–2012); para Y1 quase igual, para os limites muito maior.

**10.6 Retrodesign** (`r8_f4_g1_retrodesign.csv`; poder / erro de sinal / exagero M se significativo):

| D (p.p.) | Y1 (EP 3,19) | Y1b (EP 7,99) | Y1c (EP 5,22) |
|---|---|---|---|
| 2 | 0,10 / 0,050 / 3,86 | 0,06 / 0,237 / 9,41 | 0,07 / 0,143 / 6,20 |
| 3 | 0,16 / 0,012 / 2,64 | 0,07 / 0,147 / 6,32 | 0,09 / 0,063 / 4,19 |
| 4 | 0,24 / 0,003 / 2,03 | 0,08 / 0,088 / 4,78 | 0,12 / 0,027 / 3,19 |
| 5 | 0,35 / 0,001 / 1,68 | 0,10 / 0,051 / 3,86 | 0,16 / 0,011 / 2,59 |
| 6 | 0,47 / 0,000 / 1,45 | 0,12 / 0,029 / 3,25 | 0,21 / 0,004 / 2,20 |
| 7 | 0,59 / 0,000 / 1,30 | 0,14 / 0,016 / 2,81 | 0,27 / 0,002 / 1,92 |
| 8 | 0,71 / 0,000 / 1,19 | 0,17 / 0,009 / 2,49 | 0,34 / 0,001 / 1,71 |
| 9 | 0,81 / 0,000 / 1,12 | 0,20 / 0,005 / 2,24 | 0,41 / 0,000 / 1,55 |
| 10 | 0,88 / 0,000 / 1,07 | 0,24 / 0,003 / 2,04 | 0,48 / 0,000 / 1,43 |

Se o efeito verdadeiro em Y1 fosse 5 p.p., uma estimativa significativa exageraria em média 68% [VERIFICADO: integral ×
simulação, máx. 1% relativo].

**10.7 Pré-tendência** (`r8_f4_g1_pretendencia.csv`, CR1): Y1 δ₂₀₀₉..₂₀₁₁ = 5,0 / 4,6 / 2,9; Wald = 0: p = 0,30; Wald
"iguais à média": p = 0,76; δ₂₀₁₂ − média pré-lei = −4,15 (EP 2,20). Y1b: p = 0,43 e 0,25; Y1c: p = 0,41 e 0,27.

**10.8 H4 (base 2012 atípica): não refutada.** θ_pre(Y1) = 4,89 ≤ 9,04 − 3 = 6,04 e igualdade pré-lei não rejeitada
(p = 0,76) → **o +9,0 vem em boa parte do ano-base** (2012 fica 4,2 p.p. abaixo da média 2009–2011) [VERIFICADO].
H1 e H2 refutadas pela regra (saída C); **H3 é a saída**.

**10.9 FDR** (15 testes, base média, BH): nenhum significativo; menor q = 0,076 (Y1c, 2016–2019; p nominal 0,005).

**10.10 Verificação** (`verificacoes_fase4.md`): δ_k e EP CR1 pelo `statsmodels` (dummies montadas pelo pandas),
contrastes refeitos a partir deles, identidade, pesos lineares, curva de poder e retrodesign por simulação.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Contra a média de 2009–2011, a parcela de negros entre ingressantes das federais tratadas mudou entre −3 e +15 p.p.
  em 2016–2019, conforme se contem os ingressantes sem cor como negros ou não; com a incerteza, o conjunto vai de −19
  a +25 p.p. e inclui zero. Não é possível afirmar que a lei aumentou nem que não aumentou." (C3, saída C)
- "Entre quem declarou cor, o aumento foi de +4,9 p.p. (IC −1,4 a 11,1) contra a média pré-lei; o +9,0 publicado usava
  2012, ano abaixo da média, como base."
- "Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre declarados e de 15 a
  22 p.p. nos limites."

## 12. Afirmações proibidas

- "As cotas aumentaram" ou "as cotas não aumentaram" sem os dois limites [θ_Y1b; θ_Y1c] na mesma frase ou tela.
- O +9,0 (base 2012) como número principal.
- Qualquer frase que dependa do M̄ conservador do G1 (seção 10b).
- "Não detectado" como "não funciona".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-12-19 | Claude Code | Marca "a confirmar" de lei retirada: implantação de no mínimo 25% da reserva por ano, em até 4 anos (Lei 12.711, art. 8º), conferida na R8.4.4 §10.1 |

## 14. Decisões do Felipe

- 14/11/2026, Desvio 35 ("decisão 1: a"): o C3 fica como está. Com o EP realizado do G1, a regra só alcança as saídas
  A ou C; a saída B ("não aumentaram de forma relevante") fica como possibilidade teórica (P(B) ≤ 0,049 na grade).
- §11: _pendente_.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
