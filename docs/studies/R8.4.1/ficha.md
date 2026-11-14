# Ficha de pesquisa — `R8.4.1` · G1 por identificação parcial: média pré-lei, limites [Y1b, Y1c], curva de poder da regra e retrodesign

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.1` (`docs/rumo8/FASE_4_causal_g1.md`, tarefas 4.1, 4.2 e 4.3; Anexo A, problemas 2 e 3; critério C3 do Anexo C; reescreve as seções 5 e 8 do `G1`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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
- **Adoção gradual** (25% ao ano até 2016 [a confirmar no texto da lei]) — 2013–2015 mistura implantação; por isso
  2016–2019 é a principal.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "As cotas aumentaram" ou "as cotas não aumentaram" sem os dois limites [θ_Y1b; θ_Y1c] na mesma frase ou tela.
- O +9,0 (base 2012) como número principal.
- Qualquer frase que dependa do M̄ conservador do G1 (seção 10b).
- "Não detectado" como "não funciona".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
