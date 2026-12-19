# IR1 — T6: onde está a diferença com a Fazenda (2023, M1)

Gerado por `src/auditoria/ir1_t6_spe.py`. Desenho na §15 da ficha IR1, commitado antes de rodar (2f21e91).
Só estimativa pontual.

| Candidato | Descrição | Hiato (%) | Média geral (R$) | Decisão (§15) |
|---|---|---|---|---|
| base | S0, conjuntas divididas, média das pessoas (como no IR1) | 125,5 | 38764 | conferência |
| H-T6a | média por raça pelo grão: centésimos | 115,5 | 38764 | explica em parte |
| H-T6a | média por raça pelo grão: centésimos, c100 em milésimos | 121,0 | 38764 | não explica |
| conf. grão | PNADC sem correção, centésimos (sem correção pelas pessoas: 71,0) | 69,8 | 29159 | conferência |
| conf. grão | PNADC sem correção, centésimos, c100 em milésimos (sem correção pelas pessoas: 71,0) | 71,0 | 29159 | conferência |
| (b) | × 13⅓ só no trabalho principal formal; secundários × 12 | 124,8 | 38754 | não explica |
| (c) | Negra = pardos e pretos ponderados pela população da Tabela 4 da SPE | 125,5 | 38764 | não explica |

Referência: a Fazenda implica cerca de 108%; a diferença a explicar é de 17,5 p.p. (base 125,5%). Regra: explica em 108 ± 5 com a média geral a ±5% de R$ 39,1 mil; explica em parte se fechar ao menos metade (≤ 116,7%) sem passar de 103.

## Leitura

- **H-T6a (grão da média): explica em parte.** Com a média por raça calculada por centésimos, o hiato cai para 115,5% e fecha 10,0 dos 17,5 p.p. (57%). O resultado depende do grão: com o centésimo 100 em milésimos, o hiato volta para 121,0%. O efeito vem do topo corrigido (na PNADC sem correção, o grão quase não muda o hiato): no centésimo 100, a média é puxada pelas rendas do IRPF e, por centésimo, os negros desse centésimo recebem essa média.
- **(b) e (c): não explicam** (mudam o hiato em menos de 1 p.p.).
- O relatório da Fazenda diz que os dados "foram estimados por centésimos", mas não diz como as médias por raça foram calculadas; a H-T6a é compatível com o texto e não é confirmada por ele. O restante da diferença fica sem explicação (a reponderação do `bfmcorr` abaixo da junção não é testável com o que foi publicado).
- O número principal do IR1 (média das pessoas) não muda.
