# Revisão 6, Fase B: verificação por amostra

*24/12/2026. Branch `revisao6/diagnostico`. Os scripts estão em `src/auditoria/revisao6_*.py` e não importam nada de
`src/`.*

## 1. Critério de inclusão e sorteio (escrito antes de ver a permutação)

**Moldura.** São os 434 números de `docs/proveniencia/numeros_readme.csv` (coluna `numeros`), um por posição. Anos e
marcadores já ficaram fora no próprio registro.

**Sorteio.** A moldura inteira é embaralhada com `random.Random(20261224).shuffle`, em
`src/auditoria/revisao6_amostra.py`. A permutação é lida em ordem e cada número é aceito ou recusado pelo critério
abaixo, até completar 15 aceitos. Toda recusa fica registrada na seção 2, com o motivo.

**Entra** um número que seja um **resultado estatístico tirado dos dados**: estimativa, limite de IC, razão,
proporção, diferença, contagem de pessoas ou óbitos, correlação ou percentil.

**Sai:**
1. **Números sobre o repositório:** imagens, slides, passos, testes, GB, versão do Python, número de trimestres com
   hash.
2. **Definições e entradas fixadas pelo autor:**
   - idades e faixas etárias;
   - cortes como P10, P90, "10% mais ricos", "50%", "95%", "80% de chance";
   - cenários de entrada, como "5% imputado", "troca de 3 p.p." e "0 a 3 p.p.";
   - limiares de critério, como 0,6;
   - linhas de pobreza e valores de corte em R$ quando são escolha (US$ 8,30, R$ 50 mil, meio salário mínimo);
   - códigos, como CINE 0912;
   - número de simulações ou de réplicas;
   - número de Onda ou de fase.
3. **Contagens de objetos do método:** quantidade de estudos, de UFs ("27 UFs"), de grupos ("3 ou 4 grupos"), de
   especificações e de percentis ("5 dos 6").
4. **Números que repetem outro da mesma linha** só por formato, como "~66%" e "60%" derivados de 65,7. O número
   repetido sai; o primeiro vale.

**Caso de dúvida.** Um valor em R$ que o texto apresenta como resultado entra, por exemplo "R$ 3.000 é a renda
mediana" ou "R$ 766". O mesmo valor usado como corte sai.

**Recálculo.** Cada número aceito é recalculado da fonte mais próxima do microdado que existir no repositório: primeiro
`data/raw` (microdado ou extrato) e, se não houver, a tabela de origem em `data/processed` ou `docs/auditoria`. A seção 3
registra o nível usado. Recalcular da tabela de origem só confere o passo tabela → README. Isso fica dito por número.
