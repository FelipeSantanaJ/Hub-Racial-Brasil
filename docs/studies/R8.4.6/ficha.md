# Ficha de pesquisa — `R8.4.6` · G1 dose-resposta: o ΔY1 das tratadas acompanha a queda de não declarados ou a reserva étnica?

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.6` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.6) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). Nenhuma variação entre as tratadas foi vista; conheço só as
> médias de grupo do G1 (Y3 das tratadas 55,5 em 2012 → 15,1 em 2016).

## 1. Pergunta

Entre as 73 federais tratadas, as que mais aumentaram a % negra entre declarados são as que mais reduziram a parcela
sem cor (artefato) ou as que mais receberam ingressantes por reserva étnica (efeito real)?

## 2. Tipo

`D`/`Q` fraco: associação entre instituições, sem variação exógena na dose. Não identifica efeito.

## 3. Estimando

Por instituição tratada i:
- ΔY1_i = média(Y1, 2016–2019) − média(Y1, 2009–2011) (base média pré-lei, como a R8.4.1); exige ≥ 2 anos válidos
  em cada janela;
- ΔY3_i, idem, para a parcela sem cor;
- S_i = Σ `QT_ING_RVETNICO` / Σ `QT_ING` em 2016–2019, em p.p.
- **M1:** ΔY1 ~ ΔY3; **M2:** ΔY1 ~ S; **M3 (principal):** ΔY1 ~ ΔY3 + S. Coeficientes por 10 p.p. de ΔY3 e de S.
- Secundário: o mesmo com ΔY1b no lugar de ΔY1.

## 4. População

As 73 tratadas da R8.4.1 (a tendência do controle é uma constante comum e cai no intercepto).

## 5. Método

- MQO ponderado pelos ingressantes de 2012; EP HC1 (uma observação por instituição). Sensibilidade sem pesos.
- **Diagnóstico de separabilidade:** correlação ponderada entre S e ΔY3 e VIF de M3. Se |r| > 0,8, a ficha diz "S e
  ΔY3 não são separáveis com estes dados" e as saídas abaixo não se aplicam.
- **EMD** de β_S e β_ΔY3 = 2,80 × EP realizado, por 10 p.p.
- **Regra (M3, Y1):**
  - **Artefato** se β_ΔY3 < 0 com IC 95% excluindo 0 **e** IC de β_S incluindo 0;
  - **Efeito real** se β_S > 0 com IC excluindo 0 **e** IC de β_ΔY3 incluindo 0;
  - **Ambos** se os dois excluírem 0 nos sinais acima;
  - **Indeterminado** nos demais casos (inclusive sinais contrários aos previstos, que vão relatados).
- **Família de testes (FDR):** {β_ΔY3, β_S} de M3 × {ΔY1, ΔY1b} = 4 testes, BH.
- **Verificação independente (regra 3):** `statsmodels` WLS HC1 contra a álgebra matricial em numpy — 1e-9 no ponto,
  1e-6 no EP; ΔY e S recalculados em DuckDB direto do parquet (1e-9).

## 6. Dados

Censo da Educação Superior 2009–2023 (o do G1): `QT_ING`, `QT_ING_RVETNICO`, cor/raça e `QT_ING_CORND`. O que conta
como `QT_ING_RVETNICO` (subcota PPI da Lei 12.711 ou também reservas próprias) [o dicionário do INEP (2014 e 2023) diz só "alunos que participam do programa de reserva de vagas – cunho étnico": não separa a Lei 12.711 de reservas próprias].

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Efeito real** (mais vagas reservadas → mais negros) | β_S > 0 controlando ΔY3 |
| H2 | **Artefato de declaração** (Y1 sobe onde mais gente passou a declarar) | β_ΔY3 < 0; β_S ≈ 0 |
| H3 | **Ambos** | os dois |

## 8. O que refutaria

A regra da seção 5, sem reinterpretação; o sinal "contrário" (β_S < 0 ou β_ΔY3 > 0 com IC excluindo 0) refuta a
hipótese correspondente e vai relatado.

## 9. Armadilhas

- **S não é exógena:** a lei fixa a subcota pela % de PPI da UF (IBGE) — S carrega o contexto regional, que pode ter
  tendência própria de Y1.
- **ΔY3 é consequência da lei** (cotista tem de declarar): é mediadora do processo, não confusão; "associado a",
  nunca "explicado por".
- **Colinearidade mecânica:** mais reserva → mais declaração. Por isso o diagnóstico de separabilidade.
- **Ecológico:** instituições, não estudantes.
- 73 pontos: EMD provavelmente grande; "não detectado" não é "ausente".

## 10. Resultados

Rodado em 14/11/2026 (código c478409; `src/auditoria/r8_f4_dose.py`; saídas `docs/auditoria/r8_f4_dose_*`).

**Amostra.** 73 tratadas; ΔY1 existe em **60** (13 têm menos de 2 anos com ≥ 30 declarados em 2009–2011, quando a
maioria não declarava cor); ΔY1b em 73. Médias ponderadas: ΔY1 +13,7, ΔY1b −14,4, ΔY3 −43,0 p.p., S = 20,2%
(0 a 38,9) [VERIFICADO].

**Separabilidade.** Correlação ponderada S × ΔY3 = −0,26 (sem pesos −0,26); VIF 1,07 → separáveis; a regra se aplica.

**M3, com pesos (por 10 p.p.; EP HC1):**

| Desfecho | β_ΔY3 (IC 95%) | β_S (IC 95%) | EMD β_ΔY3 / β_S | q (BH, 4 testes) | Saída |
|---|---|---|---|---|---|
| ΔY1 (principal; n = 60) | −0,56 (−1,82 a 0,70) | +3,67 (−0,54 a 7,89) | 1,8 / 6,0 | 0,38 / 0,12 | **indeterminado** |
| ΔY1b (secundário; n = 73) | +6,07 (4,84 a 7,29) | +7,99 (4,22 a 11,75) | 1,7 / 5,4 | < 0,001 / < 0,001 | **indeterminado** |

- **ΔY1:** nenhum dos dois coeficientes exclui 0. H1 e H2 não são refutadas nem confirmadas; com EMD de 6 p.p. por 10
  p.p. de S, um efeito de reserva menor que isso não seria detectado [VERIFICADO].
- **ΔY1b:** β_ΔY3 > 0 (sinal contrário ao previsto para "artefato") é em grande parte **mecânico**: Y1b = Y1c + Y3, então
  ΔY1b = ΔY1c + ΔY3 carrega ΔY3 com coeficiente 1 por p.p. (10 por 10 p.p.); o estimado, 0,61 por p.p., é menor
porque ΔY1c sobe onde ΔY3 cai [INFERIDO pela identidade]. A regra
  literal dá "indeterminado" (β_ΔY3 exclui 0 com o sinal contrário). β_S > 0 com IC excluindo 0: **controlando ΔY3, as
  tratadas com mais reserva étnica têm ΔY1b maior** [VERIFICADO]; não identifica efeito (S carrega a % PPI da UF;
  ficha §9).
- **Sensibilidade sem pesos (fora da regra):** ΔY1, β_S +2,71 (0,02 a 5,39), por pouco excluindo 0; β_ΔY3 −0,46
  (−1,42 a 0,50). Sem pesos, a leitura seria "efeito real" no limite; com pesos (a pré-registrada), "indeterminado".

**Verificação** (`r8_f4_verif.csv`): ΔY1, ΔY1b, ΔY3 e S por instituição recalculados em DuckDB direto do parquet (máx.
|dif| ≤ 1e-9; mesmos faltantes; 73 tratadas); β e EP HC1 de M1–M3, com e sem pesos, pelo `statsmodels` (≤ 1e-9 e
1e-6 relativo).

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Entre as federais tratadas, não dá para dizer se o aumento da % de negros entre declarados acompanha mais a queda
  dos sem cor ou a parcela de vagas com reserva étnica: os dois coeficientes têm IC que inclui zero."
- "Considerando os sem cor como possíveis negros (Y1b), as instituições com mais reserva étnica aumentaram mais a
  parcela de negros, comparando instituições com a mesma queda de não declarados; é associação entre instituições, não
  efeito da reserva."

## 12. Afirmações proibidas

- "O aumento é explicado pela declaração" ou "pela reserva".
- Ler β_S como efeito causal da subcota.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): `QT_ING_RVETNICO` lido no dicionário do INEP 2014 e 2023: não separa a Lei 12.711 de reservas próprias |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
