# Fase R, roteiro F4 — HonestDiD (Rambachan–Roth) no G1

Gerado por `python -m src.auditoria.faseR_f4_honestdid --relatorio` a partir de `faseR_f4_honestdid.csv` e
`faseR_f4_benchmark.csv`. Método fixado na ficha R8.4.5 (14/11/2026); implementação própria em Python
(`src/inference/honestdid.py`), sem o pacote R.

## 1. Validação

**(a) Casos com solução conhecida** (`tests/test_honestdid.py`): sem ruído, o IC de Δ^RM(M̄) converge para o
conjunto identificado analítico (M̄ = 0; 0,5; 1); Δ^SD(0) em forma fechada é exatamente não viesado e igual ao ARP
sem ruído; tamanho sob H0 no caminho de produção (híbrido C-LF) ≤ 8,5% em 200 réplicas (Desvio 84; antes, só o
teste condicional, ≤ 15% em 60). O benchmark do Medicaid é recalculado do código no teste, a partir de β̂ e V
versionados (`faseR_f4_benchmark_entrada.csv`).

**(b) Benchmark externo** — exemplo do Medicaid do README do pacote R (`ehec_data.dta`, TWFE com EF de estado e
ano, cluster por estado; n = 344, 43 estados; l = 1º período pós):

| Restrição | M / M̄ | Método | Python | README do pacote | Diferença máx. |
|---|---|---|---|---|---|
| SD | 0,00 | forma fechada (FLCI) | [0,0260; 0,0607] | [0,0259; 0,0607] | 0,0001 |
| RM | 0,50 | ARP C-LF | [0,0221; 0,0688] | [0,0241; 0,0673] | 0,0020 |
| RM | 1,00 | ARP C-LF | [0,0161; 0,0731] | [0,0171; 0,0720] | 0,0011 |
| RM | 1,50 | ARP C-LF | [0,0076; 0,0802] | [0,0086; 0,0796] | 0,0010 |
| RM | 2,00 | ARP C-LF | [−0,0014; 0,0886] | [−0,0011; 0,0883] | 0,0004 |

Δ^SD(0) bate na 4ª casa. Δ^RM: o IC em Python é sempre um pouco **mais largo** (até 5% da
largura do pacote), a diferença cai com M̄, e o M̄ de ruptura é o mesmo (2). O critério de concordância
(≤ 10% da largura e mesma ruptura) foi fixado depois de ver M̄ = 0,5 e 1 [declarado].

**(c) Limitação achada (28/11/2026):** com M̄ = 0 (e M̄ pequeno), as restrições pós viram (quase) igualdades, a
estatística ARP fica censurada em 0 e o teste condicional degenera (IC infinito em caso sintético; o híbrido cai no
1º estágio). Por isso: M̄ = 0 é reportado pelo IC original (Δ^RM(0) = tendências paralelas exatas após 2012; o
pacote também começa em M̄ = 0,5 no README), e os IC com M̄ pequeno são **conservadores** (no Y1c, o de M̄ = 0,25
sai mais largo que o de M̄ = 0,5). Δ^SD com M > 0 não foi feito: o pacote usa FLCI (otimização cônica), não
implementado; o ARP sob suavidade é ineficiente (Y1, M = 0: −24 a 91 pelo ARP × 4,8 a 33,5 pelo FLCI).

## 2. G1, efeito médio de 2016–2019 (base 2012; p.p.)

| Restrição | Y1 (declarados) | Y1b (limite inferior) | Y1c (limite superior) |
|---|---|---|---|
| tendências paralelas (IC original) | 2,7 a 15,4 | −21,3 a 11,3 (inclui 0) | 9,3 a 25,7 |
| Δ^SD(0): tendência linear (FLCI) | 4,8 a 33,5 | −39,2 a 27,0 (inclui 0) | 11,8 a 47,0 |
| Δ^RM(M̄ = 0,25) | −9,8 a 28,0 (inclui 0) | −48,7 a 29,2 (inclui 0) | −8,8 a 43,7 (inclui 0) |
| Δ^RM(M̄ = 0,50) | −16,6 a 34,6 (inclui 0) | −78,2 a 48,9 (inclui 0) | −8,0 a 42,2 (inclui 0) |
| Δ^RM(M̄ = 1,00) | −41,1 a 59,1 (inclui 0) | −140,1 a 110,6 (inclui 0) | −30,0 a 65,1 (inclui 0) |
| Δ^RM(M̄ = 1,50) | −65,7 a 83,6 (inclui 0) | −202,1 a 172,6 (inclui 0) | −52,5 a 87,9 (inclui 0) |
| Δ^RM(M̄ = 2,00) | −90,3 a 108,2 (inclui 0) | −264,3 a 234,8 (inclui 0) | −75,3 a 110,8 (inclui 0) |

Maior variação pré (|δ_t+1 − δ_t|, 2009–2012), a referência do Δ^RM: Y1 2,9, Y1b 7,8, Y1c 3,9 p.p.

## 3. Regra da R8.4.5 e leitura

- **§8 (decide):** IC de Δ^SD(0) para Y1 = 4,8 a 33,5 → **H1 não refutada**: o efeito do Y1 resiste a uma pré-tendência linear. Armadilha da §9: com 3 anos pré, a extrapolação depende de 2012; a pré-tendência desce até 2012, e a reta projeta o contrafactual para baixo (efeito maior).
- **Δ^RM (descreve):** o IC passa a incluir 0 com M̄ entre 0,00 e 0,25 (Y1), já em M̄ = 0 (Y1b) e entre 0,00 e 0,25 (Y1c). É propriedade da restrição, não manchete: o viés admitido cresce com o horizonte (2016–2019 está a 4–7 anos de 2012) e com a incerteza da maior variação pré; e os IC com M̄ pequeno são conservadores (1c).
- Nada disso muda a conclusão publicada do G1 (contra a base média pré-lei, o conjunto inclui 0 e não é possível afirmar efeito): com Y1b, nem tendências paralelas exatas excluem 0.

