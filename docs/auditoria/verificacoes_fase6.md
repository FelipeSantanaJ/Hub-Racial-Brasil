# Verificações — Fase 6 do Rumo ao 8

Gerado por `src/auditoria/r8_f6_relatorio.py` a partir de `docs/auditoria/r8_f6_verif_*.csv` (regra 3 do mestre:
segundo cálculo por caminho distinto; pontuais 1e-9, EP 1e-6, contagens com fonte externa tolerância 0). Linhas do tipo
"amostra×universo" comparam fontes diferentes (HB2, tolerância 1 p.p.) e ficam fora do total de implementação.

**Implementação: 177 de 179 ok.** Concordância entre fontes: 284 de 345 dentro de 1 p.p.

| Ficha | Implementação (ok/total) |
|---|---|
| SA0 | 16/16 |
| VI0 | 6/6 |
| HB0 | 6/6 |
| SA1 | 18/18 |
| SA2 | 36/38 |
| SA3 | 24/24 |
| HB1 | 11/11 |
| HB2 | 20/20 |
| HB3 | 7/7 |
| VI1 | 18/18 |
| VI2 | 15/15 |

## Todas as linhas

| Ficha | Arquivo | Número | Tipo | Publicado | Independente | Tolerância | Dif. | Resultado |
|---|---|---|---|---|---|---|---|---|
| HB0 | r8_f6_verif_hb0.csv | Censo, % cor ignorada ou imputada (pessoas, Brasil) | pontual | 0.01560592682 | 0.01560592682 | 1e-09 | 1.0e-16 | ok |
| HB0 | r8_f6_verif_hb0.csv | Censo, % cor imputada entre responsáveis (Brasil) | pontual | 0.01882276734 | 0.01882276734 | 1e-09 | 8.7e-17 | ok |
| HB0 | r8_f6_verif_hb0.csv | Censo, % imputado em D0250 (DPPO, Brasil) | pontual | 0.09248252044 | 0.09248252044 | 1e-09 | 3.5e-16 | ok |
| HB0 | r8_f6_verif_hb0.csv | Censo, % domicílios concordantes (grupo, Brasil) | pontual | 74.70450187 | 74.70450187 | 1e-09 | 7.1e-14 | ok |
| HB0 | r8_f6_verif_hb0.csv | PNADC Visita 1 2016, % cor ignorada (Brasil) | pontual | 0.006224347205 | 0.006224347205 | 1e-09 | 1.8e-16 | ok |
| HB0 | r8_f6_verif_hb0.csv | PNADC Visita 1 2025, % cor ignorada (Brasil) | pontual | 0.01475513627 | 0.01475513627 | 1e-09 | 6.9e-18 | ok |
| HB1 | r8_f6_verif_hb1.csv | esgoto_adequado Negra 2025 (pessoas) | pontual | 0.6339190747 | 0.6339190747 | 1e-09 | 2.4e-15 | ok |
| HB1 | r8_f6_verif_hb1.csv | EP esgoto_adequado Negra 2025 (pessoas) | EP | 0.003965272609 | 0.003965272609 | 1e-06 | 0.0e+00 | ok |
| HB1 | r8_f6_verif_hb1.csv | esgoto_adequado Branca 2025 (pessoas) | pontual | 0.7739925349 | 0.7739925349 | 1e-09 | 3.7e-15 | ok |
| HB1 | r8_f6_verif_hb1.csv | EP esgoto_adequado Branca 2025 (pessoas) | EP | 0.003228360288 | 0.003228360288 | 1e-06 | 0.0e+00 | ok |
| HB1 | r8_f6_verif_hb1.csv | agua_rede_geral Negra 2025 (pessoas) | pontual | 0.828795416 | 0.828795416 | 1e-09 | 4.0e-15 | ok |
| HB1 | r8_f6_verif_hb1.csv | EP agua_rede_geral Negra 2025 (pessoas) | EP | 0.002924911995 | 0.002924911995 | 1e-06 | 8.7e-19 | ok |
| HB1 | r8_f6_verif_hb1.csv | agua_rede_geral Branca 2025 (pessoas) | pontual | 0.8842604568 | 0.8842604568 | 1e-09 | 6.2e-15 | ok |
| HB1 | r8_f6_verif_hb1.csv | EP agua_rede_geral Branca 2025 (pessoas) | EP | 0.00215492477 | 0.00215492477 | 1e-06 | 0.0e+00 | ok |
| HB1 | r8_f6_verif_hb1.csv | hiato adensamento_excessivo Negra-Branca 2025 (pessoas) | pontual | 0.08400754361 | 0.08400754361 | 1e-09 | 7.6e-16 | ok |
| HB1 | r8_f6_verif_hb1.csv | EP hiato adensamento_excessivo 2025 (pessoas) | EP | 0.002916431414 | 0.002916431414 | 1e-06 | 4.3e-19 | ok |
| HB1 | r8_f6_verif_hb1.csv | esgoto_adequado Negra 2025 (domicílio, raça do responsável) | pontual | 0.6542987746 | 0.6542987746 | 1e-09 | 2.2e-16 | ok |
| HB2 | r8_f6_verif_hb2.csv | I1 B Brasil (domicílio, resp.) | pontual | 0.8722293986 | 0.8722293986 | 1e-09 | 3.2e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I1 N Brasil (domicílio, resp.) | pontual | 0.8152107265 | 0.8152107265 | 1e-09 | 1.1e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I1 N−B Brasil (domicílio, resp.) | pontual | -0.05701867208 | -0.05701867208 | 1e-09 | 4.4e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I2 B Brasil (domicílio, resp.) | pontual | 0.7272506925 | 0.7272506925 | 1e-09 | 1.7e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I2 N Brasil (domicílio, resp.) | pontual | 0.5884987282 | 0.5884987282 | 1e-09 | 1.1e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I2 N−B Brasil (domicílio, resp.) | pontual | -0.1387519642 | -0.1387519642 | 1e-09 | 4.7e-16 | ok |
| HB2 | r8_f6_verif_hb2.csv | I7 B Brasil (domicílio, resp.) | pontual | 0.7292520406 | 0.7292520406 | 1e-09 | 1.0e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I7 N Brasil (domicílio, resp.) | pontual | 0.6987999504 | 0.6987999504 | 1e-09 | 2.1e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | I7 N−B Brasil (domicílio, resp.) | pontual | -0.03045209027 | -0.03045209027 | 1e-09 | 1.0e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | W I2 amostra (regressão com efeitos de célula) | pontual | 0.2809346018 | 0.2809346018 | 1e-09 | 3.7e-15 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=1 delta (SQL) | pontual | -0.140652415 | -0.140652415 | 1e-09 | 2.8e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=1 entre_mun (SQL) | pontual | -0.1082419536 | -0.1082419536 | 1e-09 | 1.2e-16 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=1 entre_setor (SQL) | pontual | -0.02884435404 | -0.02884435404 | 1e-09 | 1.7e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=1 dentro_setor (SQL) | pontual | -0.003566107403 | -0.003566107403 | 1e-09 | 2.4e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=1 W_mun (SQL) | pontual | 0.2304294699 | 0.2304294699 | 1e-09 | 6.1e-16 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=2 delta (SQL) | pontual | -0.1410055426 | -0.1410055426 | 1e-09 | 5.6e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=2 entre_mun (SQL) | pontual | -0.1068645623 | -0.1068645623 | 1e-09 | 1.4e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=2 entre_setor (SQL) | pontual | -0.02993814538 | -0.02993814538 | 1e-09 | 3.1e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=2 dentro_setor (SQL) | pontual | -0.004202834903 | -0.004202834903 | 1e-09 | 3.8e-17 | ok |
| HB2 | r8_f6_verif_hb2.csv | universo I2 X=2 W_mun (SQL) | pontual | 0.2421250942 | 0.2421250942 | 1e-09 | 1.4e-16 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B BR X=1 | amostra×universo | 0.8722293986 | 0.8725197213 | 0.01 | 2.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N BR X=1 | amostra×universo | 0.8152107265 | 0.8135477825 | 0.01 | 1.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 11 X=1 | amostra×universo | 0.4904013344 | 0.4828007062 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 11 X=1 | amostra×universo | 0.4525225632 | 0.4519188493 | 0.01 | 6.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 12 X=1 | amostra×universo | 0.5628165322 | 0.5567923808 | 0.01 | 6.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 12 X=1 | amostra×universo | 0.5278883419 | 0.5219043741 | 0.01 | 6.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 13 X=1 | amostra×universo | 0.6786793732 | 0.6574023115 | 0.01 | 2.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 13 X=1 | amostra×universo | 0.6845855689 | 0.6722479756 | 0.01 | 1.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 14 X=1 | amostra×universo | 0.8655244686 | 0.8390175514 | 0.01 | 2.7e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 14 X=1 | amostra×universo | 0.845851787 | 0.823713848 | 0.01 | 2.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 15 X=1 | amostra×universo | 0.4994812518 | 0.5019020018 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 15 X=1 | amostra×universo | 0.4865963059 | 0.4866786748 | 0.01 | 8.2e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 16 X=1 | amostra×universo | 0.4301616897 | 0.4310576738 | 0.01 | 9.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 16 X=1 | amostra×universo | 0.4385478691 | 0.4354965199 | 0.01 | 3.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 17 X=1 | amostra×universo | 0.8378433829 | 0.8357095258 | 0.01 | 2.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 17 X=1 | amostra×universo | 0.8133764759 | 0.8128214422 | 0.01 | 5.6e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 21 X=1 | amostra×universo | 0.6973325679 | 0.6948085025 | 0.01 | 2.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 21 X=1 | amostra×universo | 0.6566735815 | 0.6550641712 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 22 X=1 | amostra×universo | 0.7834298624 | 0.7864836411 | 0.01 | 3.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 22 X=1 | amostra×universo | 0.7676998518 | 0.769119567 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 23 X=1 | amostra×universo | 0.8193232363 | 0.8208765341 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 23 X=1 | amostra×universo | 0.7836473726 | 0.7837453722 | 0.01 | 9.8e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 24 X=1 | amostra×universo | 0.8620153832 | 0.865399659 | 0.01 | 3.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 24 X=1 | amostra×universo | 0.8433498768 | 0.8436699265 | 0.01 | 3.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 25 X=1 | amostra×universo | 0.7652367548 | 0.7697181848 | 0.01 | 4.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 25 X=1 | amostra×universo | 0.7368664591 | 0.734477157 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 26 X=1 | amostra×universo | 0.7277200418 | 0.7288700945 | 0.01 | 1.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 26 X=1 | amostra×universo | 0.711964832 | 0.7109307322 | 0.01 | 1.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 27 X=1 | amostra×universo | 0.6977116994 | 0.6976602151 | 0.01 | 5.1e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 27 X=1 | amostra×universo | 0.6788644834 | 0.6769737841 | 0.01 | 1.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 28 X=1 | amostra×universo | 0.8849892028 | 0.8861091922 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 28 X=1 | amostra×universo | 0.8478507011 | 0.8465086724 | 0.01 | 1.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 29 X=1 | amostra×universo | 0.8387910189 | 0.8399322955 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 29 X=1 | amostra×universo | 0.8318777054 | 0.8328426862 | 0.01 | 9.6e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 31 X=1 | amostra×universo | 0.8829021777 | 0.8839742205 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 31 X=1 | amostra×universo | 0.8765845202 | 0.8762956971 | 0.01 | 2.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 32 X=1 | amostra×universo | 0.8105534933 | 0.8110866112 | 0.01 | 5.3e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 32 X=1 | amostra×universo | 0.864792436 | 0.864272056 | 0.01 | 5.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 33 X=1 | amostra×universo | 0.8745755905 | 0.8734205279 | 0.01 | 1.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 33 X=1 | amostra×universo | 0.8305740495 | 0.8282208417 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 35 X=1 | amostra×universo | 0.9583158853 | 0.9577724336 | 0.01 | 5.4e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 35 X=1 | amostra×universo | 0.9566908196 | 0.9539991863 | 0.01 | 2.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 41 X=1 | amostra×universo | 0.8843108978 | 0.8849478851 | 0.01 | 6.4e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 41 X=1 | amostra×universo | 0.8960973943 | 0.8955245928 | 0.01 | 5.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 42 X=1 | amostra×universo | 0.8346572463 | 0.8363757968 | 0.01 | 1.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 42 X=1 | amostra×universo | 0.8706502683 | 0.8687400455 | 0.01 | 1.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 43 X=1 | amostra×universo | 0.8607982063 | 0.8614663098 | 0.01 | 6.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 43 X=1 | amostra×universo | 0.8895550442 | 0.8853902223 | 0.01 | 4.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 50 X=1 | amostra×universo | 0.877609372 | 0.8814486417 | 0.01 | 3.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 50 X=1 | amostra×universo | 0.8729300726 | 0.8721635818 | 0.01 | 7.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 51 X=1 | amostra×universo | 0.8062462072 | 0.806921658 | 0.01 | 6.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 51 X=1 | amostra×universo | 0.8137841405 | 0.8098340484 | 0.01 | 4.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 52 X=1 | amostra×universo | 0.8615495138 | 0.8624809842 | 0.01 | 9.3e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 52 X=1 | amostra×universo | 0.8386253799 | 0.837587028 | 0.01 | 1.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 53 X=1 | amostra×universo | 0.9435703787 | 0.9437683395 | 0.01 | 2.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 53 X=1 | amostra×universo | 0.9271605957 | 0.9261009264 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B BR X=1 | amostra×universo | 0.7272506925 | 0.7266428148 | 0.01 | 6.1e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N BR X=1 | amostra×universo | 0.5884987282 | 0.5859903998 | 0.01 | 2.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 11 X=1 | amostra×universo | 0.1538123374 | 0.1474630616 | 0.01 | 6.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 11 X=1 | amostra×universo | 0.1272868056 | 0.1319465346 | 0.01 | 4.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 12 X=1 | amostra×universo | 0.4512916946 | 0.4418407337 | 0.01 | 9.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 12 X=1 | amostra×universo | 0.3621662694 | 0.3576198501 | 0.01 | 4.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 13 X=1 | amostra×universo | 0.4336074613 | 0.4237959542 | 0.01 | 9.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 13 X=1 | amostra×universo | 0.3364489269 | 0.3314614018 | 0.01 | 5.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 14 X=1 | amostra×universo | 0.5730450146 | 0.5488685214 | 0.01 | 2.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 14 X=1 | amostra×universo | 0.4734564607 | 0.4596416281 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 15 X=1 | amostra×universo | 0.2664853819 | 0.2621574617 | 0.01 | 4.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 15 X=1 | amostra×universo | 0.1876082218 | 0.1869132897 | 0.01 | 6.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 16 X=1 | amostra×universo | 0.1611140974 | 0.1608628575 | 0.01 | 2.5e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 16 X=1 | amostra×universo | 0.110810195 | 0.1131044476 | 0.01 | 2.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 17 X=1 | amostra×universo | 0.3694959295 | 0.3712348473 | 0.01 | 1.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 17 X=1 | amostra×universo | 0.2777400377 | 0.2750018384 | 0.01 | 2.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 21 X=1 | amostra×universo | 0.248368385 | 0.249416921 | 0.01 | 1.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 21 X=1 | amostra×universo | 0.1683296071 | 0.16653257 | 0.01 | 1.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 22 X=1 | amostra×universo | 0.2392617189 | 0.2333820307 | 0.01 | 5.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 22 X=1 | amostra×universo | 0.1750045033 | 0.172481903 | 0.01 | 2.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 23 X=1 | amostra×universo | 0.4765378592 | 0.4743769786 | 0.01 | 2.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 23 X=1 | amostra×universo | 0.3928157809 | 0.3911085937 | 0.01 | 1.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 24 X=1 | amostra×universo | 0.3748570822 | 0.3746045951 | 0.01 | 2.5e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 24 X=1 | amostra×universo | 0.304584162 | 0.2979471869 | 0.01 | 6.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 25 X=1 | amostra×universo | 0.5575281251 | 0.5559717174 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 25 X=1 | amostra×universo | 0.462555568 | 0.4615469771 | 0.01 | 1.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 26 X=1 | amostra×universo | 0.6064816974 | 0.6050849168 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 26 X=1 | amostra×universo | 0.5090857567 | 0.5057871956 | 0.01 | 3.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 27 X=1 | amostra×universo | 0.3788983714 | 0.3786311915 | 0.01 | 2.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 27 X=1 | amostra×universo | 0.3298216138 | 0.3275796067 | 0.01 | 2.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 28 X=1 | amostra×universo | 0.609627663 | 0.6148674258 | 0.01 | 5.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 28 X=1 | amostra×universo | 0.5252107979 | 0.5199311864 | 0.01 | 5.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 29 X=1 | amostra×universo | 0.5541463509 | 0.5520564357 | 0.01 | 2.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 29 X=1 | amostra×universo | 0.5379091258 | 0.5377896191 | 0.01 | 1.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 31 X=1 | amostra×universo | 0.8390543149 | 0.8402263434 | 0.01 | 1.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 31 X=1 | amostra×universo | 0.7879273236 | 0.7861171958 | 0.01 | 1.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 32 X=1 | amostra×universo | 0.7493206168 | 0.748092113 | 0.01 | 1.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 32 X=1 | amostra×universo | 0.7595879303 | 0.7595257737 | 0.01 | 6.2e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 33 X=1 | amostra×universo | 0.8606079651 | 0.8601250642 | 0.01 | 4.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 33 X=1 | amostra×universo | 0.8345358075 | 0.8327861412 | 0.01 | 1.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 35 X=1 | amostra×universo | 0.9269973773 | 0.9268961278 | 0.01 | 1.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 35 X=1 | amostra×universo | 0.8938343546 | 0.8917418669 | 0.01 | 2.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 41 X=1 | amostra×universo | 0.7220990918 | 0.7216758995 | 0.01 | 4.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 41 X=1 | amostra×universo | 0.6680566534 | 0.6655415862 | 0.01 | 2.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 42 X=1 | amostra×universo | 0.5433692762 | 0.5415277062 | 0.01 | 1.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 42 X=1 | amostra×universo | 0.5540707439 | 0.5499856095 | 0.01 | 4.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 43 X=1 | amostra×universo | 0.6334918378 | 0.6323489072 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 43 X=1 | amostra×universo | 0.6567431213 | 0.6484530454 | 0.01 | 8.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 50 X=1 | amostra×universo | 0.5728725971 | 0.5697854609 | 0.01 | 3.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 50 X=1 | amostra×universo | 0.4719777803 | 0.4673783263 | 0.01 | 4.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 51 X=1 | amostra×universo | 0.3659959499 | 0.3650032013 | 0.01 | 9.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 51 X=1 | amostra×universo | 0.3333199273 | 0.3291053458 | 0.01 | 4.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 52 X=1 | amostra×universo | 0.6033757617 | 0.6000355023 | 0.01 | 3.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 52 X=1 | amostra×universo | 0.5039053859 | 0.4999624273 | 0.01 | 3.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 53 X=1 | amostra×universo | 0.879737349 | 0.8811171676 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 53 X=1 | amostra×universo | 0.849688584 | 0.8491526446 | 0.01 | 5.4e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B BR X=1 | amostra×universo | 0.9499705751 | 0.949668135 | 0.01 | 3.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N BR X=1 | amostra×universo | 0.8948695199 | 0.8935346225 | 0.01 | 1.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 11 X=1 | amostra×universo | 0.7899293629 | 0.7893540499 | 0.01 | 5.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 11 X=1 | amostra×universo | 0.8012011147 | 0.8004039335 | 0.01 | 8.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 12 X=1 | amostra×universo | 0.8383986247 | 0.8349588909 | 0.01 | 3.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 12 X=1 | amostra×universo | 0.7861815101 | 0.7810772106 | 0.01 | 5.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 13 X=1 | amostra×universo | 0.9038114785 | 0.8873040835 | 0.01 | 1.7e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 13 X=1 | amostra×universo | 0.8445138497 | 0.8368400811 | 0.01 | 7.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 14 X=1 | amostra×universo | 0.8923300582 | 0.8774107313 | 0.01 | 1.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 14 X=1 | amostra×universo | 0.8594722254 | 0.8465262321 | 0.01 | 1.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 15 X=1 | amostra×universo | 0.8455488977 | 0.8414582842 | 0.01 | 4.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 15 X=1 | amostra×universo | 0.7725461332 | 0.7705188676 | 0.01 | 2.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 16 X=1 | amostra×universo | 0.9415809971 | 0.9373917347 | 0.01 | 4.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 16 X=1 | amostra×universo | 0.9013709041 | 0.9039236492 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 17 X=1 | amostra×universo | 0.8841869636 | 0.8834704287 | 0.01 | 7.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 17 X=1 | amostra×universo | 0.8458342219 | 0.8457952222 | 0.01 | 3.9e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 21 X=1 | amostra×universo | 0.7926371603 | 0.7946615518 | 0.01 | 2.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 21 X=1 | amostra×universo | 0.7005333014 | 0.6997348946 | 0.01 | 8.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 22 X=1 | amostra×universo | 0.786672198 | 0.7895548839 | 0.01 | 2.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 22 X=1 | amostra×universo | 0.7237785512 | 0.7246762433 | 0.01 | 9.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 23 X=1 | amostra×universo | 0.8843643462 | 0.8850402294 | 0.01 | 6.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 23 X=1 | amostra×universo | 0.8462657653 | 0.8448292168 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 24 X=1 | amostra×universo | 0.9217559399 | 0.9224076278 | 0.01 | 6.5e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 24 X=1 | amostra×universo | 0.9013746158 | 0.9014470208 | 0.01 | 7.2e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 25 X=1 | amostra×universo | 0.8656540662 | 0.8685373661 | 0.01 | 2.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 25 X=1 | amostra×universo | 0.8393876828 | 0.8371907787 | 0.01 | 2.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 26 X=1 | amostra×universo | 0.8838122509 | 0.883313782 | 0.01 | 5.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 26 X=1 | amostra×universo | 0.8486229359 | 0.8472094902 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 27 X=1 | amostra×universo | 0.8925946411 | 0.8924644093 | 0.01 | 1.3e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 27 X=1 | amostra×universo | 0.8661721249 | 0.8657806132 | 0.01 | 3.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 28 X=1 | amostra×universo | 0.9289789311 | 0.9298051543 | 0.01 | 8.3e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 28 X=1 | amostra×universo | 0.9105253532 | 0.9115496818 | 0.01 | 1.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 29 X=1 | amostra×universo | 0.8453657082 | 0.8455846125 | 0.01 | 2.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 29 X=1 | amostra×universo | 0.8328509314 | 0.8327555767 | 0.01 | 9.5e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 31 X=1 | amostra×universo | 0.9453031168 | 0.9451990607 | 0.01 | 1.0e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 31 X=1 | amostra×universo | 0.9152710596 | 0.9144467021 | 0.01 | 8.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 32 X=1 | amostra×universo | 0.9234170511 | 0.923772922 | 0.01 | 3.6e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 32 X=1 | amostra×universo | 0.9342964807 | 0.9345610969 | 0.01 | 2.6e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 33 X=1 | amostra×universo | 0.9873395555 | 0.9864629483 | 0.01 | 8.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 33 X=1 | amostra×universo | 0.9762809289 | 0.9748050414 | 0.01 | 1.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 35 X=1 | amostra×universo | 0.9914996641 | 0.9908285609 | 0.01 | 6.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 35 X=1 | amostra×universo | 0.9889207846 | 0.9870479956 | 0.01 | 1.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 41 X=1 | amostra×universo | 0.9448165289 | 0.9452831752 | 0.01 | 4.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 41 X=1 | amostra×universo | 0.9443813931 | 0.9435060292 | 0.01 | 8.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 42 X=1 | amostra×universo | 0.9687123073 | 0.9680842043 | 0.01 | 6.3e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 42 X=1 | amostra×universo | 0.9673441831 | 0.9645773607 | 0.01 | 2.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 43 X=1 | amostra×universo | 0.9556236847 | 0.9556120754 | 0.01 | 1.2e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 43 X=1 | amostra×universo | 0.9552731184 | 0.9526340524 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 50 X=1 | amostra×universo | 0.9279891996 | 0.9295036022 | 0.01 | 1.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 50 X=1 | amostra×universo | 0.9131854596 | 0.9125978226 | 0.01 | 5.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 51 X=1 | amostra×universo | 0.8950491939 | 0.8966145852 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 51 X=1 | amostra×universo | 0.889426043 | 0.8884492948 | 0.01 | 9.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 52 X=1 | amostra×universo | 0.9509995718 | 0.9513110306 | 0.01 | 3.1e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 52 X=1 | amostra×universo | 0.9397132324 | 0.9396603354 | 0.01 | 5.3e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 53 X=1 | amostra×universo | 0.9931882287 | 0.9925679446 | 0.01 | 6.2e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 53 X=1 | amostra×universo | 0.985939422 | 0.9859833523 | 0.01 | 4.4e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B BR X=2 | amostra×universo | 0.8722293986 | 0.8654538729 | 0.01 | 6.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N BR X=2 | amostra×universo | 0.8152107265 | 0.803730829 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 11 X=2 | amostra×universo | 0.4904013344 | 0.4761793894 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 11 X=2 | amostra×universo | 0.4525225632 | 0.4460881312 | 0.01 | 6.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 12 X=2 | amostra×universo | 0.5628165322 | 0.5328309805 | 0.01 | 3.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 12 X=2 | amostra×universo | 0.5278883419 | 0.5106717464 | 0.01 | 1.7e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 13 X=2 | amostra×universo | 0.6786793732 | 0.623540288 | 0.01 | 5.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 13 X=2 | amostra×universo | 0.6845855689 | 0.6552065284 | 0.01 | 2.9e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 14 X=2 | amostra×universo | 0.8655244686 | 0.7990433057 | 0.01 | 6.6e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 14 X=2 | amostra×universo | 0.845851787 | 0.7997148369 | 0.01 | 4.6e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 15 X=2 | amostra×universo | 0.4994812518 | 0.4910711085 | 0.01 | 8.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 15 X=2 | amostra×universo | 0.4865963059 | 0.481549285 | 0.01 | 5.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 16 X=2 | amostra×universo | 0.4301616897 | 0.4199224418 | 0.01 | 1.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 16 X=2 | amostra×universo | 0.4385478691 | 0.4298223984 | 0.01 | 8.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 17 X=2 | amostra×universo | 0.8378433829 | 0.813398715 | 0.01 | 2.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 17 X=2 | amostra×universo | 0.8133764759 | 0.7997551465 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 21 X=2 | amostra×universo | 0.6973325679 | 0.676456674 | 0.01 | 2.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 21 X=2 | amostra×universo | 0.6566735815 | 0.6460461421 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 22 X=2 | amostra×universo | 0.7834298624 | 0.7714955511 | 0.01 | 1.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 22 X=2 | amostra×universo | 0.7676998518 | 0.7601107021 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 23 X=2 | amostra×universo | 0.8193232363 | 0.804234583 | 0.01 | 1.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 23 X=2 | amostra×universo | 0.7836473726 | 0.7723324109 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 24 X=2 | amostra×universo | 0.8620153832 | 0.8562489716 | 0.01 | 5.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 24 X=2 | amostra×universo | 0.8433498768 | 0.8336466296 | 0.01 | 9.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 25 X=2 | amostra×universo | 0.7652367548 | 0.7576323046 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 25 X=2 | amostra×universo | 0.7368664591 | 0.723255842 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 26 X=2 | amostra×universo | 0.7277200418 | 0.7169640891 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 26 X=2 | amostra×universo | 0.711964832 | 0.7001162516 | 0.01 | 1.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 27 X=2 | amostra×universo | 0.6977116994 | 0.686450274 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 27 X=2 | amostra×universo | 0.6788644834 | 0.6688628811 | 0.01 | 1.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 28 X=2 | amostra×universo | 0.8849892028 | 0.8706478092 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 28 X=2 | amostra×universo | 0.8478507011 | 0.8365082025 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 29 X=2 | amostra×universo | 0.8387910189 | 0.8241549859 | 0.01 | 1.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 29 X=2 | amostra×universo | 0.8318777054 | 0.8237093098 | 0.01 | 8.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 31 X=2 | amostra×universo | 0.8829021777 | 0.8772351644 | 0.01 | 5.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 31 X=2 | amostra×universo | 0.8765845202 | 0.8671843759 | 0.01 | 9.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 32 X=2 | amostra×universo | 0.8105534933 | 0.8060579479 | 0.01 | 4.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 32 X=2 | amostra×universo | 0.864792436 | 0.8569325933 | 0.01 | 7.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 33 X=2 | amostra×universo | 0.8745755905 | 0.8660213028 | 0.01 | 8.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 33 X=2 | amostra×universo | 0.8305740495 | 0.8185262753 | 0.01 | 1.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 35 X=2 | amostra×universo | 0.9583158853 | 0.9544592908 | 0.01 | 3.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 35 X=2 | amostra×universo | 0.9566908196 | 0.9463057894 | 0.01 | 1.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 41 X=2 | amostra×universo | 0.8843108978 | 0.881336308 | 0.01 | 3.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 41 X=2 | amostra×universo | 0.8960973943 | 0.8852912223 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 42 X=2 | amostra×universo | 0.8346572463 | 0.8324069408 | 0.01 | 2.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 42 X=2 | amostra×universo | 0.8706502683 | 0.8493601825 | 0.01 | 2.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 43 X=2 | amostra×universo | 0.8607982063 | 0.8578900309 | 0.01 | 2.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 43 X=2 | amostra×universo | 0.8895550442 | 0.8660585948 | 0.01 | 2.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 50 X=2 | amostra×universo | 0.877609372 | 0.8750481081 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 50 X=2 | amostra×universo | 0.8729300726 | 0.8633991077 | 0.01 | 9.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 51 X=2 | amostra×universo | 0.8062462072 | 0.7936772444 | 0.01 | 1.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 51 X=2 | amostra×universo | 0.8137841405 | 0.796964315 | 0.01 | 1.7e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 52 X=2 | amostra×universo | 0.8615495138 | 0.8543334363 | 0.01 | 7.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 52 X=2 | amostra×universo | 0.8386253799 | 0.8292886257 | 0.01 | 9.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 B 53 X=2 | amostra×universo | 0.9435703787 | 0.9399954866 | 0.01 | 3.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I1 N 53 X=2 | amostra×universo | 0.9271605957 | 0.9215358265 | 0.01 | 5.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B BR X=2 | amostra×universo | 0.7272506925 | 0.7213879643 | 0.01 | 5.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N BR X=2 | amostra×universo | 0.5884987282 | 0.5803824217 | 0.01 | 8.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 11 X=2 | amostra×universo | 0.1538123374 | 0.1508532621 | 0.01 | 3.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 11 X=2 | amostra×universo | 0.1272868056 | 0.1347397677 | 0.01 | 7.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 12 X=2 | amostra×universo | 0.4512916946 | 0.4266140006 | 0.01 | 2.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 12 X=2 | amostra×universo | 0.3621662694 | 0.3526953006 | 0.01 | 9.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 13 X=2 | amostra×universo | 0.4336074613 | 0.4101363827 | 0.01 | 2.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 13 X=2 | amostra×universo | 0.3364489269 | 0.3279917342 | 0.01 | 8.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 14 X=2 | amostra×universo | 0.5730450146 | 0.5309082625 | 0.01 | 4.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 14 X=2 | amostra×universo | 0.4734564607 | 0.4516035916 | 0.01 | 2.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 15 X=2 | amostra×universo | 0.2664853819 | 0.2619665089 | 0.01 | 4.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 15 X=2 | amostra×universo | 0.1876082218 | 0.1880207272 | 0.01 | 4.1e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 16 X=2 | amostra×universo | 0.1611140974 | 0.1665141572 | 0.01 | 5.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 16 X=2 | amostra×universo | 0.110810195 | 0.117046869 | 0.01 | 6.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 17 X=2 | amostra×universo | 0.3694959295 | 0.3690424693 | 0.01 | 4.5e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 17 X=2 | amostra×universo | 0.2777400377 | 0.2753901543 | 0.01 | 2.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 21 X=2 | amostra×universo | 0.248368385 | 0.2481031885 | 0.01 | 2.7e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 21 X=2 | amostra×universo | 0.1683296071 | 0.1676455144 | 0.01 | 6.8e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 22 X=2 | amostra×universo | 0.2392617189 | 0.233693108 | 0.01 | 5.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 22 X=2 | amostra×universo | 0.1750045033 | 0.1735855799 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 23 X=2 | amostra×universo | 0.4765378592 | 0.4690640999 | 0.01 | 7.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 23 X=2 | amostra×universo | 0.3928157809 | 0.388394551 | 0.01 | 4.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 24 X=2 | amostra×universo | 0.3748570822 | 0.3739639555 | 0.01 | 8.9e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 24 X=2 | amostra×universo | 0.304584162 | 0.2981617479 | 0.01 | 6.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 25 X=2 | amostra×universo | 0.5575281251 | 0.5497029333 | 0.01 | 7.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 25 X=2 | amostra×universo | 0.462555568 | 0.4570269269 | 0.01 | 5.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 26 X=2 | amostra×universo | 0.6064816974 | 0.5968144121 | 0.01 | 9.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 26 X=2 | amostra×universo | 0.5090857567 | 0.5000055315 | 0.01 | 9.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 27 X=2 | amostra×universo | 0.3788983714 | 0.3763234518 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 27 X=2 | amostra×universo | 0.3298216138 | 0.3263217357 | 0.01 | 3.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 28 X=2 | amostra×universo | 0.609627663 | 0.6060281714 | 0.01 | 3.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 28 X=2 | amostra×universo | 0.5252107979 | 0.5154270797 | 0.01 | 9.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 29 X=2 | amostra×universo | 0.5541463509 | 0.5435714685 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 29 X=2 | amostra×universo | 0.5379091258 | 0.5330895919 | 0.01 | 4.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 31 X=2 | amostra×universo | 0.8390543149 | 0.8338953006 | 0.01 | 5.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 31 X=2 | amostra×universo | 0.7879273236 | 0.7779996337 | 0.01 | 9.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 32 X=2 | amostra×universo | 0.7493206168 | 0.7423738852 | 0.01 | 6.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 32 X=2 | amostra×universo | 0.7595879303 | 0.7520243007 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 33 X=2 | amostra×universo | 0.8606079651 | 0.8529775101 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 33 X=2 | amostra×universo | 0.8345358075 | 0.8233946258 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 35 X=2 | amostra×universo | 0.9269973773 | 0.9233070662 | 0.01 | 3.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 35 X=2 | amostra×universo | 0.8938343546 | 0.8836114452 | 0.01 | 1.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 41 X=2 | amostra×universo | 0.7220990918 | 0.7190296331 | 0.01 | 3.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 41 X=2 | amostra×universo | 0.6680566534 | 0.6584674119 | 0.01 | 9.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 42 X=2 | amostra×universo | 0.5433692762 | 0.5401319984 | 0.01 | 3.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 42 X=2 | amostra×universo | 0.5540707439 | 0.5432500182 | 0.01 | 1.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 43 X=2 | amostra×universo | 0.6334918378 | 0.6299910072 | 0.01 | 3.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 43 X=2 | amostra×universo | 0.6567431213 | 0.6348220675 | 0.01 | 2.2e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 50 X=2 | amostra×universo | 0.5728725971 | 0.5678457545 | 0.01 | 5.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 50 X=2 | amostra×universo | 0.4719777803 | 0.4660078087 | 0.01 | 6.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 51 X=2 | amostra×universo | 0.3659959499 | 0.3648485514 | 0.01 | 1.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 51 X=2 | amostra×universo | 0.3333199273 | 0.3291633255 | 0.01 | 4.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 52 X=2 | amostra×universo | 0.6033757617 | 0.5977051476 | 0.01 | 5.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 52 X=2 | amostra×universo | 0.5039053859 | 0.4983982162 | 0.01 | 5.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 B 53 X=2 | amostra×universo | 0.879737349 | 0.8783122665 | 0.01 | 1.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I2 N 53 X=2 | amostra×universo | 0.849688584 | 0.8457386666 | 0.01 | 3.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B BR X=2 | amostra×universo | 0.9499705751 | 0.9457553522 | 0.01 | 4.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N BR X=2 | amostra×universo | 0.8948695199 | 0.888242231 | 0.01 | 6.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 11 X=2 | amostra×universo | 0.7899293629 | 0.7817502699 | 0.01 | 8.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 11 X=2 | amostra×universo | 0.8012011147 | 0.7938602383 | 0.01 | 7.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 12 X=2 | amostra×universo | 0.8383986247 | 0.8153068536 | 0.01 | 2.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 12 X=2 | amostra×universo | 0.7861815101 | 0.7716270709 | 0.01 | 1.5e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 13 X=2 | amostra×universo | 0.9038114785 | 0.860875284 | 0.01 | 4.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 13 X=2 | amostra×universo | 0.8445138497 | 0.8250474189 | 0.01 | 1.9e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 14 X=2 | amostra×universo | 0.8923300582 | 0.8514895278 | 0.01 | 4.1e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 14 X=2 | amostra×universo | 0.8594722254 | 0.8317721617 | 0.01 | 2.8e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 15 X=2 | amostra×universo | 0.8455488977 | 0.8292880861 | 0.01 | 1.6e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 15 X=2 | amostra×universo | 0.7725461332 | 0.7652060332 | 0.01 | 7.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 16 X=2 | amostra×universo | 0.9415809971 | 0.9214331448 | 0.01 | 2.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 16 X=2 | amostra×universo | 0.9013709041 | 0.896347435 | 0.01 | 5.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 17 X=2 | amostra×universo | 0.8841869636 | 0.8703469276 | 0.01 | 1.4e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 17 X=2 | amostra×universo | 0.8458342219 | 0.8379273675 | 0.01 | 7.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 21 X=2 | amostra×universo | 0.7926371603 | 0.779710958 | 0.01 | 1.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 21 X=2 | amostra×universo | 0.7005333014 | 0.6931772132 | 0.01 | 7.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 22 X=2 | amostra×universo | 0.786672198 | 0.7791801026 | 0.01 | 7.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 22 X=2 | amostra×universo | 0.7237785512 | 0.7191470054 | 0.01 | 4.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 23 X=2 | amostra×universo | 0.8843643462 | 0.8767253065 | 0.01 | 7.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 23 X=2 | amostra×universo | 0.8462657653 | 0.8393241468 | 0.01 | 6.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 24 X=2 | amostra×universo | 0.9217559399 | 0.9177866507 | 0.01 | 4.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 24 X=2 | amostra×universo | 0.9013746158 | 0.8962903925 | 0.01 | 5.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 25 X=2 | amostra×universo | 0.8656540662 | 0.8630593123 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 25 X=2 | amostra×universo | 0.8393876828 | 0.8320632071 | 0.01 | 7.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 26 X=2 | amostra×universo | 0.8838122509 | 0.8774303304 | 0.01 | 6.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 26 X=2 | amostra×universo | 0.8486229359 | 0.8420011474 | 0.01 | 6.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 27 X=2 | amostra×universo | 0.8925946411 | 0.8859523399 | 0.01 | 6.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 27 X=2 | amostra×universo | 0.8661721249 | 0.8610750783 | 0.01 | 5.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 28 X=2 | amostra×universo | 0.9289789311 | 0.9227752721 | 0.01 | 6.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 28 X=2 | amostra×universo | 0.9105253532 | 0.906771663 | 0.01 | 3.8e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 29 X=2 | amostra×universo | 0.8453657082 | 0.8372547182 | 0.01 | 8.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 29 X=2 | amostra×universo | 0.8328509314 | 0.8280004961 | 0.01 | 4.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 31 X=2 | amostra×universo | 0.9453031168 | 0.9414174001 | 0.01 | 3.9e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 31 X=2 | amostra×universo | 0.9152710596 | 0.9095455058 | 0.01 | 5.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 32 X=2 | amostra×universo | 0.9234170511 | 0.9210582879 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 32 X=2 | amostra×universo | 0.9342964807 | 0.9311419786 | 0.01 | 3.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 33 X=2 | amostra×universo | 0.9873395555 | 0.9832314194 | 0.01 | 4.1e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 33 X=2 | amostra×universo | 0.9762809289 | 0.9703058526 | 0.01 | 6.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 35 X=2 | amostra×universo | 0.9914996641 | 0.9891867113 | 0.01 | 2.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 35 X=2 | amostra×universo | 0.9889207846 | 0.9833339459 | 0.01 | 5.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 41 X=2 | amostra×universo | 0.9448165289 | 0.9432253003 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 41 X=2 | amostra×universo | 0.9443813931 | 0.937746175 | 0.01 | 6.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 42 X=2 | amostra×universo | 0.9687123073 | 0.9661835414 | 0.01 | 2.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 42 X=2 | amostra×universo | 0.9673441831 | 0.9571088092 | 0.01 | 1.0e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 43 X=2 | amostra×universo | 0.9556236847 | 0.9534118198 | 0.01 | 2.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 43 X=2 | amostra×universo | 0.9552731184 | 0.9419462215 | 0.01 | 1.3e-02 | **DIVERGE** |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 50 X=2 | amostra×universo | 0.9279891996 | 0.9258075768 | 0.01 | 2.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 50 X=2 | amostra×universo | 0.9131854596 | 0.9074809937 | 0.01 | 5.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 51 X=2 | amostra×universo | 0.8950491939 | 0.8878056849 | 0.01 | 7.2e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 51 X=2 | amostra×universo | 0.889426043 | 0.8801308896 | 0.01 | 9.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 52 X=2 | amostra×universo | 0.9509995718 | 0.9476148704 | 0.01 | 3.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 52 X=2 | amostra×universo | 0.9397132324 | 0.9357232122 | 0.01 | 4.0e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 B 53 X=2 | amostra×universo | 0.9931882287 | 0.9906105236 | 0.01 | 2.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | amostra×universo I4 N 53 X=2 | amostra×universo | 0.985939422 | 0.9835354348 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I1 cor 1 Brasil × SIDRA | amostra×universo | 0.8666897146 | 0.8663378309 | 0.01 | 3.5e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I1 cor 2 Brasil × SIDRA | amostra×universo | 0.8426944717 | 0.8412057857 | 0.01 | 1.5e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I1 cor 4 Brasil × SIDRA | amostra×universo | 0.7949728152 | 0.7936604058 | 0.01 | 1.3e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I2 cor 1 Brasil × SIDRA | amostra×universo | 0.7107429949 | 0.7091122162 | 0.01 | 1.6e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I2 cor 2 Brasil × SIDRA | amostra×universo | 0.6343174151 | 0.6319558853 | 0.01 | 2.4e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I2 cor 4 Brasil × SIDRA | amostra×universo | 0.5494828142 | 0.5467445565 | 0.01 | 2.7e-03 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I7 cor 1 Brasil × SIDRA | amostra×universo | 0.7368121251 | 0.7369062258 | 0.01 | 9.4e-05 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I7 cor 2 Brasil × SIDRA | amostra×universo | 0.7101058316 | 0.7099414814 | 0.01 | 1.6e-04 | ok |
| HB2 | r8_f6_verif_hb2.csv | pessoas I7 cor 4 Brasil × SIDRA | amostra×universo | 0.7197521779 | 0.7195991545 | 0.01 | 1.5e-04 | ok |
| HB3 | r8_f6_verif_hb3.csv | H3.4 razão Branca ÷ Negra (principal, 5% a.a.) | pontual | 2.025272242 | 2.025272242 | 1e-09 | 0.0e+00 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 G PPML ln(m_B/m_N) | pontual | 0.6054908427 | 0.6054908427 | 1e-09 | 8.9e-16 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 G log (ȳ_B − ȳ_N) | pontual | 0.5369206615 | 0.5369206615 | 1e-09 | 8.7e-14 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 R PPML (statsmodels GLM) | pontual | 0.3439196166 | 0.3439196166 | 1e-09 | 3.0e-15 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 R log (lstsq) | pontual | 0.2282399036 | 0.2282399036 | 1e-09 | 1.4e-13 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 EP de R PPML (jacobiano numérico) | EP | 0.02510840482 | 0.02510840481 | 1e-06 | 4.7e-12 | ok |
| HB3 | r8_f6_verif_hb3.csv | HB3 EP de R log-OLS (jacobiano numérico) | EP | 0.01712115903 | 0.01712115903 | 1e-06 | 1.0e-12 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 todas, % ignorado | pontual | 1.866582571 | 1.866582571 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 <1 ano, % ignorado | pontual | 6.079300617 | 6.079300617 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 materno, % ignorado | pontual | 1.68128655 | 1.68128655 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 circulatorias, % ignorado | pontual | 1.681352679 | 1.681352679 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 neoplasias, % ignorado | pontual | 1.779442562 | 1.779442562 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 externas, % ignorado | pontual | 1.426656641 | 1.426656641 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 infecciosas, % ignorado | pontual | 2.057663126 | 2.057663126 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 respiratorias, % ignorado | pontual | 1.826515139 | 1.826515139 | 1e-09 | 2.2e-16 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 endocrinas, % ignorado | pontual | 1.865922145 | 1.865922145 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SIM 2022 mal definidas, % ignorado | pontual | 2.346332191 | 2.346332191 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SINASC 2022 mae, % ignorado | pontual | 2.595941641 | 2.595941641 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | SINASC 2022 recem-nascido, % ignorado | pontual | 2.197217558 | 2.197217558 | 1e-09 | 0.0e+00 | ok |
| VI0 | r8_f6_verif_qualidade.csv | SIM 2022 homicidio, % ignorado | pontual | 1.441530738 | 1.441530738 | 1e-09 | 0.0e+00 | ok |
| VI0 | r8_f6_verif_qualidade.csv | SIM 2022 intervencao legal Y35, % ignorado | pontual | 0.9799118079 | 0.9799118079 | 1e-09 | 0.0e+00 | ok |
| VI0 | r8_f6_verif_qualidade.csv | SIM 2022 indeterminada Y10-Y34, % ignorado | pontual | 1.809051696 | 1.809051696 | 1e-09 | 2.2e-16 | ok |
| VI0 | r8_f6_verif_qualidade.csv | peso da indeterminada 2022, Brasil | pontual | 0.2507668464 | 0.2507668464 | 1e-09 | 5.6e-17 | ok |
| VI0 | r8_f6_verif_qualidade.csv | ESC ignorada, homicídio 15-29, 2022 | pontual | 15.54408677 | 15.54408677 | 1e-09 | 0.0e+00 | ok |
| VI0 | r8_f6_verif_qualidade.csv | homicídio 15-29 2022, % ignorada × EF5 R2 (máx. /dif/ em 27 UFs) | pontual | 0 | 0 | 1e-09 | 0.0e+00 | ok |
| SA0 | r8_f6_verif_qualidade.csv | inclinação r_n_max, SIM todas | pontual | 0.0007518440311 | 0.0007518440311 | 1e-09 | 3.2e-16 | ok |
| SA0 | r8_f6_verif_qualidade.csv | inclinação r_b_max, SIM todas | pontual | 0.01177940129 | 0.01177940129 | 1e-09 | 4.9e-17 | ok |
| SA0 | r8_f6_verif_qualidade.csv | PNS 2019 morador selecionado, % ignorado ponderado | pontual | 0.008734205845 | 0.008734205845 | 1e-09 | 4.3e-17 | ok |
| SA0 | r8_f6_verif_qualidade.csv | PNS 2019 todos os moradores, % ignorado ponderado | pontual | 0.006809709495 | 0.006809709495 | 1e-09 | 5.2e-18 | ok |
| SA1 | r8_f6_verif_sa1.csv | TP Negra 2022, todas (por 100 mil) | pontual | 723.5203351 | 723.5203351 | 1e-09 (relativa) | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | TP Branca 2022, todas (por 100 mil) | pontual | 759.4057546 | 759.4057546 | 1e-09 (relativa) | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_b Negra÷Branca 2022, todas | pontual | 0.7082148099 | 0.7082148099 | 1e-09 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_as Negra÷Branca 2022, todas | pontual | 0.9527453942 | 0.9527453942 | 1e-09 | 1.1e-16 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_as IC inferior 2022, todas | pontual | 0.9496484731 | 0.9496484731 | 1e-06 | 1.1e-16 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_asu Negra÷Branca 2022, todas | pontual | 0.9469193483 | 0.9469193483 | 1e-09 | 1.3e-15 | ok |
| SA1 | r8_f6_verif_sa1.csv | EP de ln R_asu 2022, todas | pontual | 0.001820147552 | 0.001820147552 | 1e-06 | 8.8e-17 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_asu Negra÷Branca 2022, circulatórias | pontual | 0.9924404405 | 0.9924404405 | 1e-09 | 1.2e-15 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_asu Negra÷Branca 2022, externas (sem UF fora) | pontual | 1.267873367 | 1.267873367 | 1e-09 | 2.2e-16 | ok |
| SA1 | r8_f6_verif_sa1.csv | R_as (iii) 2019, denominador PNADC | pontual | 0.872094135 | 0.872094135 | 1e-09 | 1.0e-15 | ok |
| SA1 | r8_f6_verif_sa1.csv | EP de ln R_as (iii) 2019 (Poisson + linearização) | pontual | 0.01142885036 | 0.01142885036 | 1e-06 | 6.2e-17 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, Branca (SIM parquet × TabNet) | pontual | 787363 | 787363 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, Preta (SIM parquet × TabNet) | pontual | 131005 | 131005 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, Amarela (SIM parquet × TabNet) | pontual | 9261 | 9261 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, Parda (SIM parquet × TabNet) | pontual | 582469 | 582469 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, Indígena (SIM parquet × TabNet) | pontual | 5343 | 5343 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, ignorada (SIM parquet × TabNet) | pontual | 28825 | 28825 | 0 | 0.0e+00 | ok |
| SA1 | r8_f6_verif_sa1.csv | Óbitos 2022 por residência, total (SIM parquet × TabNet) | pontual | 1544266 | 1544266 | 0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | TMI Negra 2023+24 (RN, por mil) | pontual | 10.47512498 | 10.47512498 | 1e-09 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | TMI Branca 2023+24 (RN, por mil) | pontual | 14.10554377 | 14.10554377 | 1e-09 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | TMI razão N/B 2023+24 | pontual | 0.7426246838 | 0.7426246838 | 1e-09 | 1.1e-16 | ok |
| SA2 | r8_f6_verif_sa2.csv | EP ln razão TMI | pontual | 0.009440456437 | 0.009440456437 | 1e-06 | 8.0e-17 | ok |
| SA2 | r8_f6_verif_sa2.csv | RMM razão N/B 2022-24 | pontual | 1.156298626 | 1.156298626 | 1e-09 | 2.2e-16 | ok |
| SA2 | r8_f6_verif_sa2.csv | RMM Negra 2022-24 (por 100 mil) | pontual | 56.11245554 | 56.11245554 | 1e-09 | 7.1e-15 | ok |
| SA2 | r8_f6_verif_sa2.csv | % 7+ consultas Negra 2024 | pontual | 0.7662623373 | 0.7662623373 | 1e-09 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | % 7+ consultas Branca 2024 | pontual | 0.8496803332 | 0.8496803332 | 1e-09 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Dif. padronizada 7+ N-B 2024 (UF x idade) | pontual | -0.04285644684 | -0.04285644684 | 1e-09 | 7.6e-17 | ok |
| SA2 | r8_f6_verif_sa2.csv | EP dif. padronizada 7+ 2024 | pontual | 0.0007307293111 | 0.0007307293111 | 1e-06 | 5.7e-17 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, Branca (parquet × TabNet) | pontual | 840050 | 840050 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, Preta (parquet × TabNet) | pontual | 196325 | 196325 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, Amarela (parquet × TabNet) | pontual | 11956 | 11956 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, Parda (parquet × TabNet) | pontual | 1413640 | 1413640 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, Indígena (parquet × TabNet) | pontual | 29623 | 29623 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, ignorada (parquet × TabNet) | pontual | 45982 | 45982 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2023, total (parquet × TabNet) | pontual | 2537576 | 2537576 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, Branca (parquet × TabNet) | pontual | 789924 | 789924 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, Preta (parquet × TabNet) | pontual | 190023 | 190023 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, Amarela (parquet × TabNet) | pontual | 10920 | 10920 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, Parda (parquet × TabNet) | pontual | 1333485 | 1333485 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, Indígena (parquet × TabNet) | pontual | 29143 | 29143 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, ignorada (parquet × TabNet) | pontual | 35830 | 35830 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Nascidos vivos (RN) 2024, total (parquet × TabNet) | pontual | 2389325 | 2389325 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, Branca (parquet × TabNet) | pontual | 12187 | 12187 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, Preta (parquet × TabNet) | pontual | 1049 | 1049 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, Amarela (parquet × TabNet) | pontual | 46 | 46 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, Parda (parquet × TabNet) | pontual | 16012 | 16012 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, Indígena (parquet × TabNet) | pontual | 766 | 766 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, ignorada (parquet × TabNet) | pontual | 1956 | 1957 | 0.0 | 1.0e+00 | **DIVERGE** |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2023, total (parquet × TabNet) | pontual | 32016 | 32017 | 0.0 | 1.0e+00 | **DIVERGE** |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, Branca (parquet × TabNet) | pontual | 11527 | 11527 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, Preta (parquet × TabNet) | pontual | 1043 | 1043 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, Amarela (parquet × TabNet) | pontual | 38 | 38 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, Parda (parquet × TabNet) | pontual | 15055 | 15055 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, Indígena (parquet × TabNet) | pontual | 712 | 712 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, ignorada (parquet × TabNet) | pontual | 1645 | 1645 | 0.0 | 0.0e+00 | ok |
| SA2 | r8_f6_verif_sa2.csv | Óbitos < 1 ano 2024, total (parquet × TabNet) | pontual | 30020 | 30020 | 0.0 | 0.0e+00 | ok |
| SA3 | r8_f6_verif_sa3.csv | A1 Negra 2019 | pontual | 0.06668955068 | 0.06668955068 | 1e-09 | 8.3e-17 | ok |
| SA3 | r8_f6_verif_sa3.csv | A1 Branca 2019 | pontual | 0.04665890995 | 0.04665890995 | 1e-09 | 2.1e-16 | ok |
| SA3 | r8_f6_verif_sa3.csv | A2 Negra 2019 | pontual | 0.7385025492 | 0.7385025492 | 1e-09 | 1.8e-14 | ok |
| SA3 | r8_f6_verif_sa3.csv | A2 Branca 2019 | pontual | 0.7933742748 | 0.7933742748 | 1e-09 | 1.1e-15 | ok |
| SA3 | r8_f6_verif_sa3.csv | A3 Negra 2019 | pontual | 0.185847958 | 0.185847958 | 1e-09 | 3.1e-15 | ok |
| SA3 | r8_f6_verif_sa3.csv | A3 Branca 2019 | pontual | 0.3713715662 | 0.3713715662 | 1e-09 | 5.2e-15 | ok |
| SA3 | r8_f6_verif_sa3.csv | A1 Δ_p 2019 (idade x sexo x UF) | pontual | 0.01919899069 | 0.01919899069 | 1e-09 | 3.5e-18 | ok |
| SA3 | r8_f6_verif_sa3.csv | EP de Δ_p A1 2019 | pontual | 0.002755278472 | 0.002755278472 | 1e-06 | 3.6e-17 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2013 Total | pontual | 66.194224 | 66.2 | 0.05 | 5.8e-03 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2013 Branca | pontual | 70.338922 | 70.3 | 0.05 | 3.9e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2013 Preta | pontual | 61.874185 | 61.9 | 0.05 | 2.6e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2013 Parda | pontual | 62.42235 | 62.4 | 0.05 | 2.2e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2019 Total | pontual | 66.112379 | 66.1 | 0.05 | 1.2e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2019 Branca | pontual | 71.019874 | 71 | 0.05 | 2.0e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2019 Preta | pontual | 62.945537 | 62.9 | 0.05 | 4.6e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 4756/4738 autoavaliação boa ou muito boa (18+) 2019 Parda | pontual | 62.071704 | 62.1 | 0.05 | 2.8e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 5061/5362 consultou médico em 12 meses (todas as idades) 2019 Total | pontual | 76.177277 | 76.2 | 0.05 | 2.3e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 5061/5362 consultou médico em 12 meses (todas as idades) 2019 Branca | pontual | 79.425896 | 79.4 | 0.05 | 2.6e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 5061/5362 consultou médico em 12 meses (todas as idades) 2019 Preta | pontual | 74.815062 | 74.8 | 0.05 | 1.5e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 5061/5362 consultou médico em 12 meses (todas as idades) 2019 Parda | pontual | 73.280695 | 73.3 | 0.05 | 1.9e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 7573/10908 plano de saúde médico (todas as idades) 2019 Total | pontual | 26.045172 | 26 | 0.05 | 4.5e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 7573/10908 plano de saúde médico (todas as idades) 2019 Branca | pontual | 36.522402 | 36.5 | 0.05 | 2.2e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 7573/10908 plano de saúde médico (todas as idades) 2019 Preta | pontual | 18.376887 | 18.4 | 0.05 | 2.3e-02 | ok |
| SA3 | r8_f6_verif_sa3.csv | SIDRA 7573/10908 plano de saúde médico (todas as idades) 2019 Parda | pontual | 17.593155 | 17.6 | 0.05 | 6.8e-03 | ok |
| VI1 | r8_f6_verif_vi1.csv | TP Negra 2022, homicídio (por 100 mil) | pontual | 29.59976856 | 29.59976856 | 1e-09 (relativa) | 4.8e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | TP Branca 2022, homicídio (por 100 mil) | pontual | 11.82031709 | 11.82031709 | 1e-09 (relativa) | 1.5e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_b Negra÷Branca 2022, homicídio | pontual | 2.795503939 | 2.795503939 | 1e-09 | 4.4e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_as Negra÷Branca 2022, homicídio | pontual | 2.504143361 | 2.504143361 | 1e-09 | 1.8e-15 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_asu Negra÷Branca 2022, homicídio | pontual | 2.179837812 | 2.179837812 | 1e-09 | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | EP de ln R_asu 2022, homicídio | pontual | 0.01255823368 | 0.01255823368 | 1e-06 | 5.7e-17 | ok |
| VI1 | r8_f6_verif_vi1.csv | IC inferior R_asu 2022, homicídio | pontual | 2.126838895 | 2.126838895 | 1e-06 | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Limite R_asu (+100% Y10–Y34) 2022 | pontual | 1.886212017 | 1.886212017 | 1e-09 | 4.4e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | Limite R_asu IC superior 2022 | pontual | 1.923911446 | 1.923911446 | 1e-06 | 4.4e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_asu Negra÷Branca 2022, homicídio 15–29 | pontual | 2.562954064 | 2.562954064 | 1e-09 | 8.9e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_as Negra÷Branca 2022, homicídio 15–29 | pontual | 3.035375421 | 3.035375421 | 1e-09 | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa Y35 Negra 2022–2024, Brasil (por 100 mil/ano) | pontual | 1.747012056 | 1.747012056 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa Y35 Branca 2022–2024, Brasil (por 100 mil/ano) | pontual | 0.533178973 | 0.533178973 | 1e-09 (relativa) | 2.1e-16 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa bruta 15–29 Negra 2022 (VI1, universo EF5) × EF5 R2 | pontual | 68.79581365 | 68.79581365 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa bruta 15–29 Branca 2022 (VI1, universo EF5) × EF5 R2 | pontual | 22.12630798 | 22.12630798 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa bruta 15–29 Negra 2022 (SQL) × EF5 R2 | pontual | 68.79581365 | 68.79581365 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | Taxa bruta 15–29 Branca 2022 (SQL) × EF5 R2 | pontual | 22.12630798 | 22.12630798 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI1 | r8_f6_verif_vi1.csv | R_as (iii) 2022, homicídio, denominador PNADC | pontual | 2.505179069 | 2.505179069 | 1e-09 | 1.8e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L1, principal | pontual | 2.632510987 | 2.632510987 | 1e-09 (relativa) | 1.3e-14 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L2, principal | pontual | 2.093435371 | 2.093435371 | 1e-09 (relativa) | 3.7e-14 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L3, principal | pontual | 2.224128981 | 2.224128981 | 1e-09 (relativa) | 5.8e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Taxa Negra L3, principal (por 100 mil/ano) | pontual | 4.812921282 | 4.812921282 | 1e-09 (relativa) | 9.0e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Taxa Branca L3, principal (por 100 mil/ano) | pontual | 2.163957811 | 2.163957811 | 1e-09 (relativa) | 2.9e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L1, limite baixo | pontual | 2.417555914 | 2.417555914 | 1e-09 (relativa) | 1.4e-14 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L1, limite alto | pontual | 2.665100621 | 2.665100621 | 1e-09 (relativa) | 1.3e-14 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L3, limite baixo | pontual | 2.255616123 | 2.255616123 | 1e-09 (relativa) | 5.7e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B L3, limite alto | pontual | 5.025330883 | 5.025330883 | 1e-09 (relativa) | 5.8e-15 | ok |
| VI2 | r8_f6_verif_vi2.csv | Razão N÷B bruta 15–29 | pontual | 3.168784132 | 3.168784132 | 1e-09 (relativa) | 2.5e-14 | ok |
| VI2 | r8_f6_verif_vi2.csv | EP ln R L1, principal | pontual | 0.01538471386 | 0.01538471386 | 1e-06 | 3.1e-17 | ok |
| VI2 | r8_f6_verif_vi2.csv | EP ln R L2, principal | pontual | 0.01532236446 | 0.01532236446 | 1e-06 | 7.3e-17 | ok |
| VI2 | r8_f6_verif_vi2.csv | EP ln R L3, principal | pontual | 0.07023621101 | 0.07023621101 | 1e-06 | 1.4e-17 | ok |
| VI2 | r8_f6_verif_vi2.csv | Taxa 15–29 Negra 2022 (SQL) × EF5 R2 | pontual | 68.79581365 | 68.79581365 | 1e-09 (relativa) | 0.0e+00 | ok |
| VI2 | r8_f6_verif_vi2.csv | Taxa 15–29 Branca 2022 (SQL) × EF5 R2 | pontual | 22.12630798 | 22.12630798 | 1e-09 (relativa) | 0.0e+00 | ok |

## Sem segundo cálculo

- SA1/VI1: IC de Fay–Feuer das taxas padronizadas e EP de ln R por delta — uma implementação (o ponto e o EP de ln R_asu da VI1 têm 2º cálculo; o IC gama não)
- HB2: EPs por bootstrap de domicílios (500 réplicas, piso sem conglomerado) — uma implementação
- VI2: EP do denominador por bootstrap (piso); a verificação refaz só a combinação com o Poisson a partir das réplicas salvas
- SA3: EP de Taylor da PNS — conferido por âncoras SIDRA no ponto, não no EP
- Concordância amostra × universo do HB2 com X = 2: ponta conservadora do sigilo; relatada, não corrigida
