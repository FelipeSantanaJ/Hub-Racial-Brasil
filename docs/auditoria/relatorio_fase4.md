# Relatório — Fase 4 do Rumo ao 8 (Desenho causal, G1)

Data: 14/11/2026. Branch `rumo8/fase4`, a partir de `rumo8/fase3` (Desvio 34), sem push. Fichas: R8.4.1, R8.4.4,
R8.4.5 (bloqueada), R8.4.6, R8.4.7, R8.4.9 e G3 §15; adendos 10c no G1 e 10b no G4. Verificações:
[verificacoes_fase4.md](verificacoes_fase4.md). Todos os números saem de `src/auditoria/r8_f4_relatorio.py`.

## Critério do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C3, cotas (G1)** | **Saída C: "não identificado: o conjunto identificado inclui 0 e +24,9 p.p."** LI95(Y1b) −19,1; LS95(Y1c) 24,9. C em 9/9 combinações base × janela, no Callaway–Sant'Anna e em 13/13 sensibilidades |

## Perguntas do meio do caminho

1. **Efeito verdadeiro de 0, 5 ou 9 p.p.: o que a regra conclui?** Quase sempre C. P(A) vai de
   0,013 (τ = 0) a 0,18 (τ = 9, sem mudança de
   declaração); P(B) nunca passa de 0,049. A regra pode afirmar efeito, mas raramente; não pode, na
   prática, afirmar ausência (Desvio 35).
2. **Qual é o número principal?** A média pré-lei: Y1 +4,9 (−1,4 a 11,1) contra +9,0 (2,7 a 15,4) na base 2012. O +9,0 vem em boa
   parte do ano-base (2012 fica 4,2 p.p. abaixo da média 2009–2011). Mas o número
   principal é o par de limites [Y1b; Y1c] = [−3,4; 14,6], não Y1 sozinho.
3. **ΔY1 acompanha ΔY3 ou a reserva étnica?** Não dá para dizer: os dois coeficientes têm IC com zero
   (−1,82 a 0,70 e −0,54 a
   7,88 por 10 p.p.), com regressores pouco correlacionados (r =
   −0,26) → indeterminado.
4. **O que o HonestDiD diz que o M̄ conservador não dizia?** Sem resposta: R não está instalado e a R8.4.5 ficou
   "Bloqueado (por ambiente)" (Desvio 32 a). O M̄ sai de publicação de qualquer forma.

## O que foi feito

| Tarefa | Ficha | Resultado |
|---|---|---|
| 4.1 | R8.4.1 → G1 | Regra por identificação parcial (C3); curva de poder em τ ∈ {0, 2, 5, 9}: A ≤ 0,18, B ≤ 0,049 |
| 4.2 | R8.4.1 | Três bases (média 2009–2011, 2012, 2011), CR1 completo; saída C em todas |
| 4.3 | R8.4.1 | EMD Y1 8,9 / Y1b 22,4 / Y1c 14,6; retrodesign 2–10 p.p. |
| 4.4 | R8.4.4 | CS co-principal: Y1b −5,9 (−14,5 a 2,6); Y1c 16,0 (8,7 a 23,2) → C. Coortes das tratadas: 2013 (30), 2014 (16), 2015 (12), 2016–2023 (13), nunca (2); 15 de 40 controles adotam depois de 2012 |
| 4.5 | R8.4.5 | Bloqueado (por ambiente); M̄ fora de publicação |
| 4.6 | R8.4.6 | Dose-resposta indeterminada (Y1 e Y1b) |
| 4.7 | R8.4.7 | C em 13 de 13 rodadas; nenhuma muda a saída |
| 4.8 | G3 §15 | Desenho pré-registrado antes de qualquer dado (1a6b669); Bloqueado (por dado) |
| 4.9 | R8.4.9 → G4 | PNAD anual: EMD pior caso 1,43 (PNADC 3,41) → segue Bloqueado (por poder) |

## Números antes e depois

| Número | Antes (G1/G4 publicados) | Depois |
|---|---|---|
| Y1, 2016–2019 | +9,0 (2,7 a 15,4) (base 2012) | +4,9 (−1,4 a 11,1) (média 2009–2011) |
| Y1b / Y1c | −5,0 / 17,5 (base 2012) | −3,4 / 14,6; com IC, de −19 a +25 p.p. |
| Y3 | −22,5 | −18,1 |
| Regra | "não afirma efeito" (assimétrica) | C3 por identificação parcial: saída C |
| EMD de Y1 | 8,5 (simulação da G6) | 8,9 (EP realizado); limites 14,6 e 22,4 |
| Robustez a tendências | M̄ de ruptura 0,19 na ficha (0,17 na tabela regenerada com o CR1 completo da Fase 1) | retirado; HonestDiD bloqueado |
| CS, média pós-adoção, Y1 | 8,7 ("ainda não", g−1) | 9,6 (média pré-adoção), sempre com Y1b e Y1c |
| G4, EMD pior caso | 3,41 (PNADC) | 1,43 (PNAD anual) |

## Testes de aceitação (FASE_4)

| Critério | Situação |
|---|---|
| `g1_cotas_federais` traz as três bases e os dois limites juntos | **passou** (bases: 2011, 2012, g−1, média 2009–2011, média pré-adoção; Y1b e Y1c presentes; 0 metas "-modificado") |
| Curva de poder da regra na ficha: três conclusões com probabilidade em 0, 5 e 9 | **passou** (R8.4.1 §10.4; B é teórica, Desvio 35) |
| Retrodesign com exagero esperado para 2–10 p.p. | **passou** (R8.4.1 §10.6) |
| Nenhum texto proposto diz "aumentaram"/"não aumentaram" sem os dois limites; nenhum depende de M̄ | **passou nas propostas** (R8.4.x §11, adendo 10c do G1, `pendencias_textuais.md`). Observação: a 2ª frase da R8.4.1 §11 e a 3ª da R8.4.4 §11 citam Y1 sozinho; não dizem "aumentaram", mas devem ir à mesma tela que os limites (a R8.4.4 §12 já proíbe Y1 sem Y1b/Y1c) |
| Ficha do G3 commitada antes de qualquer dado | **passou** (1a6b669; "Dados recebidos" vazio) |

Régua (02_REGUA), causal e políticas: G1 contra média pré-lei, limites sempre juntos, retrodesign, dose-resposta e
regra que pode dar A ou C — **atendidos**; HonestDiD — **não** (bloqueado por ambiente); segundo desenho (G3) — só
pré-registrado, sem dado. Pela régua, sem G3 o teto desta dimensão é ~7.

Verificação independente: 162 de 162. Textos públicos só na Fase 8 (frases propostas em
`pendencias_textuais.md`, seção da Fase 4).

## O que ficou sem verificação

Ver [verificacoes_fase4.md](verificacoes_fase4.md), seção final. O principal: os EPs por bootstrap e a covariância
conjunta de Y1b e Y1c que alimenta a curva de poder têm uma implementação só.

## O que exige decisão do Felipe

1. **Seções 11 (propostas)** de R8.4.1, R8.4.4, R8.4.6, R8.4.7, R8.4.9 e as propostas dos adendos 10c (G1) e 10b
   (G4), inclusive retirar a 2ª frase atual da §11 do G1 e a seção 10b.
2. **Frases que citam Y1 sozinho** (R8.4.1 §11, 2ª; R8.4.4 §11, 3ª): manter só na mesma tela dos limites ou retirar.
   Recomendo retirar a da R8.4.4 e manter a da R8.4.1 junto com a 1ª.
3. **Frases públicas da Fase 4** em `pendencias_textuais.md` (README, PPTX slide 3, PROXIMOS_PASSOS, PAUTAS P21,
   gráfico do event study): aplicar só na Fase 8.
4. **Desvios 34 e 36** (informativos) e o merge das Fases 1–4 em `main`.
5. **Aprovação da fase:** "aprovo a Fase 4".
