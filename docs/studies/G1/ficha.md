# Ficha de pesquisa — `G1` · Lei 12.711/2012 (cotas): a presença de estudantes negros entre os ingressantes das federais aumentou?

| Campo | Valor |
|---|---|
| ID no plano | `G1` (`docs/PLANO_DE_ANALISE.md`, Bloco G) |
| Onda | 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-20 / 2026-10-20 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 20/10/2026) |
| PR | `onda5/g` |

> Seções 1–9 escritas **antes** de rodar (20/10/2026). Antes desta ficha foram olhados só: os totais de ingressantes por
> ano (conferência contra os números oficiais) e a variável de **tratamento** (ingressantes por reserva étnica,
> `QT_ING_RVETNICO`), para contar instituições e coortes — **nenhuma** proporção de negros por instituição × ano. Os
> **níveis** de 2014 e 2023 das federais presenciais já tinham sido vistos no E6 (51,2% e 49,9% de negros entre os
> declarados); nem a tendência antes da lei nem o grupo de comparação foram vistos.
> Substitui o desenho antigo com coortes da PNADC (`did_cotas_universitarias*`, R2 da auditoria).
>
> **Rumo ao 8, Fase 4 (14/11/2026):** a regra de decisão (seções 5 e 8) e o número principal são substituídos pelo
> pré-registro da [R8.4.1](../R8.4.1/ficha.md): identificação parcial pelo critério C3 (limites [Y1b, Y1c] juntos),
> base = média pré-lei 2009–2011, curva de poder da regra e retrodesign. Co-principal escalonado na
> [R8.4.4](../R8.4.4/ficha.md); HonestDiD no lugar do M̄ da seção 10b na [R8.4.5](../R8.4.5/ficha.md); dose-resposta
> na [R8.4.6](../R8.4.6/ficha.md); sensibilidades na [R8.4.7](../R8.4.7/ficha.md). As seções 10–12 abaixo valem até o
> adendo da Fase 4.

## 1. Pergunta

A Lei 12.711/2012 — reserva, a partir de 2013 e completa em 2016, de metade das vagas das instituições federais para
egressos de escola pública, com subcota para pretos, pardos e indígenas — aumentou a proporção de pessoas negras
entre os ingressantes dos cursos presenciais de graduação das federais que não tinham reserva étnica própria?

## 2. Tipo

`Q`. Diferença em diferenças com dado administrativo (censo das instituições), data de tratamento fixada em lei.
**Não permite concluir:** efeito sobre conclusão, renda ou mobilidade (G2); efeito sobre o sistema inteiro (pode haver
deslocamento de estudantes negros de estaduais/privadas para federais); efeito em federais que já tinham reserva.

## 3. Estimando

- **Y1 (principal):** % de ingressantes negros (pretos + pardos) entre os ingressantes com cor/raça declarada, por
  instituição × ano (cursos presenciais de graduação).
- **Y1b (conservador contra o artefato de declaração):** não declarados contados como negros. Como a lei exige
  autodeclaração dos cotistas, a declaração sobe nas tratadas; com esta definição, isso empurra o efeito **para baixo**.
- **Y1c:** não declarados contados como não negros (empurra para cima; só como limite).
- **Y2 (primeiro estágio):** % de ingressantes vindos de escola pública, entre os de procedência informada.
- **Y3 (mecanismo do artefato):** % de ingressantes sem cor/raça declarada.
- **Parâmetro:** ATT pós-implantação = média dos coeficientes do event study em **2016–2019** (lei completa, antes da
  pandemia), em p.p.; também 2013–2015 (implantação gradual) e 2020–2023, e cada ano.

## 4. População

- **Unidades:** instituições públicas (`TP_CATEGORIA_ADMINISTRATIVA` 1 federal, 2 estadual, 3 municipal), soma dos
  cursos presenciais de graduação (`TP_NIVEL_ACADEMICO` = 1, `TP_MODALIDADE_ENSINO` = 1).
- **Painel balanceado:** instituições com ≥ 30 ingressantes em todos os anos 2009–2023 (157: 92 federais, 59 estaduais,
  6 municipais).
- **Tratadas:** federais **sem** reserva étnica antes da lei — `QT_ING_RVETNICO` < 5% dos ingressantes em todos os anos
  2009–2012 (73 federais). Data de tratamento: 2013, para todas (a lei).
- **Controles:** estaduais e municipais sem reserva étnica em 2009–2012 (mesmo critério; 40: 34 estaduais e 6 municipais). Estaduais que adotaram
  reserva depois por lei estadual continuam no controle (definição só com dado antes da lei) — isso puxa o efeito para
  zero (conservador).
- **Fora:** federais com reserva própria antes de 2013 (19) e estaduais com reserva antes de 2013 (análise à parte, só
  descritiva).
- **Sensibilidade obrigatória:** (a) controle só com quem nunca adotou até 2023 (condiciona em dado posterior —
  declarado); (b) painel não balanceado; (c) sem pesos; (d) limiar de 1% e 10% na definição de "sem reserva";
  (e) **versão escalonada** (Callaway–Sant'Anna com coorte = primeiro ano com reserva étnica ≥ 5%, controle "nunca
  tratado" e "ainda não tratado"), que usa todas as instituições — com a ressalva de que a reserva informada oscila
  (71 instituições ficam abaixo do limiar depois de adotar: tratamento medido com erro).

## 5. Método

- **Estimador principal:** event study `Y_it = α_i + γ_t + Σ_{k≠2012} δ_k·1[t = k]·Tratada_i + ε_it`, 2009–2023,
  ano-base 2012, ponderado pelos ingressantes da instituição em 2012 (pergunta sobre estudantes, não sobre
  instituições). Com uma única data de tratamento, Callaway–Sant'Anna e Sun–Abraham coincidem com este estimador (o
  viés do TWFE com adoção escalonada não ocorre); a versão escalonada da seção 4(e) usa Callaway–Sant'Anna.
- **Incerteza:** EP agrupado por instituição (CR1) e bootstrap por instituição (999 reamostragens, percentil) — o
  reportado é o maior dos dois.
- **Pré-tendência:** δ_2009, δ_2010, δ_2011 conjuntamente iguais a zero (Wald); e o limite de Rambachan–Roth não é
  feito (sem pacote validado; feito depois em implementação própria: adendos da Fase R F4 e do Roteiro 2 R2.2, abaixo).
- **EMD:** ficha G6 (simulação só com 2009–2012). **Efeitos plausíveis (pré-registro):** de **2 a 10 p.p.** em Y1.
  Conta mecânica: com a lei completa, ≈ 50% das vagas para escola pública e, dentro delas, ≈ a proporção de PPI da UF
  (≈ metade ou mais) → ≈ 25% das vagas reservadas para PPI de escola pública; parte deles entraria de qualquer forma
  (deslocamento), o que deixa o efeito líquido plausível entre poucos pontos e ~10 p.p. Literatura com efeitos
  positivos sobre o ingresso de estudantes de escola pública e PPI: Vieira & Arends-Kuenning (2019, *Economics of
  Education Review* 73, 101931) e Mello (2022, *AEJ: Economic Policy* 14(3), 166–197).
- **Regra de decisão:** a da ficha G6.
- **Família de testes (FDR):** {Y1, Y1b, Y2, Y3} × {2013–15, 2016–19, 2020–23} (12 testes), BH.
- **Regra de amostra:** instituição × ano com < 30 ingressantes declarados sai do Y1 (vira ausente).
  - *Nota de 24/12/2026 (Desvio 92, posterior ao resultado):* o código (`src/processing/bloco_g.py`, `MIN_ING = 30`) aplica o mesmo limite aos outros desfechos, cada um no seu denominador: o Y2 fica ausente com < 30 ingressantes de procedência informada (escola pública + privada); Y1b, Y1c e Y3, com < 30 no total. Achado na validação independente da revisão 5 (`docs/auditoria/revisao5_faseC.md`). Nenhum número muda.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| INEP, Censo da Educação Superior (cursos) | `CO_IES`, categoria, modalidade, nível, `QT_ING`, `QT_ING_{BRANCA,PRETA,PARDA,AMARELA,INDIGENA,CORND}`, `QT_ING_RESERVA_VAGA`, `QT_ING_RVETNICO`, `QT_ING_PROCESC*` | 2009–2023 | `data/raw/externos/parquet/censo_superior_ies_2009_2023.parquet` (`src/ingestion/censo_superior_painel.py`) | público; download autorizado em 20/10/2026 |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A lei aumentou o ingresso negro** | δ > 0 em Y1 a partir de 2013, crescente até 2016; Y1b também > 0; Y2 > 0 |
| H2 | **Artefato de declaração** (a lei só fez declarar quem antes não declarava) | Y3 cai muito nas tratadas; Y1 sobe, mas Y1b não |
| H3 | **SiSU/REUNI, não a lei** (a nacionalização da seleção e a expansão das federais mudaram a composição) | pré-tendência ≠ 0 em 2009–2011 (expansão e SiSU começam antes de 2013), ou efeito sem degrau em 2013–2016 |
| H4 | **Deslocamento sem efeito líquido no sistema** | δ > 0 nas federais com queda equivalente nas estaduais do controle — não identificável aqui; ressalva obrigatória |

## 8. O que refutaria

- **H1** é refutada se o ATT de 2016–2019 em Y1 tiver IC 95% inteiramente abaixo de 2 p.p. (o limite inferior do
  plausível), com EMD ≤ 2; ou se Y1b (conservador) tiver IC contendo zero **e** Y3 cair mais de 10 p.p. (então o
  aumento de Y1 é compatível com artefato de declaração e a ficha não afirma efeito).
- **Pré-tendência:** Wald de δ_2009–2011 com p < 0,05 → o efeito vira "não identificado" (descrição apenas).

## 9. Armadilhas

- **Declaração:** cor/raça não declarada era ~33% nas federais presenciais em 2014 e ~7% em 2023 (E6); a lei obriga
  declaração dos cotistas → Y1b e Y3 obrigatórios.
- **Reclassificação racial** no país no mesmo período (B2): afeta tratados e controles; o DiD remove o comum.
- **SiSU (2010+) e REUNI (2007–2012)** concentrados nas federais: confundidores com momento parecido.
- **Reserva informada oscila** (tratamento medido com erro) → o desenho principal usa a data legal, não o dado.
- **Controles diferentes** (estaduais e municipais, menores, outras leis estaduais de cotas); 40 controles, quase todos
  estaduais.
- **Novas instituições e desmembramentos** (ex.: campi que viram universidades) somem do painel balanceado ou mudam o
  tamanho da original; sensibilidade com painel não balanceado.
- 2020–2021: pandemia (ingresso e registro atípicos) — fora do parâmetro principal.

## 10. Resultados

Tabelas: `g1_cotas_federais` (event study, sensibilidades, Callaway–Sant'Anna) e `g1_series_grupos` (médias por grupo
e ano); `src/processing/bloco_g.py`, `--so g1`. EMD de Y1 = 8,5 p.p. (G6): o desenho só detecta efeitos dessa ordem.
113 instituições (73 federais tratadas, 40 estaduais/municipais de controle), 2009–2023. "ep" = maior entre CR1 e
bootstrap por instituição (999); FDR (BH) na família principal de 12 testes.

**Event study, especificação principal (p.p., relativo a 2012)**

| Desfecho | 2013–2015 | **2016–2019** | 2020–2023 | Pré-tendência (p, 2009–2011) |
|---|---|---|---|---|
| Y1 · % negra entre declarados | +11,4 (5,6 a 17,3) | **+9,0 (3,0 a 15,1)**, p-BH 0,022 | +1,5 (−4,4 a 7,4) | 0,26 |
| Y1b · não declarados como negros (conservador) | −0,2 (−10,2 a 9,7) | **−5,0 (−20,7 a 10,6)** | −10,4 (−23,0 a 2,2) | 0,39 |
| Y1c · não declarados como não negros (limite) | +10,6 (2,5 a 18,8) | +17,5 (9,3 a 25,6) | +6,6 (−4,6 a 17,8) | 0,37 |
| Y2 · % de escola pública (EMD 16 p.p.) | +6,3 (−13,5 a 26,2) | +17,1 (−3,8 a 38,0) | +8,7 (−7,0 a 24,4) | 0,39 |
| Y3 · % sem cor/raça declarada | −10,8 (−25,2 a 3,6) | **−22,5 (−39,9 a −5,1)**, p-BH 0,045 | −17,0 (−35,2 a 1,3) | 0,19 |

**Sensibilidades de Y1 em 2016–2019:** sem pesos +5,8 (0,5 a 11,1); painel não balanceado +8,2 (2,7 a 13,8); limiar
de 1% +8,9 (2,3 a 15,6); limiar de 10% +7,5 (1,9 a 13,1); controle só com quem nunca adotou +8,6 (1,8 a 15,4). Y1b
em todas: IC contém zero, exceto "controle só com quem nunca adotou", em que é **negativo** (−12,0; −22,1 a −1,8).
**Callaway–Sant'Anna** (adoção escalonada pelo dado, todas as 157 públicas): média pós-adoção até 2019 +6,4 (3,1 a
9,7) com controle "nunca tratado" e +8,7 (4,3 a 13,1) com "ainda não tratado"; efeito máximo 1–3 anos depois da
adoção, perto de zero a partir do 6º ano.

**Séries brutas (médias ponderadas):** nas federais tratadas, a % negra entre declarados passou de 42,3 (2012) para
~55 (2014–2019) e 50,3 (2023); no controle, de 37,2 para ~40 e 43,1. Ao mesmo tempo, a % **sem cor declarada** nas
tratadas caiu de 55,5 (2012) para 15,1 (2016) e 6,0 (2023); no controle, de 44,9 para 23,6 e 16,7. Antes da lei,
**mais da metade** dos ingressantes das federais não tinha cor/raça registrada.

**Leitura das hipóteses (regras da seção 8)**

- **H1 (a lei aumentou o ingresso negro): não afirmada.** Y1 sobe 9,0 p.p. (acima do EMD), mas a regra
  pré-registrada se aplica: o IC de Y1b contém zero **e** Y3 cai 22 p.p. (> 10). O aumento de Y1 é compatível com
  artefato de declaração — a lei obrigou cotistas a declarar cor, e a declaração passou de menos da metade para quase
  todos os ingressantes, mais nas tratadas que no controle.
- **H2 (artefato de declaração): não refutada** (é a leitura que os dados não conseguem descartar).
- **H3 (SiSU/REUNI):** pré-tendência não rejeitada (p = 0,26), mas os δ de 2009–2011 são positivos (+5,0, +4,6,
  +2,9): 2012 é um ano atípico no controle (Y1 do controle salta de 34,7 para 37,2). Contra a média de 2009–2011 em
  vez de 2012, o ganho de 2016–2019 seria ~5 p.p. (9,0 − 4,1; conta aritmética, sem IC) — abaixo do EMD. Fragilidade
  declarada; não foi reestimado (seria desvio do registro).
- **H4 (deslocamento):** não identificável aqui (ressalva mantida).
- **Primeiro estágio (Y2) sem poder** (EMD 16 p.p.; procedência escolar mal preenchida, ausente em 2009).

<!-- lint-ok-inicio: seção 10b (M̄) fora de publicação pelo adendo 10c aprovado; fica como registro -->
### 10b. Análise posterior (NÃO pré-registrada, 20/10/2026): Rambachan–Roth, magnitudes relativas

Pedida depois dos resultados (decisão do Felipe, 20/10/2026). Tabela `g1_sensibilidade_rr` (`bloco_g --so g1rr`).
Pergunta: quanto as tendências de federais e controles poderiam divergir depois de 2012 — em múltiplos M̄ da maior
variação anual da diferença antes da lei (Δmax = 2,85 p.p. em Y1, entre 2011 e 2012) — antes que o IC inclua zero?
Versão **conservadora e simplificada** de Rambachan & Roth (2023, *Review of Economic Studies*): Δmax tratado como
conhecido e viés acumulado M̄·Δmax·h somado ao IC (o FLCI do artigo é mais estreito; o pacote `HonestDiD` não foi usado).

| Y1 · % negra entre declarados | Estimativa | IC com M̄ = 0,25 | IC com M̄ = 1 | **M̄ de ruptura** |
|---|---|---|---|---|
| 2013–2015 | +11,4 | 4,2 a 18,7 | −0,1 a 23,0 | **0,98** |
| 2016–2019 (parâmetro principal) | +9,0 | −1,0 a 19,0 | −12,7 a 30,8 | **0,19** |
| 2020–2023 | +1,5 | −11,2 a 14,2 | — | 0 (IC já contém zero) |

**Leitura:** o salto de 2013–2015 resiste a violações de tendência do tamanho da maior variação pré-lei; o efeito de
2016–2019 não resiste nem a um quinto dela. Reforça a seção 10: não há efeito afirmável em 2016–2019. Y1b (conservador)
tem IC contendo zero já com M̄ = 0.

<!-- r8f4:inicio -->
<!-- lint-ok-fim -->

### 10c. Adendo da Fase 4 (Rumo ao 8, 14/11/2026): identificação parcial, base pré-lei e retirada do M̄

Gerado por `src/auditoria/r8_f4_relatorio.py`. Substitui a leitura da seção 10 e a seção 10b. Detalhes:
[R8.4.1](../R8.4.1/ficha.md) (regra C3, poder, retrodesign), [R8.4.4](../R8.4.4/ficha.md) (Callaway–Sant'Anna
co-principal), [R8.4.5](../R8.4.5/ficha.md) (HonestDiD, bloqueada), [R8.4.6](../R8.4.6/ficha.md) (dose-resposta),
[R8.4.7](../R8.4.7/ficha.md) (sensibilidades). Verificação: `docs/auditoria/verificacoes_fase4.md`.

**Contrastes em 2016–2019 (p.p.; IC 95%; EP = maior entre CR1 e bootstrap)**

| Desfecho | Base média 2009–2011 (principal) | Base 2012 (seção 10; IC com o CR1 completo da Fase 1) | Base 2011 | CS, média pré-adoção, até 2019 (co-principal) |
|---|---|---|---|---|
| Y1 · % negra entre declarados | **+4,9 (−1,4 a 11,1)** | +9,0 (2,7 a 15,4) | +6,2 (0,0 a 12,3) | +9,6 (5,1 a 14,1) |
| Y1b · sem cor como negros (limite inferior) | **−3,4 (−19,1 a 12,2)** | −5,0 (−21,3 a 11,3) | −1,2 (−16,9 a 14,5) | −5,9 (−14,5 a 2,6) |
| Y1c · sem cor como não negros (limite superior) | **+14,6 (4,4 a 24,9)** | +17,5 (9,3 a 25,7) | +16,2 (5,1 a 27,3) | +16,0 (8,7 a 23,2) |
| Y3 · % sem cor declarada | **−18,1 (−38,9 a 2,8)** | −22,5 (−40,6 a −4,3) | −17,4 (−40,4 a 5,7) | −21,9 (−33,7 a −10,1) |

- **Critério C3 (anexo C): saída C — "não identificado: o conjunto identificado inclui 0 e +24,9 p.p."**
  LI95(Y1b) = −19,1 (não > 0) e LS95(Y1c) = 24,9 (não < 2). Conjunto em ponto [−3,4; 14,6]. Saída C
  em 9 de 9 combinações base × janela; o co-principal escalonado também dá C →
  **manchete C** [VERIFICADO]. Sem a hipótese de q constante, pior caso
  [−68,3; 79,5].
- **O +9,0 da seção 10 vinha do ano-base.** 2012 fica 4,2 p.p. abaixo da média
  2009–2011 em Y1 (EP 2,19); igualdade dos δ pré-lei não rejeitada (p = 0,76).
  Contra a média pré-lei, Y1 = +4,9 (IC −1,4 a 11,1), como na
  Passada B [VERIFICADO].
- **EMD pelo EP realizado** (80%, 5% bilateral): Y1 8,9 p.p.; Y1b 22,4; Y1c 14,6
  (substitui o 8,5 da G6). Retrodesign: com efeito verdadeiro de 5 p.p. em Y1, poder 0,35 e, se
  significativo, exagero médio de 1,68×.
- **Curva de poder da regra:** P(A) no máximo 0,18; P(B) no máximo 0,049 → a saída
  B ("não aumentaram de forma relevante") não é alcançável com o EP deste desenho; fica como teórica (Desvio 35,
  decisão (a) do Felipe).
- **Seção 10b (M̄) sai de publicação.** O viés admitido cresce com o horizonte, então o M̄ de ruptura cai com a
  janela qualquer que seja o dado; o HonestDiD
  (R8.4.5) está "Bloqueado (por ambiente)" (R não instalado; Desvio 32, decisão (a)). A leitura "não resiste nem a um
  quinto" deixa de valer; nenhuma frase deve depender dela.
- **Dose-resposta (R8.4.6): indeterminado.** Entre 60 tratadas com dado, ΔY1 em ΔY3
  −0,56 (IC −1,82 a 0,70) e
  na parcela de reserva étnica +3,67 (IC −0,54 a
  7,88), por 10 p.p.
- **Sensibilidades (R8.4.7):** saída C em 13 de 13 rodadas (leave-one-out dos 5 maiores controles e das 5
  maiores tratadas, limiar 5%/10%, com e sem pesos); θ(Y1) entre 2,54 e
  5,70.

**Proposta de nova seção 11** (aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8):

- "Contra a média de 2009–2011, a parcela de negros entre os ingressantes das federais tratadas mudou entre
  −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor como
  negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei aumentou nem
  que não aumentou a presença negra nas federais." (C3, saída C)
- "Antes da lei, mais da metade dos ingressantes das federais não tinha cor registrada; a lei mudou o registro ao
  mesmo tempo que as vagas, e este desenho não separa as duas coisas."
- "Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre
  declarados e de 15 a 22 p.p. nos limites."
- Sai a segunda frase atual ("~9 pontos a mais ... entre 2012 e 2016–2019"): usa 2012 como base e Y1 sem os limites.

**Proposta para a seção 12** (acrescentar): o +9,0 (base 2012) como número principal; Y1 sem Y1b e Y1c na mesma
tela; qualquer frase com o M̄ da seção 10b. Estado de publicação proposto: segue "Aprovado com ressalvas", com a
manchete na saída C do C3.
<!-- r8f4:fim -->

> **Adendo Fase R, F4 (28/11/2026), aprovado pelo Felipe em 28/11/2026 ("aprovado, pode comitar").** HonestDiD (Rambachan–Roth) rodado em Python pela [R8.4.5](../R8.4.5/ficha.md) (base 2012, efeito médio de 2016–2019; relatório `docs/auditoria/faseR_f4.md`). Com tendência linear extrapolada (Δ^SD(0)), Y1 = 4,8 a 33,5 (exclui 0), Y1b = −39,2 a 27,0, Y1c = 11,8 a 47,0. Com magnitudes relativas, os três intervalos incluem 0 a partir de M̄ = 0,25 (Y1b já com tendências paralelas exatas). A conclusão desta ficha não muda: não é possível afirmar que a lei aumentou nem que não aumentou a presença negra nas federais. O M̄ de ruptura segue fora de manchete (cresce com o horizonte e com a incerteza da maior variação pré; IC de M̄ pequeno conservadores). Substitui a pendência "HonestDiD não rodado".

> **Adendo Roteiro 2, R2.2 (28/11/2026), aprovado pelo Felipe em 28/11/2026.** Δ^SD(M) com M > 0 pelo FLCI (implementação própria, `flci_sd`; desenho fixado antes em `docs/auditoria/faseR2_r22_desenho.md`; relatório `docs/auditoria/faseR2_r22.md`). Benchmark contra o README do pacote (Medicaid, M = 0,01 a 0,05): concorda (diferença máx. 0,0003 ≤ 0,001). Y1: M = 0,5 → −3,9 a 43,3; o IC inclui 0 a partir de M ≈ 0,32 p.p./ano², abaixo da maior |segunda diferença| pré (1,33; só duas segundas diferenças, com erro amostral) → o efeito do Y1 **não resiste a curvaturas da tendência do tamanho das vistas antes de 2012**. Y1c: ruptura em M ≈ 0,55 (pré 3,53); Y1b já inclui 0 em M = 0. Descreve, não decide: a regra da §8 (M = 0) e a conclusão publicada do G1 não mudam.

## 11. Afirmações permitidas

Redação do adendo 10c, aprovada em 21/11/2026 (§14):

- "Contra a média de 2009–2011, a parcela de negros entre os ingressantes das federais tratadas mudou entre
  −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor como
  negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei aumentou nem
  que não aumentou a presença negra nas federais." (C3, saída C)
- "Antes da lei, mais da metade dos ingressantes das federais não tinha cor registrada; a lei mudou o registro ao
  mesmo tempo que as vagas, e este desenho não separa as duas coisas."
- "Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre
  declarados e de 15 a 22 p.p. nos limites."

## 12. Afirmações proibidas

- "As cotas não funcionam" a partir de um efeito não detectado.
- "As cotas aumentaram a presença negra no ensino superior brasileiro" (o desenho vê as federais tratadas, não o
  sistema; deslocamento não identificado).
- Atribuir o efeito à subcota racial separada da reserva por escola pública (as duas vêm juntas na lei).
- "A Lei de Cotas aumentou em 9 pontos a presença negra nas federais" (Y1 sem a ressalva de declaração).
- "A Lei de Cotas não aumentou a presença negra" (o desenho não separa efeito de artefato; EMD de 8,5 p.p.).
- (adendo 10c, aprovado em 21/11/2026) O +9,0 (base 2012) como número principal; Y1 sem Y1b e Y1c na mesma tela;
  qualquer frase com o M̄ da seção 10b.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-20 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-10-20 | Claude Code | resultados (seções 10–12) depois do G6 |
| 2026-10-20 | Claude Code | 10b: Rambachan–Roth (posterior, não pré-registrada) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): Rambachan–Roth feito depois (adendos Fase R F4 e R2.2) |
| 2026-12-24 | Claude Code | §5: nota da regra de 30 no Y2 (e em Y1b, Y1c, Y3), Desvio 92 (`docs/DESVIOS.md`), posterior ao resultado; sem mudança de número nem do registro prévio |

## 14. Decisões do Felipe
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): proposta do adendo 10c (nova §11) aprovada como redigida (Fase 8 aplica nos textos públicos).
