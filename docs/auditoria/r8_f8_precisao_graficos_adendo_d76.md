# Fase 8 · 8.2 (i) — Adendo ao método de supressão no grão plotado (Desvio 76 a)

Escrito em 25/11/2026, **antes de qualquer código ou rodada** deste adendo. Decisão do Felipe: "Desvio 76: a".
Complementa `r8_f8_precisao_graficos_desenho.md` (que segue valendo sem mudança). A regra é a mesma da R8.3.8:
n efetivo de Kish ≥ 30 no denominador e CV ≤ 30% no estimando plotado; para razão entre duas médias, n_kish ≥ 30 nos
**dois** termos e CV da razão ≤ 30% (`precisao.publicavel_hiato`). Mudança depois de ver resultado entra como desvio.

## 1. Razão de duas médias de células (aprofundamentos #1 e #2)

- **#1** `apr_efetiva_habitual.png`: R = M_efetiva / M_habitual (× 100), por raça (Negra = Preta + Parda) e trimestre.
  Termos: `renda.renda_efetiva_real_media` (indicador `IND_RENDA_EFETIVA_14`) e `renda.renda_habitual_real_media`
  (`IND_RENDA_14`), cada um no seu domínio (as células combinadas, com o mesmo filtro de `media_ponderada_celulas`).
- **#2** `apr_premio_escolaridade.png`: R = M(nível) / M(Médio completo) (× 100), por raça, no trimestre mais recente;
  os dois termos de `renda_por_escolaridade.renda_habitual_real_media` (`IND_RENDA`), domínios diferentes no mesmo
  trimestre. O ponto do Médio completo é 100 por construção (CV 0): fica publicável só se o seu domínio tiver
  n_kish ≥ 30.
- **Cálculo.** Mesmo DuckDB/`base`/universo do trimestre do desenho (item 3). Para cada termo k, os totais por
  (estrato, UPA) A_k, B_k, B2_k, n_k no seu domínio; M_k = ΣA_k/ΣB_k; z_k = (A_k − M_k·B_k)/ΣB_k (como em
  `cv_de_totais_upa`). Variável linearizada da razão relativa: u = z_1/M_1 − z_2/M_2 por UPA (UPA sem ninguém de um
  termo entra com 0 nesse termo); CV(R) = √Var(u), com a mesma fórmula estratificada (n_h do universo; estrato com uma
  UPA contribui u²). É a `precisao.cv_razao` com a covariância das duas médias tirada do próprio desenho.
- **Marca.** publicável ⇔ n_kish_1 ≥ 30, n_kish_2 ≥ 30 e CV(R) ≤ 30%. Os termos **não** passam pela marca de nível
  (a regra do hiato não exige CV ≤ 30% em cada média), então a média de cada termo é calculada sem marcar.
- **Registro.** `precisao_graficos.marcar_razao(cel_num, col_num, cel_den, col_den, valor)` anota o par de domínios
  (tipo "razao"); `calcular()` grava a marca na mesma `precisao_graficos.parquet` (colunas novas `tipo`, `n_kish_den`;
  `n_kish` = mínimo dos dois termos).

## 2. Pool de trimestres (aprofundamentos #12)

- `apr_validacao_ibge.png` compara 2021 (4 trimestres somados) com o IBGE. Desocupação = Σ`pop_desocupados` /
  Σ`pop_forca_trabalho` e informalidade = 100 − média de `pct_contribui_previdencia`, por raça, Brasil.
- **Domínio com vários trimestres = universo agrupado**, como `renda_multidimensional_*` (desenho, item 3 com
  `n_trimestres_agrupados`): o período é a união dos trimestres do domínio, o n_h conta as UPAs distintas por estrato
  nessa união e a mesma UPA em trimestres diferentes soma na mesma UPA (a correlação do painel rotativo entra na
  variância). Só domínios de registro marcado como agrupado podem ter mais de um trimestre; nos demais o erro de
  "domínio com mais de um trimestre" continua.
- A desocupação passa a ser combinada por `media_ponderada_celulas(…, "taxa_desocupacao_pct")` (peso
  `peso_desocupacao` = Σ pesos da força de trabalho), que é algebricamente Σdesocupados/Σforça. **Teste:** o valor
  plotado novo bate com o antigo a 1e-9 relativo (se não bater, PARE: não é refatoração pura). Informalidade: a marca é a
  do estimando `pct_contribui_previdencia` (100 − p tem o mesmo EP; o CV é o de p). [INFERIDO: o desenho marca a média
  combinada; o complemento é uma transformação do mesmo ponto.]
- O IBGE (barra cinza) é número publicado, não estimativa nossa: não tem marca.

## 3. T4 da onda 1 — razão de chances (`onda1_t4_topo_base_domiciliar.png`)

- As linhas `topo10`/`base10` de `t4_decimos_renda_domiciliar` têm `razao_de_chances` e IC 95% gravados por
  `bloco_t.t4` como exp(log RC ± 1,96·EP), com EP do log RC pela linearização Estrato/UPA. Logo EP(log RC) =
  (ln IC_sup − ln IC_inf) / (2·1,96), sem regenerar nada; CV(RC) = EP(log RC) (delta).
- n_kish dos dois grupos = `n_kish_no_decimo` da linha D10 (topo10) ou D01 (base10) do mesmo ano × visita, para o
  grupo e para Branca (o fatiamento é o mesmo `fracs[9]`/`fracs[0]` de `bloco_t.t4`; mesmo critério das linhas D).
- **Marca.** publicável ⇔ os dois n_kish ≥ 30 e CV(RC) ≤ 30%. Calculada na leitura por
  `precisao_graficos.marca_razao_de_chances(df)`, que preenche `publicavel` só nas linhas topo10/base10 e falha se faltar
  a linha D correspondente. **Teste:** exp(log RC ± 1,96·EP recuperado) reproduz os dois limites do IC a 1e-9.

## 4. As 4 tabelas de `graficos_extremos`

- `extremos_distribuicao_racial` (`pct_do_extremo`: proporção de cada raça entre quem está na fatia),
  `extremos_renda_racial` (`renda_media_extremo`: média na fatia do grupo), `extremos_composicao_racial`
  (`pct_no_extremo`) e `quartis_multi_racial` (`pct_do_quartil`): proporção da categoria na fatia/quartil do grupo.
- **Marca na geração** (`agregacoes_pnadc.gerar_extremos_racial` e `gerar_quartis_multi_racial`): cada linha ganha
  `n_kish`, `cv` e `publicavel`. Denominador = as pessoas da fatia (com o peso já repartido nos empates, R9), n_kish
  sobre esse peso; CV pela `precisao.cv_de_totais_upa` com totais por (estrato, UPA) da fatia, universo = o trimestre
  (n_h de `base`). **O limiar (P90/P10/P25…) é tratado como fixo**, como nas linhas D do T4 [INFERIDO: o desenho não
  propaga a variância do quantil em nenhuma tabela; declarado em LIMITACOES junto com a frase dos gráficos].
- Regenerar os 4 parquets de árvore limpa (`--apenas`). **Teste:** todas as colunas que já existiam são idênticas às de
  antes (≤ 1e-12 relativo); só as colunas novas mudam. Verificação independente: amostra de 10 linhas (semente
  20261125) com `variancia.variancia_linearizada` no microdado em pandas, CV a 1e-6 e n_kish a 1e-9.
- `graficos_extremos` usa `mascarar_linhas` nas linhas plotadas (barra suprimida = vazia; na barra empilhada dos
  quartis, o segmento suprimido fica vazio e a nota de supressão vai no rodapé).

## Testes que podem falhar (aceite do adendo)

- **A1 (razão, unitário).** Razão sintética com n_kish < 30 num termo é mascarada; com os dois ≥ 30 e CV baixo, não;
  a fórmula de u reproduz `precisao.cv_razao` com a covariância calculada à parte (1e-12).
- **A2 (razão, T1).** Para todo ponto de razão, ΣA_1/ΣB_1 ÷ ΣA_2/ΣB_2 do DuckDB = valor plotado (1e-9 relativo).
- **A3 (razão, T3).** 10 pontos de razão (semente 20261125): CV por `variancia_linearizada` sobre u montado no
  microdado em pandas, 1e-6.
- **A4 (pool).** #12 novo = #12 antigo (1e-9); T1 nos domínios agrupados.
- **A5 (T4).** IC reproduzido a 1e-9; nenhuma linha topo10/base10 plotada com marca nula.
- **A6 (extremos).** Colunas antigas idênticas; verificação independente de 10 linhas.
  *Nota posterior (Desvio 77, decisão do Felipe em 25/11/2026: "siga com as recomendações" → opção a):* o limite
  de 1e-12 para as colunas antigas ficou abaixo da reprodutibilidade do próprio gerador (duas rodadas do mesmo código
  diferem até 2,1e-12, ordem das somas no DuckDB); a tolerância desse item passa a 1e-9, a mesma do T1. Registrado
  depois do resultado, por decisão do Felipe; o texto original acima fica como estava.
- **A7 (aplicar).** Todos os scripts rodam em modo "aplicar" sem marca nula ou ausente.

## O que não muda

Nenhum valor plotado muda; só some o que a regra marcar. Os 4 parquets de extremos só ganham colunas.
