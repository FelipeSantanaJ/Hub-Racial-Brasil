# IR1 — F4: diferença com a SPE e fechamento da ficha

Data: 11/12/2026. Script: `src/auditoria/ir1_f3_bfm.py` (sensibilidades novas "replace por posto"; resultado
principal idêntico ao da F3). Saída: `ir1_f3_sensibilidades.csv`.

## 1. A diferença com a SPE (2023, M1)

A F3 deixou uma diferença sem explicação: a SPE publica médias por raça que dão um hiato corrigido de cerca de
**108%**, e o IR1 dá **128%** (S0). A hipótese da F3 era o passo "replace". No `bfmcorr`, usado pela SPE, as rendas
do IR são dadas às pessoas da própria PNADC, por posto, mantendo a raça delas. No IR1, o topo acima do máximo da
PNADC entra como observação nova.

**Teste:** replace por posto, com a renda do IR distribuída às observações da PNADC acima da junção pela posição
de cada uma. A renda total do topo bate com a do IR (razão 1,0000), e a ordem das rendas se mantém.

| 2023, M1 | Hiato | Média dos brancos | Média dos negros |
|---|---|---|---|
| SPE corrigido (publicado) | ≈ 108% | R$ 54,8 mil | ≈ R$ 26,3 mil¹ |
| IR1 sem correção | 71,0% | R$ 37,9 mil | R$ 22,2 mil |
| IR1, S0 (principal; conjuntas divididas) | 125,5% | R$ 56,0 mil | R$ 24,8 mil |
| IR1, replace por posto (conjuntas divididas) | 134,0% | R$ 57,6 mil | R$ 24,6 mil |
| IR1, sem replace (conjuntas divididas) | 99,3% | R$ 47,4 mil | R$ 23,8 mil |

¹ Média de pardos (R$ 26,2 mil) e pretos (R$ 26,6 mil) ponderada pela população da Tabela 4 da SPE.

**A hipótese é refutada.** O replace por posto afasta o IR1 da SPE em vez de aproximar. A diferença está quase
toda na **média dos negros** (−6% no IR1), e não na dos brancos (+2%). Como a média geral bate (R$ 38,8 mil
contra R$ 39,1 mil) e a correção só mexe no último 0,2% a 0,8% da distribuição, o mais provável é que a diferença
venha de baixo da junção: anualização, componentes de renda ou tratamento de quem não informou renda. Com o que a
SPE publica, isso não é verificável. **Fica registrada como diferença não explicada** e entra na ressalva.

## 2. Replace por posto em todos os anos (S0 não se aplica: a raça é a da PNADC)

| Δ (p.p.) | 2017 | 2019 | 2022 | 2023 | 2024 | queda 2017→2024 |
|---|---|---|---|---|---|---|
| M1, principal (S0) | +46,9 | +48,2 | +34,7 | +57,3 | +36,6 | +10,4 |
| M1, replace por posto | +54,7 | +57,6 | +21,8 | +66,3 | +49,9 | +4,8 |
| M2, principal (S0) | +11,9 | +11,7 | +9,2 | +6,7 | +6,0 | +5,9 |
| M2, replace por posto | +10,9 | +11,9 | +8,0 | +5,8 | +6,4 | +4,5 |

O nível continua muito acima do limiar de 2 p.p. em todos os anos. O salto de 2022 (+21,8) mostra o mesmo problema
da H4 por outro caminho: com o replace por posto, as maiores rendas do IR caem sobre pouquíssimas pessoas da
amostra, e a raça delas move o hiato do ano.

## 3. Fechamento

- Ficha: §10 (resultados) e §11 (afirmações permitidas, **propostas**, aguardam aprovação), §13.
- `docs/studies/INDICE.md`: IR1 incluído na seção "Depois do Rumo ao 8" (estava faltando).
- Nada commitado.
