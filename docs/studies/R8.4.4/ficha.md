# Ficha de pesquisa — `R8.4.4` · G1 escalonado: Callaway–Sant'Anna como co-principal

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.4` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.4; promove a seção 4(e) do `G1` de sensibilidade a co-principal) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego:** o G1 já publicou, só para Y1 e
> com base g−1, média pós-adoção até 2019 de +6,4 (3,1 a 9,7; controle "nunca") e +8,7 (4,3 a 13,1; "ainda não"),
> com efeito máximo 1–3 anos depois da adoção e perto de zero a partir do 6º. Y1b e Y1c nunca foram estimados neste
> desenho.

## 1. Pergunta

Usando a data em que cada instituição passou a ter reserva étnica (e não a data da lei), o efeito médio pós-adoção
sobre os limites [Y1b, Y1c] leva à mesma saída do C3 que o event study da R8.4.1?

## 2. Tipo

`Q` (DiD escalonado; Callaway & Sant'Anna 2021, *Journal of Econometrics* 225(2), 200–230). O tratamento é medido pelo
dado (reserva informada), com erro.

## 3. Estimando

- **Coorte g:** primeiro ano com `QT_ING_RVETNICO`/`QT_ING` ≥ 5% (a de `painel_g1`); g = 0 se nunca até 2023.
- **ATT(g, t)** com média ponderada pelos ingressantes de 2012 (como o G1).
- **Duas bases:** (i) g−1 (a publicada); (ii) **média pré-adoção** = média de Y nos anos g−3 a g−1 disponíveis
  (consistente com a base média pré-lei da R8.4.1). **Co-principal = (ii)**; (i) ao lado.
- **Agregados:** média pós-adoção com t ≥ g e t ≤ 2019, ponderada pelo tamanho da coorte (o do G1); e por tempo de
  evento e ∈ {−4, …, 6}.
- **Desfechos:** Y1, Y1b, Y1c (para aplicar o C3), Y3 (identidade θ_Y1b − θ_Y1c = θ_Y3).
- **Controles:** "nunca" e "ainda não" (o G1 publicou os dois). **Co-principal = "ainda não"** (usa os 15 controles
  que adotam depois e as tratadas antes de adotar; "nunca" tem só 27 instituições), "nunca" ao lado.

## 4. População

As 157 públicas do painel balanceado (todas as categorias e grupos, inclusive as com reserva prévia: a coorte vem do
dado). Coortes sem ano anterior no painel (g = 2009) saem. Distribuição de coortes entre as 73 tratadas da R8.4.1:
2013 (30), 2014 (16), 2015 (12), 2016–2020 (13), nunca (2); 15 dos 40 controles adotam depois de 2012
[VERIFICADO: `painel_g1`, 14/11/2026].

**Implantação gradual (a documentar na seção 10):** a Lei 12.711/2012, art. 8º, dá 4 anos para o cumprimento integral,
com no mínimo 25% da reserva implantada a cada ano (conferido no texto da lei em planalto.gov.br: §10.1).

## 5. Método

- **Código:** `bloco_g.cs_att`, acrescido da base média pré-adoção e dos desfechos Y1b, Y1c, Y3.
- **EP:** bootstrap por instituição (999, semente do G1) — o do G1.
- **Regra:** a mesma da R8.4.1 (C3), aplicada ao agregado pós-adoção co-principal: A se LI95(Y1b) > 0; B se
  LS95(Y1c) < 2; senão C. A manchete só sai A ou B se R8.4.1 e esta ficha concordarem.
- **Pré-tendência:** ATT(g, t) com e ∈ {−4, …, −2} (base g−1), teste conjunto pela covariância bootstrap.
- **Família de testes (FDR):** {Y1, Y1b, Y1c} × {base média pré-adoção, controle "ainda não"} = 3 testes, BH;
  demais combinações ao lado, fora.
- **Verificação independente (regra 3):** cada ATT(g, t) recalculado como DiD 2×2 por regressão ponderada
  (`statsmodels`, unidade × período só com a coorte e seus controles) — 1e-9; EP: variância analítica pela função de
  influência das médias ponderadas (soma de quadrados por instituição) contra o bootstrap — tolerância 10% (Monte
  Carlo; precedente do Desvio 28).

## 6. Dados

Os do G1 (Censo da Educação Superior 2009–2023). Nada novo.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O desenho escalonado concorda com o event study** | mesma saída C3 que a R8.4.1 |
| H2 | **A data da lei mistura coortes e dilui o efeito** | CS com Y1b ou Y1c acima do event study e saída diferente |
| H3 | **Efeito transitório** (pico 1–3 anos, some depois) | ATT por e com máximo em e ∈ {1, 2, 3} e IC de e ≥ 6 contendo 0 |

## 8. O que refutaria

- H1 refutada se a saída C3 diferir da R8.4.1 (então vale C na manchete, pela regra da R8.4.1).
- H3 refutada se o ATT de e ≥ 6 (média) tiver IC excluindo 0 com o mesmo sinal do pico.

## 9. Armadilhas

- **Tratamento com erro:** a reserva informada oscila (71 instituições ficam abaixo de 5% depois de adotar; G1). A
  coorte é o primeiro ano, não a permanência.
- **Base média pré-adoção** para a coorte 2010 tem 1 ano; para 2011, 2.
- **Coortes pequenas** (2016–2020) têm peso pequeno, mas variância grande no ATT(g, t).
- **"Ainda não"** usa como controle quem vai adotar — antecipação viesaria para zero.
- Y1b e Y1c entram aqui pela primeira vez neste desenho: não há número anterior para comparar.

## 10. Resultados

Rodado em 14/11/2026 (código c478409, antes de rodar; `src/auditoria/r8_f4_cs.py`; saídas `docs/auditoria/r8_f4_cs_*`).

**10.1 Implantação gradual da lei.** Lei 12.711/2012, art. 8º (planalto.gov.br, lido em 14/11/2026, sem emenda no
artigo): "As instituições de que trata o art. 1º desta Lei deverão implementar, no mínimo, 25% (vinte e cinco por
cento) da reserva de vagas prevista nesta Lei, a cada ano, e terão o prazo máximo de 4 (quatro) anos, a partir da data
de sua publicação, para o cumprimento integral do disposto nesta Lei." [VERIFICADO] O art. 3º (subcota PPI pela
proporção da UF no último Censo) foi alterado pelas Leis 13.409/2016 (pessoas com deficiência) e 14.723/2023
(quilombolas) [VERIFICADO: mesma página].

**10.2 Coortes** (`r8_f4_cs_coortes.csv`): tratadas 2013 (30), 2014 (16), 2015 (12), 2016–2023 (13), nunca (2);
controles 2013 (5), 2014 (1), 2015 (3), 2016–2023 (6), nunca (25); com reserva prévia (≤ 2012): 19 federais e 25
estaduais/municipais [VERIFICADO].

**10.3 Agregado pós (t ≥ g, até 2019), EP bootstrap (999):**

| Controle | Base | Y1 | Y1b | Y1c | Y3 | Saída C3 |
|---|---|---|---|---|---|---|
| **ainda não** | **média pré-adoção (co-principal)** | 9,6 (5,1 a 14,1) | −5,9 (−14,5 a 2,6) | 16,0 (8,7 a 23,2) | −21,9 | **C** |
| ainda não | g−1 | 8,7 (4,3 a 13,1) | −2,9 (−12,8 a 7,0) | 13,8 (6,5 a 21,1) | −16,7 | C |
| nunca | média pré-adoção | 7,5 (3,9 a 11,0) | −9,8 (−18,3 a −1,3) | 13,1 (7,1 a 19,1) | −22,9 | C |
| nunca | g−1 | 6,4 (3,1 a 9,7) | −7,6 (−15,6 a 0,5) | 11,5 (5,3 a 17,7) | −19,0 | C |

A base g−1 reproduz o publicado no G1 (Y1 +8,7 e +6,4) [VERIFICADO]. Identidade Y1b − Y1c = Y3 em todos os agregados
(máx. 2e-14).

- **H1 (mesma saída que a R8.4.1): não refutada.** Co-principal = C; R8.4.1 = C → **manchete C** (regra da R8.4.1).
- **H2 refutada:** a saída não muda; Y1c do CS (16,0) fica acima do event study (14,6), mas o conjunto continua
  incluindo 0 e valores altos.
- **H3 (efeito transitório), Y1: não refutada.** ATT por e (co-principal): 7,1 (e=0), 10,4 (1), 9,9 (2), 10,0 (3),
  7,2 (4), 7,4 (5), 4,2 (6); e ≥ 6 (média) 2,6 (IC −2,2 a 7,4). Em Y1c o máximo está em e = 4 (16,7) e e ≥ 6 = 8,8
  (−1,8 a 19,4): H3 nem refutada nem prevista. Em Y1b, a regra literal dá "refutada" (o "pico" é o maior valor, −0,7
  em e = 1, e e ≥ 6 = −12,4, IC −24,0 a −0,8, mesmo sinal); a leitura é que Y1b não tem pico positivo, e a regra de H3
  não se aplica a ele [INFERIDO].
- **Pré-tendência (e ∈ {−4, −3, −2}, base g−1, Wald com covariância bootstrap):** "ainda não": p = 0,23 (Y1), 0,41
  (Y1b), 0,49 (Y1c); "nunca": 0,55, 0,44, 0,63. Não rejeitada; os coeficientes de Y1 são todos negativos (−2,5 a
  −3,1), o que, se real, puxa o ATT com base g−1 para cima em relação à base média [INFERIDO].
- **FDR** (3 testes, co-principal): Y1 e Y1c significativos (q < 0,001); Y1b não (q = 0,17).

**10.4 Verificação** (`r8_f4_verif.csv`): ATT(g, t) por DiD 2×2 empilhado com EF de unidade (`statsmodels`), 209–210
células por desfecho, máx. |dif| 4e-13; EP do agregado pós pela função de influência (pesos de coorte aleatórios)
× bootstrap: Y1 2,24 × 2,30 (2,7%), Y1b 4,23 × 4,37 (3,2%), Y1c 3,692 × 3,692 (0,01%), dentro de 10%.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Com a data em que cada instituição passou a ter reserva étnica, a % de negros entre ingressantes ficou entre −6 e
  +16 p.p. em relação aos três anos antes da adoção, dependendo de como se contam os sem cor; o conjunto inclui zero."
- "O desenho escalonado chega à mesma conclusão que o event study: não identificado."
- "Entre quem declarou cor, o aumento é maior 1 a 3 anos depois da adoção e menor a partir do 6º ano; isso pode ser
  efeito transitório ou mudança na declaração."

## 12. Afirmações proibidas

- Ler o ATT escalonado como efeito "da lei" sem dizer que a coorte vem da reserva informada.
- Publicar Y1 sem Y1b e Y1c.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |
| 2026-12-19 | Claude Code | Marca "a confirmar" de lei retirada: o art. 8º da Lei 12.711 já estava conferido na §10.1 (planalto.gov.br, 14/11/2026) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
