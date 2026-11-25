# Texto para o estado-atual do Project (Rumo ao 8, Fase 8)

Gerado por `src/auditoria/r8_f8_estado_atual.py`. Bloco abaixo da linha é para colar no documento estado-atual do Project de conteúdo (fora do repositório). Os trechos citados são cópia do README.md, com as frases aprovadas pelo Felipe na §11 das fichas.

---

## Rumo ao 8 — o que mudou no Hub-Racial (revisão concluída na Fase 8)

A revisão externa de 20/10/2026 apontou 10 defeitos; todos foram tratados (lista e números antes/depois em `docs/CHANGELOG_METODOLOGICO.md`, entrada de 25/11/2026). Daqui em diante, as frases abaixo são as versões que podem ir para peça. Cada uma vem do README e da ficha citada nela.

**Manchete (C1).** **Leitura principal (revista em 21/11/2026, Rumo ao 8):** entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas supera a de pessoas negras caiu de 74,2% (2012T1) para 65,7% (2026T2). Considerando renda ausente e mudança de classificação, a queda fica entre 8,1 e 12,5 p.p. (IC95% 3,1 a 17,2); o resultado depende de suposições sobre quem muda de classificação e sobre a renda imputada pelo IBGE ([R8.2.0](docs/studies/R8.2.0/ficha.md)). A queda foi gradual, ao longo de 2021: de 2012 a 2020 o hiato ficou estável e, depois de 2021, não há tendência detectada ([B1](docs/studies/B1/ficha.md), [R8.1.3](docs/studies/R8.1.3/ficha.md)). Toda tendência do Hub usa erro-padrão robusto a autocorrelação.

**Forma da queda (B1).** O hiato caiu cerca de 10 p.p. ao longo de 2021 (de ~75% no fim de 2020 para ~64% no fim de 2021), numa queda gradual de cerca de um ano. De 2012 a 2020 ficou estável; depois de 2021 não há tendência detectada (o dado não detectaria mudanças menores que ~1 p.p. por ano) ([B1](docs/studies/B1/ficha.md), [R8.1.3](docs/studies/R8.1.3/ficha.md)). A queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2). Entre pessoas pretas não foi detectada (−0,2 p.p.; IC −8,0 a 7,5) ([R8.2.10](docs/studies/R8.2.10/ficha.md)). Por isso não há "data da igualdade" no ritmo recente ([B6](docs/studies/B6/ficha.md)). Entre todos os adultos, o hiato sobe com o desemprego (+1,6 p.p. por ponto de desocupação, [B5](docs/studies/B5/ficha.md)). A reclassificação racial existiu (mais pessoas se declaram pretas dentro das mesmas gerações, [B2](docs/studies/B2/ficha.md)). Com 0 a 3 p.p. de troca de classificação, a queda fica entre 8,6 e 9,9 p.p. se quem troca ganha como quem foi observado trocando, e entre 2,1 e 8,6 p.p. se ganha como a média da população branca ([R8.2.4](docs/studies/R8.2.4/ficha.md)); na base da distribuição o hiato até aumentou ([B3](docs/studies/B3/ficha.md)); quem nasceu depois de 1990 tem hiato menor na mesma idade ([B4](docs/studies/B4/ficha.md)).

**Decomposição nas duas escalas (C2).** Na escala da manchete (razão de médias), cerca de 71% do hiato de renda entre brancos e negros ocupados está **associado** a idade, sexo, instrução, território, horas, vínculo, ocupação e atividade (2025–26). Os 29% restantes equivalem a cerca de 16% de renda média e não são medida de discriminação nem de sua ausência. Em médias geométricas (log), a parte associada é 78%; a escala muda a leitura em cerca de 7 p.p. Na escala da manchete, instrução, ocupação e vínculo são os blocos com maior parte associada. Desde 2012, a parte associada à instrução caiu de 27% para 22% do hiato ([D1](docs/studies/D1/ficha.md), [R8.3.1](docs/studies/R8.3.1/ficha.md)). Essas características são, em boa parte, resultado de desigualdades anteriores — "associado" não quer dizer "explicado" no sentido de justificado.

**Cotas, G1 (C3).** Lei de Cotas (Onda 5, [G1](docs/studies/G1/ficha.md)): contra a média de 2009–2011, a parcela de negros entre os ingressantes das federais tratadas mudou entre −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor como negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei aumentou nem que não aumentou a presença negra nas federais. Antes da lei, mais da metade dos ingressantes das federais não tinha cor registrada; a lei mudou o registro ao mesmo tempo que as vagas, e este desenho não separa as duas coisas. Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre declarados e de 15 a 22 p.p. nos limites.

**Censo × PNADC, I1 (C4), e renda indígena (C5).** No Brasil, o Censo 2022 e a PNAD Contínua ficam a 3,3 p.p. uma da outra no hiato de renda do trabalho entre brancos e negros (sem diferença detectada; menor diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância cai para no máximo 1,1 p.p. Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a correlação entre os estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria 0,78, o que não muda o resultado do critério ([I1](docs/studies/I1/ficha.md), [R8.3.4](docs/studies/R8.3.4/ficha.md)). A PNADC não é usada para renda indígena; o Censo 2022 é a referência, com detalhamento só por UF ([R8.2.9](docs/studies/R8.2.9/ficha.md)).

**Educação: SAEB, superior e Medicina (E3, E6, EF6).** Com dados do INEP e da POF: no 9º ano, estudantes negros têm proficiência 0,4 desvio-padrão abaixo dos brancos no SAEB, e entre um terço e metade disso persiste com o mesmo nível socioeconômico e na mesma escola ([E3](docs/studies/E3/ficha.md)); metade dos ingressantes das federais é negra ([E6](docs/studies/E6/ficha.md)), mas, entre os ingressantes do ensino superior com cor declarada, a proporção dos negros que entram em Medicina é cerca da metade da dos brancos (0,8% × 1,6% em 2023, Medicina pela CINE 0912; [EF6](docs/studies/EF6/ficha.md)); na rede pública do mesmo município, alunos brancos e negros estudam em escolas com a mesma infraestrutura — a diferença nacional vem de onde moram ([E7](docs/studies/E7/ficha.md)); e, com a mesma renda, pessoas negras têm menos carro e computador em casa ([H3.2](docs/studies/H3.2/ficha.md)).

## O que ainda NÃO pode ser dito

- Fase 1 (R8.1.3): a forma escolhida é rampa ao longo de 2021, não degrau em 2022.
- C3/Fase 4: +9,0 vem do ano-base 2012; só com a base média pré-lei e os dois limites (Y1b, Y1c).
- C2/Fase 3: 'associado a', nas duas escalas (PPML 70,6% e log 77,9%).
- C4: o critério pré-registrado do I1 falhou ('refutada pelo critério').
- C6: proibido 'explicado por' e 'devido à escolaridade'; usar 'associado a'.
- C2: decomposição com mediadoras não 'explica'; usar 'associado a'.
- C2/R5: 'discriminação' não é rótulo do resíduo (nem a sua ausência).
- C3: 'aumentaram'/'não aumentaram' exigem critério que não disparou; sempre os dois limites.
- Nenhum número da Fase 6 (saúde, habitação, violência) vira conteúdo até decisão do Felipe (21/11/2026).
- Estudos bloqueados (não sustentam peça):
  - G4 (Bloqueado (por poder)): Salário mínimo × hiato por exposição regional (bite)
  - G3 (Bloqueado (por dado)): Lei 12.990 e o funcionalismo federal
  - G2 (Bloqueado (por dado)): Cotas → conclusão e renda
  - G5 (Bloqueado (por dado)): Transferências e o hiato
  - R8.4.5 (Bloqueado (por ambiente)): G1: HonestDiD (suavidade e magnitudes relativas) no lugar do M̄ conservador
  - R8.4.9 (Bloqueado (por poder)): G4: a PNAD anual 2002–2015 dá poder ao desenho do salário mínimo?
  - EF3 (Aprovado com ressalvas; fluxo individual Bloqueado (por dado)): Fluxo escolar: em que série o atraso aparece e onde ele se concentra

## O que falta

- Aprovação final do Felipe (gate da Fase 8) antes de qualquer publicação; depois, push e tag `v-rumo8`.
- Reavaliação independente (Fase R) numa sessão nova, sem este histórico.
