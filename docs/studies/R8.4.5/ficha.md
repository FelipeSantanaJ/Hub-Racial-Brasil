# Ficha de pesquisa — `R8.4.5` · G1: HonestDiD (suavidade e magnitudes relativas) no lugar do M̄ conservador

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.5` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.5; Anexo A, problema 3; substitui a seção 10b do `G1`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Aprovado com ressalvas** (Fase R, F4; §10 e §11 aprovadas pelo Felipe em 28/11/2026; implementação em Python) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego:** a seção 10b do G1 publicou o
> M̄ conservador (ruptura 0,98 em 2013–2015 e 0,19 em 2016–2019). A tarefa manda **não publicar M̄**: ele é função
> mecânica do horizonte (o viés máximo cresce com h, então a ruptura cai com a janela, qualquer que seja o dado).

## 1. Pergunta

Com o procedimento exato de Rambachan & Roth (2023, *Review of Economic Studies* 90(5), 2555–2591), quanto o efeito de
2016–2019 (Y1, Y1b, Y1c; base 2012, a do pacote) resiste a violações de tendências paralelas limitadas por suavidade
(Δ^SD(M)) e por magnitudes relativas (Δ^RM(M̄))? O que isso diz que a versão conservadora não dizia?

## 2. Tipo

`Q` (sensibilidade de identificação). Não estima o efeito; dá o conjunto de efeitos compatível com cada restrição.

## 3. Estimando

- Entrada: δ̂ = (δ_2009, …, δ_2023) e Σ̂ (CR1 completo) do event study da R8.4.1; alvo l'δ = média de 2016–2019.
- **Δ^SD(M):** a 2ª diferença da tendência diferencial é no máximo M por ano; M ∈ {0; 0,5; 1; 1,5; 2} p.p. (M = 0 é
  tendência linear extrapolada). Saída: FLCI 95%.
- **Δ^RM(M̄):** a violação pós entre anos consecutivos é no máximo M̄ × a maior pré; M̄ ∈ {0,25; 0,5; 1; 1,5; 2}.
  Saída: IC condicional (ARP/híbrido do pacote).
- **Ruptura:** menor M (ou M̄) cujo IC inclui 0, **reportado só como propriedade da restrição**, com a frase sobre a
  dependência do horizonte; nunca como manchete.

## 4. População

A da R8.4.1.

## 5. Método

- **Implementação prevista:** pacote `HonestDiD` (R), funções `createSensitivityResults` (Δ^SD) e
  `createSensitivityResults_relativeMagnitudes` (Δ^RM), com `numPrePeriods` = 3 e `numPostPeriods` = 11.
- **Bloqueio:** a Fase 0 registrou R ausente (Desvio 3; decisão do Felipe: "validar em python"). Não há
  implementação validada em Python no `.venv` (sem `cvxpy`; nenhum pacote HonestDiD). Pelo texto da tarefa, sem
  ambiente a ficha fica **"Bloqueado (por ambiente)"**. Caminhos para destravar no Desvio 32 (decisão do Felipe).
- **Se destravada:** verificação independente — Δ^SD com M = 0 tem solução fechada (extrapolação linear da pré-tendência
  com IC pela forma quadrática de Σ̂), recalculada em numpy (1e-6 no extremo do IC); para M > 0 e Δ^RM, segunda
  implementação só se o Felipe escolher a via Python (então a do R é a segunda).
- **Família de testes (FDR):** não se aplica (sensibilidade).

## 6. Dados

Os da R8.4.1 (δ̂ e Σ̂).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O efeito resiste a uma pré-tendência linear** | FLCI de Δ^SD(0) exclui 0 |
| H2 | **O efeito depende de tendências paralelas exatas** | FLCI de Δ^SD(0) inclui 0 |

## 8. O que refutaria

H1 refutada se o FLCI de Δ^SD(M = 0) para Y1 em 2016–2019 incluir 0. Δ^RM só descreve.

## 9. Armadilhas

- Com 3 períodos pré, a extrapolação linear (M = 0) é muito sensível a 2012 (o ano atípico).
- Δ^RM herda o problema do M̄: a referência é a maior variação pré (aqui, 2011→2012).
- O alvo usa a base 2012 (o pacote normaliza no último pré); a comparação com a base média pré-lei sai da R8.4.1.

## 10. Resultados

Rodado em 28/11/2026 na Fase R, F4 (`python -m src.auditoria.faseR_f4_honestdid`; relatório
`docs/auditoria/faseR_f4.md`, tabela `faseR_f4_honestdid.csv`). Implementação própria em Python
(`src/inference/honestdid.py`), validada em casos com solução conhecida e contra o README do pacote R (exemplo do
Medicaid, `faseR_f4_benchmark.csv`): Δ^SD(0) bate na 4ª casa; Δ^RM sai até ~5% mais largo, com o mesmo M̄ de ruptura.

**Desvios do método da §5** (decididos na F4 pelo Felipe, "siga com a recomendação", 28/11/2026): (i) Python no lugar do
pacote R; (ii) Δ^SD só com M = 0 (FLCI em forma fechada); M > 0 exige o FLCI cônico, não implementado na F4 (feito na R2.2, adendo abaixo); (iii) Δ^RM com
M̄ = 0 pelo IC original (o ARP degenera com igualdades) e M̄ ∈ {0,25; 0,5; 1; 1,5; 2} pelo ARP condicional-híbrido, com
IC conservadores para M̄ pequeno.

**§8: H1 não refutada** [VERIFICADO]: Δ^SD(0) do Y1 em 2016–2019 = 19,1, IC 4,8 a 33,5 (exclui 0). Y1b: −39,2 a 27,0;
Y1c: 11,8 a 47,0. Δ^RM: o IC inclui 0 a partir de M̄ = 0,25 em Y1 e Y1c, e já com tendências paralelas exatas em Y1b
(tabela no relatório).

> **Adendo Roteiro 2, R2.2 (28/11/2026), aprovado pelo Felipe em 28/11/2026.** Δ^SD(M) com M > 0 pelo FLCI (implementação própria, `flci_sd`; desenho fixado antes em `docs/auditoria/faseR2_r22_desenho.md`; relatório `docs/auditoria/faseR2_r22.md`). Benchmark contra o README do pacote (Medicaid, M = 0,01 a 0,05): concorda (diferença máx. 0,0003 ≤ 0,001). Y1: M = 0,5 → −3,9 a 43,3; o IC inclui 0 a partir de M ≈ 0,32 p.p./ano², abaixo da maior |segunda diferença| pré (1,33; só duas segundas diferenças, com erro amostral) → o efeito do Y1 **não resiste a curvaturas da tendência do tamanho das vistas antes de 2012**. Y1c: ruptura em M ≈ 0,55 (pré 3,53); Y1b já inclui 0 em M = 0. Descreve, não decide: a regra da §8 (M = 0) e a conclusão publicada do G1 não mudam.

## 11. Afirmações permitidas

(Aprovada pelo Felipe em 28/11/2026: "aprovado, pode comitar".)
- "Mesmo admitindo que a diferença entre federais tratadas e controles seguiria a tendência linear de 2009–2012, a
  parcela de negros entre os declarados das tratadas fica acima do contrafactual em 2016–2019 (IC 4,8 a 33,5 p.p.); com
  os ingressantes sem cor contados como não negros, o intervalo inclui zero. Admitindo desvios de tendência de um
  quarto da maior variação anterior à lei, todos os intervalos incluem zero." [VERIFICADO: R8.4.5]

## 12. Afirmações proibidas

- Qualquer frase com o M̄ de ruptura da seção 10b do G1 ("resiste a um quinto da maior variação").
- "Robusto" sem dizer a qual restrição e a qual M.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar); bloqueio por ambiente registrado |
| 2026-11-28 | Claude Code | §10 e proposta de §11 (Fase R, F4; Python) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 14/11/2026, antes de rodar: "decisoes: a  e a" — Desvio 32 (a): a ficha fica **"Bloqueado (por ambiente)"**; o M̄ conservador do G1 sai de publicação.
- 28/11/2026: "aprovado, pode comitar" — §10 e §11 (Fase R, F4) aprovadas.
