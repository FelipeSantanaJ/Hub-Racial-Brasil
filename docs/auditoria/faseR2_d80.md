# Desvio 80 — IC da data da queda com erro de Monte Carlo (achados B1–B3 da R2.3)

Gerado por `python -m src.auditoria.faseR2_d80_data --relatorio` a partir de `faseR2_d80.csv`. Desenho e regra
fixados antes em `faseR2_d80_desenho.md`. Mesma estatística, modelo e Σ_desenho da R2.1 (`faseR2_r21.md`).

| Cálculo | IC 95% da data | P(τ̂* ≥ 2022T1) |
|---|---|---|
| Principal (B = 20.000) | 2016T4 a 2021T4 | 0,0220 (EP Monte Carlo 0,0010) |
| Envelope de 10 sementes (B = 2000 cada) | 2016T1 a 2021T4 | 0,0170 a 0,0240 |
| Sensibilidade: Σ / 1,070² | 2017T2 a 2021T3 | 0,0164 |
| Sensibilidade: IC básico (2τ̂ − q) | 2020T4 a 2025T4 | — |

Data mais provável: 2021T2 (76% das réplicas). Sementes do envelope com fim do IC em 2022T1 ou depois: 0 de 10.

**Regra (corte 0,025): classe "fora".** 2022T1 fica fora do IC e H6 segue refutada, mas perto do corte (p + 1,96·EP = 0,0240 contra 0,025), e o IC básico, só de sensibilidade, contém 2022T1.

Sensibilidade a Σ (achado B2): com Σ deflacionado, T1 p = 0,006; T3 limiar 13,7 × D observado 12,8 (p = 0,057) → forma segue não identificada.

Persistência do erro amostral (achado B3): correlação média entre trimestres em Σ_desenho de 0,76 (1 tri.), 0,53 (4 tri.), 0,41 (8 tri.), 0,21 (20 tri.). Ela dura mais que as 5 visitas de um domicílio: vem das mesmas áreas de amostra (UPAs), que ficam na pesquisa por anos.

