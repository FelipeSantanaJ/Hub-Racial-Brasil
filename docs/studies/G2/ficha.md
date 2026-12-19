# Ficha de pesquisa — `G2` · O ingresso por cota gerou mais conclusão e renda depois?

| Campo | Valor |
|---|---|
| ID no plano | `G2` (`docs/PLANO_DE_ANALISE.md`, Bloco G) |
| Onda | 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-20 / 2026-10-20 |
| Estado de publicação | **Bloqueado** (por dado; aprovado pelo Felipe em 20/10/2026) |
| PR | `onda5/g` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** comprovado pelo git: as seções 1–9 foram commitadas em 372e951
> (20/10/2026), com a §10 "Nenhum"; o estudo não foi rodado.

## 1. Pergunta

Estudantes que entraram pela reserva de vagas concluem o curso e ganham mais, depois, do que teriam ganhado sem a
reserva?

## 2. Tipo

`Q`, que exige seguir **pessoas**: ingresso → conclusão → mercado de trabalho.

## 3. Estimando

Efeito do ingresso por reserva sobre conclusão (em 4–6 anos) e renda (5–10 anos depois do ingresso).

## 4. População

Ingressantes das federais 2013+.

## 5. Método

Não se aplica (sem dado). Seria necessário: (i) microdado de aluno com o mesmo identificador ao longo dos anos
(Censo da Educação Superior por aluno — os arquivos públicos baixados em 20/10/2026 são **por curso**; a versão por
aluno é de acesso restrito, SEDAP/INEP, *a confirmar*), e (ii) ligação com a RAIS identificada (sem vínculo
institucional; decisão de 12/10/2026). Uma comparação de concluintes ÷ ingressantes por reserva com os dados por curso
(`QT_CONC_RESERVA_VAGA`) seria só `D` e mistura coortes — não responde à pergunta.

## 6. Dados

| Fonte | Situação |
|---|---|
| Censo da Educação Superior por aluno | restrito (SEDAP) |
| RAIS identificada | restrita |
| PNADC por coorte (`mecanismo_renda_cohortes_cotas`) | não identifica cotista; correlacional |

## 7–9. Hipóteses, refutação, armadilhas

Não se aplica (sem estimação). Para o futuro: seleção de quem conclui; coortes tratadas só chegam ao mercado de
trabalho a partir de ~2017–2018.

## 10. Resultados

Nenhum.

## 11. Afirmações permitidas

- "O Hub não avalia o efeito das cotas sobre conclusão e renda: exige dado de aluno ligado à RAIS, de acesso restrito."

## 12. Afirmações proibidas

- Qualquer efeito sobre renda de cotistas a partir da PNADC.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-20 | Claude Code | criação; avaliação de viabilidade |
| 2026-12-19 | Claude Code | Declaração de pré-registro no cabeçalho (revisão de 17/12/2026, T8, achado 17), conferida no git |
