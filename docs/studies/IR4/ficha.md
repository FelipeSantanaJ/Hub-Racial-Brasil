# Ficha de pesquisa — `IR4` · O hiato do topo é renda do trabalho ou do capital?

| Campo | Valor |
|---|---|
| ID no plano | `IR4` (bloco novo pós-Rumo ao 8; pedido do Felipe em 11/12/2026: "pode fazer todas") |
| Onda | Pós-Rumo ao 8 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-12-11 / 2026-12-11 |
| Estado de publicação | **Bloqueado** (seções 1–9 aprovadas em 11/12/2026) |
| PR | branch `ir2/f0` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** não comprovável pelo git: a ficha entrou na main num commit
> único com os resultados (63deaee, 13/12/2026). O `docs/rumo8/ESTADO.md` registra a aprovação das seções 1–9 em
> 11/12/2026, antes da F1 (12/12/2026); é registro de texto, não prova.

> Seções 1–9 escritas antes de abrir as colunas de rendimento por tipo do IRPF. **Ancoragem declarada:** o
> relatório da SPE diz que, no 0,1% mais rico, a renda tributável é só 5,8% do total; os resultados do IR1 são
> conhecidos (Δ do hiato de +35 a +57 p.p. em M1, S0).

## 1. Pergunta

Do aumento do hiato de renda Branca × Negra que a correção do topo pelo IRPF produz (IR1), quanto vem de renda do
capital (lucros e dividendos, aplicações, ganhos de capital, juros sobre capital próprio) e quanto de renda do
trabalho e aposentadoria?

## 2. Tipo

`C` (decomposição contábil). A fração de cada fonte é a do **centil** do IRPF, aplicada a quem está naquela renda;
não identifica a fonte de cada pessoa.

## 3. Estimando

Δ_capital = hiato corrigido (renda total) − hiato corrigido contrafactual em que a renda das pessoas acima da
junção perde a fração de capital do seu centil; Δ_trabalho = Δ do IR1 − Δ_capital. Em p.p. e em % do Δ do IR1.
Anos do IR1; M1; S0/S1/S2.

## 4. População

A do IR1, M1 (adultos 18+).

## 5. Método

- Fração de capital c(p) por colchete da Tabela IV = (lucros e dividendos + aplicações financeiras + ganhos de
  capital + ganhos em renda variável + JCP + rendimentos de sócio de ME/EPP) ÷ RB3 *(lista fechada aqui; mudança
  só por desvio)*, interpolada no posto.
- Abaixo da junção, nada muda (a PNADC é mantida).
- **Incerteza:** Rao–Wu, 500 réplicas, correção refeita; Δ_capital pareado.
- **Decisão:** "o capital responde pela maior parte" se Δ_capital ÷ Δ do IR1 > 50% com IC95% acima de 50%;
  "minoria" se o IC ficar abaixo; senão "inconclusivo".
- **Sensibilidades:** rendimento de sócio de ME/EPP como trabalho (é pró-labore disfarçado em parte); S1/S2.

## 6. Dados

Centis do IRPF AC 2017–2024, Tabela IV, colunas de rendimento por tipo (já no disco, IR1); PNADC corrigida (IR1).

## 7. Hipóteses concorrentes

| # | Hipótese | O que prevê |
|---|---|---|
| H1 | **O hiato escondido é capital** | Δ_capital > 50% do Δ do IR1 |
| H2 | **É trabalho bem pago** | Δ_capital < 50% do Δ do IR1 |
| H3 | **Muda no tempo** | Δ_capital ÷ Δ do IR1 varia ≥ 15 p.p. entre 2017 e 2024 |

## 8. O que refutaria

H1 e H2 pela regra de decisão. H3, se a diferença 2017→2024 tiver IC dentro de ±15 p.p. **Validação
obrigatória:** soma das colunas de rendimento ≈ RB3 em cada colchete (±2%); se falhar, para.

## 9. Armadilhas

- **Pejotização:** rendimento de sócio de ME/EPP é, em parte, trabalho; por isso a sensibilidade.
- **Fração do centil:** quem tem a mesma renda tem a mesma composição; diferença de composição por raça na mesma
  renda fica de fora.
- **Topo:** depende de S, como no IR1.

## 10. Resultados

IR4 F1 (12/12/2026, `docs/auditoria/ir3_ir4_f1.md`, `ir3_ir4_resultados.csv`), S0, M1:
- Fração do Δ do IR1 que é renda de capital: 59% (2017) a 72% (2024), IC acima de 50% em todos os anos (S1 igual).
  H1 confirmada; H2 refutada.
- Sócio ME/EPP como trabalho: 52%–62%, IC cruza 50% em 2017 e 2022.
- H3: 2024 − 2017 = +13,0 p.p. [4,2; 21,7], inconclusiva.
- S2: Δ do IR1 ≈ 0, fração não definida.
- S3 (Desvio IR4-2, painel do IRPF de 2026): S3a 59,7% a 73,8% (IC acima de 50% todos os anos); S3b 46,2% a 62,5%, IC cruza 50% em 2017–2023. Variação 2024 − 2017 inconclusiva nos dois (`docs/auditoria/ir34_s3.md`).

## 11. Afirmações permitidas

*Aprovadas em 12/12/2026; trocada pelo S3 em 15/12/2026 ("aprovado a troca da §11 do IR3 e IR4"):*
- "Se o topo que falta tem a composição racial do 0,1% mais rico da PNADC, ou a do painel do IRPF com o 'não
  informado' branco, entre 59% e 74% do hiato que a correção pelo IR revela vem da renda de capital do centil. Com o
  'não informado' negro, fica entre 46% e 62,5% e só em 2024 passa de 50% com segurança."
- "Não dá para afirmar que essa parte cresceu de 2017 a 2024."

## 12. Afirmações proibidas

- "Brancos ricos vivem de dividendos" (a fonte é a do centil, não da pessoa nem da raça).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-11 | Claude Code | criação (seções 1–9), sem dado novo aberto |
| 2026-12-11 | Claude Code | F1: validação falha; Desvio IR4-1 proposto, nada por raça calculado para leitura |
| 2026-12-12 | Claude Code | Desvio IR4-1 (a) aprovado; validação passa; bootstrap completo; §10 preenchida, §11 proposta |
| 2026-12-15 | Claude Code | Desvio IR4-2 aprovado; S3a/S3b rodados (`docs/auditoria/ir34_s3.md`); troca da §11 proposta |
| 2026-12-19 | Claude Code | Declaração de pré-registro no cabeçalho (revisão de 17/12/2026, T8, achado 17), conferida no git |

## 14. Decisões do Felipe

- 11/12/2026: "aprovado, pode seguir com a F1 do IR3 e IR4" — seções 1–9 aprovadas como redigidas; ordem IR3+IR4 → IR2 → IR5; patrimônio fora.
- **Desvio IR4-1 (a) (proposto em 11/12/2026; aprovado em 12/12/2026: "aprovado os dois desvios, pode rodar o completo").** A soma das partes da RB3 não bate com a RB3: explode nos centis de RB3 ≈ 0 e passa de 103% a 114% em 2022–2024 (2017–2019: 98,6%–100%). Proposta: fração de capital ÷ soma das partes; validação do c50 para cima, com a diferença de 2022–2024 declarada (`docs/auditoria/ir3_ir4_f1.md`).
- 12/12/2026: "aprovado, pode seguir com a F1 do IR2" — Desvio IR4-1 (a), resultados da F1 (§10) e afirmações da §11 aprovados.
- **Desvio IR4-2 (proposto em 15/12/2026; aprovado em 15/12/2026: "aprovado os desvios, pode rodar o completo").** Proposta: rodar o IR4 também em S3a e S3b (composição do topo pelo painel do IRPF de 2026, Desvio IR1-6 (a), "não informado" todo branco ou todo negro), só trocando a lista de cenários em `ir3_ir4_topo.py` por `bfm.CENARIOS`. S0 continua principal; validação, decisões (FDR e regras) e afirmações do S0 não mudam; S0–S2 devem sair iguais byte a byte. S3a/S3b entram como sensibilidade descritiva, com as mesmas regras de decisão aplicadas só para leitura. Fixado antes de ver os números: se em S3a ou S3b o IC da fração de capital cruzar 50%, proponho trocar a §11 (hoje condicionada à composição do 0,1% mais rico da PNADC); senão, a §11 troca a condição pela faixa S3a–S3b. Limite herdado do IR1-6: composição de 2026 fixa em todos os anos.
- 15/12/2026: "aprovado a troca da §11 do IR3 e IR4" — §11 trocada pelo texto do S3 (`docs/auditoria/ir34_s3.md`).
