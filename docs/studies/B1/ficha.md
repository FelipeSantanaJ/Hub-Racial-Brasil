# Ficha de pesquisa — `B1` · Tendência 2012–2026 do hiato, com EP robusto a autocorrelação e quebras

| Campo | Valor |
|---|---|
| ID no plano | `B1` (`docs/PLANO_DE_ANALISE.md`, Bloco B) |
| Onda | 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-13 / 2026-10-13 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 13/10/2026) |
| PR | `onda2/b-c` |

> Seções 1–9 escritas **antes** de rodar (13/10/2026).

## 1. Pergunta

O hiato racial de renda caiu, subiu ou ficou estável de 2012 a 2026? Em que ritmo (p.p./ano e log-pontos/ano), com
incerteza que respeite a autocorrelação da série, e houve mudança de patamar na recessão (2015), na pandemia (2020)
ou no pós-pandemia (2022)?

## 2. Tipo

`D`. Tendência descritiva; as quebras são datas fixadas antes, não estimadas, e não têm leitura causal.

## 3. Estimando

- Inclinação β da reta hiato_t = α + β·t (t em anos), para as séries:
  - P1, trimestral: hiato % e log-pontos Branca × Negra, Branca × Indígena, Preta × Parda (`hiato_racial`,
    `hiato_branca_indigena`, `hiato_preta_parda`, `a2_metricas_hiato`);
  - Bloco T: hiato P4 (todos os adultos) Branca × Negra total, homens, mulheres (`sensibilidade_hiato_populacao`);
    hiato da renda domiciliar per capita (`t1_renda_domiciliar_per_capita`, anual, 2012–2025).
- Mudança de patamar: γ_k em hiato_t = α + β·t + Σ_k γ_k·1[t ≥ t_k], t_k ∈ {2015T1, 2020T1, 2022T1}.
- **R6:** refazer `ritmo_convergencia_hiatos` e `quebra_estrutural` com o mesmo EP.

## 4. População

P1 (ocupados 18+ com `VD4016` > 0) e, ao lado (Bloco T), P4 e a população inteira com renda domiciliar per capita.

## 5. Método

- **Estimador:** OLS sobre a série publicada (cada ponto já é uma estimativa design-based).
- **Incerteza:** **EWC** com t de Student (ν = ⌊0,4·T^(2/3)⌋ = 5 para T = 58; = 2 para as anuais), Newey-West e GLS
  AR(1) ao lado (`src/inference/tendencia.py`; escolha justificada por simulação nas pendências da Onda 1). Uma
  tendência é chamada de **confiável** só se os três ICs excluem zero e GLS tem o mesmo sinal.
- **FDR:** não se aplica a tendências (decisão do Ponto de parada 1: tendência usa correção de autocorrelação, não
  FDR sobre trimestres). As 3 quebras de uma série formam uma família (BH).
- **EMD:** para "o hiato B×I não sobe", EMD = (t_{0,975;ν} + t_{0,80;ν}) × EP da inclinação.

## 6. Dados

Tabelas já publicadas em `data/processed` (derivadas da PNAD Contínua trimestral v2 e anual v2).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Convergência lenta** do hiato Branca × Negra em P1 (OLS i.i.d.: −0,78 p.p./ano) | β < 0 confiável |
| H2 | **Queda em degrau, não tendência:** o hiato caiu de patamar depois da pandemia e ficou estável | γ_2022 < 0 e β (com degraus) não distinguível de zero |
| H3 | **Divergência Branca × Indígena** (afirmação retirada por falta de HAC) | β > 0 confiável na série B×I |
| H4 | **Bloco T conta outra história:** na população inteira (P4, per capita) o hiato não cai | β de P4/T1 com IC incluindo zero |

## 8. O que refutaria

- H1 é refutada se o IC EWC da inclinação de Branca × Negra (P1) incluir zero.
- H3 é **refutada para fins de publicação** (a afirmação continua retirada) se a inclinação B×I não for confiável.

## 9. Armadilhas

- Série com degrau (pandemia) faz a reta "ver" tendência que é degrau: por isso o modelo com degraus.
- 58 trimestres não são 58 evidências (rotação de domicílios) — o EWC trata, mas cobre ≈ 89% com AR(1) 0,7.
- Hiato % e log-pontos podem discordar quando o nível muda muito (convergência proporcional).
- Composição racial muda no tempo (F1): a tendência mistura renda com reclassificação (B2).

## 10. Resultados

> **Adendo C5 (revisão independente 3, 22/12/2026, achado 3; decisão do Felipe: "siga sua recomendação").** A C5 disparou em 13/11/2026 (R8.2.9): a PNADC não é usada para renda indígena em nenhuma peça (`docs/auditoria/r8_f8_c5_graficos_desenho.md`, Desvio 72 a). Saíram desta seção a série Branca × Indígena (tabela de inclinações e R6) e, da redação vigente da §11, a frase sobre o hiato Branca × Indígena; a hipótese H3 e a proibição da §12 ficam como registro. Os valores antigos ficam no git (`fa43339`). O desenho (§1–§9) fica como foi pré-registrado.

`b1_tendencia_hiato.parquet` e `b1_degraus_hiato.parquet`. Inclinação por ano (IC 95% EWC; "confiável" = EWC,
Newey-West e GLS AR(1) excluem zero):

| Série | 2012 → fim | Inclinação (p.p./ano) | Confiável? | Desde 2022 (p.p./ano) |
|---|---|---|---|---|
| P1 · Branca × Negra | 74,2% → 65,7% | **−0,78** (−1,25 a −0,32) | sim | +0,55 (−0,14 a 1,25) |
| P1 · Branca × Negra (log-pontos/ano) | 0,555 → 0,505 | −0,0046 (−0,0073 a −0,0019) | sim | — |
| P1 · Preta × Parda | 0,3% → −6,0% | −0,31 (−0,51 a −0,12) | sim | −0,87 (−1,66 a −0,09) |
| P4 · Branca × Negra | 79,0% → 71,8% | −0,91 (−1,88 a 0,05) | não (ρ = 0,89) | −0,05 (−0,25 a 0,15) |
| P4 · Branca × Negra, mulheres | 78,8% → 76,1% | −0,74 (−1,73 a 0,25) | não | −0,15 |
| T1 · Branca × Negra (domiciliar, anual) | 98,7% → 81,7% | −1,24 (−3,13 a 0,66) | não (ν = 2; NW: −1,93 a −0,55) | — |

<!-- lint-ok-inicio: resultado e leitura de 13/10/2026 do modelo de degraus, superados pelo adendo 10B e pela §11 aprovada em 13/11/2026 -->
> **Leitura de 13/10/2026, superada.** Com o crítico simulado (adendo 10B), nenhum degrau sobrevive ao FDR, e a forma
> escolhida para a queda é uma rampa ao longo de 2021 ([R8.1.3](../R8.1.3/ficha.md)); a §11 foi trocada em 13/11/2026.
> A tabela e a leitura abaixo ficam como registro.

**Degraus** (modelo com tendência comum e mudanças de patamar em 2015T1, 2020T1, 2022T1):

| Série | Tendência com degraus | Degrau 2015T1 | Degrau 2020T1 | Degrau 2022T1 |
|---|---|---|---|---|
| P1 · Branca × Negra (p.p.) | **−0,16 (−0,63 a 0,30)** | +1,2 (−0,8 a 3,2) | −2,5 (−6,9 a 1,9) | **−5,0 (−6,8 a −3,1)** |
| P4 · Branca × Negra (p.p.) | −0,08 (−1,06 a 0,91) | +4,8 (0,5 a 9,0) | −2,5 | **−10,3 (−16,9 a −3,6)** |
| P4 · mulheres (p.p.) | −0,02 | **+4,4 (1,6 a 7,2)** | +0,5 | **−12,1 (−19,1 a −5,2)** |

**R6 refeito** (`ritmo_convergencia_hiatos`, `quebra_estrutural`; antes × depois em
`docs/auditoria/antes_depois_pre_b1_onda2.json`): as inclinações pontuais não mudam (mesma reta); o EP agora é EWC.
A série Branca × Indígena saiu pela C5 (adendo no topo desta seção). A coluna "anos para zerar" saiu (é o B6). No teste tipo Chow, com EWC e BH entre os 3 eventos, a
reforma da previdência (2019T4) **deixa de ser significativa** (p ajustado 0,17); reforma trabalhista (2017T3) e
recessão (2015T1) seguem (p ajustado 0,04). O coeficiente de patamar passou a medir o salto **na data do evento**
(antes, por parametrização, media a diferença extrapolada até 2012T1 e não tinha leitura).

**Leitura das hipóteses.** H1 confirmada na série inteira, mas **H2 também**: quando se permite mudança de patamar,
a tendência de P1 some (−0,16 p.p./ano, IC inclui zero) e tudo vem de um degrau de −5 p.p. em 2022; desde 2022 a
série está plana. H3 refutada para publicação (B×I sem tendência confiável). H4 parcialmente: na população inteira a
queda é de degrau (2022) e não há tendência confiável; a renda domiciliar per capita cai, mas com 14 anos o EWC não
confirma (só o Newey-West).
<!-- lint-ok-fim -->

### 10B. Adendo Rumo ao 8, Fase 1 (02/11/2026): valor crítico simulado nos degraus

A R8.1.3 mostrou que o t EWC nominal (t₅, crítico 2,571) rejeita 21–28% a 5% no modelo de degraus. Na tarefa 1.5a,
`b1_degraus_hiato` passou a usar crítico simulado (`tendencia.degraus_ewc_simulado`): 2.000 simulações de erros AR(1)
para ρ ∈ {0; 0,5; 0,8; ρ̂ dos resíduos}, com o maior crítico entre os quatro. `p_valor`/`p_valor_bh` agora são os
simulados; os nominais seguem em `ic_inferior`/`ic_superior`/`p_valor_ewc`. Críticos entre 3,4 e 5,6, contra 2,571.

| Série (p.p.) | Termo | Estimativa | IC nominal | IC crítico simulado | p simulado | q (BH na série) |
|---|---|---|---|---|---|---|
| P1 · Branca × Negra | tendência | −0,2 | −0,6 a 0,3 | −0,8 a 0,5 | 0,54 | — |
| P1 · Branca × Negra | degrau 2015T1 | +1,2 | −0,8 a 3,2 | −2,5 a 4,9 | 0,44 | 0,50 |
| P1 · Branca × Negra | degrau 2020T1 | −2,5 | −6,9 a 1,9 | −10,8 a 5,8 | 0,50 | 0,50 |
| P1 · Branca × Negra | degrau 2022T1 | **−5,0** | −6,8 a −3,1 | **−9,0 a −0,9** | **0,021** | 0,064 |
| P4 · Branca × Negra | degrau 2015T1 | +4,8 | 0,5 a 9,0 | −3,2 a 12,7 | 0,18 | 0,27 |
| P4 · Branca × Negra | degrau 2022T1 | −10,3 | −16,9 a −3,6 | −24,8 a 4,3 | 0,12 | 0,27 |
| P4 · mulheres | degrau 2015T1 | +4,4 | 1,6 a 7,2 | −0,8 a 9,7 | 0,083 | 0,14 |
| P4 · mulheres | degrau 2022T1 | −12,1 | −19,1 a −5,2 | −27,3 a 3,0 | 0,091 | 0,14 |

Em toda a tabela (54 degraus), os significativos caem de 18 para 2 no nível nominal e de 14 para 0 no FDR. As
estimativas pontuais não mudam. Os dois que restam são o degrau de 2022T1 de P1 · Branca × Negra, em p.p. e em
log-pontos.

**Leitura.** O degrau de 2022 na população ocupada (P1) continua com IC simulado que exclui zero, mas não sobrevive ao
BH entre os três degraus da série (q = 0,064). Os degraus de P4 e das mulheres deixam de ser distinguíveis de zero.
A conclusão de que a tendência some quando se permite mudança de patamar (H2) não muda: a tendência com degraus
continua com IC incluindo zero, agora mais largo.

**Para decisão do Felipe** (a seção 11 não foi alterada): a frase "a queda se concentrou em um degrau depois da
pandemia (−5 p.p. em 2022)" depende do degrau de 2022T1, que agora não sobrevive ao FDR. A nova redação já proposta
na R8.1.3 (queda gradual ao longo de 2021, forma de rampa; ver `docs/auditoria/pendencias_textuais.md`, problema 1)
é coerente com este adendo e o substitui. Não proponho uma terceira redação.

## 11. Afirmações permitidas

> **Redação vigente** (revisão independente de 17/12/2026, achados 6 e 14; aprovada pelo Felipe em 17/12/2026: "aprovado
> todos, com a frase da data da queda"). Consolida os adendos F1, R2.1 e D80 abaixo, que ficam como registro, com o
> texto-base desta seção ("~10 p.p.", "~64%", "queda gradual", "estável"), que **não vale mais**.
>
> - "O hiato caiu cerca de 12 p.p. do fim de 2020 ao fim de 2021 (de ~75% para ~63%; 2020T4 a 2021T4). A série tem uma
>   mudança de patamar, com data mais provável em 2021T2 (IC de 2016T1 a 2021T4, envelope de 10 simulações); uma queda
>   gradual desde cerca de 2016 não é excluída, e não dá para distinguir uma queda gradual de uma mudança de patamar.
>   Antes e depois de 2021 não há tendência detectada: contando o erro amostral, que se repete entre trimestres, o dado
>   não detectaria mudanças menores que ~1 p.p. por ano de 2012 a 2020 e ~1,7 p.p. por ano depois de 2021."
> - Janelas: "~12 p.p." é 2020T4 a 2021T4 (`queda_2021_q4q4`); 13,9 p.p. (13,4 com deflator nacional) é 2020T3 a 2021T4
>   (faseR_f1). Citar sempre a janela junto do número.
> - (A frase sobre o hiato Branca × Indígena saiu em 22/12/2026 pela C5: a PNADC não é usada para renda indígena.)
>
> Texto-base de 13/11/2026 (registro, não vale mais):

- "O hiato caiu cerca de 10 p.p. ao longo de 2021 (de ~75% no fim de 2020 para ~64% no fim de 2021), numa queda
  gradual de cerca de um ano. De 2012 a 2020 ficou estável; depois de 2021 não há tendência detectada (o dado não
  detectaria mudanças menores que ~1 p.p. por ano)." (redação da R8.1.3, aprovada em 13/11/2026; §14)
- "Não há evidência de que o hiato entre pessoas brancas e indígenas esteja aumentando ou diminuindo."

> **Adendo Fase R, F1 (27/11/2026), aprovado pelo Felipe em 27/11/2026 ("aprovado").** A frase acima (com "estável") deixa de valer pela regra 8 desta ficha quando o erro amostral entra: o EP de desenho da inclinação, com a covariância entre trimestres (Taylor e Rao–Wu conjuntos, razão 0,99 a 1,03), é 4,2× o da EWC em 2012T1–2020T4 (IC conservador −0,78 a 0,87; EMD 1,18 p.p./ano, fora de ±0,5) e 3,4× em 2021T4–2026T2 (EMD 1,73). Regra fixada antes de rodar em `docs/auditoria/faseR_f1_desenho.md` (a); resultados em `docs/auditoria/faseR_f1.md`. Redação proposta (já no README): "O hiato caiu cerca de 10 p.p. ao longo de 2021 (de ~75% no fim de 2020 para ~63% no fim de 2021), numa queda gradual de cerca de um ano. Antes e depois de 2021 não há tendência detectada: contando o erro amostral, que se repete entre trimestres, o dado não detectaria mudanças menores que ~1 p.p. por ano de 2012 a 2020 e ~1,7 p.p. por ano depois de 2021." [VERIFICADO]. Data e forma (sup-Wald, Bai-Perron, AIC) não foram refeitas com esse erro [INFERIDO: a queda de 2021, 13,9 ± 4,3 p.p., é grande perto dele].

> **Adendo Roteiro 2, R2.1 (28/11/2026), aprovado pelo Felipe em 28/11/2026.** Data e forma refeitas com o erro amostral entre trimestres (Σ_desenho por Taylor conjunto; desenho fixado antes em `docs/auditoria/faseR2_r21_desenho.md`; relatório `docs/auditoria/faseR2_r21.md`). Mudança de patamar **existe** (p = 0,013); data 2021T2 com IC 95% de **2016T3 a 2021T4** (2022T1 segue fora); **forma não identificada**: o ΔAIC de 12,8 a favor da rampa fica abaixo do quantil 95% sob degrau (15,9; p = 0,07; poder 22%). "Queda gradual" sai do texto público; redação nova no README: "a queda se concentra entre 2020T4 e 2021T4, mas não dá para distinguir uma queda gradual de uma mudança de patamar".

## 12. Afirmações proibidas

- "O hiato vai acabar em 20XX" (é o B6, com premissas).
- "O hiato Branca × Indígena está aumentando" sem tendência confiável.
- Ler as quebras como efeito de política.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-10-13 | Felipe Santana | aprovada com ressalvas |
| 2026-11-02 | Claude Code | Rumo ao 8 1.5a: adendo 10B (crítico simulado); proposta de nova redação da seção 11, aguardando decisão |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 passa à redação da R8.1.3 (queda gradual em 2021, forma de rampa) no lugar do degrau de −5 p.p. em 2022 (adendo 10B).

> **Adendo Desvio 80 (05/12/2026), aprovado pelo Felipe em 05/12/2026.** O IC da data da R2.1 foi refeito com B = 20.000 e um envelope de 10 sementes (achado B1 da R2.3; desenho fixado antes em `docs/auditoria/faseR2_d80_desenho.md`). Data mais provável 2021T2; IC 2016T4 a 2021T4 (principal) e 2016T1 a 2021T4 (envelope). 2022T1 segue fora pela regra, mas perto do corte (p + 1,96·EP = 0,024 contra 0,025); o IC básico, só de sensibilidade, contém 2022T1. Com Σ deflacionado em 7% (achado B2), a forma segue não identificada. Números em `docs/auditoria/faseR2_d80.md`.
