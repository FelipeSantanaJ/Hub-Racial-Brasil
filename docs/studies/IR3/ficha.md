# Ficha de pesquisa — `IR3` · Quanto de IR brancos e negros pagam sobre a própria renda

| Campo | Valor |
|---|---|
| ID no plano | `IR3` (bloco novo pós-Rumo ao 8; pedido do Felipe em 11/12/2026: "pode fazer todas") |
| Onda | Pós-Rumo ao 8 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-12-11 / 2026-12-11 |
| Estado de publicação | **Bloqueado** (seções 1–9 aprovadas em 11/12/2026) |
| PR | branch `ir2/f0` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** não comprovável pelo git: a ficha entrou na main num commit
> único com os resultados (63deaee, 13/12/2026). O `docs/rumo8/ESTADO.md` registra a aprovação das seções 1–9 em
> 11/12/2026, antes da F1 (12/12/2026); é registro de texto, não prova.

> Seções 1–9 escritas antes de abrir as colunas de imposto devido do IRPF. **Ancoragem declarada:** o relatório da
> SPE mostra a alíquota efetiva subindo até perto do P99 e caindo no topo (cerca de 4,6% para o 0,01% mais rico em
> 2023); os resultados do IR1 são conhecidos.

## 1. Pergunta

Qual é a alíquota efetiva média de IRPF (imposto devido ÷ renda total) de adultos brancos e negros, e quanto muda
o hiato de renda quando se olha a renda depois do imposto, com o topo corrigido pelo IRPF?

## 2. Tipo

`C` (contabilidade). A alíquota é a do **centil de renda** do IRPF aplicada a quem está naquela renda; não é a de
cada pessoa. Não diz nada sobre evasão nem sobre quem deveria pagar o quê.

## 3. Estimando

Por raça e ano: (a) alíquota efetiva média = Σ imposto ÷ Σ renda (%); (b) participação no IR total ÷ participação
na renda total; (c) hiato % antes e depois do IR e a diferença em p.p.; (d) os mesmos números no 1% mais rico.
Anos 2017, 2019, 2022, 2023, 2024, como no IR1.

## 4. População

Adultos 18+ da PNADC corrigida do IR1 (M1, S0/S1/S2). Renda abaixo do menor centil com imposto positivo: alíquota
zero.

## 5. Método

- Curva t(p) = imposto devido ÷ RB3 por colchete da Tabela IV do IRPF, interpolada no posto (p) da população
  adulta; cada pessoa da PNADC corrigida recebe o t da sua posição. Os sintéticos do topo recebem o t do topo.
- **Incerteza:** Rao–Wu, 500 réplicas, correção do IR1 refeita em cada uma; Δ pareado (depois × antes do IR).
- **Decisão:** "o IR mexe no hiato" se q < 0,05 (BH sobre os anos) e |Δ| ≥ 2 p.p.; "não mexe" só se o IC95%
  ficar em ±2 p.p.; senão "inconclusivo" (regra do IR1-3).
- **Sensibilidades:** sem correção do topo (PNADC pura com o mesmo t(p)); S1/S2; t constante dentro de cada
  colchete × interpolado.

## 6. Dados

Centis do IRPF AC 2017–2024, colunas "Imposto Devido" e RB3 (já no disco, IR1); PNADC corrigida (IR1).

## 7. Hipóteses concorrentes

| # | Hipótese | O que prevê |
|---|---|---|
| H1 | **IR progressivo na média** | alíquota efetiva média dos brancos > dos negros; hiato depois do IR < antes |
| H2 | **O topo regressivo come a progressividade** | no 1% mais rico, a alíquota cai com a renda; sem a queda (t do P99 para todo o topo), o hiato depois do IR cai ≥ 2 p.p. a mais |
| H3 | **O IR quase não mexe no hiato** | |Δ| < 2 p.p. com IC dentro de ±2 p.p. |

## 8. O que refutaria

H1, se a alíquota dos negros ≥ a dos brancos ou se o hiato depois do IR não cair. H2, se o contrafactual mudar
< 2 p.p. H3, se Δ "mexe". **Validação obrigatória:** o IR total reconstruído bate com a soma do imposto devido da
Tabela IV (±1%); se falhar, para.

## 9. Armadilhas

- **Alíquota do centil, não da pessoa:** brancos e negros na mesma renda recebem o mesmo t; diferenças de
  deduções por raça ficam de fora.
- **Só IRPF:** sem impostos indiretos (que pesam mais embaixo) nem tributação na empresa; "progressivo" aqui é só
  do IRPF.
- **Topo:** depende de S, como no IR1.

## 10. Resultados

IR3 F1 (12/12/2026, `docs/auditoria/ir3_ir4_f1.md`, `ir3_ir4_resultados.csv`), S0, M1:
- Alíquota efetiva: brancos 5,2%–5,6%, negros 2,2%–3,2% (2017–2024).
- IR reduz o hiato em 4,9 a 7,3 p.p. ("mexe" todos os anos; S1 e S2 iguais a ±1 p.p.). H1 confirmada; H3 refutada.
- H2 parcial: alíquota do P99 em todo o topo reduziria mais 1,6 a 3,6 p.p.; IC além de 2 p.p. só em 2019 e 2023.
- S3 (Desvio IR3-2, painel do IRPF de 2026): efeito do IR no hiato −4,8 a −7,3 p.p. em S3a e S3b, "mexe" em todos os anos. H2 depende do "não informado": S3a −2,0 a −4,7 p.p.; S3b −0,4 a +0,4 (`docs/auditoria/ir34_s3.md`).

## 11. Afirmações permitidas

*Aprovadas em 12/12/2026; trocadas pelo S3 em 15/12/2026 ("aprovado a troca da §11 do IR3 e IR4"):*
- "O IRPF reduz o hiato racial de renda corrigido em cerca de 5 a 7 p.p., porque a alíquota efetiva do centil de
  renda dos brancos é maior que a dos negros; o resultado vale com a composição racial do topo da PNADC ou do painel
  do IRPF."
- "Uma alíquota no topo igual à do P99 reduziria o hiato em mais 2 a 5 p.p. se o topo que falta for quase todo
  branco; se metade dele for negra (o 'não informado' do painel), o efeito some." (H2 inconclusiva.)
- Ressalva obrigatória na mesma tela (Desvio IR3-1 (a), aplicada na revisão independente de 22/12/2026, achado 6):
  "O imposto reconstruído fica 6% a 12% abaixo do total declarado à Receita; a conferência passou na alíquota
  efetiva agregada dos declarantes (diferença de −0,24 a −0,31 p.p., tolerância ±0,5 p.p.), não no total."
  (`docs/auditoria/ir3_ir4_f1.md`, seção "Decisão e validação refeita")

## 12. Afirmações proibidas

- "O sistema tributário é regressivo/progressivo para negros" (só IRPF, sem impostos indiretos).
- "Negros pagam menos imposto" (ou "brancos pagam mais") sem dizer que é a alíquota do centil de renda (corrigido em
  22/12/2026: a frase antiga, "Brancos pagam menos imposto", era o contrário do resultado).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-11 | Claude Code | criação (seções 1–9), sem dado novo aberto |
| 2026-12-11 | Claude Code | F1: validação falha; Desvio IR3-1 proposto, nada por raça calculado para leitura |
| 2026-12-12 | Claude Code | Desvio IR3-1 (a) aprovado; validação passa; bootstrap completo; §10 preenchida, §11 proposta |
| 2026-12-15 | Claude Code | Desvio IR3-2 aprovado; S3a/S3b rodados (`docs/auditoria/ir34_s3.md`); troca da §11 proposta |
| 2026-12-19 | Claude Code | Declaração de pré-registro no cabeçalho (revisão de 17/12/2026, T8, achado 17), conferida no git |

## 14. Decisões do Felipe

- 11/12/2026: "aprovado, pode seguir com a F1 do IR3 e IR4" — seções 1–9 aprovadas como redigidas; ordem IR3+IR4 → IR2 → IR5; patrimônio fora.
- **Desvio IR3-1 (a) (proposto em 11/12/2026; aprovado em 12/12/2026: "aprovado os dois desvios, pode rodar o completo").** A validação do IR total (±1%) falha (−6,4% a −12,1%): entre P90 e a junção a PNADC corrigida tem 6% a 30% menos renda que o IR na mesma posição. Proposta: validar a alíquota efetiva agregada dos declarantes (±0,5 p.p.) e pôr a falta de imposto em nível na ressalva (`docs/auditoria/ir3_ir4_f1.md`).
- 12/12/2026: "aprovado, pode seguir com a F1 do IR2" — Desvio IR3-1 (a), resultados da F1 (§10) e afirmações da §11 aprovados.
- **Desvio IR3-2 (proposto em 15/12/2026; aprovado em 15/12/2026: "aprovado os desvios, pode rodar o completo").** Proposta: rodar o IR3 também em S3a e S3b (composição do topo pelo painel do IRPF de 2026, Desvio IR1-6 (a), "não informado" todo branco ou todo negro), só trocando a lista de cenários em `ir3_ir4_topo.py` por `bfm.CENARIOS`. S0 continua principal; validação, decisões (FDR e regras) e afirmações do S0 não mudam; S0–S2 devem sair iguais byte a byte. S3a/S3b entram como sensibilidade descritiva, com as mesmas regras de decisão aplicadas só para leitura. Fixado antes de ver os números: se em S3a ou S3b o efeito do IR no hiato sair de "mexe" (IC dentro de ±2 p.p. ou cruzando 2), proponho ressalva na §11; senão, a §11 ganha só a faixa S3a–S3b. Limite herdado do IR1-6: composição de 2026 fixa em todos os anos.
- 15/12/2026: "aprovado a troca da §11 do IR3 e IR4" — §11 trocada pelo texto do S3 (`docs/auditoria/ir34_s3.md`).
