# Ficha de pesquisa — `R8.4.5` · G1: HonestDiD (suavidade e magnitudes relativas) no lugar do M̄ conservador

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.5` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.5; Anexo A, problema 3; substitui a seção 10b do `G1`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado (por ambiente)** — R não instalado (Desvio 3); ver Desvio 32 |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego:** a seção 10b do G1 publicou o
> M̄ conservador (ruptura 0,98 em 2013–2015 e 0,19 em 2016–2019). A tarefa manda **não publicar M̄**: ele é função
> mecânica do horizonte (o viés máximo cresce com h, então a ruptura cai com a janela, qualquer que seja o dado).

## 1. Pergunta

Com o procedimento exato de Rambachan & Roth (2023, *Review of Economic Studies* [a confirmar]), quanto o efeito de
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

(Preenchido depois de rodar, se destravada.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Qualquer frase com o M̄ de ruptura da seção 10b do G1 ("resiste a um quinto da maior variação").
- "Robusto" sem dizer a qual restrição e a qual M.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar); bloqueio por ambiente registrado |

## 14. Decisões do Felipe

- 14/11/2026, antes de rodar: "decisoes: a  e a" — Desvio 32 (a): a ficha fica **"Bloqueado (por ambiente)"**; o M̄ conservador do G1 sai de publicação.
