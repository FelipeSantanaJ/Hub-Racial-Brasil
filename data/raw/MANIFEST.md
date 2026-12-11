# data/raw — MANIFEST

Inventário de 01/11/2026 (Fase 0 do Rumo ao 8, tarefa 0.9), branch `rumo8/fase0`. Gerado em 01/11/2026 por um script que não foi versionado (achado C6 da R2.3). Desde o Desvio 83 (06/12/2026): conferido por `python -m src.ingestion.manifest verificar`; a seção da RAIS é gerada por `python -m src.ingestion.manifest rais`; a versão de cada zip da PNADC trimestral fica em `pnadc_zips.csv` (conferida pelo extrator). Não editar à mão.
Arquivos avulsos: uma linha por arquivo. Datasets particionados (parquet por ano/trimestre): uma linha por partição; o hash da partição é SHA-256 sobre as linhas `caminho_relativo<TAB>sha256` de cada arquivo, em ordem.
"data_local" é a data de modificação no disco (≈ data do download/extração), não a data de publicação.
PNADC trimestral: os zips foram apagados após a extração; a versão indicada é o zip publicado hoje no FTP, que é o mesmo da extração [VERIFICADO por download e soma de V1028 em 2012T1 e 2026T2; INFERIDO para os demais pela data: extração 04/09/2026 > último Last-Modified 14/08/2026].
URLs marcadas [a confirmar] não estão registradas no código; confirmar na Fase 1 ao regenerar.

Total: 271 itens, 724 arquivos, 4,43 GB.

## Downloads de verificação desta fase (apagados após a checagem)

| Arquivo | URL | Data | Bytes | SHA-256 |
|---|---|---|---|---|
| PNADC_012012_20250815.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip | 2026-11-01 | 216651311 | `1982a8a7754e4ac172084b485feb5925770cd712cc119541899845a598c48288` |
| PNADC_022026.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip | 2026-11-01 | 233417777 | `53f813034dc6d18268e8962716a05a1b374e3f23fc2f596fafc7146cf3bb0b0a` |

## Inventário

### IBGE, Censo Demográfico 2022 (FTP) [URL exata a confirmar]

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| externos/censo_2022/Agregados_por_setores_basico_BR_20260520.zip | arquivo | 1 | 15418417 | 2026-10-20 | 20260520 | `ec04624286233d699ebe69c7b9625744a1cfdfc8352126f30245bdef5e9bdc63` |  |
| externos/censo_2022/Agregados_por_setores_cor_ou_raca_BR.zip | arquivo | 1 | 43838759 | 2026-10-20 |  | `cd4d628878f619b69c9e0d06e613011a05b67643edbb3cfc25735ae6b6941b1a` |  |
| externos/censo_2022/Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip | arquivo | 1 | 9370011 | 2026-10-20 | 20260508 | `141c83e7635674e7e2c941e55f98811e538fcbf2e1e1125b0aa7892c260f4a23` |  |
| externos/censo_2022/dicionario_de_dados_renda_responsavel_20260508.xlsx | arquivo | 1 | 10197 | 2026-10-20 | 20260508 | `fea6e2b2439eeb167c6fa9c136ed7cb13ebcb06f4c875d634e3e2578c668a48d` |  |
| externos/censo_2022/doc/dic_setores.xlsx | arquivo | 1 | 118369 | 2026-10-20 |  | `0b8aedece57f6125d785b6aa2234cfd587e92dfb6ce5ca6ace8c67f140831344` |  |
| externos/censo_2022/doc/layout_publico.xlsx | arquivo | 1 | 37172 | 2026-10-20 |  | `cb7d175e7d43dc5040a002ea2e6387c0a5e1199f40bf4aa5577604338420e4a6` |  |
| externos/censo_2022/microdados/11_RO.zip | arquivo | 1 | 8665562 | 2026-10-20 |  | `d44b4a7dc69bcf787ffe93ab65d1bcdae13c66b85c84021367a2028d09bd81f5` |  |
| externos/censo_2022/microdados/12_AC.zip | arquivo | 1 | 5498057 | 2026-10-20 |  | `56541ea0a1717928a4968665e96cf49bb1b45fdcf86f9d7b6b6005f3f9694cb4` |  |
| externos/censo_2022/microdados/13_AM.zip | arquivo | 1 | 16874370 | 2026-10-20 |  | `ab01bb9f0eebb3e7186371d5d1c162d2001a0bcc93545988c172356eda47acfe` |  |
| externos/censo_2022/microdados/14_RR.zip | arquivo | 1 | 3905185 | 2026-10-20 |  | `5670a530c35713e11503bc235998f8b02c0c154c1c3d93222b6f9152177b73d3` |  |
| externos/censo_2022/microdados/15_PA.zip | arquivo | 1 | 39258741 | 2026-10-20 |  | `041909f47d45ce54c09996e8384338395b18136636042f914582bfdba1551a49` |  |
| externos/censo_2022/microdados/16_AP.zip | arquivo | 1 | 3129032 | 2026-10-20 |  | `c3d4f768026d813e72e43bd3162200fdcc5290bffc9e566059ac745ea7975981` |  |
| externos/censo_2022/microdados/17_TO.zip | arquivo | 1 | 13711736 | 2026-10-20 |  | `af536537c44e2065c91ebca72976ef76e5c2a79b0f41250135817e53477748e0` |  |
| externos/censo_2022/microdados/21_MA.zip | arquivo | 1 | 38118123 | 2026-10-20 |  | `1565ee4d3788047b8b5eb19f8fd62dda4de31a3598cd8b17bf5261734a11ccf6` |  |
| externos/censo_2022/microdados/22_PI.zip | arquivo | 1 | 24605259 | 2026-10-20 |  | `530ad5063f9c92e49c0f702acfbd8f6e750fa9e73e659b436498653a5ac80658` |  |
| externos/censo_2022/microdados/23_CE.zip | arquivo | 1 | 44112101 | 2026-10-20 |  | `384184c63d5297fb8d3d53890f7b01eb7dd45518686e3c46efe50d5c5cecc320` |  |
| externos/censo_2022/microdados/24_RN.zip | arquivo | 1 | 22341102 | 2026-10-20 |  | `db40e1ea95b3f9dd71013c75381ee63ea8fafdd3bee83d7d30fd925a98fade8a` |  |
| externos/censo_2022/microdados/25_PB.zip | arquivo | 1 | 29112332 | 2026-10-20 |  | `2bc9da47bcf8507c0b406208a07aba5c7a16ea0f6aa36a9c726f78725e184e39` |  |
| externos/censo_2022/microdados/26_PE.zip | arquivo | 1 | 46122294 | 2026-10-20 |  | `c16fbbab2c549a2994c37a539722cb16f42cafe783b8fb0bb634bedcf566b058` |  |
| externos/censo_2022/microdados/27_AL.zip | arquivo | 1 | 17079691 | 2026-10-20 |  | `306baa7fb12f52c027819885dfa55dffd9e18a947cfd438ce37f75f63737ef10` |  |
| externos/censo_2022/microdados/28_SE.zip | arquivo | 1 | 13280571 | 2026-10-20 |  | `51cfb4fae46c1067e86d2039fd8b4a3c650ac64e49c622fd1dcf65f79da7ce31` |  |
| externos/censo_2022/microdados/29_BA.zip | arquivo | 1 | 82004831 | 2026-10-20 |  | `2303bd69b02497aaff1eaf961ab5ffef16bb542d12d58268f0fbd61484404604` |  |
| externos/censo_2022/microdados/31_MG.zip | arquivo | 1 | 131343782 | 2026-10-20 |  | `b72a9e7f23e2d1337180516da1aef2b3bcc4dca3c06ab37347d68d4dd312ee17` |  |
| externos/censo_2022/microdados/32_ES.zip | arquivo | 1 | 21559214 | 2026-10-20 |  | `520eb44619d6f7f0b88ff231ce173fa3325de26c4d23941598b51adf8ea611e5` |  |
| externos/censo_2022/microdados/33_RJ.zip | arquivo | 1 | 58566954 | 2026-10-20 |  | `3adda2628ecf098772c2b2f4874daa1dc9d24acbf0443a09d150b6064f967baa` |  |
| externos/censo_2022/microdados/35_SP.zip | arquivo | 1 | 190356656 | 2026-10-20 |  | `4e597eebb94d340be536d1cf82592ee616b417b782b5654233a0e2a312b4a68f` |  |
| externos/censo_2022/microdados/41_PR.zip | arquivo | 1 | 71211326 | 2026-10-20 |  | `f4d086d3fd53e675ee2d314e1328a728a1f3fe9671ab0cf2f9920e05c120f391` |  |
| externos/censo_2022/microdados/42_SC.zip | arquivo | 1 | 48386531 | 2026-10-20 |  | `4665e662a3ca95c94ac63a4a13e9443f7689f9cd1be6868b7bc248aadd2ee7a3` |  |
| externos/censo_2022/microdados/43_RS.zip | arquivo | 1 | 72213323 | 2026-10-20 |  | `37ad195b76b7272ebf38ea541da9316e70171ccad5a2a759a4675c1c7b352e30` |  |
| externos/censo_2022/microdados/50_MS.zip | arquivo | 1 | 15262755 | 2026-10-20 |  | `1c5e388cd2ec438a2e03ab974d76284f6ffd5d3a873fb6e6d040f1389bd494f0` |  |
| externos/censo_2022/microdados/51_MT.zip | arquivo | 1 | 22437079 | 2026-10-20 |  | `cc2e75376fc85b48650dc10436a12031987982e140ee113754f226ba79fe9e00` |  |
| externos/censo_2022/microdados/52_GO.zip | arquivo | 1 | 41449037 | 2026-10-20 |  | `6b7784e8ff7c36ade1a5996f9563e524f9711714ca2c8ad626a364262043a840` |  |
| externos/censo_2022/microdados/53_DF.zip | arquivo | 1 | 7142861 | 2026-10-20 |  | `35ceec19fd2e0fc6c9fa7f62b137087d15a4bf12c9d17090ee6b03559d00640d` |  |

### INEP, microdados (download.inep.gov.br) [URL exata a confirmar]

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| externos/inep/microdados_censo_da_educacao_superior_2009.zip | arquivo | 1 | 4583371 | 2026-10-20 |  | `e8c597a12a780266bee5a780edd091fcf6e2120dd1bfcbf181f77b622bccb660` |  |
| externos/inep/microdados_censo_da_educacao_superior_2010.zip | arquivo | 1 | 5113986 | 2026-10-20 |  | `33e1b9d0ce1cc604dcae537dae1329e2a0ed191eb600878ef76d2655136985c4` |  |
| externos/inep/microdados_censo_da_educacao_superior_2011.zip | arquivo | 1 | 5855660 | 2026-10-20 |  | `23bfbc1688d4af73347c6bee3f0e5e9ea774c06b33e4bed5a9bd09cf7cd0c18a` |  |
| externos/inep/microdados_censo_da_educacao_superior_2012.zip | arquivo | 1 | 10033479 | 2026-10-20 |  | `5616b17dd2bb36435807a6ae479eca48542abba695cdf151d2c99d4fbf3c7d92` |  |
| externos/inep/microdados_censo_da_educacao_superior_2013.zip | arquivo | 1 | 6526456 | 2026-10-20 |  | `9fea82d72630d6455295e627ef4118964613672829b16a853967355d9711a47e` |  |
| externos/inep/microdados_censo_da_educacao_superior_2014.zip | arquivo | 1 | 8534227 | 2026-10-20 |  | `d1f348af3ef6738eac3d2a901ef5113c15c22aab68dbecd8e9f9c7a425d457e5` |  |
| externos/inep/microdados_censo_da_educacao_superior_2015.zip | arquivo | 1 | 8400033 | 2026-10-20 |  | `e1559a328c494acaebfe03a03e8f9f7666735354649ddc82be9e86c2ab23f4f4` |  |
| externos/inep/microdados_censo_da_educacao_superior_2016.zip | arquivo | 1 | 9099395 | 2026-10-20 |  | `4e679c25bd6034653db62281dea9cbf9f3bb8336da55c54dfbc789adc805bf41` |  |
| externos/inep/microdados_censo_da_educacao_superior_2017.zip | arquivo | 1 | 10668382 | 2026-10-20 |  | `424eba0a9ca7cc6dc91ea4090bc8e4fc6b307c145224349c5a331de258fd36e2` |  |
| externos/inep/microdados_censo_da_educacao_superior_2018.zip | arquivo | 1 | 13216969 | 2026-10-20 |  | `8095b602240e361420653853a03d07656b30f3d4ea9dace53856aecc994d94b1` |  |
| externos/inep/microdados_censo_da_educacao_superior_2019.zip | arquivo | 1 | 16905590 | 2026-10-20 |  | `97a4169d006474f3337fd42ee6479f10033dd286deda4e91c3576fd3d4130aee` |  |
| externos/inep/microdados_censo_da_educacao_superior_2020.zip | arquivo | 1 | 22263418 | 2026-10-20 |  | `3d0d9fd2549b0d78785f71cdd10a0dfa25ee54d29f7b7b8c2caf923d6f6c8449` |  |
| externos/inep/microdados_censo_da_educacao_superior_2021.zip | arquivo | 1 | 26554655 | 2026-10-20 |  | `75e9c5dfd9ab205cd59f113098e5e225dabd915819afa509be7cc20b763ce06c` |  |
| externos/inep/microdados_censo_da_educacao_superior_2022.zip | arquivo | 1 | 33161794 | 2026-10-20 |  | `f30830c26956a3575c3786634e51c9a643faa3907f5f895c8c326386ff1df6e8` |  |
| externos/inep/microdados_censo_da_educacao_superior_2023.zip | arquivo | 1 | 38411202 | 2026-10-20 |  | `a7a3b905777a7ddbaf287c242bf6ed55c056f17350d042a4199fb1e10cf3b2c5` |  |
| externos/inep/microdados_censo_escolar_2024.zip | arquivo | 1 | 33829396 | 2026-10-20 |  | `ae29d81d45ddecef59e11eda39788cbfd30dfa1cc71be9d29f23051fc2d640db` |  |
| externos/inep/microdados_saeb_2023.zip | arquivo | 1 | 693837927 | 2026-10-20 |  | `817945f439d650766b27376a645811cf19efd721ba05c8eecc8fbeb753889cad` |  |

### Derivado local de externos/ (parquet intermediário) — não é dado baixado

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| externos/parquet/censo2022_pessoas/uf=11.parquet | arquivo | 1 | 2128064 | 2026-10-20 |  | `6e7691e8ade108ab89c3ddcf6006511e38a0c75a9d5c8c21e3743f0a4dc700a1` |  |
| externos/parquet/censo2022_pessoas/uf=12.parquet | arquivo | 1 | 1327499 | 2026-10-20 |  | `b068da05b2e9095b45e7283ae6487de37fe572e86180e888abfcd37c70874935` |  |
| externos/parquet/censo2022_pessoas/uf=13.parquet | arquivo | 1 | 3671749 | 2026-10-20 |  | `a47b026104b9619ee75a82f26f4c03044ccb2df2e4739265805e5539c2d058be` |  |
| externos/parquet/censo2022_pessoas/uf=14.parquet | arquivo | 1 | 873649 | 2026-10-20 |  | `9d3384b3130fd10b40fc04ab18224f126b78865f6ab0a846dc787be7c113b53a` |  |
| externos/parquet/censo2022_pessoas/uf=15.parquet | arquivo | 1 | 8856314 | 2026-10-20 |  | `456eeb216a589ea5c0bc98bda4655d23c1340347ed8059f663e942f2aacc96d7` |  |
| externos/parquet/censo2022_pessoas/uf=16.parquet | arquivo | 1 | 638588 | 2026-10-20 |  | `813b5f664ae50e1bee72c184da690dc0c65cd8d4b315033ecfbdae97f095da68` |  |
| externos/parquet/censo2022_pessoas/uf=17.parquet | arquivo | 1 | 3168970 | 2026-10-20 |  | `f83697baa44716d4eb31f2e396ae83ee0a7dfa4d6ab33fcf448b4c01a8224f99` |  |
| externos/parquet/censo2022_pessoas/uf=21.parquet | arquivo | 1 | 8715983 | 2026-10-20 |  | `486c1b06b0ae79180e314184c58d434883e1d173b302d263fcffe6692123a709` |  |
| externos/parquet/censo2022_pessoas/uf=22.parquet | arquivo | 1 | 5716630 | 2026-10-20 |  | `947d0e958af0a52fd377e876da33e9ca198a34fc0371b041f99e2ed33a8ccbaa` |  |
| externos/parquet/censo2022_pessoas/uf=23.parquet | arquivo | 1 | 10338352 | 2026-10-20 |  | `204c9793ead6930a10befc3b1ca2dc8608b40549bf56a62699348cf71bf3faa7` |  |
| externos/parquet/censo2022_pessoas/uf=24.parquet | arquivo | 1 | 5168772 | 2026-10-20 |  | `471ad3eace2053c16a5890fc5e5c7755c16f95e5cd118cb701d718018dc685aa` |  |
| externos/parquet/censo2022_pessoas/uf=25.parquet | arquivo | 1 | 6838391 | 2026-10-20 |  | `bde38b59a3ef298bfe3f4558541f00221183729736e58aafaefca227da17b1d2` |  |
| externos/parquet/censo2022_pessoas/uf=26.parquet | arquivo | 1 | 10824621 | 2026-10-20 |  | `37257d2f9ef54169985a7b11078cf9facfe93e1fc8c71804d356f7c1c18437d5` |  |
| externos/parquet/censo2022_pessoas/uf=27.parquet | arquivo | 1 | 3891714 | 2026-10-20 |  | `42eaf5cd829d28d07ee00313780eac9747d0244fde059023e8fe3ef3f90926ac` |  |
| externos/parquet/censo2022_pessoas/uf=28.parquet | arquivo | 1 | 3117420 | 2026-10-20 |  | `894b7d8ae232524078b25806e34bebab6368856b684a1a893ae04bc3499a0f1f` |  |
| externos/parquet/censo2022_pessoas/uf=29.parquet | arquivo | 1 | 19000964 | 2026-10-20 |  | `9b9a2b17d49f5f2ebca678e6b44c46698de215464c261ccdf9ffc449965bd06f` |  |
| externos/parquet/censo2022_pessoas/uf=31.parquet | arquivo | 1 | 30900801 | 2026-10-20 |  | `10a4fef48cf67a14d3a32ccf5a65d84e5864c925ab6d0f22b1e772d524794f40` |  |
| externos/parquet/censo2022_pessoas/uf=32.parquet | arquivo | 1 | 5061940 | 2026-10-20 |  | `7ad9f7c3fe14cdd257596695cc4f741d305216f7b87dbe8e5990160e7b9cf5d1` |  |
| externos/parquet/censo2022_pessoas/uf=33.parquet | arquivo | 1 | 13528034 | 2026-10-20 |  | `1ffe1e73517ad9101451ffcea0f8782bbb359496e02795c190ac670ea389ada8` |  |
| externos/parquet/censo2022_pessoas/uf=35.parquet | arquivo | 1 | 44310501 | 2026-10-20 |  | `ceb1c32a5e374ed0853f41a101c6c30f38735e9ecd5cede36621c330888cf550` |  |
| externos/parquet/censo2022_pessoas/uf=41.parquet | arquivo | 1 | 16744756 | 2026-10-20 |  | `3f04f6210db3cffa70e74d90e2f7000a7dfb7befec9a9ef3f28184028b974a5d` |  |
| externos/parquet/censo2022_pessoas/uf=42.parquet | arquivo | 1 | 11260026 | 2026-10-20 |  | `dd9b23a6d9f152c60e2f98c2f66097c086c1824e373cdf5edabee70320e2bd9c` |  |
| externos/parquet/censo2022_pessoas/uf=43.parquet | arquivo | 1 | 17101701 | 2026-10-20 |  | `fde8efccf17d850e722e3e3fdeffaab7689494e6f87709bbe95ac500dd45e4e0` |  |
| externos/parquet/censo2022_pessoas/uf=50.parquet | arquivo | 1 | 3522199 | 2026-10-20 |  | `8dc28f26a101690e1dada27d10f57267756f7631eb4d9b4d7fd8453d17e15ff5` |  |
| externos/parquet/censo2022_pessoas/uf=51.parquet | arquivo | 1 | 5212752 | 2026-10-20 |  | `56a2a8f8215efe6c351e9ee293a4087d5d41a93be7862692de449d96d8222e4b` |  |
| externos/parquet/censo2022_pessoas/uf=52.parquet | arquivo | 1 | 9650881 | 2026-10-20 |  | `e4eebdb0b103baa357dad7cb249d537a8346e4a5dfe76e1e9a607a660eb2d624` |  |
| externos/parquet/censo2022_pessoas/uf=53.parquet | arquivo | 1 | 1601813 | 2026-10-20 |  | `43670ebc0163e86a5c88851709a0a8ad1ae58843095b2b1aa392d57b97f0b4b5` |  |
| externos/parquet/censo2022_setores.parquet | arquivo | 1 | 8935710 | 2026-10-20 |  | `dede41090b8e51708cdcad71a2f498279fcb4889d0c660a62693cdfc2b86f8ce` |  |
| externos/parquet/censo_escolar_2024.parquet | arquivo | 1 | 3335498 | 2026-10-20 |  | `b9fb28bfd6a97715ac2fcc21bc7b582aebb0c8efa0952de4b17d9169e591350a` |  |
| externos/parquet/censo_superior_2014.parquet | arquivo | 1 | 1233461 | 2026-10-20 |  | `5910278df08547cfb3d51ed1fd0738dd3597d3e2156a482c0a0a0bb9eb6e5355` |  |
| externos/parquet/censo_superior_2023.parquet | arquivo | 1 | 6753537 | 2026-10-20 |  | `024b3a65c7c5074d705f5d448038e64ed5ea90c7977e010fd3fdfbba6bb47d83` |  |
| externos/parquet/censo_superior_ies_2009_2023.parquet | arquivo | 1 | 1244991 | 2026-10-20 |  | `5219900129ace846a936d328801e03a90e59047c344dd646f4a643de079659c1` |  |
| externos/parquet/censo_superior_ies_nomes.parquet | arquivo | 1 | 295821 | 2026-10-20 |  | `eaf298d048665d28a0bb9f4cd39fe2948e977d9efc658924d713d807f1eb508d` |  |
| externos/parquet/pof_inventario.parquet | arquivo | 1 | 3428789 | 2026-10-20 |  | `ecd58d4875b5c05e1765a25b87f24c5fc70052239739ef81b7812a8aa5f2bd0f` |  |
| externos/parquet/pof_morador.parquet | arquivo | 1 | 6096829 | 2026-10-20 |  | `c3da4ec9d39ed0c03157862f101749bd51491b90f72086d95eb33877507a2c7d` |  |
| externos/parquet/saeb_2023_34EM.parquet | arquivo | 1 | 33510600 | 2026-10-20 |  | `a8ed3784a833d401223809abff8ee9d13b49d8b0676ab8f4e5a26bb8873cffa1` |  |
| externos/parquet/saeb_2023_5EF.parquet | arquivo | 1 | 44884420 | 2026-10-20 |  | `39a1722cccd6d5834dffb0eadde13b087a4c940ce59f39603dd74f6ca3b9c764` |  |
| externos/parquet/saeb_2023_9EF.parquet | arquivo | 1 | 45221276 | 2026-10-20 |  | `3a5f246a8c0c8dfb8c0dc02754745efc123062f46d4fc182dc01a8dcafe149b3` |  |

### IBGE, POF 2017–2018, microdados (FTP) [URL exata a confirmar]

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| externos/pof_2017_18/Dados_20230713.zip | arquivo | 1 | 146294013 | 2026-10-20 | 20230713 | `f5b71f85452345e6e82caee15c70578c948981d8a8e5f99bd90ec60fac5b7932` |  |
| externos/pof_2017_18/Documentacao_20230713.zip | arquivo | 1 | 5203471 | 2026-10-20 | 20230713 | `cbb075d2a8b986f0ddbe4800b09f972139d1d757dc3f3d373c76e9432048d755` |  |
| externos/pof_2017_18/Programas_de_Leitura_20230713.zip | arquivo | 1 | 6702 | 2026-10-20 | 20230713 | `5449c6c85c6294d85173ae56557cf3e171e1379a35525b9a6ed3767c57d9a080` |  |
| externos/pof_2017_18/Tradutores_20230713.zip | arquivo | 1 | 469982 | 2026-10-20 | 20230713 | `7589e60701db494e70af87a98459904df7f70adef8d3be1de05ed54b0610d430` |  |

### Banco Mundial, API v2 (api.worldbank.org) — linhas_pobreza_ppc.py

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| externos/wb_FP.CPI.TOTL_BRA.json | arquivo | 1 | 3580 | 2026-10-13 |  | `23d30e5ed42f20e63e6525ec63fa06f99953f0f785ff6056fc350b011502ec5f` |  |
| externos/wb_PA.NUS.PRVT.PP_BRA.json | arquivo | 1 | 4715 | 2026-10-13 |  | `16a37cd8c8422ff1ee2dcd5b93414e7866b8be45f4887aa867b4fcc017ceb9e4` |  |

### IBGE, PNAD Contínua anual por visita, microdados (FTP)

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2012_a_2014_visita1_20220224.txt | arquivo | 1 | 25642 | 2026-10-12 | 20220224 | `a4caf74a92dc76e7eddcd8b102e1f0368b7fa86ef29177b3a6596ca5bc90ac01` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2015_visita1_20220224.txt | arquivo | 1 | 28250 | 2026-10-12 | 20220224 | `570f6d867465cfa76638d3e86c2a081087c96a62a16194adc15a712d4b64d48e` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2016_visita1_20220224.txt | arquivo | 1 | 28034 | 2026-10-12 | 20220224 | `6a55b7f15122136c2363df4b2f73bfd076ec7a83310ea050317055c90bf82276` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2017_visita1_20220224.txt | arquivo | 1 | 28305 | 2026-10-12 | 20220224 | `088585881f0fd2612f187d7e0cdbf013f4369952575f2b93cda0e16764ed3d41` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2018_visita1_20220224.txt | arquivo | 1 | 28424 | 2026-10-12 | 20220224 | `e742051827bd4b359882aeaa736811c2c5ccf9f95e36cf6ab47a040e467cd5a2` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2019_visita1_20230811.txt | arquivo | 1 | 28661 | 2026-10-12 | 20230811 | `554ca448769254084e5ffceb6c7db7d3ff81fb11a0a2ad1b2face279876d69c0` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2022_visita1_20231129.txt | arquivo | 1 | 28198 | 2026-10-12 | 20231129 | `cd6e5f72bd36aa406928226cbcb45bafbf2551a41a4cdd4434934c9c5a3a3c87` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2023_visita1_20241220.txt | arquivo | 1 | 28196 | 2026-10-12 | 20241220 | `a1bbdc441bf1e7c3b2f4ccba33211256406ec3573043ae6b36ca1859f67605fe` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2024_visita1_20251119.txt | arquivo | 1 | 28194 | 2026-10-12 | 20251119 | `72d5f6b7ca44e4982ac928aaaebfff97a55f386e0bab2d18a6c7b90e9283d153` |  |
| pnadc_anual_v2/visita1/_tmp/input_PNADC_2025_visita1_20260923.txt | arquivo | 1 | 28194 | 2026-10-12 | 20260923 | `72d5f6b7ca44e4982ac928aaaebfff97a55f386e0bab2d18a6c7b90e9283d153` |  |
| pnadc_anual_v2/visita1/parquet/_resumo_extracao.csv | arquivo | 1 | 324 | 2026-10-12 |  | `931b9628f9a7871928f404578b0ef216e274465e92f7bcb811457481a5e73118` |  |
| pnadc_anual_v2/visita1/parquet/ano=2012/ | partição parquet | 4 | 13025868 | 2026-10-12 |  | `1a52bf492797431a289381ce2373b95a6747c94ec25556eba2abdf851d1d03e9` |  |
| pnadc_anual_v2/visita1/parquet/ano=2013/ | partição parquet | 4 | 13521578 | 2026-10-12 |  | `967732ede4eebcd7a638058fae654f1c097f869e13ae2008050a585dd8bd1ad9` |  |
| pnadc_anual_v2/visita1/parquet/ano=2014/ | partição parquet | 4 | 13687698 | 2026-10-12 |  | `cd2faf4252e48350a83b6f9b50584b00de0edec5e87dc0cfd6f4bed7bc1269ff` |  |
| pnadc_anual_v2/visita1/parquet/ano=2015/ | partição parquet | 4 | 15010812 | 2026-10-12 |  | `9e6d04352106b28740b5d6e7ba91b808a4ca523641488818d272ae6de018a167` |  |
| pnadc_anual_v2/visita1/parquet/ano=2016/ | partição parquet | 4 | 19974800 | 2026-10-12 |  | `7f07e652a8ab6cca5cad2efa8359c5eeb3ed6fc2aba0900daed67df70cb6a150` |  |
| pnadc_anual_v2/visita1/parquet/ano=2017/ | partição parquet | 4 | 20191154 | 2026-10-12 |  | `72f0dd2b4f8868eb700296dca1b4bd7f26c2d214c881679b78428330bc4e21e0` |  |
| pnadc_anual_v2/visita1/parquet/ano=2018/ | partição parquet | 4 | 20141025 | 2026-10-12 |  | `41ef542d89624f077f1bc0d2fcf606d693a2329dd03d8787e5a9cc094aaab9bc` |  |
| pnadc_anual_v2/visita1/parquet/ano=2019/ | partição parquet | 4 | 19997379 | 2026-10-12 |  | `6f668e42878206bdb4471a985eb37d592879cedbfc264781f07a81833d3d660c` |  |
| pnadc_anual_v2/visita1/parquet/ano=2022/ | partição parquet | 3 | 17021502 | 2026-10-12 |  | `0a3d0ff3a74219a268f02a646f4473337f22d39e8e6b0a9817c314baf4382fbb` |  |
| pnadc_anual_v2/visita1/parquet/ano=2023/ | partição parquet | 3 | 17545292 | 2026-10-12 |  | `76784cff357f56f077679b6a43a8f531e56cb8b3dc570c673304ed57486ceb83` |  |
| pnadc_anual_v2/visita1/parquet/ano=2024/ | partição parquet | 3 | 17711545 | 2026-10-12 |  | `15b05ab39c2ad7e99d951c210a73688047fba907b0ed4325142b49112360ed9e` |  |
| pnadc_anual_v2/visita1/parquet/ano=2025/ | partição parquet | 4 | 19196506 | 2026-10-12 |  | `363cf08a38efc4281043840421ae6ee937b0b1b5c7011dfed8acf6a0677eaddf` |  |
| pnadc_anual_v2/visita5/_tmp/input_PNADC_2020_visita5_20220224.txt | arquivo | 1 | 24193 | 2026-10-12 | 20220224 | `857107f2a2c13f9e5cf22fee9dfa48ef7798b02b179fc9ab905913d1671ca045` |  |
| pnadc_anual_v2/visita5/_tmp/input_PNADC_2021_visita5.txt | arquivo | 1 | 24193 | 2026-10-12 |  | `857107f2a2c13f9e5cf22fee9dfa48ef7798b02b179fc9ab905913d1671ca045` |  |
| pnadc_anual_v2/visita5/parquet/_resumo_extracao.csv | arquivo | 1 | 64 | 2026-10-12 |  | `1c12ef5c70cba91ab8eae180e4d31cb796ac964d5ed193b34b8e76b7fa043d1c` |  |
| pnadc_anual_v2/visita5/parquet/ano=2020/ | partição parquet | 3 | 13866248 | 2026-10-12 |  | `1787a40b4e7cff04ddc8d7c828bc75f19d0c0a8df16a0e8efe83de1aac62d710` |  |
| pnadc_anual_v2/visita5/parquet/ano=2021/ | partição parquet | 3 | 12908303 | 2026-10-12 |  | `c0e4ee7af9e7727a93daf16010b8bbd1f68163f1465e78d546b6599a687238f7` |  |
| pnadc_anual_visita1/_tmp/dic_2016.xls | arquivo | 1 | 262144 | 2026-09-13 |  | `bc78bcb05c192bc2306578672f8f402a65ba19bd45d5e709950a753eac2fe190` |  |
| pnadc_anual_visita1/_tmp/dic_2025.xls | arquivo | 1 | 250368 | 2026-09-13 |  | `0b988670b417d15e18dda5877e13f9ba4da8ef6bfadd439b4ab60fabe0e1d930` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2016_visita1_20220224.txt | arquivo | 1 | 28034 | 2026-09-13 | 20220224 | `6a55b7f15122136c2363df4b2f73bfd076ec7a83310ea050317055c90bf82276` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2017_visita1_20220224.txt | arquivo | 1 | 28305 | 2026-09-13 | 20220224 | `088585881f0fd2612f187d7e0cdbf013f4369952575f2b93cda0e16764ed3d41` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2018_visita1_20220224.txt | arquivo | 1 | 28424 | 2026-09-13 | 20220224 | `e742051827bd4b359882aeaa736811c2c5ccf9f95e36cf6ab47a040e467cd5a2` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2019_visita1_20230811.txt | arquivo | 1 | 28661 | 2026-09-13 | 20230811 | `554ca448769254084e5ffceb6c7db7d3ff81fb11a0a2ad1b2face279876d69c0` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2022_visita1_20231129.txt | arquivo | 1 | 28198 | 2026-09-13 | 20231129 | `cd6e5f72bd36aa406928226cbcb45bafbf2551a41a4cdd4434934c9c5a3a3c87` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2023_visita1_20241220.txt | arquivo | 1 | 28196 | 2026-09-13 | 20241220 | `a1bbdc441bf1e7c3b2f4ccba33211256406ec3573043ae6b36ca1859f67605fe` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2024_visita1_20251119.txt | arquivo | 1 | 28194 | 2026-09-13 | 20251119 | `72d5f6b7ca44e4982ac928aaaebfff97a55f386e0bab2d18a6c7b90e9283d153` |  |
| pnadc_anual_visita1/_tmp/input_PNADC_2025_visita1_20260508.txt | arquivo | 1 | 27691 | 2026-09-13 | 20260508 | `ca14a8ee1f15797add7c9af5b1ce12d02dc39c70d3508672b39b82f7d8c2e260` |  |
| pnadc_anual_visita1/parquet/_resumo_extracao.csv | arquivo | 1 | 220 | 2026-09-13 |  | `6db9fc0088809196501396230cdec1099b0f2e24a375d52f67300cc02c7e8cb6` |  |
| pnadc_anual_visita1/parquet/ano=2016/ | partição parquet | 4 | 5609673 | 2026-09-13 |  | `1a3a481280cd0ba69770b7a4973cb04a9ef1b3f7833a2ea658c618ba6f322b29` |  |
| pnadc_anual_visita1/parquet/ano=2017/ | partição parquet | 4 | 5657077 | 2026-09-13 |  | `625230ed5417de988e791985fc658769ff3189b91f41d77c8a6fbe7cd765d358` |  |
| pnadc_anual_visita1/parquet/ano=2018/ | partição parquet | 4 | 5655046 | 2026-09-13 |  | `33998e9879919033772cc7e358bd695a42dd0fc26a468bfb23719ba040348cdf` |  |
| pnadc_anual_visita1/parquet/ano=2019/ | partição parquet | 4 | 5859163 | 2026-09-13 |  | `3668e9e98c9b09672cadd21233a1782897c5d85d8a9aee083b3aa595bd727f93` |  |
| pnadc_anual_visita1/parquet/ano=2022/ | partição parquet | 3 | 5146446 | 2026-09-13 |  | `78408d64fa18f2e3490b1e6e53a19a61321b0d9ca1674c06956e43603f93b135` |  |
| pnadc_anual_visita1/parquet/ano=2023/ | partição parquet | 3 | 5306223 | 2026-09-13 |  | `822a8d9cab59b5900abfba03990946f7f70494c569b8d319258657897ec3a92b` |  |
| pnadc_anual_visita1/parquet/ano=2024/ | partição parquet | 3 | 5276817 | 2026-09-13 |  | `35b7a544e58931bec296fce8c0ae468d6f248b7c865e0ca938544190c005fe67` |  |
| pnadc_anual_visita1/parquet/ano=2025/ | partição parquet | 4 | 5689762 | 2026-09-13 |  | `b43be6a4c02b636fde090a8e7be73066b1283bd3bb4b3dba2e681e1f0aa50280` |  |

### IBGE, documentação/deflatores PNADC (FTP Documentacao)

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_extraido/_tmp/Deflatores.zip | arquivo | 1 | 256656 | 2026-09-04 |  | `2052f6137db8042fef41307e4e4c9afe20c50bfaca8c8578c41b589680205d61` |  |
| pnadc_extraido/_tmp/Dicionario_e_input_20221031.zip | arquivo | 1 | 70208 | 2026-09-04 | 20221031 | `691ce2acd94e805741c71ea699888ad628a5fb5cbf1037fdf9626eba6b99cadc` |  |
| pnadc_extraido/_tmp/deflatores/Deflatores.zip | arquivo | 1 | 256656 | 2026-09-04 |  | `2052f6137db8042fef41307e4e4c9afe20c50bfaca8c8578c41b589680205d61` |  |
| pnadc_extraido/_tmp/deflatores/deflator_PNADC_2026_trimestral_040506.xls | arquivo | 1 | 953856 | 2026-09-04 |  | `06b6cd1a4b2f992cc25a98b8e10926cdddcab6e2c0f0685b1ec3d03f255e6310` |  |
| pnadc_extraido/_tmp/dicionario/dicionario_PNADC_microdados_trimestral.xls | arquivo | 1 | 354304 | 2026-09-04 |  | `3f6b46ea00fd1549b52f878e3834135b6b2ae71a09ed576c458330e522e80eda` |  |
| pnadc_extraido/_tmp/dicionario/input_PNADC_trimestral.sas | arquivo | 1 | 23028 | 2026-09-04 |  | `6d89c404138d2467ce08db087d433ab0b165d138edc85e2f16e8204a807b51ad` |  |
| pnadc_extraido/_tmp/dicionario/input_PNADC_trimestral.txt | arquivo | 1 | 23028 | 2026-09-04 |  | `6d89c404138d2467ce08db087d433ab0b165d138edc85e2f16e8204a807b51ad` |  |
| pnadc_extraido_v2/_tmp/Dicionario_e_input_20221031.zip | arquivo | 1 | 70208 | 2026-10-12 | 20221031 | `691ce2acd94e805741c71ea699888ad628a5fb5cbf1037fdf9626eba6b99cadc` |  |
| pnadc_extraido_v2/_tmp/dicionario/dicionario_PNADC_microdados_trimestral.xls | arquivo | 1 | 354304 | 2026-10-12 |  | `3f6b46ea00fd1549b52f878e3834135b6b2ae71a09ed576c458330e522e80eda` |  |
| pnadc_extraido_v2/_tmp/dicionario/input_PNADC_trimestral.sas | arquivo | 1 | 23028 | 2026-10-12 |  | `6d89c404138d2467ce08db087d433ab0b165d138edc85e2f16e8204a807b51ad` |  |
| pnadc_extraido_v2/_tmp/dicionario/input_PNADC_trimestral.txt | arquivo | 1 | 23028 | 2026-10-12 |  | `6d89c404138d2467ce08db087d433ab0b165d138edc85e2f16e8204a807b51ad` |  |

### IBGE, PNAD Contínua trimestral, microdados (FTP) — extrato v1

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_extraido/parquet/_resumo_extracao.csv | arquivo | 1 | 1714 | 2026-09-04 |  | `e91952739fd9fd7080e595d9faa4c607e844f9a2d7b79559dc7b325c8282eb60` |  |
| pnadc_extraido/parquet/ano=2012/trimestre=1/ | partição parquet | 4 | 9621626 | 2026-09-04 | PNADC_012012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) [INFERIDO: zip apagado após extração] | `e2ff9d42c6bc8a413bb7fed890f0e9fc8620048bce4255c2408c3dd551f6a47e` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip |
| pnadc_extraido/parquet/ano=2012/trimestre=2/ | partição parquet | 4 | 9639465 | 2026-09-04 | PNADC_022012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) [INFERIDO: zip apagado após extração] | `1d364ce7075c28c6b71835f99f04d60185036440bfb19cc03cc220e5fa29641e` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_022012_20250815.zip |
| pnadc_extraido/parquet/ano=2012/trimestre=3/ | partição parquet | 4 | 9532016 | 2026-09-04 | PNADC_032012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:41 GMT) [INFERIDO: zip apagado após extração] | `1bcea095b1772548186ad406b83504841d60e1fb5cc2498a675fb6f7d406c54a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_032012_20250815.zip |
| pnadc_extraido/parquet/ano=2012/trimestre=4/ | partição parquet | 4 | 9464377 | 2026-09-04 | PNADC_042012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:41 GMT) [INFERIDO: zip apagado após extração] | `ce9cd7dbada639345981b27dbef69e3fa4aa3800e6a658350f1cd84f17559c1e` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_042012_20250815.zip |
| pnadc_extraido/parquet/ano=2013/trimestre=1/ | partição parquet | 4 | 9580369 | 2026-09-04 | PNADC_012013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:50 GMT) [INFERIDO: zip apagado após extração] | `5175dfba9245408ce5e42d1b134329533fc88c67e94d508b28b0bafe185f7c21` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_012013_20250815.zip |
| pnadc_extraido/parquet/ano=2013/trimestre=2/ | partição parquet | 4 | 9725928 | 2026-09-04 | PNADC_022013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:50 GMT) [INFERIDO: zip apagado após extração] | `8a86ae1d8478a8fd617c52dda4c3ef2b8e5fa26dfc1233ef4ed3bd9d6703610d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_022013_20250815.zip |
| pnadc_extraido/parquet/ano=2013/trimestre=3/ | partição parquet | 4 | 9733965 | 2026-09-04 | PNADC_032013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:58 GMT) [INFERIDO: zip apagado após extração] | `814172af5c6c05a8f58bfdba9a8ad81664a014de5c71700f521aacf147fb7cdf` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_032013_20250815.zip |
| pnadc_extraido/parquet/ano=2013/trimestre=4/ | partição parquet | 4 | 9717557 | 2026-09-04 | PNADC_042013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:58 GMT) [INFERIDO: zip apagado após extração] | `0a7e9cd91104769d410b5b5b8324cf256c4f52c491c461baca19ad76a656bad2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_042013_20250815.zip |
| pnadc_extraido/parquet/ano=2014/trimestre=1/ | partição parquet | 4 | 9755275 | 2026-09-04 | PNADC_012014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:06 GMT) [INFERIDO: zip apagado após extração] | `c2979c7d125f773ca1acb99b5f03d7cf4e6f02b7f553e2d3843b42345114d872` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_012014_20250815.zip |
| pnadc_extraido/parquet/ano=2014/trimestre=2/ | partição parquet | 4 | 9745039 | 2026-09-04 | PNADC_022014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:06 GMT) [INFERIDO: zip apagado após extração] | `23b890a1f42dd5b9b3c43eed032db58343a3c5c6bfc2f300b71e17dfb734282f` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_022014_20250815.zip |
| pnadc_extraido/parquet/ano=2014/trimestre=3/ | partição parquet | 4 | 9838185 | 2026-09-04 | PNADC_032014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:15 GMT) [INFERIDO: zip apagado após extração] | `6006d5cefd4e79fb6d64d53897367f35086201a3bc831265ac6b23edc6721f26` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_032014_20250815.zip |
| pnadc_extraido/parquet/ano=2014/trimestre=4/ | partição parquet | 4 | 9843799 | 2026-09-04 | PNADC_042014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:15 GMT) [INFERIDO: zip apagado após extração] | `b71ddb56147e7a7b06190609a9b0b4510e44cb97b51b3722f53781d4e8be3a1f` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_042014_20250815.zip |
| pnadc_extraido/parquet/ano=2015/trimestre=1/ | partição parquet | 4 | 9817495 | 2026-09-04 | PNADC_012015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:23 GMT) [INFERIDO: zip apagado após extração] | `b08e878bc2f333677727014c59e36abcb0c68f7cae3e4daa487ffd563d5bfab4` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_012015_20250815.zip |
| pnadc_extraido/parquet/ano=2015/trimestre=2/ | partição parquet | 4 | 9821799 | 2026-09-04 | PNADC_022015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:23 GMT) [INFERIDO: zip apagado após extração] | `362c7125a21547250ddf72febccb031438dcd740da666507d6f68c4e2340462d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_022015_20250815.zip |
| pnadc_extraido/parquet/ano=2015/trimestre=3/ | partição parquet | 4 | 9797811 | 2026-09-04 | PNADC_032015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:32 GMT) [INFERIDO: zip apagado após extração] | `187c4922f01e124a293d53828b230bb3c2a30e1253557a2793587263ecb59425` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_032015_20250815.zip |
| pnadc_extraido/parquet/ano=2015/trimestre=4/ | partição parquet | 4 | 9937471 | 2026-09-04 | PNADC_042015_20251210.zip (Last-Modified Tue, 09 Dec 2025 14:15:35 GMT) [INFERIDO: zip apagado após extração] | `18c4ec5d16f37a9860a647a2bc82734fe70efbc26b10549ea0053fedb095da74` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_042015_20251210.zip |
| pnadc_extraido/parquet/ano=2016/trimestre=1/ | partição parquet | 4 | 9973945 | 2026-09-04 | PNADC_012016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:41 GMT) [INFERIDO: zip apagado após extração] | `14caa841bcb458f97dd63414f0a1375ad2e47c4e0547d0db118e7d97cb3075a1` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_012016_20250815.zip |
| pnadc_extraido/parquet/ano=2016/trimestre=2/ | partição parquet | 4 | 10025383 | 2026-09-04 | PNADC_022016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:41 GMT) [INFERIDO: zip apagado após extração] | `dd313b72ce43657dc071d41536c7643c9fdce8c2311c3e72bd7b99ddc6a0c8f1` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_022016_20250815.zip |
| pnadc_extraido/parquet/ano=2016/trimestre=3/ | partição parquet | 4 | 10016299 | 2026-09-04 | PNADC_032016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:49 GMT) [INFERIDO: zip apagado após extração] | `b36d983d1ef5712f73f9686dd041a2aa204f551e26b5f73cd5d914191fa8ff36` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_032016_20250815.zip |
| pnadc_extraido/parquet/ano=2016/trimestre=4/ | partição parquet | 4 | 9966033 | 2026-09-04 | PNADC_042016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:49 GMT) [INFERIDO: zip apagado após extração] | `5edc6bfe4dcbcddd0cd7a2d0165ca604da57c89ff93a9538d723aa5b041bd92d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_042016_20250815.zip |
| pnadc_extraido/parquet/ano=2017/trimestre=1/ | partição parquet | 4 | 10012670 | 2026-09-04 | PNADC_012017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:58 GMT) [INFERIDO: zip apagado após extração] | `f086f8f63f225b45a59b346bc253385a06dcd4fc0b66bd41d6cc3de42c5435bf` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_012017_20250815.zip |
| pnadc_extraido/parquet/ano=2017/trimestre=2/ | partição parquet | 4 | 9994665 | 2026-09-04 | PNADC_022017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:58 GMT) [INFERIDO: zip apagado após extração] | `166d4285d981745eb7771ed2e03da9fc251bb4bd6d6f5c202fdbf46a309b230f` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_022017_20250815.zip |
| pnadc_extraido/parquet/ano=2017/trimestre=3/ | partição parquet | 4 | 9960491 | 2026-09-04 | PNADC_032017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:07 GMT) [INFERIDO: zip apagado após extração] | `64e00c7bf9df122a47e02d897753f26262c605272becef17b4241721fa8f43f1` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_032017_20250815.zip |
| pnadc_extraido/parquet/ano=2017/trimestre=4/ | partição parquet | 4 | 9914016 | 2026-09-04 | PNADC_042017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:07 GMT) [INFERIDO: zip apagado após extração] | `c5c9b413d6122c881ac3c6032da0a4965f6076543370ecd9360b9fae480eecc4` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_042017_20250815.zip |
| pnadc_extraido/parquet/ano=2018/trimestre=1/ | partição parquet | 4 | 9849666 | 2026-09-04 | PNADC_012018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:16 GMT) [INFERIDO: zip apagado após extração] | `b9a5176682e100e8dcf9f434575412a5381b632f8170481878c2e72beaa580f2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_012018_20250815.zip |
| pnadc_extraido/parquet/ano=2018/trimestre=2/ | partição parquet | 4 | 9819386 | 2026-09-04 | PNADC_022018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:16 GMT) [INFERIDO: zip apagado após extração] | `10097d738a15463bdcb4d1cd0a009f9c201eb86ddf075f7c24dce7244391be38` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_022018_20250815.zip |
| pnadc_extraido/parquet/ano=2018/trimestre=3/ | partição parquet | 4 | 9891225 | 2026-09-04 | PNADC_032018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:24 GMT) [INFERIDO: zip apagado após extração] | `00a1fa4137cd1489f4a7eec3365f48f10eabdfbcb9e4014136b8a32092912413` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_032018_20250815.zip |
| pnadc_extraido/parquet/ano=2018/trimestre=4/ | partição parquet | 4 | 9823071 | 2026-09-04 | PNADC_042018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:24 GMT) [INFERIDO: zip apagado após extração] | `e7e8387f2869c992f4b584882457fcac78b39eb8817949f398a1f9466c536fac` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_042018_20250815.zip |
| pnadc_extraido/parquet/ano=2019/trimestre=1/ | partição parquet | 4 | 9785089 | 2026-09-04 | PNADC_012019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:33 GMT) [INFERIDO: zip apagado após extração] | `41af20ecf32b06d9970bd94525db01da5240d00a89682020333e8b27fceadb5a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_012019_20250815.zip |
| pnadc_extraido/parquet/ano=2019/trimestre=2/ | partição parquet | 4 | 9768874 | 2026-09-04 | PNADC_022019_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:33:36 GMT) [INFERIDO: zip apagado após extração] | `e71f27b6779018e723c86c7eb2f660c455a8dad34e2d8302b9cb8b74e89fc294` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_022019_20260324.zip |
| pnadc_extraido/parquet/ano=2019/trimestre=3/ | partição parquet | 4 | 9775233 | 2026-09-04 | PNADC_032019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) [INFERIDO: zip apagado após extração] | `4415fe8b2e3395776841dcb75dec44627353769132c26ac32be84a95cf784320` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_032019_20250815.zip |
| pnadc_extraido/parquet/ano=2019/trimestre=4/ | partição parquet | 4 | 9666698 | 2026-09-04 | PNADC_042019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) [INFERIDO: zip apagado após extração] | `57a9e9b4ce54fadde587132dce9e875dabbdc0fb3366df03dca701d77c683697` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_042019_20250815.zip |
| pnadc_extraido/parquet/ano=2020/trimestre=1/ | partição parquet | 4 | 8738846 | 2026-09-04 | PNADC_012020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:49 GMT) [INFERIDO: zip apagado após extração] | `4de95a08539e98f7b5630484824fe2b929aeb02306e46b6fd3506be783af4396` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_012020_20250815.zip |
| pnadc_extraido/parquet/ano=2020/trimestre=2/ | partição parquet | 3 | 6566369 | 2026-09-04 | PNADC_022020_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:28:02 GMT) [INFERIDO: zip apagado após extração] | `25288b6c4a5683e6a7e6f6533439690e79c850739f21ccca2420b9daed85d2ea` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_022020_20260324.zip |
| pnadc_extraido/parquet/ano=2020/trimestre=3/ | partição parquet | 3 | 6511509 | 2026-09-04 | PNADC_032020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:53 GMT) [INFERIDO: zip apagado após extração] | `a094726446468805df0e1dcb2293174a2ae858eb15a8fa50381f33779433b639` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_032020_20250815.zip |
| pnadc_extraido/parquet/ano=2020/trimestre=4/ | partição parquet | 3 | 6033550 | 2026-09-04 | PNADC_042020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:54 GMT) [INFERIDO: zip apagado após extração] | `994d265a62389991967ba0d9124bb179af9485435a6446ef03f6529b3d2b5000` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_042020_20250815.zip |
| pnadc_extraido/parquet/ano=2021/trimestre=1/ | partição parquet | 3 | 5781251 | 2026-09-04 | PNADC_012021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:59 GMT) [INFERIDO: zip apagado após extração] | `9169a96c4a8b583a4c84c6fc493bc4b67a533b5f404a0f0be9249595e875cfff` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_012021_20250815.zip |
| pnadc_extraido/parquet/ano=2021/trimestre=2/ | partição parquet | 3 | 6393611 | 2026-09-04 | PNADC_022021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:00 GMT) [INFERIDO: zip apagado após extração] | `2edbc2c6ec09d83c1b7b9ef776acf65377660c01b64d17a2d75624ec901b53ea` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_022021_20250815.zip |
| pnadc_extraido/parquet/ano=2021/trimestre=3/ | partição parquet | 4 | 7792876 | 2026-09-04 | PNADC_032021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:06 GMT) [INFERIDO: zip apagado após extração] | `dbbca2cbb4c47f499da881584bce92f0d4fd0434a68d91cf6709045484b618fd` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_032021_20250815.zip |
| pnadc_extraido/parquet/ano=2021/trimestre=4/ | partição parquet | 4 | 8290039 | 2026-09-04 | PNADC_042021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:07 GMT) [INFERIDO: zip apagado após extração] | `83122082f00a1c3d6c0441f1c152dd114bafcdee6c99f3080a5e0a18ccdfca4d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_042021_20250815.zip |
| pnadc_extraido/parquet/ano=2022/trimestre=1/ | partição parquet | 4 | 8515498 | 2026-09-04 | PNADC_012022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:13 GMT) [INFERIDO: zip apagado após extração] | `e42f1cbbfdad92b79ee954e8497d76f76217b861b66a5613cf099195c140339d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_012022_20250815.zip |
| pnadc_extraido/parquet/ano=2022/trimestre=2/ | partição parquet | 4 | 8737971 | 2026-09-04 | PNADC_022022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:14 GMT) [INFERIDO: zip apagado após extração] | `3fe23e6cd4594f4b32692b3fa61aec80b75323656349d2a6296902356990489a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_022022_20250815.zip |
| pnadc_extraido/parquet/ano=2022/trimestre=3/ | partição parquet | 4 | 8859535 | 2026-09-04 | PNADC_032022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:23 GMT) [INFERIDO: zip apagado após extração] | `73a5bcaf743cbfd68a95d46181536a0cc308ca9cf97bf1b0d83ea0388288a93c` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_032022_20250815.zip |
| pnadc_extraido/parquet/ano=2022/trimestre=4/ | partição parquet | 4 | 8668370 | 2026-09-04 | PNADC_042022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:23 GMT) [INFERIDO: zip apagado após extração] | `572835d6c1dbf9aa65ec8ce62dabed50eb5594848dc4296a58735a20aa1cfcd9` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_042022_20250815.zip |
| pnadc_extraido/parquet/ano=2023/trimestre=1/ | partição parquet | 4 | 8581135 | 2026-09-04 | PNADC_012023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:33 GMT) [INFERIDO: zip apagado após extração] | `5ac76bf0930240deeb55f1fea44bfb1596a2f57b0bc63d4652f43800e9a1f404` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_012023_20250815.zip |
| pnadc_extraido/parquet/ano=2023/trimestre=2/ | partição parquet | 4 | 8656250 | 2026-09-04 | PNADC_022023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:33 GMT) [INFERIDO: zip apagado após extração] | `86a0406fe278b03a06d4b0b56ed61bd4b2f3a32ea6a0f940937420f284f88f22` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_022023_20250815.zip |
| pnadc_extraido/parquet/ano=2023/trimestre=3/ | partição parquet | 4 | 8783195 | 2026-09-04 | PNADC_032023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:41 GMT) [INFERIDO: zip apagado após extração] | `1c026d2b386ad1221a206c136b9ec6b67decf82c4a63363f7dc9fb257f58ece8` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_032023_20250815.zip |
| pnadc_extraido/parquet/ano=2023/trimestre=4/ | partição parquet | 4 | 8671218 | 2026-09-04 | PNADC_042023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:41 GMT) [INFERIDO: zip apagado após extração] | `6b0833397efe17243e5fc8dd881ee419d15963941b38141277bfcc4383846c61` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_042023_20250815.zip |
| pnadc_extraido/parquet/ano=2024/trimestre=1/ | partição parquet | 4 | 8799725 | 2026-09-04 | PNADC_012024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:49 GMT) [INFERIDO: zip apagado após extração] | `490f89289554a5a4b236b001f3442d500414768d8aced0ca21c9bd2b53155188` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_012024_20250815.zip |
| pnadc_extraido/parquet/ano=2024/trimestre=2/ | partição parquet | 4 | 8791234 | 2026-09-04 | PNADC_022024_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:24:29 GMT) [INFERIDO: zip apagado após extração] | `ce5928f4d94c8fb9121bd818b1b13b30f88d781921851704dad58be8c887da86` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_022024_20260324.zip |
| pnadc_extraido/parquet/ano=2024/trimestre=3/ | partição parquet | 4 | 8865822 | 2026-09-04 | PNADC_032024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:58 GMT) [INFERIDO: zip apagado após extração] | `390336749e2a67b80a4823cf584ad100be800c2c2d42ca65e05e121232661997` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_032024_20250815.zip |
| pnadc_extraido/parquet/ano=2024/trimestre=4/ | partição parquet | 4 | 8679696 | 2026-09-04 | PNADC_042024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:58 GMT) [INFERIDO: zip apagado após extração] | `3232112be2e370616b96aef0cbdcea1ad1eb8244fa7120a2728b644d744516f8` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_042024_20250815.zip |
| pnadc_extraido/parquet/ano=2025/trimestre=1/ | partição parquet | 4 | 8724605 | 2026-09-04 | PNADC_012025.zip (Last-Modified Fri, 15 Aug 2025 13:24:06 GMT) [INFERIDO: zip apagado após extração] | `68e482a136af0545b03c25abf62316f420532a62dd50db1a5e8f8f7da62a852c` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_012025.zip |
| pnadc_extraido/parquet/ano=2025/trimestre=2/ | partição parquet | 4 | 8776475 | 2026-09-04 | PNADC_022025.zip (Last-Modified Mon, 25 Aug 2025 12:00:07 GMT) [INFERIDO: zip apagado após extração] | `64854d9eb4e08219538e18bf653de413bc51a399489f8b2fa371c544d85c2ca9` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_022025.zip |
| pnadc_extraido/parquet/ano=2025/trimestre=3/ | partição parquet | 4 | 9047363 | 2026-09-04 | PNADC_032025.zip (Last-Modified Mon, 17 Nov 2025 12:00:14 GMT) [INFERIDO: zip apagado após extração] | `15138ad097fe3d5584052c7aef50392ed028719db4ed5b5dc58d8bc8df67e02e` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_032025.zip |
| pnadc_extraido/parquet/ano=2025/trimestre=4/ | partição parquet | 4 | 9203899 | 2026-09-04 | PNADC_042025.zip (Last-Modified Thu, 26 Feb 2026 12:00:14 GMT) [INFERIDO: zip apagado após extração] | `a14db97f02c5d40e5e5e6a6fc5e48e78efc9c97a76118d945c31d38eaea82ffc` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_042025.zip |
| pnadc_extraido/parquet/ano=2026/trimestre=1/ | partição parquet | 4 | 9439456 | 2026-09-04 | PNADC_012026.zip (Last-Modified Fri, 24 Apr 2026 11:33:57 GMT) [INFERIDO: zip apagado após extração] | `f3bc732574445cac082da662fd3954b21a791cbdfe5d71a07af0ba13f64681e3` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_012026.zip |
| pnadc_extraido/parquet/ano=2026/trimestre=2/ | partição parquet | 4 | 9638769 | 2026-09-04 | PNADC_022026.zip (Last-Modified Fri, 14 Aug 2026 12:00:10 GMT) [INFERIDO: zip apagado após extração] | `c6c15377c2c8e527d360565de16afce1c5523e4963e467a2a9375a3038155f91` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip |

### IBGE, PNAD Contínua trimestral, microdados (FTP) — extrato v2

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_extraido_v2/parquet/_resumo_extracao.csv | arquivo | 1 | 1714 | 2026-10-13 |  | `e91952739fd9fd7080e595d9faa4c607e844f9a2d7b79559dc7b325c8282eb60` |  |
| pnadc_extraido_v2/parquet/ano=2012/trimestre=1/ | partição parquet | 4 | 15814076 | 2026-10-12 | PNADC_012012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) [INFERIDO: zip apagado após extração] | `9d46901f904ed924935d9b0acae8551f6863b7e97f916bc7ad695adf3e228742` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2012/trimestre=2/ | partição parquet | 4 | 15859406 | 2026-10-12 | PNADC_022012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) [INFERIDO: zip apagado após extração] | `518cabe8abb601a71e66b3341bd9e5acc2176f4d6af45d816a6d5ffd2a46316c` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_022012_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2012/trimestre=3/ | partição parquet | 4 | 15700147 | 2026-10-12 | PNADC_032012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:41 GMT) [INFERIDO: zip apagado após extração] | `16a9136f218ba16c0f2aa9745cfebaf8333a486f30c8cc317756620d96e0c17a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_032012_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2012/trimestre=4/ | partição parquet | 4 | 15570247 | 2026-10-12 | PNADC_042012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:41 GMT) [INFERIDO: zip apagado após extração] | `b39eeaad2713779d06839ddb756ec33ba953582b445c30ac102d39d4ec028122` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_042012_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2013/trimestre=1/ | partição parquet | 4 | 15818793 | 2026-10-12 | PNADC_012013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:50 GMT) [INFERIDO: zip apagado após extração] | `0f334d8e8f6386a7790b5bc59ff09a26471a120be7e0caabdabe1662195bdb2a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_012013_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2013/trimestre=2/ | partição parquet | 4 | 16048568 | 2026-10-13 | PNADC_022013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:50 GMT) [INFERIDO: zip apagado após extração] | `570aaa4b8eb7beb5755bcb91eefe65475590c00aa269de0f79de35618514f3af` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_022013_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2013/trimestre=3/ | partição parquet | 4 | 16041955 | 2026-10-13 | PNADC_032013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:58 GMT) [INFERIDO: zip apagado após extração] | `3a8bdd2ffcd29a872fb3f399a5ba41dba94e1c24000e7e6a5cc2a5844c837e26` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_032013_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2013/trimestre=4/ | partição parquet | 4 | 16030306 | 2026-10-13 | PNADC_042013_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:58 GMT) [INFERIDO: zip apagado após extração] | `cb099739233a2b637cbf429f2fcc78b5fb358386fdfe06a362b61ddc5adb82c9` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2013/PNADC_042013_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2014/trimestre=1/ | partição parquet | 4 | 16087612 | 2026-10-13 | PNADC_012014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:06 GMT) [INFERIDO: zip apagado após extração] | `68a7d3faa59e855506898874a1484bcd42a4ab37ffda0c23f1a22c7d8ba02649` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_012014_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2014/trimestre=2/ | partição parquet | 4 | 16068275 | 2026-10-13 | PNADC_022014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:06 GMT) [INFERIDO: zip apagado após extração] | `a1b9e8ecc542dfe6eaae578f62cc8d8fc9a9dd84820c6275a1712af31aa43406` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_022014_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2014/trimestre=3/ | partição parquet | 4 | 16209541 | 2026-10-13 | PNADC_032014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:15 GMT) [INFERIDO: zip apagado após extração] | `e7747b87331652c18746fba0d8414523f19ce38175e5883882a376a830dd01a0` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_032014_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2014/trimestre=4/ | partição parquet | 4 | 16206608 | 2026-10-13 | PNADC_042014_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:15 GMT) [INFERIDO: zip apagado após extração] | `3a15388462f78897ee933b8f3efc2a0a08773b7495f09dc3a0e73c7c3776b479` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2014/PNADC_042014_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2015/trimestre=1/ | partição parquet | 4 | 16141512 | 2026-10-13 | PNADC_012015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:23 GMT) [INFERIDO: zip apagado após extração] | `88d580c393e93f4579c45ccbaad42bb428394d9ba6a55252f15d06f45fd38931` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_012015_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2015/trimestre=2/ | partição parquet | 4 | 16161598 | 2026-10-13 | PNADC_022015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:23 GMT) [INFERIDO: zip apagado após extração] | `c420c5888eb19c3ba37f2db084f5a95927f27aae72c076dcbb150c40b04bf417` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_022015_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2015/trimestre=3/ | partição parquet | 4 | 16124799 | 2026-10-13 | PNADC_032015_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:32 GMT) [INFERIDO: zip apagado após extração] | `6366a6e3b6447a5c06345f1a22079fd4d01de9583b2175ad472fd349361b7dac` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_032015_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2015/trimestre=4/ | partição parquet | 4 | 15737058 | 2026-10-13 | PNADC_042015_20251210.zip (Last-Modified Tue, 09 Dec 2025 14:15:35 GMT) [INFERIDO: zip apagado após extração] | `c2fcdd257c9d62095ade6cbbbd8b75b49193d1256d205b0ddcea412a0a53e76a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2015/PNADC_042015_20251210.zip |
| pnadc_extraido_v2/parquet/ano=2016/trimestre=1/ | partição parquet | 4 | 15782111 | 2026-10-13 | PNADC_012016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:41 GMT) [INFERIDO: zip apagado após extração] | `2be99f30253b245c797672387cb6038355400fa9b4f0861113fd6815880c08e5` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_012016_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2016/trimestre=2/ | partição parquet | 4 | 15865864 | 2026-10-13 | PNADC_022016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:41 GMT) [INFERIDO: zip apagado após extração] | `91a4ba63eef3b73c896fec370e178a9779ccf588bf707839eb252bfedb161b7c` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_022016_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2016/trimestre=3/ | partição parquet | 4 | 15842609 | 2026-10-13 | PNADC_032016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:49 GMT) [INFERIDO: zip apagado após extração] | `e4a13de17741248ba22505a2a9c813d18a4cf94c8f8d93af2520f08164912725` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_032016_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2016/trimestre=4/ | partição parquet | 4 | 15779160 | 2026-10-13 | PNADC_042016_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:49 GMT) [INFERIDO: zip apagado após extração] | `39b4bec184908fdaaa602513c87ac34d355eb792e9f22848016568562ef56680` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2016/PNADC_042016_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2017/trimestre=1/ | partição parquet | 4 | 15831970 | 2026-10-13 | PNADC_012017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:58 GMT) [INFERIDO: zip apagado após extração] | `5b1d1716cae258890b3bae5d9a4299beb95674e8817ec29beaa40b3a83a6f2a2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_012017_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2017/trimestre=2/ | partição parquet | 4 | 15803019 | 2026-10-13 | PNADC_022017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:21:58 GMT) [INFERIDO: zip apagado após extração] | `57b10b841ef4c76357f6e2f0550abfcf34a270f759453fe8b2b84c382c6f9231` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_022017_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2017/trimestre=3/ | partição parquet | 4 | 15746215 | 2026-10-13 | PNADC_032017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:07 GMT) [INFERIDO: zip apagado após extração] | `11be32eac71047dad567b30238a182c92bf67dd2b4192ad58b51c25d7133180e` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_032017_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2017/trimestre=4/ | partição parquet | 4 | 15642816 | 2026-10-13 | PNADC_042017_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:07 GMT) [INFERIDO: zip apagado após extração] | `0d2cfa85e273f51184c6afabef7b100cd2b388e262fd963f5b466ce081939122` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2017/PNADC_042017_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2018/trimestre=1/ | partição parquet | 4 | 15484833 | 2026-10-13 | PNADC_012018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:16 GMT) [INFERIDO: zip apagado após extração] | `c85a47e8aa69f02c88ba316fc6b8bc4ea7d38c5e845cec9d795e95fc15b1a584` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_012018_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2018/trimestre=2/ | partição parquet | 4 | 15426319 | 2026-10-13 | PNADC_022018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:16 GMT) [INFERIDO: zip apagado após extração] | `c5a911f783b487d4a8e9200784598cc7d7e807e8861edad0041511a42020754b` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_022018_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2018/trimestre=3/ | partição parquet | 4 | 15543291 | 2026-10-13 | PNADC_032018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:24 GMT) [INFERIDO: zip apagado após extração] | `edf1ed7ee5ee8596ad977571fd99aa302305b4caba7b312763750ead5bdd1e1d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_032018_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2018/trimestre=4/ | partição parquet | 4 | 15436240 | 2026-10-13 | PNADC_042018_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:24 GMT) [INFERIDO: zip apagado após extração] | `f764d7a8e233034bea3e06835d98747935ce39afe62ee1aa0967d4a358fc57a3` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2018/PNADC_042018_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2019/trimestre=1/ | partição parquet | 4 | 15365732 | 2026-10-13 | PNADC_012019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:33 GMT) [INFERIDO: zip apagado após extração] | `21c8cefbe78b01ae98afeaf6678d548d8fc725dc5b419489a200f80246c49b0b` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_012019_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2019/trimestre=2/ | partição parquet | 4 | 15354679 | 2026-10-13 | PNADC_022019_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:33:36 GMT) [INFERIDO: zip apagado após extração] | `369664d611e58379bb5b76d8249c2d9bc58276003ec1a20a91ea3001ce8ef8c0` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_022019_20260324.zip |
| pnadc_extraido_v2/parquet/ano=2019/trimestre=3/ | partição parquet | 4 | 15335874 | 2026-10-13 | PNADC_032019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) [INFERIDO: zip apagado após extração] | `36e3864756ac3cbeb2b76609d71ef7722555f66570620ac26795a640a128f42b` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_032019_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2019/trimestre=4/ | partição parquet | 4 | 15159719 | 2026-10-13 | PNADC_042019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) [INFERIDO: zip apagado após extração] | `499e287db2ebf092de3812b34bc05769a9941d2c05ef107c36d6a2bd7269bab8` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_042019_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2020/trimestre=1/ | partição parquet | 4 | 13682894 | 2026-10-13 | PNADC_012020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:49 GMT) [INFERIDO: zip apagado após extração] | `ed1710a55179169218d8bb84c265a6ba036c080cd3c7e5fadde9e31b9be344b5` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_012020_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2020/trimestre=2/ | partição parquet | 3 | 10301063 | 2026-10-13 | PNADC_022020_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:28:02 GMT) [INFERIDO: zip apagado após extração] | `b782db58fe0b605e263986f7cdb3a83f6982d5e38ef57087486f584dd8e0e344` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_022020_20260324.zip |
| pnadc_extraido_v2/parquet/ano=2020/trimestre=3/ | partição parquet | 3 | 10229543 | 2026-10-13 | PNADC_032020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:53 GMT) [INFERIDO: zip apagado após extração] | `78e3800de5f4bdce4d49c6041cc2277bdf6e364c08ef6ad5fc4b27bace5768a4` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_032020_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2020/trimestre=4/ | partição parquet | 3 | 9444954 | 2026-10-13 | PNADC_042020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:54 GMT) [INFERIDO: zip apagado após extração] | `854d730bcf7490184a66c52e178659693117cba33e8238390c6a24e1ebcfd218` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_042020_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2021/trimestre=1/ | partição parquet | 3 | 9040362 | 2026-10-13 | PNADC_012021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:59 GMT) [INFERIDO: zip apagado após extração] | `02305c256a29aef759da36b3dd65edcddb5299e4ccb66fb7e0bf1f726f209c72` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_012021_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2021/trimestre=2/ | partição parquet | 3 | 10019032 | 2026-10-13 | PNADC_022021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:00 GMT) [INFERIDO: zip apagado após extração] | `2f3ab929bd1e367d050400df8a5966fed4ade8b51bf46126118ed48c4d218456` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_022021_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2021/trimestre=3/ | partição parquet | 4 | 12227749 | 2026-10-13 | PNADC_032021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:06 GMT) [INFERIDO: zip apagado após extração] | `1eb53c9ee01cdfde9525d98778eebc2792c0bcd4f9fb84055abe5e0668dfeb50` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_032021_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2021/trimestre=4/ | partição parquet | 4 | 13014746 | 2026-10-13 | PNADC_042021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:07 GMT) [INFERIDO: zip apagado após extração] | `1653405f482c335ad109734722dc8bd6d3d105cd5d64e8a15cdba9c5977cc9a8` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_042021_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2022/trimestre=1/ | partição parquet | 4 | 13357025 | 2026-10-13 | PNADC_012022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:13 GMT) [INFERIDO: zip apagado após extração] | `b4afa1b98f800def36a8d0b612e512a97cca7094c0fb29bf72246f01d1a020e2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_012022_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2022/trimestre=2/ | partição parquet | 4 | 13676345 | 2026-10-13 | PNADC_022022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:14 GMT) [INFERIDO: zip apagado após extração] | `5b7ebda90b650fe7f17057d228701938685982eaff5a881aa2eae183517f7bcf` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_022022_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2022/trimestre=3/ | partição parquet | 4 | 13864047 | 2026-10-13 | PNADC_032022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:23 GMT) [INFERIDO: zip apagado após extração] | `7b0bc919f4f213e0ef9b5655472d6154de58931024a0f6fbe34b9d444cc8946d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_032022_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2022/trimestre=4/ | partição parquet | 4 | 13573221 | 2026-10-13 | PNADC_042022_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:23 GMT) [INFERIDO: zip apagado após extração] | `f36a72d06d4b21f438b05af9596e71706137526baecb39a92beb78c814895f94` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2022/PNADC_042022_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2023/trimestre=1/ | partição parquet | 4 | 13420912 | 2026-10-13 | PNADC_012023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:33 GMT) [INFERIDO: zip apagado após extração] | `c52674803c7e5686edb4b28a0dc439b7e53eb7500f8fde368362d625f1eeec51` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_012023_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2023/trimestre=2/ | partição parquet | 4 | 13510231 | 2026-10-13 | PNADC_022023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:33 GMT) [INFERIDO: zip apagado após extração] | `3bd1456603f67e3aa31a94b629c350fc047fe53470acd6df648ef8cb88e84fc7` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_022023_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2023/trimestre=3/ | partição parquet | 4 | 13700103 | 2026-10-13 | PNADC_032023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:41 GMT) [INFERIDO: zip apagado após extração] | `18f49f7dfed48c98402bb04c8dad545d6748bfd3f56a1825a263a23f9c2b1789` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_032023_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2023/trimestre=4/ | partição parquet | 4 | 13530882 | 2026-10-13 | PNADC_042023_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:41 GMT) [INFERIDO: zip apagado após extração] | `602f34de274444f6529fa92a5b7433add09bb7f2078c1b8326190da302d70172` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2023/PNADC_042023_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2024/trimestre=1/ | partição parquet | 4 | 13716542 | 2026-10-13 | PNADC_012024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:49 GMT) [INFERIDO: zip apagado após extração] | `73694a19038cc1065d79cd5ea87b389ecbb91d159225ac4b8c3a46f0dc8fe692` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_012024_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2024/trimestre=2/ | partição parquet | 4 | 13710182 | 2026-10-13 | PNADC_022024_20260324.zip (Last-Modified Mon, 23 Mar 2026 12:24:29 GMT) [INFERIDO: zip apagado após extração] | `9df1adcbd9a461baea106e8d1d0616b260ac3875bdc778468522d1557bceb6c9` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_022024_20260324.zip |
| pnadc_extraido_v2/parquet/ano=2024/trimestre=3/ | partição parquet | 4 | 13797369 | 2026-10-13 | PNADC_032024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:58 GMT) [INFERIDO: zip apagado após extração] | `6883820148888237b3e4411a18b3db277df61b5ccd5a7dfa1cbd790e7434c917` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_032024_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2024/trimestre=4/ | partição parquet | 4 | 13511445 | 2026-10-13 | PNADC_042024_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:58 GMT) [INFERIDO: zip apagado após extração] | `556c87946492ee485ac04500b9b15d23f3ee731637aa7cb3364863b90b8034a2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2024/PNADC_042024_20250815.zip |
| pnadc_extraido_v2/parquet/ano=2025/trimestre=1/ | partição parquet | 4 | 13570553 | 2026-10-13 | PNADC_012025.zip (Last-Modified Fri, 15 Aug 2025 13:24:06 GMT) [INFERIDO: zip apagado após extração] | `e7e025989c94bb2b27569656696ae8a3b5ab352ee119f6f49adb6a2058481eec` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_012025.zip |
| pnadc_extraido_v2/parquet/ano=2025/trimestre=2/ | partição parquet | 4 | 13666810 | 2026-10-13 | PNADC_022025.zip (Last-Modified Mon, 25 Aug 2025 12:00:07 GMT) [INFERIDO: zip apagado após extração] | `946934f96697164a59d804b296439f580a3745fe4ce34c0d8081da68f2baa751` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_022025.zip |
| pnadc_extraido_v2/parquet/ano=2025/trimestre=3/ | partição parquet | 4 | 14101145 | 2026-10-13 | PNADC_032025.zip (Last-Modified Mon, 17 Nov 2025 12:00:14 GMT) [INFERIDO: zip apagado após extração] | `5684f0c0e03eb73e32020e7617901b8f13229f31767e76da193362bb7048940d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_032025.zip |
| pnadc_extraido_v2/parquet/ano=2025/trimestre=4/ | partição parquet | 4 | 14345986 | 2026-10-13 | PNADC_042025.zip (Last-Modified Thu, 26 Feb 2026 12:00:14 GMT) [INFERIDO: zip apagado após extração] | `138f81bd5eee78be8f559f4dd4abc3f2404af5dbba56dbd847a9b6ea0d90b9ed` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_042025.zip |
| pnadc_extraido_v2/parquet/ano=2026/trimestre=1/ | partição parquet | 4 | 14700878 | 2026-10-13 | PNADC_012026.zip (Last-Modified Fri, 24 Apr 2026 11:33:57 GMT) [INFERIDO: zip apagado após extração] | `fed4886f6d0fc9def069c38ce36fecf4ff805e4e6a3866b0717d723a3b1c5ae4` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_012026.zip |
| pnadc_extraido_v2/parquet/ano=2026/trimestre=2/ | partição parquet | 4 | 15027032 | 2026-10-13 | PNADC_022026.zip (Last-Modified Fri, 14 Aug 2026 12:00:10 GMT) [INFERIDO: zip apagado após extração] | `abe1f49522046551dc2fb0f936e63b9cdbbdf76d26d929d801a43ab77707f6ac` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip |

### Derivado local (pares H4.2) da PNAD Contínua trimestral — não é dado baixado

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_pares_h42/ | partição parquet | 58 | 116585734 | 2026-10-20 |  | `50bcd409b78799d1e68f64b81d8e4e1397a1340972b1207f0150e13cf4476f43` |  |

## Fase 1 do Rumo ao 8 (01/11/2026, tarefa 1.1) — pesos replicados

Zips baixados para extrair V1028001–V1028200 e apagados após a extração (SHA-256 do zip também em `_fonte.json` da partição). Gerado por `src/auditoria/r8_replicados.py extrair`; hash de partição pelo mesmo método do inventário acima.

| Arquivo | URL | Data | Bytes | SHA-256 |
|---|---|---|---|---|
| PNADC_012012_20250815.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip | 2026-11-01 | 216651311 | `1982a8a7754e4ac172084b485feb5925770cd712cc119541899845a598c48288` |
| PNADC_042019_20250815.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_042019_20250815.zip | 2026-11-01 | 225919942 | `d36039e9b46f82ab86c8070c9ae09de0e20b2af479eb1713a504e4325e5ee547` |
| PNADC_022026.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip | 2026-11-01 | 233417777 | `53f813034dc6d18268e8962716a05a1b374e3f23fc2f596fafc7146cf3bb0b0a` |

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_extraido_v2/pesos_replicados/ano=2012/trimestre=1/ | partição parquet | 5 | 275708428 | 2026-11-01 | PNADC_012012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) | `a80c28435925871ecd82f20396343f57ef0f26beb33579362c1274d12ee1eb75` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip |
| pnadc_extraido_v2/pesos_replicados/ano=2019/trimestre=4/ | partição parquet | 5 | 282550474 | 2026-11-01 | PNADC_042019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) | `e561fd999e9e8a35d0ccbabfdbb1c85f38495c9d2a3739ca98debf7644124b1a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_042019_20250815.zip |
| pnadc_extraido_v2/pesos_replicados/ano=2026/trimestre=2/ | partição parquet | 5 | 285564563 | 2026-11-01 | PNADC_022026.zip (Last-Modified Fri, 14 Aug 2026 12:00:10 GMT) | `204870bd99de2925b2510fb7917901658ae6d5c067bc0f5013abd4d6dfa97906` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip |

**Fase 5 (19/11/2026, EF1, Desvio 41 (b))** — replicados de 2025T2 para a verificação do EP do EF1, mesmo extrator e mesmo método de hash de partição (conferido: reproduz o hash de 2026T2 acima).

| Arquivo | URL | Data | Bytes | SHA-256 |
|---|---|---|---|---|
| PNADC_022025.zip | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_022025.zip | 2026-11-19 | 214254416 | `f6edbe24a17ad7b126a5dbb4377b673b016ab8dfbd7f40135ec0f962daaa0fba` |

| Item | Tipo | Arquivos | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|---|---|
| pnadc_extraido_v2/pesos_replicados/ano=2025/trimestre=2/ | partição parquet | 5 | 260506724 | 2026-11-19 | PNADC_022025.zip (Last-Modified Mon, 25 Aug 2025 12:00:07 GMT) | `073a68b6db55e28cecbcfc5b781067e90d2538842b0b1e54ce219a6a57ad74a2` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2025/PNADC_022025.zip |

## Fase 2 do Rumo ao 8 (08/11/2026, ficha R8.2.1) — variáveis V4033*
Zips baixados para extrair V4033, V40331, V403311, V403312, V40332, V403321, V403322 e V40333 e apagados após a extração. O SHA-256 abaixo é o do zip (também em `_fonte.json`). Gerado por `src/auditoria/r8_f2_v4033.py`. Derivados locais, sem download novo: `pnadc_pares_r824/` (`r8_f2_painel.py`) e `externos/parquet/censo2022_r829/` (`r8_f2_indigena.py`, a partir dos zips do Censo já registrados).

| Item | Tipo | Bytes do zip | Data local | Versão | SHA-256 do zip | URL |
|---|---|---|---|---|---|---|
| pnadc_extraido_v2/rendimento_compl/ano=2012/trimestre=1/ | partição parquet | 216651311 | 2026-11-08 | PNADC_012012_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:20:34 GMT) | `1982a8a7754e4ac172084b485feb5925770cd712cc119541899845a598c48288` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2012/PNADC_012012_20250815.zip |
| pnadc_extraido_v2/rendimento_compl/ano=2019/trimestre=4/ | partição parquet | 225919942 | 2026-11-08 | PNADC_042019_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:41 GMT) | `d36039e9b46f82ab86c8070c9ae09de0e20b2af479eb1713a504e4325e5ee547` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2019/PNADC_042019_20250815.zip |
| pnadc_extraido_v2/rendimento_compl/ano=2020/trimestre=3/ | partição parquet | 155649822 | 2026-11-08 | PNADC_032020_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:22:53 GMT) | `a29076899ec7068ac37dcb646d2e3cd5a531f2d28993485328d4786dbcaf05f5` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2020/PNADC_032020_20250815.zip |
| pnadc_extraido_v2/rendimento_compl/ano=2021/trimestre=4/ | partição parquet | 196239264 | 2026-11-08 | PNADC_042021_20250815.zip (Last-Modified Fri, 15 Aug 2025 13:23:07 GMT) | `73d047eb54f6b94d98ad531bdb278a98e34b75e4234b3c08c65025d338de1a16` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2021/PNADC_042021_20250815.zip |
| pnadc_extraido_v2/rendimento_compl/ano=2026/trimestre=2/ | partição parquet | 233417777 | 2026-11-08 | PNADC_022026.zip (Last-Modified Fri, 14 Aug 2026 12:00:10 GMT) | `53f813034dc6d18268e8962716a05a1b374e3f23fc2f596fafc7146cf3bb0b0a` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/2026/PNADC_022026.zip |

## Fase 4 do Rumo ao 8 (14/11/2026, ficha R8.4.9) — PNAD anual 2002–2015 sem 2010 (Desvio 33)
Baixados em 14/11/2026 para `pnad_anual/` (nome local = caminho no FTP com `/` → `__`), mantidos como zip (não extraídos). Vintage: 2002–2012 da pasta `reponderacao_2001_2012` (pesos refeitos com a projeção pós-Censo 2010; a pasta `reponderacao_2001_2009` é a versão anterior e não foi baixada); 2013–2015 da pasta do ano. Data na coluna Versão = data do arquivo no FTP. Base das URLs: `https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_anual/microdados/`.

| Item | Bytes | Data local | Versão (FTP) | SHA-256 | Caminho no FTP |
|---|---|---|---|---|---|
| PNAD_reponderado_2002.zip | 25018210 | 2026-11-14 | 2016-08-17 | `7c990b42a5ef01ce7461d090faa2a0a593b8109764630214f57e6edb8ab47073` | reponderacao_2001_2012/PNAD_reponderado_2002.zip |
| PNAD_reponderado_2003_20150814.zip | 29056598 | 2026-11-14 | 2016-08-17 | `f332a8eecb5837e4ccbfbc34347a0544dddbe6f877f87f8d7785194a5173458f` | reponderacao_2001_2012/PNAD_reponderado_2003_20150814.zip |
| PNAD_reponderado_2004.zip | 28799328 | 2026-11-14 | 2017-12-14 | `b72b4ef15f0585e336d642a8f4c79fc5339d7b7d0485c8bbf48ac4489990e2f6` | reponderacao_2001_2012/PNAD_reponderado_2004.zip |
| PNAD_reponderado_2005.zip | 28291017 | 2026-11-14 | 2018-07-04 | `ebf2ef88f67448b9bb79c1c6fd23da7506139fbb62359fc5534635b4ee052442` | reponderacao_2001_2012/PNAD_reponderado_2005.zip |
| PNAD_reponderado_2006.zip | 28080952 | 2026-11-14 | 2016-08-17 | `a063a5d3d76dde3cf63644cc442282a242753b19959f56487a4eb9bad3da17fd` | reponderacao_2001_2012/PNAD_reponderado_2006.zip |
| PNAD_reponderado_2007_20150814.zip | 34448726 | 2026-11-14 | 2016-08-17 | `6e35588a7bd46aae191f3eeea0bc8bcf9decc99b03738f9597a890cae1e11184` | reponderacao_2001_2012/PNAD_reponderado_2007_20150814.zip |
| PNAD_reponderado_2008.zip | 44672482 | 2026-11-14 | 2016-08-17 | `95b105944c5327c56f40f60c621de0be32573e0fdb8df3e87628383bbcbbd4e1` | reponderacao_2001_2012/PNAD_reponderado_2008.zip |
| PNAD_reponderado_2009_20171228.zip | 39994727 | 2026-11-14 | 2017-12-28 | `7fc120d31e50a06fb6c90d15355928e34d7ee5e01458df2ce003b65484b9fca9` | reponderacao_2001_2012/PNAD_reponderado_2009_20171228.zip |
| PNAD_reponderado_2011_20150814.zip | 32230643 | 2026-11-14 | 2016-08-17 | `d5ac2e9fd438dc9cebc8137fb8a500254fff37e4cabb858aa4be4f611594307b` | reponderacao_2001_2012/PNAD_reponderado_2011_20150814.zip |
| PNAD_reponderado_2012_20150814.zip | 31066419 | 2026-11-14 | 2016-08-17 | `0c6f0eb5b17a291fc62d47d1daa6a377cccaabc0970d34aa4a1a4f531b33c89b` | reponderacao_2001_2012/PNAD_reponderado_2012_20150814.zip |
| nota_tecnica.pdf (reponderação) | 104901 | 2026-11-14 | 2016-08-17 | `62dfb50b7a51ac498bffc7f05435aea420690935528c637ebea424dc3e1c720b` | reponderacao_2001_2012/nota_tecnica.pdf |
| Dados_20170807.zip (2013) | 28485816 | 2026-11-14 | 2017-08-07 | `df47aed5c4bde3ed017a95270ee292b4482d807adc4cfb6887ffa33f20dbd116` | 2013/Dados_20170807.zip |
| Dicionarios_e_input_20170807.zip (2013) | 133895 | 2026-11-14 | 2017-08-07 | `2cf5e58f408460038d59a0c35cfe9ce91c941c9b4707099d3167069ad4fc5e0f` | 2013/Dicionarios_e_input_20170807.zip |
| Dados_20170323.zip (2014) | 32856069 | 2026-11-14 | 2017-03-23 | `f7b97aef17806717c0744b2ded20bc6fe14e9ec32ab4d30675220ffa4c5c9477` | 2014/Dados_20170323.zip |
| Dicionarios_e_input_20170323.zip (2014) | 212392 | 2026-11-14 | 2017-03-23 | `dc085a2339029dd3f2977e7cd5dd70a7c02bdb1d2dea727269eea533ef6fcb20` | 2014/Dicionarios_e_input_20170323.zip |
| Dados_20170517.zip (2015) | 30597147 | 2026-11-14 | 2017-05-17 | `10498a90ab7d45d5367b2a40447afb5c8c64becd97c6c9f2fd0ee8fb9b142743` | 2015/Dados_20170517.zip |
| Dicionarios_e_input_20170517.zip (2015) | 162795 | 2026-11-14 | 2017-05-17 | `88105f26694b2165e7413cab6163fce1e052b35e4924abce8d7bbcc2640c6e6f` | 2015/Dicionarios_e_input_20170517.zip |

Deflator do salário mínimo (mesma ficha), em `externos/`:

| Item | Bytes | Data local | Versão | SHA-256 | URL |
|---|---|---|---|---|---|
| sidra_1736_inpc_setembro_2002_2015.json | 4311 | 2026-11-14 | SIDRA tabela 1736, variável 2289 (INPC, número-índice), setembro de 2002–2009 e 2011–2015 | `dfae8d986010b301db8b704b792a9084e2169a4e2938ac447e7421f3a07f43cf` | https://apisidra.ibge.gov.br/values/t/1736/n1/all/v/2289/p/200209,200309,200409,200509,200609,200709,200809,200909,201109,201209,201309,201409,201509 |

Derivado local (não é download): `pnad_anual/parquet/pes_<ano>.parquet` (`src/ingestion/pnad_anual.py`).

## Fase 5 do Rumo ao 8 (19/11/2026) — trilha educacional (EF1–EF5)

### PNADC anual, Trimestre 2 (Educação) e Visita 5 (trabalho de crianças e adolescentes)
Baixados por `src/ingestion/extrator_pnadc_f5.py` (todas as variáveis menos pesos replicados); zip apagado depois da conversão para `pnadc_f5/{trimestre2,visita5}/parquet/ano=AAAA/`. Registro bruto: `pnadc_f5/_downloads.csv`.

| Módulo | Ano | Arquivo | Bytes | Last-Modified | SHA-256 | Linhas |
|---|---|---|---|---|---|---|
| visita5 | 2016 | PNADC_2016_visita5_20260520.zip | 194134856 | Wed, 20 May 2026 15:45:42 GMT | `3b671044c87d195ebfc72b769eb2b3f362cbb7a9fd233b911dac2b97e840884e` | 447334 |
| visita5 | 2017 | PNADC_2017_visita5_20260520.zip | 195212486 | Wed, 20 May 2026 15:53:42 GMT | `eaf030a7d7212ffd467715001782bc9d91754a90d59a71f70e5c8088a3c92895` | 445385 |
| trimestre2 | 2016 | PNADC_2016_trimestre2_20260619.zip | 257406940 | Fri, 19 Jun 2026 13:00:02 GMT | `29b2c6dab2af95bdb67f36d312a4c645736b9bb1005cd55928dec7b50738d9a9` | 570653 |
| visita5 | 2018 | PNADC_2018_visita5_20250822.zip | 194472466 | Thu, 21 Aug 2025 18:37:30 GMT | `7957595ca4726f37c76b8f66214cc408396f11faedc2d78a6e8c1f14d5badeaa` | 438591 |
| trimestre2 | 2017 | PNADC_2017_trimestre2_20260619.zip | 258471333 | Fri, 19 Jun 2026 13:00:25 GMT | `42f77f0c00a51990d22cef9dda4264336e29607d3c3a43d452cd71af880c25f6` | 568313 |
| visita5 | 2019 | PNADC_2019_visita5_20250822.zip | 193777285 | Thu, 21 Aug 2025 18:37:34 GMT | `6f25ab95db13d8173d4fcf99689bfb60e95e79bd2caf0c90694dc901f67e6349` | 433535 |
| visita5 | 2022 | PNADC_2022_visita5_20250822.zip | 176133996 | Thu, 21 Aug 2025 18:37:45 GMT | `73c573ad2f7ac59638efa5c0374ffa6228921eb50b7aeb5e1a3c0602c5d8eb3d` | 380928 |
| trimestre2 | 2018 | PNADC_2018_trimestre2_20260619.zip | 256446017 | Fri, 19 Jun 2026 13:00:51 GMT | `54de29cff904bf52ef2a33ead12d92e03ca3c5f8288eb3001dfa8712229c4d8b` | 556186 |
| visita5 | 2023 | PNADC_2023_visita5_20250822.zip | 174578392 | Thu, 21 Aug 2025 18:37:46 GMT | `0059fdc229040ad3ee7f1a4c65854aa51b3f60746efb66d6fe4156f542f08975` | 377794 |
| trimestre2 | 2019 | PNADC_2019_trimestre2_20260619.zip | 256455276 | Fri, 19 Jun 2026 13:01:10 GMT | `a192c7d9fbddd5bf79cc181c7dc15ce6e5d7f5a9eeb125eb771e89e6d32974e8` | 551348 |
| visita5 | 2024 | PNADC_2024_visita5.zip | 180106169 | Mon, 01 Sep 2025 11:42:09 GMT | `0cbcbbd7982dccad6257ec7b7fd9cf45b043cd895e809f018bbb06d0f02e26da` | 381581 |
| visita5 | 2025 | PNADC_2025_visita5_20261016.zip | 178259071 | Fri, 16 Oct 2026 13:00:05 GMT | `c99529ef09c02675e2962484b2c650922c69669cb727023a479b5de54a3f6443` | 373974 |
| trimestre2 | 2022 | PNADC_2022_trimestre2_20260619.zip | 281587837 | Fri, 19 Jun 2026 13:01:39 GMT | `0a4bf1fe528d3976ad0d5ed3331dee4a92ab1792f6e64c0bf6ebf73ec8b26a36` | 482118 |
| trimestre2 | 2023 | PNADC_2023_trimestre2_20260619.zip | 232310830 | Fri, 19 Jun 2026 13:02:10 GMT | `524f0677e98d9293e8e12b4a08c33e69ea7b917760099cd022fcc5113eab40e3` | 474575 |
| trimestre2 | 2024 | PNADC_2024_trimestre2_20260619.zip | 239187003 | Fri, 19 Jun 2026 13:02:30 GMT | `44b39853f2c2ef42742956ec99f18939ec21648e0d9b3da280d03ddc698bf480` | 479986 |
| trimestre2 | 2025 | PNADC_2025_trimestre2_20260619.zip | 240023981 | Fri, 19 Jun 2026 13:02:57 GMT | `796ca109205c1e81d78959f59df4bf96030d37383aaad1d112f2e1aef805c80b` | 475590 |

Documentação (inputs SAS e dicionários) em `pnadc_f5/_doc/`:

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| dicionario_PNADC_microdados_2016_visita5_20260921.xls | 284672 | `978ed6a71a78bdc68168be38758c2e59de7305d9363962eda3f4ddb7f6acf0ac` |
| dicionario_PNADC_microdados_2024_visita5_24092025.xls | 285696 | `9874db97284b31e0b12e1eb5106dfde494d810159ed6a1e642426553f223b19f` |
| dicionario_PNADC_microdados_trimestre2_20260619.xls | 528896 | `9e50864b76a7e8be6ecaf8dbbddbdacd84252f188921b7b78b6f480625604ae2` |
| input_PNADC_2016_visita5_20231222.txt | 30765 | `8608b0dca727da5a349a33c13f5f6d3be857a0cfdced6998d89fab092bbd6b33` |
| input_PNADC_2019_visita5_20231222.txt | 32190 | `6063d0ae2bc1723a68df6795900cc77de76cfcd9c08d169f14a586db899753c9` |
| input_PNADC_2022_visita5_20231222.txt | 32190 | `6063d0ae2bc1723a68df6795900cc77de76cfcd9c08d169f14a586db899753c9` |
| input_PNADC_2024_visita5.txt | 32246 | `7ef4d07cd3ec93a2ae42f1b2fc2857f81a092023584e75233edfb4d1f7b1323b` |
| input_PNADC_2025_visita5_20261016.txt | 34469 | `e51c600ede97a4fe1a0d18c4f09fdd87bbd1c6ea7f06d9d9cc6c10b1e216af4e` |
| input_PNADC_trimestre2_20260619.txt | 48548 | `ac0cdb4080f60bc2386b928037bb3fa579899023e87e1b06883bac651a779e24` |

### SIM e SINASC (DATASUS, FTP `ftp.datasus.gov.br/dissemin/publicos/`), 2015–2024
Baixados e lidos por `src/ingestion/datasus_f5.py` no venv separado `~/.venvs/r8_datasus` (Desvio 39; pyreaddbc 2.0.4). `.dbc` mantido em `externos/datasus/{sim,sinasc}/dbc/`; parquet derivado com colunas selecionadas.

| Fonte | Ano | Arquivo | Bytes | SHA-256 | Linhas |
|---|---|---|---|---|---|
| sim | 2015 | DOBR2015.dbc | 116986741 | `910cb570709a0a09a24882c6cebec74ca13a2b8761b0531ba2c165b2936da906` | 1264175 |
| sim | 2016 | DOBR2016.dbc | 134856658 | `0184758761329f9ae8bf5ac92a564789b9034493b7d8652a2be240c10a9b82ad` | 1309774 |
| sim | 2017 | DOBR2017.dbc | 130537318 | `66d3f08a9fa1ab7c0ad765381f6cc605c198bbf45a138c63da0b5efee22f1289` | 1312663 |
| sim | 2018 | DOBR2018.dbc | 105417747 | `88e9b7fe3a852ad381f3daef6da5c8b76a906d7618a95ef15f4ccd7bcb22335e` | 1316719 |
| sim | 2019 | DOBR2019.dbc | 108439772 | `31f195d204230bed798ed8f012601aeb85242e7941e398cf6d0725e24aae474f` | 1349801 |
| sim | 2020 | DOBR2020.dbc | 133027280 | `e51538d0836f7344d3c7e78966c73d45b96ae4ef15881270f936319598666cc1` | 1556824 |
| sim | 2021 | DOBR2021.dbc | 147289435 | `a11c48f43c207d8b76a5a0601cfb013c02a3fedad7f1395320110e76da826b8d` | 1832649 |
| sim | 2022 | DOBR2022.dbc | 125953335 | `bce7076c45f800bb0890692c252cf2dd06c81b0183c3fa61f8b706d5e02b67bc` | 1544266 |
| sim | 2023 | DOBR2023.dbc | 130355169 | `dbb9739014b7289726d681ed52f67dc88424236bc3209c504d2ae654ff6d333f` | 1465610 |
| sim | 2024 | DOBR2024.dbc | 137713772 | `bd5cbcd32e249a8d2851a479e389b05ec20648fc8d67d0e00c028316fbc4d0e0` | 1532015 |
| sinasc | 2015 | DNBR2015.dbc | 209991929 | `7bac846f65bc051eae4f88fad8eda87a90da62321c2213d7b1e1b28a977cc73b` | 3017668 |
| sinasc | 2016 | DNBR2016.dbc | 140543220 | `f9ec52e49b2db03142d3488debc447b2bdd839640ddb3c819b764f7374855d62` | 2857800 |
| sinasc | 2017 | DNBR2017.dbc | 207510277 | `fa0d5cdf350e5140ac0cd9fcae635eb29c3304be07d50f0a9a01e9c5e2e313f3` | 2923535 |
| sinasc | 2018 | DNBR2018.dbc | 145084576 | `d0305bd7096325b1ce9dacd90036929b0e5f997c63c23574cb3fa46c0ee9b020` | 2944932 |
| sinasc | 2019 | DNBR2019.dbc | 140032877 | `7b7a1c30b7e6c6fa13014cb03ea5aa33e16944934dc7fd699ca84dcd65745769` | 2849146 |
| sinasc | 2020 | DNBR2020.dbc | 134429338 | `8285434639a2fcf1f3fe175bace80e3cda479313d1554c38533cd3cee07884b8` | 2730145 |
| sinasc | 2021 | DNBR2021.dbc | 131594988 | `366a6d3b9b01d95ba24132f55b86e7304ef13701400685bbd49be94e6a48813e` | 2677101 |
| sinasc | 2022 | DNBR2022.dbc | 126589728 | `48ba72b875b0f7310c041c1528f3e8fda82ea7436b86244b86592919b92de5ce` | 2561922 |
| sinasc | 2023 | DNBR2023.dbc | 125549172 | `6fd6070d5effbdc87f9a3118c66507febc3aaaddf13d3ad648e7c8357abf83a9` | 2537576 |
| sinasc | 2024 | DNBR2024.dbc | 117643243 | `5c45cc4b1952d3c0095b200d71541b861d4856e45ac041e2a55dded0ebc3f82c` | 2389325 |

### INEP (download.inep.gov.br; curl, por falha de cadeia de certificado no `requests`)

| Arquivo | Bytes | Last-Modified | SHA-256 | URL |
|---|---|---|---|---|
| microdados_censo_escolar_2019.zip | 26219731 | Wed, 08 Mar 2023 20:18:00 GMT | `ff023a2fccab4402772a1e1d87426cf5d35e10fcf2d13749a8bcb862d86894e7` | https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2019.zip |
| microdados_censo_escolar_2020.zip | 26033386 | Wed, 08 Mar 2023 20:18:00 GMT | `1e4bd258c08906908438bbc0fbcf7e6a378919c467f11afb4785e3fd4b098f04` | https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2020.zip |
| microdados_censo_escolar_2021.zip | 25942916 | Wed, 08 Mar 2023 20:18:00 GMT | `b4083b55058ba19d7e45982239e5d6f3e843786da210b657e77c653e5558b1f2` | https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2021.zip |
| microdados_censo_escolar_2022.zip | 26394408 | Mon, 06 Feb 2023 22:19:00 GMT | `450d6f60d3447a8ca926b58d64eb5a0c4da823da07f045e129c3c8f154253a39` | https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2022.zip |
| microdados_censo_escolar_2023.zip | 32094587 | Mon, 19 Feb 2024 21:11:24 GMT | `8ed0db8c557137593727b0574d5c99d0abb52491cd7c5769f8cefa98e1fa9e66` | https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2023.zip |
| tx_rend_escolas_2024.zip | 69731077 | Mon, 11 Aug 2025 18:58:15 GMT | `f6697abec0930917b47f80439c996020fd019a2b8096507831d3de10d312d5d7` | https://download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/2024/tx_rend_escolas_2024.zip |
| TDI_2024_ESCOLAS.zip | 34988097 | Thu, 27 Mar 2025 17:57:59 GMT | `8018c5af4d3ac95fd9bc7a169c63fcd06c64894e075f1f7a44ad8ae61b68b3ac` | https://download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/2024/TDI_2024_ESCOLAS.zip |

### Censo 2022 (SIDRA tabela 9606), denominador do EF5

| Arquivo | Bytes | SHA-256 | URL |
|---|---|---|---|
| sidra_9606_censo2022_uf_cor_sexo_15a29.json | 328109 | `d340c17f3a85b095d3a3fd7157c5606d2b95dea809fc426346b41b7d7f122d5a` | https://apisidra.ibge.gov.br/values/t/9606/n1/all/n3/all/v/93/p/2022/c86/2776,2777,2778,2779,2780/c2/4,5/c287/93086,93087,93088 |

## Fase 6 (Rumo ao 8; 20/11/2026)

### Censo 2022 (SIDRA tabela 9606), denominador do SA1/VI1 (todas as idades, grupos quinquenais)

Brasil + 27 UFs × cor/raça (Total + 5) × sexo (2) × 21 grupos de idade (0–4 … 95–99, 100+) = 7.056 linhas; total Brasil 203.080.756.

| Arquivo | Bytes | SHA-256 | URL |
|---|---|---|---|
| sidra_9606_censo2022_uf_cor_sexo_quinquenal.json | 2749172 | `4b297325349f8ceaec4c992a156abbcaf7f1cd36c77b08cc1fb7f97b6d283733` | https://apisidra.ibge.gov.br/values/t/9606/n1/all/n3/all/v/93/p/2022/c86/95251,2776,2777,2778,2779,2780/c2/4,5/c287/93070,93084,93085,93086,93087,93088,93089,93090,93091,93092,93093,93094,93095,93096,93097,93098,49108,49109,60040,60041,6653 |

### PNS 2013 e 2019 (FTP do IBGE; Desvio 55) — `externos/pns/<ano>/`

| Arquivo | Bytes | SHA-256 | URL |
|---|---|---|---|
| 2013/PNS_2013.zip | 20519716 | `623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913` | ftp://ftp.ibge.gov.br/PNS/2013/Microdados/Dados/PNS_2013.zip |
| 2013/Dicionario_e_input_20200930.zip | 139560 | `df8c7df2223c3335076000016ef59e486d3a3a40914c5d3e6257a2b1d77b6624` | ftp://ftp.ibge.gov.br/PNS/2013/Microdados/Documentacao/Dicionario_e_input_20200930.zip |
| 2013/Chaves_PNS_2013.pdf | 113997 | `9070df13454591c5cee1525b5c5b4ae2ee848cb1982c9ec62fad72ccffca88bb` | ftp://ftp.ibge.gov.br/PNS/2013/Microdados/Documentacao/Chaves_PNS_2013.pdf |
| 2019/PNS_2019_20220525.zip | 29512476 | `a789f6b0cbf6057111939fb3d1fe62ad1d5e848ba9c1f7860d7b44daa4be6057` | ftp://ftp.ibge.gov.br/PNS/2019/Microdados/Dados/PNS_2019_20220525.zip |
| 2019/Dicionario_e_input_20220530.zip | 172422 | `bcfed57f8835c07cac38b7343950a500759692974359e007e43217904a2f78da` | ftp://ftp.ibge.gov.br/PNS/2019/Microdados/Documentacao/Dicionario_e_input_20220530.zip |
| 2019/Chaves_PNS_2019.pdf | 113841 | `abf8cf0ab09791fa7daa094fd6d1dd332476c6a192428c4e848fb7aa7edb595a` | ftp://ftp.ibge.gov.br/PNS/2019/Microdados/Documentacao/Chaves_PNS_2019.pdf |

### Censo 2022, agregados por setor — características do domicílio (Desvio 57 b) — `externos/censo_2022/`

| Arquivo | Bytes | SHA-256 | URL (base `ftp://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/`) |
|---|---|---|---|
| Agregados_por_setores_caracteristicas_domicilio1_BR_20261021.zip | 24197389 | `29db91e0a65776a317addbb1a2a1367c5ca2e1d72f5ffd223f80304800657810` | Agregados_por_Setor_csv/Agregados_por_setores_caracteristicas_domicilio1_BR_20261021.zip |
| Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip | 83971374 | `513f8a0d9c84b1325487f651f6d5d90bbc6f5ad7af60460b53598555ac008759` | Agregados_por_Setor_csv/Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip |
| Agregados_por_setores_caracteristicas_domicilio3_BR_20250417.zip | 52708037 | `f38010582b8329f4b3d63708f3e8aae3b8df1c1b471398b2c67f5ef3ad1ba5c7` | Agregados_por_Setor_csv/Agregados_por_setores_caracteristicas_domicilio3_BR_20250417.zip |
| dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx | 124013 | `c2630e685e1156e4bd3a62c79c62b93a83d8a41bfa0da75f6e21b9404619c3f0` | dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx |

### SIM e SINASC 2015–2024, reextração (SA2) — sem download

`src/ingestion/datasus_f6.py` relê os mesmos `.dbc` da Fase 5 (SHA-256 conferido contra `_downloads.csv`, 20/20; linhas iguais, 20/20) e grava `datasus/<fonte>/parquet_f6/` com as colunas da Fase 5 + `OBITOGRAV`, `OBITOPUERP` (SIM) e `CONSULTAS`, `CONSPRENAT`, `MESPRENAT` (SINASC); nenhuma coluna ausente. Registro em `datasus/_reextracao_f6.csv`.

### PNADC anual, Visita 1 — dicionários oficiais 2016–2025 (HB1, §13) — `pnadc_anual_visita1/_doc/`

Baixados em 20/11/2026 (curl, FTP do IBGE). Só documentação; nenhum microdado novo.

| Arquivo | Bytes | SHA-256 | URL |
|---|---|---|---|
| dicionario_PNADC_microdados_2016_visita1_20220224.xls | 262144 | `bc78bcb05c192bc2306578672f8f402a65ba19bd45d5e709950a753eac2fe190` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2016_visita1_20220224.xls |
| dicionario_PNADC_microdados_2017_visita1_20220224.xls | 262144 | `405e6bab88ad90cfa9b6141fce20739428391a969b3dc47128a17571aff67c3d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2017_visita1_20220224.xls |
| dicionario_PNADC_microdados_2018_visita1_20220224.xls | 262656 | `78f512f0a70c36168220842902c168d3fc3a75349ac33c31ecdc10a01ccbc4fe` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2018_visita1_20220224.xls |
| dicionario_PNADC_microdados_2019_visita1_20230811.xls | 234496 | `dff91e598addb8f651103d4e7848b4e55d40b593db99a60b15739b810795e171` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2019_visita1_20230811.xls |
| dicionario_PNADC_microdados_2022_visita1_20231129.xls | 244224 | `63f4173be4da301c4b45f6e76ff156bd4d86d0acb2105a54d0c4dc3403502256` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2022_visita1_20231129.xls |
| dicionario_PNADC_microdados_2023_visita1_20241220.xls | 244224 | `7bdae1f25d002c0eaf198cb2c00771737aa036d6551e46a12fbeced7d2bd63b8` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2023_visita1_20241220.xls |
| dicionario_PNADC_microdados_2024_visita1_20251119.xls | 267264 | `b47d2dd73d4d13e83fd006a83b0e8377fb32315d067d77a1049c6bbef5581de0` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2024_visita1_20251119.xls |
| dicionario_PNADC_microdados_2025_visita1_20260923.xls | 267264 | `fcc3070313cd3218fa4b004e8197598d453601cc5c1cfbc855438c60c49005f7` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/dicionario_PNADC_microdados_2025_visita1_20260923.xls |
| Observacoes_PNADC_2015_2016_visita1.pdf | 115186 | `fefd7462aa70b38bac6258a3c6795e2a97dd13ce3dedc6d379ed5132ee12644d` | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Documentacao/Observacoes_PNADC_2015_2016_visita1.pdf |

### PNADC anual, Visita 1 — pesos replicados V1032001–200, 2019 e 2024 (HB1 item 4) — `pnadc_anual_visita1_rep/`

Baixados em 20/11/2026 por `src/ingestion/pnadc_visita1_replicados.py` (zip apagado após a leitura; só chaves, V1032 e réplicas). Mesma versão da extração v1 (linhas iguais).

| Arquivo | Bytes | SHA-256 | Linhas | Origem (zip; bytes; SHA-256) |
|---|---|---|---|---|
| ano=2019/replicados.parquet | 226675858 | `e744e12755abc2981145db6ad94ff5456ac247c7f55551d2504be787e42b8db0` | 443790 | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Dados/PNADC_2019_visita1_20250822.zip; 193339990; f2350f5bd6799f2403c4a0b18b2efb3525594a60250b7ae189a892e87cad4d2e |
| ano=2024/replicados.parquet | 206571197 | `5f4aede644a76850c8e1781c020555e27ac8cae105dad1444214407143ba776f` | 381815 | https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/Visita_1/Dados/PNADC_2024_visita1_20251119.zip; 177508095; e6f631a6ecf55f16a486f12f56409be50ca522488ea52dd2b6446de3f63c8b52 |

<!-- rais:inicio -->
## RAIS, vínculos (PDET/MTE, FTP) — Fase R, F3 (gerado por `python -m src.ingestion.manifest rais`)

Hashes gravados no download por `faseR_f3_rais baixar`; os .7z ficam em `externos/rais/<ano>/`.

| Arquivo | URL | Bytes | SHA-256 | MDTM (servidor) |
|---|---|---|---|---|
| externos/rais/2019/RAIS_VINC_PUB_CENTRO_OESTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_CENTRO_OESTE.7z | 224488639 | `35d780c327127d0df94ab222d478963b57784e709625da12dba3b43e1c74f53c` | 20260424185004 |
| externos/rais/2019/RAIS_VINC_PUB_MG_ES_RJ.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_MG_ES_RJ.7z | 530349639 | `a3b0e332aefdfb0593e1c3ebd705180f7cf057ba07aa3954d33ecca0e7a03f16` | 20260424185935 |
| externos/rais/2019/RAIS_VINC_PUB_NORDESTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_NORDESTE.7z | 385829294 | `6e22e9842339c99f412a622a4ef530ebee09f6e70665d0c1dd8f3d7f05e1105d` | 20260424185948 |
| externos/rais/2019/RAIS_VINC_PUB_NORTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_NORTE.7z | 123507782 | `7648de7a8bd9d146fe4f874adb5a90525961cd81bf01bc7cbc3a1d8b584323d9` | 20211217170029 |
| externos/rais/2019/RAIS_VINC_PUB_SP.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_SP.7z | 805974450 | `06328c1e4236c86ce1c3b6595e9568823c240f249f439ee06f506a4b2dbeddec` | 20260424190017 |
| externos/rais/2019/RAIS_VINC_PUB_SUL.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2019/RAIS_VINC_PUB_SUL.7z | 502535667 | `c0ef21415c08a33ca86286c7f1a6068842bc47e55724542c52eae27bac835c1d` | 20260424190032 |
| externos/rais/2020/RAIS_VINC_PUB_CENTRO_OESTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2020/RAIS_VINC_PUB_CENTRO_OESTE.7z | 223045956 | `874247a450ef883d1e4aeb8642e2d912cd81e5f5a218442b50f361ede8d200dc` | 20211220162742 |
| externos/rais/2022/RAIS_VINC_PUB_CENTRO_OESTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_CENTRO_OESTE.7z | 279182629 | `466e18284136c53a8a271933f56dd20ee0932b044283d8ee7125ada93815c3c4` | 20250812144657 |
| externos/rais/2022/RAIS_VINC_PUB_MG_ES_RJ.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_MG_ES_RJ.7z | 628291547 | `fcaee576c4b364d8c4e039ce7f27ac1619bccda3e434d36aae1f290d9bc991c0` | 20250812144301 |
| externos/rais/2022/RAIS_VINC_PUB_NI.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_NI.7z | 63071 | `5f49cb8614a6c2ff0edc0853910d009f36ff66225092595bc4508ceccb0a30ac` | 20250812144301 |
| externos/rais/2022/RAIS_VINC_PUB_NORDESTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_NORDESTE.7z | 462393275 | `943ca74e2dba77c3871a88cf9e41c65e90e6b04c7207b79723641dcca853a62b` | 20250812144355 |
| externos/rais/2022/RAIS_VINC_PUB_NORTE.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_NORTE.7z | 156214163 | `cd66982c95127ad412d28fdc463b9c007e7e8f95ef5d336640db67aeb4c90720` | 20250812144411 |
| externos/rais/2022/RAIS_VINC_PUB_SP.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_SP.7z | 947704550 | `0ffdc75b2076bc2c4afe3396559907a501a006a21f4401ed8d4a466539aa4d6d` | 20250812144555 |
| externos/rais/2022/RAIS_VINC_PUB_SUL.7z | ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2022/RAIS_VINC_PUB_SUL.7z | 599471446 | `02b6baa6d3f749f53d5b272625f1cc8ab29e1cfa1bd840b1d2d42449e08ee2f1` | 20250812144815 |
<!-- rais:fim -->

<!-- receita:inicio -->
## Receita Federal, IRPF — estudo IR1 (gerado por `python -m src.ingestion.manifest receita`)

Hashes gravados no download por `python -m src.ingestion.receita_irpf`; arquivos em `externos/receita_irpf/<série>/<AC>/`.

| Arquivo | URL | Bytes | SHA-256 | Acesso |
|---|---|---|---|---|
| externos/receita_irpf/centis/2017/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2017/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | 281391 | `5074ee1f9197e025133447e4345253158738b1d5be935b1eb094f2ed2e7d0b65` | 2026-12-11 |
| externos/receita_irpf/centis/2017/distribuicao-de-renda-por-centis-2017.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2017/distribuicao-de-renda-por-centis-2017.xlsx | 22101080 | `1b6c965731d34000afe2ce0c6f0a95fb5f0a96785ea1e4eb84bb9e9f3e9a63f1` | 2026-12-11 |
| externos/receita_irpf/centis/2018/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2018/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | 281391 | `5074ee1f9197e025133447e4345253158738b1d5be935b1eb094f2ed2e7d0b65` | 2026-12-11 |
| externos/receita_irpf/centis/2018/distribuicao-de-renda-por-centis-2018.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2018/distribuicao-de-renda-por-centis-2018.xlsx | 22201727 | `ad2abc1e994d0215958d352c01455dc381d97e7cda590ec0e44f20d89fa36df2` | 2026-12-11 |
| externos/receita_irpf/centis/2019/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2019/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | 281391 | `5074ee1f9197e025133447e4345253158738b1d5be935b1eb094f2ed2e7d0b65` | 2026-12-11 |
| externos/receita_irpf/centis/2019/distribuicao-de-renda-por-centis-2019.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2019/distribuicao-de-renda-por-centis-2019.xlsx | 22275830 | `2fe1c134e6d93a38e985353ab57c7faccb2bec0b3ca4d237cd279763eb22bcfd` | 2026-12-11 |
| externos/receita_irpf/centis/2020/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2020/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | 281391 | `5074ee1f9197e025133447e4345253158738b1d5be935b1eb094f2ed2e7d0b65` | 2026-12-11 |
| externos/receita_irpf/centis/2020/distribuicao-de-renda-por-centis-2020.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2020/distribuicao-de-renda-por-centis-2020.xlsx | 22331881 | `977bbbf4540a5fec026782e92930428b92299b82a53188452d8c5b7bb2beee70` | 2026-12-11 |
| externos/receita_irpf/centis/2021/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2021/capa-metodologia-e-metadados-centis-2017-a-2022.pdf | 281391 | `5074ee1f9197e025133447e4345253158738b1d5be935b1eb094f2ed2e7d0b65` | 2026-12-11 |
| externos/receita_irpf/centis/2021/distribuicao-de-renda-por-centis-2021.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2021/distribuicao-de-renda-por-centis-2021.xlsx | 22493893 | `1b6214566dc04e7dd27805fe0e9ad10e9bbfa7a1274f98995d54377f0a53a310` | 2026-12-11 |
| externos/receita_irpf/centis/2022/centis-br_ac2022_abril_2025.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2022/centis-br_ac2022_abril_2025.xlsx | 880245 | `9f165befae9907703b71c626ad2bbbcb411ec09f54af178ec9509a0b1a6b6739` | 2026-12-11 |
| externos/receita_irpf/centis/2022/metadados-centis-ac-2022_abril_2025.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2022/metadados-centis-ac-2022_abril_2025.pdf | 285666 | `3953d04a0b41b26a9493640528f04a7f7748f5c0ca3582deacdcd5d465102ecf` | 2026-12-11 |
| externos/receita_irpf/centis/2023/centis-br-ac2023-versao-nov-2025.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2023/centis-br-ac2023-versao-nov-2025.xlsx | 891448 | `bfeb503fc48dedffa08fde102697f06728ffc0e2c4c176c8af0c77702ef19c71` | 2026-12-11 |
| externos/receita_irpf/centis/2023/metadados-centis-ac2023-versao-novembro-2025.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2023/metadados-centis-ac2023-versao-novembro-2025.pdf | 327925 | `87c43e23b5b6404137557de89e9e4adf2d5ccdd94cd9e28659b25574d97470e1` | 2026-12-11 |
| externos/receita_irpf/centis/2024/centis-br-ac2024.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2024/centis-br-ac2024.xlsx | 1068182 | `c0ab867b13865b350e98220a69bb63b2e4a106827fc3c73286822112b9ae07d3` | 2026-12-11 |
| externos/receita_irpf/centis/2024/metadados-centis-ac2024.pdf | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/distribuicao-da-renda/distribuicao-de-renda-por-centis-estudo-ampliado-2017-a-2023/2024/metadados-centis-ac2024.pdf | 391049 | `3e2aa2a9ec76f7ce71ab471e4983b5ac28c8f929058bca412281d1a4505a6152` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2017/gn-irpf-2018-2017.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/gn-irpf-2018-2017.xlsx | 3005922 | `2693f76f6cbc9f2d90bb82eabb7883fa61235b1ccd89f6a626c8fddaf690ed8e` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2018/gn-irpf-2019-2018.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/gn-irpf-2019-2018.xlsx | 3132356 | `17342d2254e81d8fe04e237e266e904e8c9121176f4d7114c3720168068eec1d` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2019/gn-irpf-2020-2019.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/gn-irpf-2020-2019.xlsx | 4654390 | `410b9dca3cbea86714f7d6174b8d28cdaccbf2821a7139d01698dfaa1b40291f` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2020/gn-irpf-2021-2020.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/gn-irpf-2021-2020.xlsx | 6232931 | `c3f04140bb905189c4ee5b4273528f6739c4266be01e95c60419c9ef75e73ca6` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2021/grandes-numeros-do-irpf-2022-ano-calendario-2021-tabelas.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/grandes-numeros-do-irpf-2022-ano-calendario-2021-tabelas | 17034593 | `ada95800979d826350491142d4398f5b73252247a00b82c2fb48e3b8340feee8` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2022/grandes-numeros-do-irpf-2023-ano-calendario-2022-tabelas.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/grandes-numeros-do-irpf-2023-ano-calendario-2022-tabelas | 13912272 | `58332dacf9d482592fc8d6a1263468c25549b500d85a8bfe8e6b66108c798884` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2023/grandes-numeros-do-irpf-2024-ano-calendario-2023-tabelas-1.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/grandes-numeros-do-irpf-2024-ano-calendario-2023-tabelas-1 | 18847873 | `bc9af824d12716adf54de4cd81ea63cb8bfa11078f8c89974df5a25a4e026904` | 2026-12-11 |
| externos/receita_irpf/grandes_numeros/2024/grandes-numeros-do-irpf-2025-ano-calendario-2024-tabelas.xlsx | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025/grandes-numeros-do-irpf-2025-ano-calendario-2024-tabelas | 19537587 | `11c257affb3d00dce5de63baae86924213e2ffe0a36a76176c697358b5098334` | 2026-12-11 |
<!-- receita:fim -->
