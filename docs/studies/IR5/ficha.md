# Ficha de pesquisa — `IR5` · A correção do topo muda o hiato de forma diferente entre as regiões?

| Campo | Valor |
|---|---|
| ID no plano | `IR5` (bloco novo pós-Rumo ao 8; pedido do Felipe em 11/12/2026: "pode fazer todas") |
| Onda | Pós-Rumo ao 8 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-12-11 / 2026-12-11 |
| Estado de publicação | **Bloqueado** (seções 1–9 aprovadas em 11/12/2026) |
| PR | branch `ir2/f0` |

> Seções 1–9 escritas antes de baixar os centis por UF. Só a lista de arquivos da página de 2024 foi vista (há
> planilhas por UF das Tabelas I a XI; a página de 2017 não tem). Resultados do IR1 conhecidos.

## 1. Pergunta

Nas cinco grandes regiões, quanto a correção do topo pelo IRPF muda o hiato de renda Branca × Negra (M1), nos anos
em que a Receita publica centis por UF?

## 2. Tipo

`D` (sensibilidade da medida, por região). Mesmos limites do IR1: sem raça no IRPF.

## 3. Estimando

Hiato % sem correção e corrigido, e Δ, por região e ano; diferença de Δ entre regiões.

## 4. População

Adultos 18+ da PNADC (5ª visita) por região de residência; IRPF por UF do declarante, agregado em região.

## 5. Método

- Correção do IR1 feita por região: a distribuição do IRPF da região é a soma das distribuições das suas UFs
  (cada UF interpolada como no IR1); junção endógena por região.
- S0 por região; com n < 100 no 0,1% mais rico, empilha os anos disponíveis; se ainda < 100, usa o S0 nacional
  *(regra fixada aqui)*.
- **Incerteza:** Rao–Wu, 500 réplicas, correção refeita.
- **Decisão:** por região, a regra do IR1 (q < 0,05 e |Δ| ≥ 2 p.p.; IR1-3). Diferença entre regiões: só
  descritiva, com IC.

## 6. Dados

Centis do IRPF por UF (Tabela IV/RB3), anos em que existirem (2024 visto; 2022–2023 a conferir na F1), a baixar
com o mesmo `receita_irpf.py` e o MANIFEST; PNADC 5ª visita (no disco).

## 7. Hipóteses concorrentes

| # | Hipótese | O que prevê |
|---|---|---|
| H1 | **Efeito parecido** | Δ das regiões dentro de ±10 p.p. do Δ nacional |
| H2 | **Maior onde o topo é mais branco** | Δ maior no Sul e Sudeste que no Norte e Nordeste |

## 8. O que refutaria

H1, se alguma região sair de ±10 p.p. com IC excluindo isso. H2, se a ordem não se confirmar. **Validação
obrigatória:** soma das UFs = Brasil (pessoas e renda por colchete agregado, ±0,5%); se falhar, para.

## 9. Armadilhas

- **Amostra:** o topo da PNADC por região tem poucas pessoas; S0 empilhado ou nacional.
- **UF do declarante × residência:** quem declara num estado pode morar em outro.
- **Poucos anos:** sem 2017, não há tendência; só nível.

## 10. Resultados

Só 2022–2024, com o Desvio IR5-1. Detalhes em `docs/auditoria/ir5_f1.md` e `ir5_resultados.csv`.
- A correção mexe no hiato em todas as regiões e anos (S0): Δ de 15,6 (Norte 2023) a 60,2 p.p. (Sudeste 2023);
  no Brasil, de 34,7 a 57,3.
- **H1 refutada:** em 2023, o Δ do Norte (−41,7 [−57,2; −26,2]) e o do Nordeste (−25,1 [−40,1; −10,2]) ficam
  abaixo do Δ nacional além de 10 p.p. Nas outras 13 combinações, o resultado é inconclusivo.
- **H2 inconclusiva:** o menor Δ de Sul/Sudeste fica acima do maior Δ de Norte/Nordeste em 0,6, 9,2 e 8,3 p.p.,
  com todos os IC incluindo zero; em S2 a ordem se inverte.
- O Centro-Oeste usa o S0 nacional (n=81 empilhado).

## 11. Afirmações permitidas

*Aprovadas em 13/12/2026:*
- "Em S0, a correção do topo aumenta o hiato racial de renda em todas as regiões, de 16 a 60 p.p., entre 2022 e
  2024."
- "Em S0, em 2023, o aumento foi menor no Norte e no Nordeste do que no Brasil como um todo."
- "Não dá para dizer que o efeito é maior no Sul e no Sudeste do que no Norte e no Nordeste: a ordem vai nessa
  direção em S0, mas sem precisão, e se inverte em S2."

## 12. Afirmações proibidas

- Qualquer número regional sem a suposição S na mesma frase.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-11 | Claude Code | criação (seções 1–9), sem dado novo aberto |
| 2026-12-12 | Claude Code | F1: centis por UF baixados (AC 2022–2024; 2017–2021 não existem); validação falha só nos 0,02% mais ricos; Desvio IR5-1 proposto, nada da PNADC calculado |
| 2026-12-12 | Claude Code | Desvio IR5-1 (a) aplicado; validação passa; 500 réplicas; §10 preenchida e §11 proposta (H1 refutada em 2023, H2 inconclusiva) |

## 14. Decisões do Felipe

- 11/12/2026: "aprovado, pode seguir com a F1 do IR3 e IR4" — seções 1–9 aprovadas como redigidas; ordem IR3+IR4 → IR2 → IR5; patrimônio fora.
- **Desvio IR5-1 (proposto e aprovado em 12/12/2026, opção a).** Soma das UFs = Brasil passa nos totais e até o dm8; falha nos dm9–dm10 (pessoas −0,6% a −3,1%; RB3 −0,66% em 2023). Proposta: ±0,5% até o dm8 e ±5% (pessoas) / ±1% (renda) nos dm9–dm10, declarado (`docs/auditoria/ir5_f1.md`). Anos: só 2022–2024.
- 13/12/2026: "aprovado os resultados e a §11 do IR5" — §10 e §11 aprovadas como redigidas.
