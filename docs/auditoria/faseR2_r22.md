# Roteiro 2, R2.2 — FLCI de Δ^SD(M) com M > 0 no G1

Gerado por `python -m src.auditoria.faseR2_r22_flci --relatorio` a partir de `faseR2_r22.csv`. Desenho fixado
antes em `faseR2_r22_desenho.md`. Implementação própria (`src/inference/honestdid.py`, `flci_sd`), sem o pacote R.

## 1. Benchmark externo (README do pacote, exemplo do Medicaid, l = 1º pós)

| M | Python | README do pacote | Diferença máx. |
|---|---|---|---|
| 0,01 | [0,0132; 0,0787] | [0,0132; 0,0787] | 0,0000 |
| 0,02 | [0,0029; 0,0907] | [0,0029; 0,0907] | 0,0000 |
| 0,03 | [−0,0071; 0,1007] | [−0,0071; 0,1010] | 0,0003 |
| 0,04 | [−0,0171; 0,1107] | [−0,0171; 0,1110] | 0,0003 |
| 0,05 | [−0,0271; 0,1207] | [−0,0271; 0,1210] | 0,0003 |

Critério (fixado antes): |diferença| ≤ 0,001 em cada borda → **concorda** (maior diferença 0,0003; o README imprime 3 algarismos). Com M = 0, o FLCI é a forma fechada da F4.

## 2. G1, efeito médio de 2016–2019 (base 2012; p.p.)

| Δ^SD(M) | Y1 (declarados) | Y1b (limite inferior) | Y1c (limite superior) |
|---|---|---|---|
| M = 0,0 | 4,8 a 33,5 | −39,2 a 27,0 (inclui 0) | 11,8 a 47,0 |
| M = 0,5 | −3,9 a 43,3 (inclui 0) | −46,6 a 36,0 (inclui 0) | 1,4 a 55,3 |
| M = 1,0 | −14,6 a 55,1 (inclui 0) | −58,8 a 50,1 (inclui 0) | −11,7 a 65,9 (inclui 0) |
| M = 1,5 | −25,0 a 66,8 (inclui 0) | −71,1 a 64,2 (inclui 0) | −24,5 a 76,0 (inclui 0) |
| M = 2,0 | −35,0 a 78,4 (inclui 0) | −83,3 a 78,2 (inclui 0) | −37,3 a 85,0 (inclui 0) |
| M de ruptura (menor M com IC contendo 0) | 0,32 | já em M = 0 | 0,55 |
| maior \|segunda diferença\| pré (2009–2012) | 1,33 | 15,09 | 3,53 |

M em p.p. por ano²: o quanto a inclinação da tendência diferencial pode mudar de um ano para o outro.

## 3. Leitura (regra fixada no desenho)

- A regra da R8.4.5 §8 (decide com M = 0) não muda: FLCI(0) do Y1 = 4,8 a 33,5, igual à F4 → H1 segue **não refutada**.
- O efeito do Y1 **não resiste a curvaturas da tendência do tamanho das vistas antes de 2012**: o IC passa a incluir 0 com M ≈ 0,32, abaixo da maior |segunda diferença| pré (1,33).
- Descreve, não decide. Com 3 anos pré, a maior segunda diferença pré sai de só duas segundas diferenças, com erro amostral: é referência, não estimativa de M.
- A conclusão publicada do G1 (contra a base média pré-lei, não é possível afirmar efeito) não fica mais forte; o README não muda.
