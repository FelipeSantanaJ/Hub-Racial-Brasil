# Reprodução inteira em clone limpo (problemas 5 e 9 da R2.4)

Rodada de 13–14/12/2026. Clone novo da `main` (`9ed97de`) em `~/Projects/hub_limpo_r25`, venv novo com
`requirements.lock` (Python 3.12.10, mesma máquina). Roteiro: os 174 passos de `src/reproduzir.py`, executados por
`r25_reproducao/retomar.py`, que segue o mesmo plano, roda também os 2 passos do venv DATASUS e grava o tempo de
cada passo. Critério da R2.4: saída igual aos arquivos versionados (tolerância de 1e-9) e `manifest verificar` sem
divergência. Cerca de 20 h de máquina.

## Situação

- **Rodaram:** 166 de 174 passos.
- **Pendentes:** os passos 51, 52 e 58 (`r8_replicados`, `r8_replicados comparar` e `r8_f2_v4033`) dependem do
  FTP do IBGE, que está fora do ar desde 13/12 por volta das 17h40.
- **Não rodam pelo roteiro:** 5 passos (65, 66, 108, 133 e 134), por problemas do próprio roteiro (achado A6).

## Comparação com os arquivos versionados (1.529 arquivos em `data/processed` e `docs/`)

| Classe | Arquivos |
|---|---|
| Idênticos byte a byte | 1.008 |
| Iguais dentro de 1e-9 (ou só a ordem das linhas mudou) | 250 |
| Só metadado (`_meta.json`: data, commit, módulo, hash e contagem de insumos) | 183 |
| Diferentes: tabelas (CSV ou parquet) | 27 |
| Diferentes: relatórios `.md`, JSON, pptx, xlsx, png e gz regerados | 61 |

Lista completa em `r25_reproducao/comparacao.csv`.

**Decisões:** dos 14 `*_decisao.json` e afins, 13 ficam idênticos. Muda **uma** classe: EF7, período
2025T3–2026T2, Parda, escala PPML, que passa de "comparáveis" para "A maior parte fica dentro do nível" (achado A1).

## Achados

**A1. Bootstrap e sorteios não se repetem entre execuções (o mais importante).** Consultas DuckDB com JOIN e sem
`ORDER BY` devolvem as linhas numa ordem que muda a cada execução, porque o join roda em paralelo. Em seguida,
`pd.factorize` numera as UPAs e os estratos pela ordem em que aparecem. Com a mesma semente, os sorteios do Rao–Wu,
do hot-deck e da segregação aleatória caem em UPAs diferentes.
- *Prova:* duas execuções seguidas de `r8_f5_ef7` no mesmo clone dão EP Rao–Wu diferentes (até 0,26).
- *Efeito:* as estimativas pontuais são iguais; os EP, IC e p-valores variam. As diferenças relativas chegam a 15%
  (EF7 caminhos), 11% (hot-deck da F2), 9% (EF4.2 e EF8) e 4% (C1).
- *Correção:* ordenar a saída do SQL ou usar `factorize(sort=True)` antes de sortear, e depois regerar. Não feita.

**A2. Dois parquets versionados estão desatualizados.** O commit `9a20f2b` (14/11, R8.3.8, "antes de regenerar")
mudou o bloco C, mas `c123_racaxsexo_domiciliar_anual` e `c4_penalidade_maternidade` não foram regenerados depois.
- No `c123`, as estimativas são as mesmas e há 2 colunas novas (`cv_razao`, `n_kish`).
- No `c4`, as estimativas são as mesmas, mas os EP mudam (até 37 em 682). Uma célula deixa de ser significativa,
  tanto no teste nominal quanto no FDR.

**A3. Insumos sem downloader.**
- PNAD anual 2002–2015 (17 arquivos): as URLs estão no MANIFEST. Baixei os arquivos e os SHA-256 batem.
- Censo 2022, POF e INEP (54 arquivos): estão no MANIFEST, mas sem URL confirmada. Copiei do projeto em uso; os
  SHA-256 batem.
- `pnadc_anual_visita1` (extração v1, 8 anos): nenhum script atual a gera. Copiei; o hash das partições bate.

**A4. Insumos fora do MANIFEST e sem downloader:** 3 JSONs do SIDRA (1736 e 9606), o zip de características do
domicílio do Censo e a PNS 2013 e 2019. Copiei do projeto em uso e registrei o SHA-256 em
`r25_reproducao/insumos_fora_manifest.csv`.

**A5. Pesos replicados não saem do roteiro.** O passo 1 roda `extrator_pnadc` sem os replicados e depois com
`--pesos-replicados`. Na segunda rodada, cada trimestre aparece como "já processado" e nada é gravado em
`pesos_replicados/`. Copiei do projeto em uso (igual com `_fonte.json`). Além disso, o MANIFEST lista 2026T2,
mas a pasta em uso tem 2025T2.

**A6. Passos que o roteiro não consegue rodar:**
- 65 (`r8_f3_regenera_supressao`) exige a árvore do git limpa, o que é impossível no meio de uma reprodução.
- 66 lê `data/processed/_legado/`, que não está versionado.
- 108 (`r8_f6_hb0_verif`) e 134 (`r8_f8_relatorio`, sem `--pytest`) não recebem os argumentos obrigatórios.
- 133 (`r8_f8_estado_atual`) não acha a âncora "Leitura principal (revista em" no README.

**A7. `manifest verificar` com 6 divergências, todas de metadado ou de versão da fonte:**
- os `_resumo_extracao.csv` ganharam colunas de proveniência;
- os JSONs do Banco Mundial mudaram só em `lastupdated`;
- o `Deflatores.zip` do IBGE agora traz o 2026T3 (o deflator versionado ficou intacto).

Os 58 zips trimestrais da PNADC são os mesmos de antes, e os 56 que não tinham SHA-256 passaram a ter
(`pnadc_zips.csv`). Isso resolve a metade do problema 9 que dependia de download.

**A8. Diferenças pequenas de verdade:**
- `d3_segregacao`: só as colunas `_aleatorio`/`_excesso`, até 0,0013; o mesmo mecanismo de A1.
- Shapley da Fase R e EF7 níveis: diferenças de 1e-9 a 5e-9, ruído de ponto flutuante.

## Leitura

As estimativas pontuais do Hub se reproduzem do zero, com o código de hoje e os mesmos insumos. A reprodução não
é bit a bit por dois motivos: os sorteios dependem da ordem das linhas do DuckDB (A1), e dois parquets versionados
estão desatualizados (A2). O caminho "do zero" também depende de insumos que só existem na máquina em uso (A3–A5).

O que fica pendente (correções em A1, A2, A5 e A6; downloader ou URLs para A3 e A4; os 3 passos do FTP) só
será feito com pedido.

## Arquivos

`docs/auditoria/r25_reproducao/`: os scripts da rodada (`retomar`, `comparar`, `detalhar`, `causas`, `decisoes`,
`baixar_pnad_anual`, `copiar_insumos`), mais `comparacao.csv`, `repro_tempos.csv` e as listas de insumos copiados.
Os logs de execução ficaram no scratchpad da sessão. O clone continua em `~/Projects/hub_limpo_r25` (17,8 GB).
