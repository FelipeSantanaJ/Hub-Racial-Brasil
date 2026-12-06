# Desvio 80 — IC da data da queda (R2.1, T2) com erro de Monte Carlo: desenho fixado ANTES

Escrito em 05/12/2026, antes de rodar. Origem: achados B1, B2 e B3 da R2.3 ([faseR2_r23.md](faseR2_r23.md)),
aprovados pelo Felipe ("aprovo 80 a 84"). Conhecido antes de escrever: com B = 2000, P(τ̂* ≥ 2022T1) ficou entre 0,017
e 0,024 em 8 sementes (triagem da R2.3), e o limite inferior do IC entre 2016T1 e 2017T2.

## O que muda e o que não muda

- Não muda: estatística (sup-Wald de patamar da R8.1.3), modelo v (tendência + degrau em τ̂), Σ_desenho
  (`faseR2_r21_sigma.csv`, sem microdado), IC por percentis 2,5–97,5% de τ̂*. Os resultados da R2.1 ficam como estão
  (histórico); o texto público passa a citar este desvio.
- Muda: número de réplicas e a forma de reportar.

## Cálculos

1. **Principal:** T2 com B = 20.000 (semente 20261205). IC por percentis; P(τ̂* ≥ 2022T1) com EP de Monte Carlo
   √(p(1−p)/B).
2. **Envelope de sementes:** 10 sementes (1 a 10), B = 2000 cada; limites do IC em cada uma; o texto cita o envelope
   (menor início, maior fim).
3. **Sensibilidade B2 (Σ inflado):** a diagonal de Σ_desenho excede o EP de Taylor por trimestre em 3,2% a 7,0% nos 4
   trimestres conferidos (`faseR_f1_tendencia.csv`). Sensibilidade: Σ / 1,070² (deflação uniforme pelo maior excesso,
   o lado oposto ao do Σ original); refazer T1, T2 (B = 20.000) e T3 (B = 2000) com ele. Só sensibilidade: não decide.
4. **IC "básico"** (2τ̂ − quantis): reportado como sensibilidade, não decide (com massa discreta e assimétrica de τ̂*,
   o IC de percentis é o do desenho da R2.1).

## Regra para H6 (2022T1 como data da queda), fixada antes

Com p = P(τ̂* ≥ 2022T1) no cálculo principal e e = 1,96 · EP de Monte Carlo:

- **fora do IC (H6 refutada)** se p + e < 0,025 **e** nenhuma das 10 sementes do envelope tem fim do IC ≥ 2022T1;
- **dentro do IC (H6 reabre)** se p − e > 0,025;
- **na borda (H6 não refutada com folga)** nos demais casos.

O texto público usa a classe resultante; "2022T1 fora" só aparece com a classe "fora do IC".

## Texto que muda (B3)

A explicação da persistência do erro amostral no README ("a mesma amostra é visitada por até cinco trimestres") passa a
dizer que a correlação vem das mesmas áreas de amostra (UPAs) que ficam na pesquisa por anos, além das visitas
repetidas aos domicílios. A correlação média de Σ por defasagem (1, 4, 8, 20 trimestres) é calculada e citada pelo
script.
