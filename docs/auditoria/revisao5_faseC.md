# Revisão 5, Fase C: validação independente do G1 e da EF7

Gerado por `src/auditoria/revisao5_faseC_comparar.py` a partir de `revisao5_faseC_g1_calculo.csv` (segundo cálculo, `src/auditoria/revisao5_faseC_g1.py`) e das saídas publicadas do Hub. Desenho, regras de independência, leituras e tolerâncias: [revisao5_faseC_desenho.md](revisao5_faseC_desenho.md), aprovadas antes de rodar. Nenhum resultado do Hub foi alterado.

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
| G1-7 | 60 | 54 |
| G1-8 | 24 | 18 |

Total (sem a 2ª leitura das séries): 415 de 446 itens dentro da tolerância. Fora dela: 31, 31 deles no Y2.

A 2ª leitura das séries (razão de somas) reproduz 6 de 148: o Hub usa a média ponderada pelo peso fixo de 2012, a leitura principal fixada antes.

**Leitura.** O painel (instituições, tratadas, controles), as séries, os δ e os contrastes θ de Y1, Y1b, Y1c e Y3, os EP CR1, a identidade, os limites e a saída da regra C3 e o EMD saem iguais a partir dos zips do INEP, com código que não usa nada do Hub. O bootstrap, com outra semente, fica dentro de ±10%.

**Observações do cálculo (não são divergências):**

- Células em que a soma das 6 categorias de cor difere de `QT_ING`: 0.
- Instituições com categoria administrativa diferente da de 2012 em algum ano: 0.
- Células sem Y1 (menos de 30 declarados): 102; sem Y2 (procedência não informada): 190.

### Divergência: Y2 (primeiro estágio)

31 itens. Nas séries, só os anos 2010, 2011, 2012 diferem: o Hub tem menos instituições com Y2 nesses anos. Na regressão, o Hub usa 1476 células e o segundo cálculo 1505, e θ (base média 2009–2011, 2016–2019) fica em 21,79 no Hub e 23,46 aqui.

**Causa provável: ficha ambígua.** A ficha define o Y2 como a % de escola pública entre os de procedência informada e não traz regra de amostra para ele; a regra de < 30 é escrita só para o Y1. O Hub usa alguma regra de amostra a mais, que a ficha não registra. Diagnóstico feito depois da comparação, sem trocar a leitura fixada (`revisao5_faseC_g1.py --diag-y2`):

| Regra para o Y2 | Células | θ | EP CR1 |
|---|---|---|---|
| leitura fixada (informados > 0) | 1505 | 23,46 | 11,10 |
| informados >= 10 | 1482 | 21,58 | 10,63 |
| informados >= 30 | 1476 | 20,22 | 10,71 |
| informados >= 50% do QT_ING | 1424 | 23,40 | 8,87 |
| não informados < 30 | 1332 | 18,27 | 12,66 |
| QT_ING no denominador | 1505 | 21,36 | 8,37 |
| **Hub (publicado)** | 1476 | 21,79 | 11,24 |

Nenhuma regra simples reproduz o Hub: "informados ≥ 30" acerta a contagem de células, mas não o θ. O Y2 não entra na regra C3 nem na manchete do G1. Mas a regra pesa: com o IC de 95% (θ ± 1,96 × EP CR1), leitura fixada (informados > 0): 1,71 a 45,21; informados >= 10: 0,75 a 42,40; informados >= 30: -0,78 a 41,22; informados >= 50% do QT_ING: 6,02 a 40,77; não informados < 30: -6,55 a 43,09; QT_ING no denominador: 4,96 a 37,77; Hub: -0,24 a 43,81. Em parte das regras o intervalo do Y2 deixa de incluir zero, então a regra de amostra do Y2 precisa ficar escrita. Fechar a causa exige ler o código do Hub que monta o Y2, o que só faço com o seu ok, depois deste registro. Nenhum número do Hub foi mudado.


## EF7

Pendente: roda depois do G1, pela opção A do desenho (zips da PNAD baixados de novo).

