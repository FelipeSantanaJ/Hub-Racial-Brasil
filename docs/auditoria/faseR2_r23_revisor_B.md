# R2.3 — Revisor B (IA, Fable; NÃO é revisão humana): métodos e código de inferência

Texto integral do relatório do revisor, sem edição de conteúdo (só a formatação de markdown). Mandato e regras em
`faseR2_r23_protocolo.md`. O revisor B da rodada de 28/11 não entregou; este foi lançado de novo em 05/12/2026, sem o
histórico do projeto e sem acesso aos pareceres A e C. Os scripts de verificação do revisor ficaram no scratchpad da
sessão (não versionados). A triagem (confirmado / parcial / não procede) está em `faseR2_r23.md`.

---

# Revisor B: métodos e código de inferência (R2.3)

Esta revisão foi feita por IA e não substitui o passo 7, que é a revisão humana externa. Não editei nada no
repositório.

**O que rodei:**
- `pytest tests/test_honestdid.py`: 9 de 9 passam.
- FLCI conferido de forma independente contra LP e contra differential evolution.
- Tamanho do ARP no caminho de produção (híbrido).
- O T2 da R2.1, refeito a partir de `faseR2_r21_sigma.csv` e `hiato_racial.parquet` (não usei microdados).
- Checagens sobre Σ_desenho.

## Achados (do mais grave para o menos grave)

### 1. ALTA: a conclusão "2022T1 fora do IC da data" (T2) muda conforme a semente do Monte Carlo e conforme o método do IC

**Onde:** `src/auditoria/faseR2_r21_quebra.py:28` (B=2000), `:129-136`; README:114; `faseR2_r21.md` ("2022T1 fora
(H6 segue refutada)").

**VERIFICADO (rodei).** Com a mesma semente (20261128), reproduzi o resultado publicado: IC [18; 39] = 2016T3 a 2021T4,
com p_des = 0,0125.
- P(τ̂* ≥ 2022T1) = 0,020. O corte é 0,025, e o erro-padrão do Monte Carlo é cerca de 0,003. A margem é de só 1,6
  erro-padrão.
- Com outras 5 sementes, o limite superior fica em 39, 39, 39, 39 e **42 (2022T3)**. A semente 0 põe 2022T1 dentro do
  IC.
- O limite inferior oscila de 16 a 20 entre sementes (2016T1 a 2017T1).
- Pelo IC "básico" (2τ̂ − q), em vez do IC de percentis, o resultado é 2020T4 a 2026T1, que contém 2022T1.

**INFERIDO.**
- O modelo v usa γ̂ = −8,52, tirado do próprio argmin. Esse γ̂ tende a ser inflado pela seleção, o que estreita o IC.
- A distribuição de τ̂* tem massa espalhada de 2014 a 2024 (16 réplicas em 2024T2, na borda do aparo). Um IC por
  percentis contínuos não descreve bem isso.

**O que muda no texto:** o README não deveria citar "2016T3 a 2021T4" como se fosse estável. "H6 segue refutada" passa a
"H6 inconclusiva: 2022T1 fica na borda do IC e entra com outra semente ou com outro método de IC". Também convém aumentar
B e reportar o erro do Monte Carlo.

### 2. MÉDIA: Σ_desenho infla a variância de cada trimestre em 3% a 7% no EP

**Onde:** `faseR2_r21_quebra.py:39-47`.

O pivot junta as UPAs de todos os 58 trimestres, preenche com zero as que faltam e calcula n_h sobre essa união.

**VERIFICADO.** Comparei o EP da diagonal de Σ com o Taylor do próprio projeto para um só trimestre
(`faseR_f1_tendencia.csv`, ep_D):

| Trimestre | EP pela diagonal de Σ | EP por trimestre (ep_D) | Razão |
|---|---|---|---|
| 2012T1 | 2,442 | 2,367 | 1,032 |
| 2019T4 | 2,876 | 2,782 | 1,034 |
| 2025T2 | 2,120 | 2,041 | 1,038 |
| 2026T2 | 1,942 | 1,816 | 1,070 |

A queda 2020T3→2021T4 bate (4,339 contra 4,338). Ou seja, a inflação vem das UPAs ausentes contadas como zero.

**Consequência:** o ruído usado em T1, T2 e T3 fica superestimado. Isso alarga o T2 e sobe o limiar do T3 (15,87 contra
D_obs 12,8; p = 0,0735). Os dois efeitos empurram para "forma não identificada".

**O que muda no texto:** declarar a convenção, ou usar n_h por trimestre. A frase "a forma não se distingue" deve ser
lida como conservadora.

### 3. MÉDIA: o modelo de ruído só amostral fica no limite do que os dados aceitam

**Onde:** `faseR2_r21_quebra.py:105-109` e README:114-116.

**VERIFICADO**, com 20.000 simulações sob Σ_desenho em torno do modelo v:
- O ρ dos resíduos observados é 0,19. Ele cai no **percentil 5,1** do nulo, cuja mediana é 0,47.
- O SSR/(T−3) observado é 2,86 contra mediana de 3,69 no nulo (percentil 21).

Os dados mostram menos persistência e menos variância do que Σ implica. Isso reforça o achado 2: T2 e T3 operam com ruído
persistente demais.

Σ também mostra correlação média de 0,41 na defasagem de 8 trimestres e de 0,21 na de 20 trimestres (5 anos). Já o README
diz que o erro se repete "porque a mesma amostra é visitada por até cinco trimestres". A persistência vem das UPAs fixas
por anos, não da rotação de 5 trimestres dos domicílios.

**O que muda no texto:** corrigir a explicação da persistência. Na R2.1, citar que o nulo de desenho é pouco compatível
com o ρ observado (p ≈ 0,05).

### 4. MÉDIA: testes do benchmark e das regras checam CSVs gravados, não o código

**Onde:** `tests/test_honestdid.py:62-72` e `:142-150`; `tests/test_readme_faseR.py:261-279`.

**VERIFICADO (leitura).**
- `test_benchmark_readme_do_pacote`, `test_g1_regra_r845_e_textos`, `test_r22_benchmark_e_regra` e
  `test_r21_regras_e_readme` só leem `faseR_f4_benchmark.csv`, `faseR2_r22.csv` e `faseR2_r21.csv`.
- Uma regressão em `honestdid.py` ou em `faseR2_r21_quebra.py` passa verde nesses testes. Eles testam coerência entre
  CSV e texto, não o método.

**O que muda no texto:** onde o texto diz "validado contra o pacote R / coberto por testes", acrescentar "sobre
resultados gravados". Ou fazer o teste recalcular o benchmark do Medicaid, que é pequeno.

### 5. MÉDIA: o teste de tamanho do ARP não exercita o caminho de produção e é frouxo

**Onde:** `tests/test_honestdid.py:48-58`.

**VERIFICADO.**
- O teste chama `hd.rejeita(...)` sem `cv_lf`, ou seja, o teste condicional puro. A produção
  (`faseR_f4_honestdid.py:84-88`, `faseR_f4_benchmark.py:76-80`) usa o híbrido C-LF.
- São 60 réplicas com limite de 15%. Um teste com tamanho real de 10% passaria.
- Rodei 400 réplicas no caminho híbrido (Δ^RM(1), δ = 0 e δ na fronteira): **0/400 rejeições**. Não há sobre-rejeição,
  mas o teste é muito conservador.

**O que muda no texto:** a frase "tamanho sob H0 ≤ 15% em 60 réplicas" em `faseR_f4.md` vale só para o teste
condicional. Para o híbrido, o correto é "conservador; tamanho empírico ≈ 0 nos cenários testados".

### 6. MÉDIA (INFERIDO): causa provável do IC de Δ^RM sair mais largo que o do pacote R

**Onde:** `src/inference/honestdid.py:48-64` e `:142-173`.

Os poliedros incluem as linhas só-pré: "s é a maior variação", |D_r| ≤ sg·D_s. Até onde lembro, o HonestDiD usa por
padrão `postPeriodMomentsOnly = TRUE` quando há mais de um período pós, e descarta essas linhas no ARP. Não conferi isso
no código do pacote.

Momentos a mais elevam o valor crítico LF e reduzem a potência do teste condicional. Isso é coerente com o desvio
observado: em M̄ = 0,5, −0,0020 e +0,0015, sobre uma largura de 0,043 (≈ 8% a 9%), e sempre para fora.

**O que muda no texto:** em `faseR_f4.md`, trocar "um pouco mais largo" por uma causa identificada, ou testar com essas
linhas removidas. O critério de 10% já está declarado como fixado depois de ver os resultados.

### 7. BAIXA: variabilidade de Monte Carlo no valor crítico LF e sementes reutilizadas

**Onde:** `honestdid.py:107-111` e `:167-172`; `faseR_f4_honestdid.py:86`; `faseR_f4_benchmark.py:79`.

- O quantil 0,995 vem de 1000 sorteios, ou seja, só 5 acima do corte.
- A mesma semente (2 na produção, 0 no benchmark, 0 por padrão) é reaproveitada em todos os poliedros.

**INFERIDO:** as bordas dos IC de Δ^RM podem mudar na 3ª casa com outra semente. Não medi isso no G1, porque o painel lê
`data/raw`.

**O que muda no texto:** reportar as bordas de Δ^RM com 2 algarismos ou com o erro do Monte Carlo.

### 8. BAIXA: CR1 com convenções diferentes na produção e no benchmark

**Onde:** `src/processing/bloco_g.py:66-70` (k inclui os efeitos fixos de instituição, que são aninhados no cluster;
convenção areg) e `faseR_f4_benchmark.py:59-63` (exclui os aninhados; convenção fixest). `faseR_g1_boot.py:67` repete a
convenção areg.

**INFERIDO:** no G1, com cerca de 15 anos, o EP fica em torno de 3% a 4% maior. A direção é conservadora, mas o "segundo
cálculo" não é independente nesse ponto.

**O que muda no texto:** dizer que o CR1 do G1 usa a convenção areg, e não a do fixest usada no benchmark.

### 9. BAIXA: as checagens "independentes" descartam estratos de UPA única, e a produção não

**Onde:** `faseR_f1_tendencia.py:80-85` e `:91-94`; `faseR2_r21_quebra.py:43-45`, que ignoram os estratos com n < 2. A
produção (`variancia.py:104-113`) os soma como z².

Por isso, nesses estratos, as razões D2/D e "réplicas/Taylor" comparam dois cálculos com a mesma omissão.

**O que muda no texto:** dizer que os dois métodos compartilham essa convenção.

### 10. BAIXA: docstring de réplicas contradiz o uso

**Onde:** `variancia.py:241-248` diz "bootstrap simples, fator = 1/R". As auditorias (`faseR_replicados.py:57`,
`faseR_f1_c1.py:142`, `faseR_f1_deflator.py:65`) usam 1/(R−1) com desvios em relação a θ̂, que é a convenção mse do
`survey` e fica levemente conservadora.

**O que muda:** só a docstring.

### 11. BAIXA (INFERIDO): IC de Imbens–Manski sobre limites que são mínimos e máximos numa grade

**Onde:** `faseR_f1_c1.py:105-135`.

O ponto da grade é escolhido com o peso principal e fixado nas réplicas, então o EP ignora a seleção do argmin (problema
de limites de interseção, Chernozhukov–Lee–Rosen). O viés do min/max aponta para fora, mas o EP fica subestimado.

**O que muda no texto:** acrescentar uma ressalva nas fichas da C1.

### 12. BAIXA (INFERIDO): a bisseção do M de ruptura supõe monotonia

**Onde:** `faseR2_r22_flci.py:41-52`.

A estimativa do FLCI muda com M: no Y1, vai de 19,11 (M = 0) para 19,66 (M = 0,5) e 20,24 (M = 1). Os IC não são
necessariamente aninhados. Com 0,32 contra 1,33, a conclusão não muda.

**O que muda:** nada no README; a ressalva vai para a ficha.

## Áreas que conferi e estão corretas

- **FLCI Δ^SD(M):** o viés máximo do código é igual ao viés por LP direto sobre o caminho em 6 casos (diferença ≤
  1e-15). A meia-largura ótima é igual à da differential evolution em 20 casos (excesso relativo ≤ 2e-16). O valor
  crítico é a raiz do quantil da χ²(1, t²) não central, como deve ser. `ic_sd0`: o Lagrange está correto e a restrição
  de não viés vale para qualquer tendência linear.
- **ARP:** dual, conjunto de condicionamento, truncamento com vup = min(vup, cv_LF) e nível (α−κ)/(1−κ) estão corretos.
  No híbrido, o tamanho não passa de α (achado 5).
- **Rao–Wu:** m_h = n_h−1 com reescala n_h/(n_h−1) está correto (`variancia.py`, `faseR_f1_tendencia.multiplicadores`).
- **Taylor:** a linearização de domínio (z = 0 fora do domínio, sem recortar a amostra) e a z de H (razão de médias)
  estão corretas. `precisao.cv_de_totais_upa` é equivalente.
- **EWC:** Ω = (1/ν)ΣΛΛ', V = (X'X)⁻¹TΩ(X'X)⁻¹ e ν = ⌊0,4T^{2/3}⌋ estão corretos. A versão vetorizada bate com a
  publicada.
- **DFL (`faseR_f1_ef42`):** a função de influência com a etapa do logit está correta.
- **CR1:** o fator G/(G−1)·(N−1)/(N−K) está correto em todos os lugares (a diferença está só em K; ver achado 8).
- **c de Imbens–Manski:** a equação Φ(c+Δ/σ)−Φ(−c) = 0,95 está correta.
- **T1 da R2.1:** reproduzido (p = 0,0125). A regra max(p_des, p_AR1) é robusta.
- **Tendência no tempo:** o EP de desenho da inclinação 2012–2020 (0,42) é 4 vezes o EWC (0,10). O projeto já usa o
  máximo dos dois, que é correto. Só o EWC subestimaria muito a incerteza.
