# Roteiro 2, R2.2 — FLCI de Δ^SD(M) com M > 0 no G1: desenho fixado ANTES

Escrito em 28/11/2026, antes de implementar o FLCI e antes de qualquer número de Δ^SD(M > 0) no G1. Pendência da F4
(`faseR_f4.md` §1c): Δ^SD com M > 0 não foi feito porque o pacote usa FLCI e o ARP é ineficiente sob suavidade.

## O que já sei (não cego)

F4: Δ^SD(0) (forma fechada = FLCI com M = 0) Y1 4,8 a 33,5; Y1b −39,2 a 27,0; Y1c 11,8 a 47,0. Δ^RM inclui 0 a
partir de M̄ = 0,25 no Y1. R8.4.5 fixou M ∈ {0; 0,5; 1; 1,5; 2} p.p. Não olhei segundas diferenças pré do G1 nesta
etapa.

## Método

FLCI de Armstrong–Kolesár como em Rambachan–Roth (2023, §4.1) e no pacote: estimador afim θ̂ = l'β̂_pós + w'β̂_pré.
- **Restrição de não viés:** w'δ_pré + l'δ_pós = 0 para toda tendência linear com δ_ref = 0.
- **Viés máximo em Δ^SD(M):** b̄(w) = M·Σ_k |c_k(w)|, com δ escrito em função da inclinação e das segundas
  diferenças η_k, |η_k| ≤ M.
- **Meia-largura:** χ(w) = σ(w)·cv_α(b̄/σ), com cv_α(t) = raiz do quantil 1 − α da χ²(1, t²) não central.
- **Escolha de w:** minimiza χ. Para cada viés-limite b numa grade, mínima variância por PQ (scipy SLSQP, |c| por
  variáveis auxiliares); depois refino em b.
- **Conferência:** Nelder–Mead direto em χ(w) a partir de vários pontos (diferença ≤ 1e-6 relativa, nos testes).

Sem cvxpy e sem o pacote R.

## Validação (critério fixado antes de rodar)

1. **Casos conhecidos (testes):**
   - FLCI(M = 0) = `ic_sd0` (1e-8);
   - meia-largura não decresce em M;
   - sem pré-período informativo para curvatura (n_pré = 1), b̄ cresce linearmente em M;
   - cobertura ≥ 93% em simulação sob δ no pior caso com M > 0 (400 réplicas).
2. **Benchmark externo:** exemplo do Medicaid do README do pacote (mesmo β̂, Σ̂ da F4; l = 1º pós),
   M ∈ {0,01; 0,02; 0,03; 0,04; 0,05}; impresso: [0,0132; 0,0787], [0,00286; 0,0907], [−0,00714; 0,101],
   [−0,0171; 0,111], [−0,0271; 0,121]. **Concorda** se |diferença| ≤ 0,001 em cada borda (≤ ~2% da largura;
   o README imprime 3 algarismos). Se não concordar: reporto a diferença, não aplico ao G1 como resultado e declaro.

## Aplicação ao G1 e como muda o texto

Y1, Y1b, Y1c; alvo = média 2016–2019 (base 2012); M ∈ {0; 0,5; 1; 1,5; 2} (R8.4.5) + M de ruptura (menor M com IC
contendo 0, por bisseção). Referência descritiva: maior |segunda diferença| pré observada (o análogo da "maior variação
pré" do Δ^RM) — **descreve, não decide**.

- A regra da R8.4.5 §8 (decide com M = 0) não muda; H1 segue "não refutada" se o FLCI(0) bater com a F4.
- Leitura pública: se o M de ruptura do Y1 for menor que a maior |segunda diferença| pré, a frase é "o efeito do Y1 não
  resiste a curvaturas da tendência do tamanho das vistas antes de 2012"; se for maior, "resiste a curvaturas até M ≈ X
  p.p./ano², acima das vistas antes de 2012". Em qualquer caso, a conclusão publicada do G1 ("não é possível afirmar"
  contra a base média pré-lei) não fica mais forte: o README só ganha texto se a leitura contrariar algo dele.
- Saídas: `src/inference/honestdid.py` (`flci_sd`), `src/auditoria/faseR2_r22_flci.py` → `faseR2_r22.csv`,
  relatório `faseR2_r22.md` gerado por script; testes em `tests/test_honestdid.py` e `tests/test_readme_faseR.py`.
