# Revisão 5, item 8 — validação independente: resultado

*Gerado por `python -m src.auditoria.revisao5_comparar`; desenho em [revisao5_item8_desenho.md](revisao5_item8_desenho.md) (aprovado pelo Felipe em 23/12/2026).*

## Resumo

- **V1 (C1, IC sem limites):** médias, hiato % e EP de Taylor de 2012T1 e 2026T2 reproduzem a tabela do Hub (erro relativo máximo 8.3e-15).
- **Emenda V1b (declarada depois de ver a comparação):** o desenho supôs que o IC publicado usava o EP de Taylor; o código e o R8.2.0 §5 usam bootstrap de Rao–Wu com 500 réplicas. Um Rao–Wu escrito do zero, com 2000 réplicas, dá EP de D = 2,99 e IC de 2,73 a 14,43 p.p.; o Hub publica 2,7 a 14,5 (EP 3,03). A diferença cabe no erro de Monte Carlo de 500 réplicas (cerca de 3% no EP). Conclusão do C1 inalterada; o último dígito do limite superior publicado depende desse ruído.
- **V2, V3 e V4 não foram rodados** (ver abaixo). Nada foi simulado nem substituído.

## Comparação número a número

| Alvo | Número | Hub | Independente | Erro relativo | Tolerância | Veredito | Nota |
|---|---|---:|---:|---:|---|---|---|
| V1 | média Branca 2012T1 | 3969.152634 | 3969.152634 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | média Negra 2012T1 | 2277.914261 | 2277.914261 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | hiato % 2012T1 | 74.24504082 | 74.24504082 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | EP Taylor do hiato % 2012T1 | 2.367032692 | 2.367032692 | 0.00e+00 | 0.001 | reproduz |  |
| V1 | média Branca 2026T2 | 4682.981647 | 4682.981647 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | média Negra 2026T2 | 2826.804726 | 2826.804726 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | hiato % 2026T2 | 65.66342923 | 65.66342923 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | EP Taylor do hiato % 2026T2 | 1.816270359 | 1.816270359 | 3.67e-16 | 0.001 | reproduz |  |
| V1 | queda D | 8.581611586 | 8.581611586 | 8.28e-15 | 1e-06 | reproduz |  |
| V1b | ep_D (Rao–Wu) | 3.02566404 | 2.985127914 | 1.34e-02 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1b | LI_sem_limites (Rao–Wu) | 2.651419038 | 2.730868386 | 3.00e-02 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1b | LS_sem_limites (Rao–Wu) | 14.51180413 | 14.43235479 | 5.47e-03 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1 | ep_D se fosse Taylor (não é o publicado) | 3.02566404 | 2.983568632 | 1.39e-02 | 0,05 (MC) | consistente (Monte Carlo) | o IC publicado usa Rao–Wu (R8.2.0 §5); o desenho supôs Taylor por engano |

## Não rodados

- **V2:** D1/R8.3.1 (parte associada, PPML e log-OLS): não rodado nesta sessão; depende de ler os parquets da PNADC da janela 2025T3–2026T2, o que ficou pendente depois do bloqueio de V3.
- **V3:** I1 (Censo × PNADC): leitura dos microdados do Censo bloqueada pela permissão da sessão.
- **V4:** E3 (SAEB 9º ano): mesmo bloqueio (parquet extraído do INEP).

Para rodar V2–V4, a sessão precisa de permissão para ler por script os microdados extraídos (`data/raw/pnadc_extraido_v2/parquet`, `data/raw/externos/parquet/censo2022_pessoas`, `data/raw/externos/parquet/saeb_2023_9EF.parquet`); o desenho continua valendo.
