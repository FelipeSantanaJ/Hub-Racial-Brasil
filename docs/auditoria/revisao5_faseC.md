# Revisão 5, Fase C: validação independente do G1 e da EF7

Gerado por `src/auditoria/revisao5_faseC_comparar.py` a partir de `revisao5_faseC_g1_calculo.csv` e `revisao5_faseC_ef7_calculo.csv` (segundo cálculo, `src/auditoria/revisao5_faseC_g1.py` e `_ef7.py`) e das saídas publicadas do Hub. Desenho, regras de independência, leituras e tolerâncias: [revisao5_faseC_desenho.md](revisao5_faseC_desenho.md), aprovadas antes de rodar. Nenhum resultado do Hub foi alterado.

**Declaração de contaminação.** O segundo cálculo foi escrito a partir das fichas G1 e R8.4.1 e dos dicionários do INEP, sem ler o código do Hub que monta o painel ou estima o G1. Quem escreveu conhecia os números publicados: não é cego. Independência de código, não de pessoa.

## G1

Entrada: os 15 zips do Censo da Educação Superior (2009–2023), com SHA-256 conferido contra o MANIFEST antes de abrir. Bootstrap com 999 réplicas e semente 20261224.

| Alvo | Itens | Reproduzem |
|---|---|---|
| G1-1 | 14 | 13 |
| G1-2 | 296 | 284 |
| G1-2 (2ª leitura) | 148 | 6 |
| G1-3 | 15 | 15 |
| G1-4 | 1 | 1 |
| G1-5 | 33 | 27 |
| G1-6 | 3 | 3 |
| G1-7 | 60 | 53 |
| G1-8 | 24 | 18 |
| G1-Y2 regra do Hub (diagnóstico) | 12 | 12 |

Total (sem a 2ª leitura das séries): 414 de 446 itens dentro da tolerância. Fora dela: 32, 32 deles no Y2.

A 2ª leitura das séries (razão de somas) reproduz 6 de 148: o Hub usa a média ponderada pelo peso fixo de 2012, a leitura principal fixada antes.

**Leitura.** O painel (instituições, tratadas, controles), as séries, os δ e os contrastes θ de Y1, Y1b, Y1c e Y3, os EP CR1, a identidade, os limites e a saída da regra C3 e o EMD saem iguais a partir dos zips do INEP, com código que não usa nada do Hub. O bootstrap, com outra semente, fica dentro de ±10%.

**Observações do cálculo (não são divergências):**

- Células em que a soma das 6 categorias de cor difere de `QT_ING`: 0.
- Instituições com categoria administrativa diferente da de 2012 em algum ano: 0.
- Células sem Y1 (menos de 30 declarados): 102; sem Y2 (procedência não informada): 190.

### Divergência: Y2 (primeiro estágio)

32 itens. Nas séries, só os anos 2010, 2011, 2012 diferem: o Hub tem menos instituições com Y2 nesses anos. Na regressão, o Hub usa 1476 células e o segundo cálculo 1505.

**Causa (confirmada no código do Hub, lido depois deste registro, com ok do Felipe em 24/12/2026).** Duas, uma de cada lado:

1. **Regra de amostra que a ficha não escreve.** O Hub (`src/processing/bloco_g.py`, `MIN_ING = 30`) deixa o Y2 ausente quando há menos de 30 ingressantes com procedência informada. A ficha G1 escreve a regra de 30 só para o Y1. A leitura fixada aqui (item 7 da §10 do desenho) foi "ausente se a soma for 0". É lacuna da ficha, não defeito de conta.
2. **Defeito do segundo cálculo.** O Y2 não existe em 2009, e o δ_2009 do Y2 entrava como 0 na média da base 2009–2011. O Hub usa só os anos estimados (2010–2011). Corrigido no segundo cálculo; os números acima já são os corrigidos.

Com a regra do Hub, o diagnóstico reproduz o publicado: 12 de 12 itens (θ e EP CR1 nas 6 combinações de base e janela) dentro da tolerância.

| Regra para o Y2 (base média, 2016–2019) | Células | θ | EP CR1 | IC 95% |
|---|---|---|---|---|
| leitura fixada (informados > 0) | 1505 | 24,79 | 12,03 | 1,21 a 48,37 |
| informados >= 10 | 1482 | 23,34 | 11,20 | 1,38 a 45,29 |
| informados >= 30 | 1476 | 21,79 | 11,24 | -0,24 a 43,81 |
| informados >= 50% do QT_ING | 1424 | 28,40 | 10,26 | 8,28 a 48,51 |
| não informados < 30 | 1332 | 16,60 | 17,70 | -18,08 a 51,29 |
| QT_ING no denominador | 1505 | 27,37 | 11,07 | 5,67 a 49,06 |
| **Hub (publicado)** | 1476 | 21,79 | 11,24 | -0,24 a 43,81 |

O Y2 não entra na regra C3 nem na manchete do G1. Mas a regra pesa: o IC do Y2 em 2016–2019 inclui zero com a regra do Hub e deixa de incluir com a leitura fixada aqui. Registrado como Desvio 92 (decisão do Felipe, 24/12/2026): nota datada na §5 da ficha G1, ao lado da regra de amostra, com a regra de 30 informados para o Y2. Nenhum número do Hub foi mudado.


## EF7

Entrada (opção A): 8 zips trimestrais da PNAD Contínua (2016T1–T4; 2025T3–2026T2), dicionário/input e deflatores baixados de novo do FTP do IBGE em 24/12/2026, lidos por código próprio (largura fixa). Nomes iguais aos do `pnadc_zips.csv`; SHA-256 conferido onde o registro tem um (2026T2). Rao–Wu com 200 réplicas e semente 20261224.

| Alvo | Itens | Reproduzem |
|---|---|---|
| EF7-1 | 5 | 5 |
| EF7-2 | 2 | 2 |
| EF7-3 | 6 | 5 |
| EF7-4 | 26 | 26 |
| EF7-5 | 68 | 68 |
| EF7-6 | 39 | 39 |

Total: 145 de 146 itens dentro da tolerância.

**Itens fora da tolerância:**

| Alvo | Item | Publicado | Independente | Tolerância |
|---|---|---|---|---|
| EF7-3 | 2025T3-2026T2 log: EP de R (Rao–Wu) | 0.004939642623219824 | 0.005626027304426309 | ±10% do publicado |

**Leitura.** Só EP de reamostragem fica fora, e nenhuma decisão muda: as 16 classes e elos comparados (16 reproduzem) saem iguais. Com 200 réplicas, o erro de Monte Carlo do EP é de cerca de 5,0%; a maior diferença (13,9%) é 2,8 vezes isso. Causa não estabelecida: pode ser acaso da semente ou a leitura do Rao–Wu (UPA como unidade nos 4 trimestres; item 15 da §10.2 do desenho), que não conferi no código do Hub. Não troquei a semente para bater.

