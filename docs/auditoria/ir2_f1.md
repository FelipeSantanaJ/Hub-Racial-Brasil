# IR2 — F1: validação contra as estimativas oficiais (12/12/2026)

Script: `src/auditoria/ir2_reforma.py --so-validacao` → `docs/auditoria/ir2_validacao.csv`. Um número por raça foi
olhado no diagnóstico: a participação branca no imposto mínimo, para saber se ela depende de τ_PJ. Nenhuma hipótese
foi lida.

## Parâmetros conferidos (ficha, "a confirmar")

- **Lei 15.270, de 26/11/2025** (planalto.gov.br, L15270.htm). Ela inclui o art. 3º-A na Lei 9.250, com efeitos a
  partir de jan/2026:
  - redução de R$ 312,89 até R$ 5.000 por mês;
  - entre R$ 5.000,01 e R$ 7.350, redução de R$ 978,62 − 0,133145 × renda.

  A tabela progressiva não muda (Lei 15.191/2025; isenção até R$ 2.428,80; desconto simplificado de R$ 607,20).
- **Imposto mínimo (art. 16-A):** vale para renda acima de R$ 600 mil por ano, com alíquota (REND/60.000 − 10)% e
  teto de 10% a partir de R$ 1,2 mi.
  - A base exclui ganhos de capital, poupança e títulos isentos, entre outros.
  - Abatem-se o IR do ajuste, o IR exclusivo na fonte, o IR definitivo e o redutor do art. 16-B (34%, 40% ou 45%).
- **Estimativas oficiais** (PL 1.087/2025, com teto de R$ 7.000):
  - Exposição de Motivos 19/2025-MF: renúncia de R$ 25,84 bi em 2026; arrecadação do imposto mínimo de
    R$ 25,22 bi em 2026.
  - Apresentação da Fazenda de 02/05/2025: "benefício para 14 milhões de pessoas" e "141 mil pessoas" no imposto
    mínimo.
  - Não há número oficial para a versão final (teto de R$ 7.350). A validação usa os parâmetros do PL; os
    resultados usarão os da lei.
- **IPCA** (SIDRA 1737): média de jan–nov/2026 ÷ média de 2024 = 1,0954.

## Validação (±25%, S0, parâmetros do PL)

| Medida | Oficial | Estimado (base da ficha) | Diferença |
|---|---|---|---|
| Beneficiários | 14 mi | 18,7 mi | **+34%** |
| Renúncia 2026 | R$ 25,84 bi | R$ 26,8 bi | +4% |
| Pagantes do imposto mínimo | 141 mil | 194 mil (τ_PJ = 0,34) a 262 mil (τ_PJ ≤ 0,24) | **+37% a +86%** |
| Arrecadação do imposto mínimo | R$ 25,22 bi | R$ 14,4 bi (τ_PJ = 0,34) a R$ 61,6 bi (τ_PJ ≤ 0,24) | **−43% a +144%** |

τ_PJ é a alíquota efetiva da empresa usada no redutor. A ficha não a fixou, e a Receita não a publica por centil.
Abaixo de 0,24, o redutor não atua, porque τ_PJ mais a alíquota mínima (até 10%) não passa de 34%.

## Diagnóstico

**Beneficiários.** A contagem depende quase toda da correção pelo IPCA.
- Sem o IPCA, com a renda em R$ de 2024: 13,9 mi beneficiários (−0,5%) e renúncia de R$ 24,7 bi (−4,4%). As duas
  passam.
- O motivo é que 9,5 mi de adultos têm renda tributável entre R$ 3.036 (início do imposto com o desconto
  simplificado) e R$ 4.000. Subir a renda em 9,5% com os limites fixos põe cerca de 5 mi deles acima do ponto em
  que começam a pagar.
- A estimativa oficial parece estar perto dos níveis de renda de 2024. A Exposição de Motivos não diz o ano da
  renda.
- A dedução do INSS no lugar do desconto simplificado não muda nada: até cerca de R$ 5 mil, o desconto de
  R$ 607,20 é maior que a contribuição.

**Imposto mínimo.** O valor depende de uma premissa sem dado, e a contagem passa do oficial em qualquer premissa.
- A arrecadação vai de R$ 13 bi a R$ 55 bi conforme τ_PJ (renda de 2024). Com τ_PJ ≈ 0,30, fica perto do oficial
  (R$ 29,8 bi; +18%).
- Os pagantes ficam acima do oficial em qualquer τ_PJ (+28% a +63% com renda de 2024), por três motivos:
  - a renda M1 e a RB3 incluem ganhos de capital, poupança e títulos isentos, que a lei tira da base;
  - o "IR já pago" (Imposto Devido da Tabela IV) não inclui o IR exclusivo na fonte (aplicações, JCP), que a lei
    abate;
  - há 737 mil adultos acima de R$ 600 mil em S0.
- **A composição racial de quem paga é estável:** 80,2% a 80,4% de brancos em S0 para τ_PJ entre 0 e 0,34. Ela vem
  quase toda de pessoas observadas na PNADC: 97% do peso acima de R$ 600 mil é amostra, não sintético.

## Desvios propostos

**Desvio IR2-1 (renda em valores de 2024).**
- (a) **[recomendo]** Usar a renda da PNADC 2024 sem corrigir pelo IPCA, contra os limites nominais da lei. Assim a
  validação de beneficiários e renúncia passa (−0,5% e −4,4%). Ressalva: isso escolhe a versão que bate com a
  estimativa oficial, cujo ano de renda não é publicado. O IPCA de 2024 a 2026 entra como sensibilidade (mais
  beneficiários, com renda perto do limite de R$ 3.036).
- (b) Manter o IPCA e parar o IR2.

**Desvio IR2-2 (imposto mínimo).**
- (a) **[recomendo]** Calibrar τ_PJ para que a arrecadação de 2026 bata com a oficial (R$ 25,22 bi) e declarar isso
  como calibração, não validação.
  - A contagem de pagantes (cerca de +30% a +40%) vai na ressalva.
  - O que se lê é a participação por raça (estável em τ_PJ) e o efeito no saldo e no hiato (H4), com τ_PJ = 0 e
    τ_PJ = 0,34 como sensibilidades.
- (b) Tirar o imposto mínimo do IR2: H3 sai, e H4 é só o alívio.
- (c) Parar o IR2.

## Decisão e validação refeita (12/12/2026)

Desvios IR2-1 (a) e IR2-2 (a) aprovados ("aprovado os dois desvios, pode rodar o completo"). Com eles
(`ir2_validacao.csv`, parâmetros do PL):
- beneficiários 13,9 mi (−0,5%) e renúncia R$ 24,7 bi (−4,4%): **passa**;
- τ_PJ calibrado em 0,311 para a arrecadação do imposto mínimo bater com R$ 25,22 bi (calibração);
- pagantes do imposto mínimo 194 mil, +37% sobre os 141 mil oficiais (declarado).

## Resultados (regra da lei, teto R$ 7.350; 500 réplicas Rao–Wu, IC95%)

Tabela gerada de `docs/auditoria/ir2_resultados.csv`. O alívio só atinge rendas abaixo da junção do IR1, então
não depende de S. A renda líquida da regra de 2025 é Y × (1 − t(p)), com t(p) do IR3.

| Medida | S0 | S1 | S2 |
|---|---|---|---|
| Beneficiários do alívio (mi) | 14,4 [14,0; 14,8] | 14,4 [14,0; 14,8] | 14,4 [14,0; 14,8] |
| Renúncia (R$ bi) | 25,9 [25,1; 26,7] | 25,9 [25,1; 26,7] | 25,9 [25,1; 26,7] |
| Pagantes do imposto mínimo (mil) | 194 [136; 251] | 194 [136; 251] | 194 [136; 251] |
| Negros na população adulta (%) | 55,4 [54,9; 56,0] | 55,4 [54,9; 56,0] | 55,5 [54,9; 56,0] |
| Negros na renda (%) | 37,5 [35,8; 39,3] | 36,1 [34,8; 37,4] | 43,7 [42,2; 45,2] |
| Negros no alívio (%) | 38,7 [37,4; 40,0] | 38,7 [37,4; 40,0] | 38,7 [37,4; 40,0] |
| Alívio − população, negros (p.p.) | −16,7 [−17,9; −15,6] | −16,7 [−17,9; −15,6] | −16,8 [−17,9; −15,6] |
| Brancos no imposto mínimo (%) | 80,2 [72,1; 88,4] | 95,9 [93,0; 98,7] | 19,0 [10,1; 27,8] |
| Alívio por adulto, brancos (R$/ano) | 222 [214; 230] | 222 [214; 230] | 222 [214; 230] |
| Alívio por adulto, negros (R$/ano) | 112 [108; 117] | 112 [108; 117] | 112 [108; 117] |
| Imposto mínimo por adulto, brancos (R$/ano) | 290 [241; 338] | 346 [307; 385] | 68 [29; 108] |
| Imposto mínimo por adulto, negros (R$/ano) | 52 [31; 73] | 12 [4; 20] | 229 [220; 237] |
| Saldo por adulto, brancos (R$/ano) | −68 [−117; −18] | −124 [−164; −84] | 153 [114; 193] |
| Saldo por adulto, negros (R$/ano) | 60 [38; 82] | 101 [91; 110] | −117 [−126; −107] |
| Hiato de renda líquida, regra 2025 (%) | 102,6 [88,5; 116,7] | 116,1 [105,6; 126,6] | 56,0 [47,6; 64,3] |
| Mudança do hiato, regra 2026 (p.p.) | −0,71 [−1,08; −0,35] | −1,34 [−1,57; −1,11] | 1,09 [0,97; 1,22] |


Sensibilidades em S0 (`ir2_sensibilidades.csv`):
- **Com o IPCA de 2024 a 2026:** a participação negra no alívio fica em 40,0% (−15,5 p.p. da população) e a
  mudança do hiato em −0,77 p.p.
- **Todo o trabalho como tributável, informal incluído:** a participação negra fica em 39,5% (−16,0 p.p.) e a
  mudança do hiato em −0,77.
- **Sem o 13º:** a mudança do hiato fica em −0,71.
- **Alíquota da empresa no redutor (τ_PJ):**
  - Com τ_PJ = 0,34, o imposto mínimo arrecada R$ 13 bi e a mudança do hiato é de −0,38 p.p.
  - Com τ_PJ = 0, arrecada R$ 55 bi e a mudança é de −1,55 p.p.
  - Os brancos ficam com 80,2% a 80,4% do imposto mínimo nos dois casos.
- **Sem abater o IR já pago:** 737 mil pagantes e mudança do hiato de −1,71 p.p. É um limite superior, não um
  cenário plausível.

## Hipóteses

- **H2 (o alívio pende para brancos): confirmada; H1 (proporcional): refutada.** Os negros são 55,4% dos adultos
  e recebem 38,7% do alívio (−16,7 p.p. [−17,9; −15,6]), em todos os cenários e sensibilidades. Isso fica perto da
  participação negra na renda (37,5% em S0). Por adulto, o alívio dá R$ 222 por ano aos brancos e R$ 112 aos
  negros. O motivo é que a isenção começa em R$ 3.036: abaixo disso, onde os negros são maioria, já não havia
  imposto.
- **H3 (o imposto mínimo é branco, ≥ 75% em S0): confirmada pela estimativa pontual (80,2%), com o IC
  [72,1; 88,4] cruzando 75.** Em S1, 96%; em S2, 19%. Diferente do resto do IR2, este resultado depende de S.
- **H4 (o saldo reduz o hiato ≥ 1 p.p.): inconclusiva.** Em S0, a reforma reduz o hiato de renda líquida em
  0,71 p.p. [−1,08; −0,35]. A queda é distinta de zero, mas o IC encosta em −1 e não fica todo dentro de ±1.
  - Em S1, −1,34 p.p.; em S2, +1,09 p.p., quando o topo que falta é negro.
  - Com τ_PJ entre 0,34 e 0, vai de −0,38 a −1,55 p.p.
- **Saldo por adulto em S0:** os brancos perdem R$ 68 por ano em média e os negros ganham R$ 60. O sinal se
  inverte em S2.

## Ressalvas

- **Estático:** sem mudança de comportamento (distribuição de lucros, pejotização) e sem a retenção de 10% sobre
  dividendos.
- **Sem deduções legais:** o cálculo usa só o desconto simplificado. Não há a parcela isenta de aposentados com
  65 anos ou mais nem as deduções de dependentes, saúde e educação.
- **Renda em R$ de 2024** contra os limites de 2026 (IR2-1). A validação escolhe a versão que bate com a estimativa
  oficial.
- **Imposto mínimo calibrado** (IR2-2) e pagantes 37% acima do oficial. A base inclui rendas que a lei exclui, e o
  IR já pago não inclui o imposto exclusivo na fonte.
- **Alíquota por centil:** a alíquota efetiva e a fração de dividendos são as do centil de renda, não as da pessoa.

## Próximo

Aprovação dos resultados e das §10–§11 da ficha do IR2.
