# Ficha de pesquisa — `IR2` · Quem ganha e quem paga com a reforma do IR de 2026, por raça

| Campo | Valor |
|---|---|
| ID no plano | `IR2` (bloco novo pós-Rumo ao 8; pedido do Felipe em 11/12/2026: "pode fazer todas") |
| Onda | Pós-Rumo ao 8 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-12-11 / 2026-12-11 |
| Estado de publicação | **Bloqueado** (seções 1–9 aprovadas em 11/12/2026) |
| PR | branch `ir2/f0` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** não comprovável pelo git: a ficha entrou na main num commit
> único com os resultados (63deaee, 13/12/2026). O `docs/rumo8/ESTADO.md` registra a aprovação das seções 1–9 em
> 11/12/2026, antes da F1 (12/12/2026); é registro de texto, não prova.

> Seções 1–9 escritas antes de abrir qualquer dado novo. Reaproveita a PNADC corrigida do IR1 (já vista).
> **Ancoragem declarada:** quem escreveu conhece os resultados do IR1 (topo ~80%–89% branco em S0) e as
> estimativas oficiais divulgadas com o projeto de lei (cerca de 10 milhões de isentos novos, renúncia da ordem de
> R$ 25 bilhões e cerca de 140 mil pagantes do imposto mínimo) *(conferido na F1, `docs/auditoria/ir2_f1.md`: renúncia de
> R$ 25,84 bi e 141 mil pagantes; o material oficial fala em 14 milhões de beneficiados, isenção e redução juntas; os
> 10 milhões de isentos novos não foram conferidos)*.

## 1. Pergunta

Na regra do IRPF de 2026 (Lei 15.270/2025 *(número e parâmetros conferidos na F1, `docs/auditoria/ir2_f1.md`)*), que parte (a) do alívio
dado pela isenção até R$ 5 mil por mês e pela redução parcial até R$ 7.350 e (b) do imposto mínimo cobrado das
rendas acima de R$ 600 mil por ano recai sobre pessoas brancas e negras?

## 2. Tipo

`C` (contabilidade de incidência estática). Aplica a regra nova e a antiga à mesma população e compara. **Não**
prevê comportamento (planejamento tributário, pejotização, mudança de distribuição de lucros), arrecadação
efetiva nem efeito sobre o hiato no futuro.

## 3. Estimando

Para cada raça (Branca, Negra; Outra no total):
- **(a) alívio:** R$ por ano de IR a menos pela regra de 2026 × regra de 2025, total e por adulto; participação no
  alívio total ÷ participação na população adulta e na renda;
- **(b) imposto mínimo:** R$ por ano de imposto a mais, total e por adulto; participação no total;
- **(c) saldo:** (a) − (b) por adulto, e o hiato de renda líquida (média Branca ÷ média Negra − 1) antes e depois.

Ano de renda: **AC 2024** (PNADC 2024 corrigida pelo IR1, valores levados a 2026 pelo IPCA *(SIDRA 1737, conferido na F1)*), regra
de 2025 × regra de 2026.

## 4. População

Adultos 18+ da PNADC 2024 (5ª visita), pesos corrigidos pelo IR1 (M1, S0/S1/S2, unidade titular). Renda tributável
mensal para (a): trabalho de quem tem posição formal (VD4009 ∈ 1, 3, 5, 7) + aposentadoria e pensão. Renda total
anual (M1) para (b).

## 5. Método

- **(a)** Imposto mensal pela tabela progressiva de 2025 e pela de 2026 (redução de até R$ 312,89 até R$ 5 mil;
  redução decrescente entre R$ 5 mil e R$ 7.350) *(parâmetros conferidos no texto da lei na F1: R$ 312,89 até R$ 5 mil; R$ 978,62 − 0,133145 × renda até R$ 7.350)*, × 13 meses para quem
  tem 13º. Sem deduções (desconto simplificado mensal). Essa faixa fica abaixo do ponto de junção do IR1
  (P99,2–P99,8): a raça é a **observada** na PNADC, sem suposição.
- **(b)** Para renda anual acima de R$ 600 mil, alíquota mínima de 0% a 10% (linear até R$ 1,2 milhão)
  *(art. 16-A da Lei 15.270, conferido na F1, `docs/auditoria/ir2_f1.md`)*, menos o IR já pago estimado pela alíquota efetiva do centil do IRPF de mesma renda (Tabela IV:
  imposto devido ÷ RB3). Raça por S0/S1/S2, como no IR1. Redutor pela tributação da empresa (teto de 34%) aplicado
  com a fração de lucros e dividendos do centil *(simplificação declarada)*.
- **Incerteza:** Rao–Wu, 500 réplicas, correção do IR1 refeita em cada uma.
- **Sensibilidades:** todo o trabalho como tributável (inclui informal); sem o 13º; IR já pago = 0 em (b); S1/S2.

## 6. Dados

PNADC 2024 5ª visita (já no disco); centis do IRPF AC 2024 (IR1); texto da Lei 15.270/2025 e exposição de motivos
do PL 1.087/2025 (a baixar na F1, só para parâmetros e números de validação); IPCA (SIDRA 1737, conferido na F1).

## 7. Hipóteses concorrentes

| # | Hipótese | O que prevê |
|---|---|---|
| H1 | **O alívio é proporcional** | participação negra no alívio a ±2 p.p. da participação negra entre os adultos |
| H2 | **O alívio pende para brancos** | participação negra no alívio < participação na população − 2 p.p. (os mais pobres, mais negros, já eram isentos) |
| H3 | **O imposto mínimo é branco** | ≥ 75% do imposto mínimo sobre brancos em S0 |
| H4 | **O saldo reduz o hiato** | hiato de renda líquida cai ≥ 1 p.p. com a regra de 2026 em S0 |

## 8. O que refutaria

H1 e H2 se excluem pelo IC95% da diferença de participação. H3, se S0 der < 75%. H4, se o IC95% da mudança do
hiato ficar dentro de ±1 p.p. (regra do IR1-3: fora disso e sem passar, "inconclusivo"). **Validação obrigatória
antes de olhar raça:** número de beneficiários e renúncia da isenção e número de pagantes do imposto mínimo contra
as estimativas oficiais, tolerância ±25%; se falhar, para.

## 9. Armadilhas

- **Formalidade:** a PNADC não diz quem declara; usar só renda formal pode subestimar autônomos com renda alta.
- **Deduções:** sem deduções, o imposto de 2025 fica alto para quem deduz muito (saúde, educação, dependentes),
  em geral mais brancos: o alívio dos brancos pode estar superestimado.
- **Imposto mínimo:** depende da raça de quem a PNADC não vê (H3 só vale como S0/S1/S2) e de simplificações do
  redutor.
- **Estático:** nenhum efeito de comportamento.

## 10. Resultados

IR2 F1 (12/12/2026, `docs/auditoria/ir2_f1.md`, `ir2_resultados.csv`), PNADC 2024 corrigida (M1), regra da Lei
15.270:
- Alívio: 14,4 mi de beneficiários, R$ 25,9 bi. Os negros são 55,4% dos adultos e recebem 38,7% do alívio
  (−16,7 p.p. [−17,9; −15,6]), perto da participação na renda (37,5%). H2 confirmada, H1 refutada.
- Imposto mínimo (calibrado a R$ 25,22 bi): 80,2% [72,1; 88,4] sobre brancos em S0 (S1 96%, S2 19%). H3 confirmada
  pela estimativa pontual.
- Hiato de renda líquida: −0,71 p.p. [−1,08; −0,35] em S0 (S1 −1,34; S2 +1,09). H4 inconclusiva.
- S3 (Desvio IR2-3, painel do IRPF de 2026): alívio igual ao S0; imposto mínimo sobre brancos 91,6% (S3a) e 54,4% (S3b); Δ hiato líquido −1,18 (S3a) e +0,18 p.p. (S3b) (`docs/auditoria/ir2_s3.md`).

## 11. Afirmações permitidas

*Aprovadas em 12/12/2026; 2ª frase trocada pelo S3 em 16/12/2026 ("aprovado a troca da §11 do IR2"):*
- "Pela regra de 2026, cerca de 39% do alívio do IRPF vai para pessoas negras, que são 55% dos adultos: a parte
  delas no alívio acompanha a parte na renda, não na população, porque a maioria das pessoas negras já era isenta."
- "Se o topo que a pesquisa não vê tiver a composição racial do 0,1% mais rico da PNADC, cerca de 80% do imposto
  mínimo recai sobre pessoas brancas; com a composição do painel do IRPF, fica entre 54% (com o 'não informado'
  negro) e 92% (com ele branco)."
- "O efeito da reforma sobre o hiato racial de renda líquida é pequeno, menos de 1,5 p.p., e o sinal depende da
  raça do topo que falta."

## 12. Afirmações proibidas

- "A reforma reduz/aumenta a desigualdade racial" sem dizer que é estático e sem comportamento.
- Qualquer número do imposto mínimo por raça sem a suposição S na mesma frase.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-11 | Claude Code | criação (seções 1–9), sem dado novo aberto |
| 2026-12-12 | Claude Code | F1: parâmetros conferidos na lei; validação falha (beneficiários +34%, imposto mínimo); Desvios IR2-1 e IR2-2 propostos |
| 2026-12-12 | Claude Code | Desvios IR2-1 (a) e IR2-2 (a) aprovados; validação passa; 500 réplicas; §10 preenchida, §11 proposta |
| 2026-12-16 | Claude Code | Desvio IR2-3 aprovado; S3a/S3b rodados (`docs/auditoria/ir2_s3.md`); troca da §11 proposta |
| 2026-12-19 | Claude Code | Declaração de pré-registro no cabeçalho (revisão de 17/12/2026, T8, achado 17), conferida no git |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de lei retiradas: número da Lei 15.270/2025, parâmetros da redução, IPCA (SIDRA 1737) e estimativas oficiais já estavam conferidos na F1 (`docs/auditoria/ir2_f1.md`); os 10 milhões de isentos novos da ancoragem ficam registrados como não conferidos |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): parâmetros do imposto mínimo (art. 16-A) já conferidos em `ir2_f1.md` |

## 14. Decisões do Felipe

- 11/12/2026: "aprovado, pode seguir com a F1 do IR3 e IR4" — seções 1–9 aprovadas como redigidas; ordem IR3+IR4 → IR2 → IR5; patrimônio fora.
- **Desvios IR2-1 (a) e IR2-2 (a) (propostos em 12/12/2026; aprovados em 12/12/2026: "aprovado os dois desvios, pode rodar o completo").** Validação falha: beneficiários +34% com o IPCA (−0,5% sem); pagantes do imposto mínimo +37% a +86% e arrecadação −43% a +144% conforme a alíquota efetiva da empresa no redutor, que não tem dado. Propostas: renda em R$ de 2024 (IPCA como sensibilidade) e τ_PJ calibrado à arrecadação oficial (`docs/auditoria/ir2_f1.md`).
- 12/12/2026: "aprovado, pode seguir com a F1 do IR5" — resultados da F1 (§10) e afirmações da §11 aprovados.
- **Desvio IR2-3 (proposto em 15/12/2026; aprovado em 16/12/2026: "aprovado o desvio, pode rodar o completo").** Proposta: rodar o IR2 também em S3a e S3b (composição racial do topo pelo painel do IRPF de 2026, Desvio IR1-6 (a), "não informado" todo branco ou todo negro; composição do exercício 2026 aplicada à PNADC 2024), trocando a lista de cenários em `ir2_reforma.py` por `bfm.CENARIOS` e o corte do nome da coluna (`col[:2]`/`col[3:]`, que só serve a nomes de 2 letras) por divisão no primeiro "_". S0 continua principal; τ_PJ calibrado no S0, validação, decisões e sensibilidades não mudam; S0–S2 devem sair iguais byte a byte. S3a/S3b entram como sensibilidade descritiva. Fixado antes de ver os números: (i) imposto mínimo sobre brancos — a §11 troca a condição "composição do 0,1% mais rico da PNADC" pela faixa S3a–S3b; se S3b ficar abaixo de 75%, proponho dizer que H3 depende do "não informado"; (ii) alívio — se em S3a ou S3b a diferença negra sair da decisão H2, proponho ressalva; (iii) hiato líquido — se S3a ou S3b passar de 1,5 p.p. em módulo, proponho trocar o "menos de 1,5 p.p." da §11.
- 16/12/2026: "aprovado a troca da §11 do IR2" — 2ª frase da §11 trocada pelo texto do S3 (`docs/auditoria/ir2_s3.md`).
