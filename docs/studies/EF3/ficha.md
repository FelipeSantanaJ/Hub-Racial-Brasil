# Ficha de pesquisa — `EF3` · Fluxo escolar: em que série o atraso aparece e onde ele se concentra

| Campo | Valor |
|---|---|
| ID no plano | `EF3` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro); fluxo individual por raça **Bloqueado (por dado)** (Desvio 38) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Desenho fixado pela decisão do Felipe no Desvio 38
> ("PNADC + ecológico"). Nenhum indicador de rendimento escolar do INEP foi baixado nem visto; do Censo Escolar 2024 só
> li o dicionário.

## 1. Pergunta

Em que série e etapa o atraso escolar (distorção idade-série) de estudantes negros passa a ser maior que o de brancos,
em que rede e localização ele se concentra, e as escolas com mais estudantes negros têm, dentro do mesmo município,
taxas maiores de reprovação, abandono e distorção?

## 2. Tipo

`D`. Duas partes: (A) PNADC, por pessoa, sem identificação da escola; (B) **ecológica**, por escola (Censo Escolar +
indicadores do INEP), sem raça no nível do aluno. A parte B não diz que o estudante negro reprova mais: diz que escolas
com mais estudantes negros têm taxas maiores (falácia ecológica). O fluxo individual por raça (reprovação, abandono,
transição série a série) não é observável no dado público.

## 3. Estimando

**Parte A (PNADC, por pessoa):**
- **Distorção idade-série:** entre quem frequenta o ensino regular (fundamental ou médio; `V3003A`), com série `V3006`,
  atraso de 2+ anos = idade em 31/03 do ano de referência ≥ idade esperada + 2, com idade esperada = 6 + (série − 1) no
  fundamental de 9 anos e 15 + (série − 1) no médio [convenção do INEP a confirmar; a idade em 31/03 vem da data de
  nascimento `V2008`/`V20081`/`V20082`]. % em distorção por raça × série (1º ano do EF ao 3º do EM), por etapa (anos
  iniciais, finais, médio), rede (`V3002A`) e área (`V1022`).
- **Série em que a diferença aparece:** a primeira série em que a diferença Negra − Branca passa de 3 p.p. com IC
  excluindo 0, e permanece acima de 3 p.p. em pelo menos mais uma série seguinte (limiar fixado aqui).
- **Transição EF → EM:** Pr(frequenta EM ou tem EM completo | EF completo), 15–17 anos.
- **Dentro de rede × área × UF:** diferença Negra − Branca na distorção por etapa, média das diferenças dentro das
  células rede × área × UF ponderada pelos estudantes negros.
- Janelas 2016 e 2025T3–2026T2 (`V3003A` e `V3006` com o mesmo questionário).

**Parte B (ecológica, escola a escola, 2024):**
- Para cada escola com matrícula de anos finais ou médio: % negra entre matrículas com cor/raça declarada
  (`QT_MAT_BAS_PRETA + _PARDA` ÷ declaradas) e % não declarada; taxas de aprovação, reprovação e abandono e taxa de
  distorção idade-série (TDI) da escola por etapa, dos indicadores educacionais do INEP 2024 [nome dos arquivos a
  confirmar].
- β = associação da taxa da escola com a % negra (por 10 p.p.), ponderada pelas matrículas da etapa: (b1) bruta
  nacional, (b2) com efeito fixo de município, (b3) com efeito fixo de município × rede × localização.
- **Qualidade do campo cor/raça (antes de qualquer β):** % de matrículas sem cor/raça por UF × rede, em 2024 e, se os
  arquivos por escola de 2019–2023 tiverem as mesmas variáveis, por ano (baixar; MANIFEST).

## 4. População

- **A:** pessoas que frequentam fundamental ou médio regular, 6–19 anos, PNADC trimestral; pesos `V1028`.
- **B:** escolas em atividade em 2024 com ≥ 30 matrículas na etapa e ≥ 50% das matrículas com cor/raça declarada;
  sensibilidade: sem o filtro de declaração, e só escolas com ≥ 80% declaradas.

## 5. Método

- **A — incerteza:** linearização Estrato/UPA; diferenças dentro de célula com as influências.
- **B — incerteza:** EP com cluster no município. Não há amostra: o EP mede a incerteza da associação como
  superpopulação, dito assim.
- **Regra A (pré-fixada):** **"atraso se forma nos anos iniciais"** se a série de aparecimento for 1º–5º ano;
  **"nos anos finais"** se 6º–9º; **"no médio"** se 1ª–3ª série; **"não aparece"** se nenhuma série passar o limiar.
  **"Concentrado em rede/área"**: a diferença dentro de rede × área × UF é ≤ 50% da bruta (IC da razão excluindo 0,5
  por cima) → a maior parte acompanha onde se estuda; ≥ 50% → persiste dentro da rede/área.
- **Regra B:** **"escolas com mais estudantes negros têm mais [desfecho] dentro do município"** se β(b2) > 0 com IC
  excluindo 0; **"entre municípios"** se β(b1) > 0 (IC) e β(b2) com IC incluindo 0; caso contrário "sem associação
  detectada". O teste da fase ("a diferença some dentro da mesma escola e série") **não é executável** (Desvio 38):
  registrado como ponto de parada.
- **Família de testes (FDR):** A: diferenças por série (12 séries) × 2 janelas = 24; B: {reprovação, abandono, TDI} ×
  {anos finais, médio} × {b1, b2, b3} = 18; famílias separadas, BH.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** A: n_kish ≥ 30, CV ≤ 30%; B: filtros de escola acima.
- **Verificação independente:** A: % distorção de 3 séries × 2 raças em DuckDB SQL (1e-9); B: β de b2 por
  `statsmodels` WLS com dummies de município contra o estimador within em numpy (1e-9 ponto; 1e-6 EP); % não declarada
  por UF recalculada direto do CSV em DuckDB.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC trimestral | `V2009`, `V2010`, `V2008`, `V20081`, `V20082`, `V3002`, `V3002A`, `V3003A`, `V3006`, `VD3004`, `V1022`, `UF` | 2016–2026 | `pnadc_extraido_v2` | público |
| Censo Escolar (por escola) | `CO_ENTIDADE`, `CO_MUNICIPIO`, `TP_DEPENDENCIA`, `TP_LOCALIZACAO`, `QT_MAT_BAS_*` | 2024 (2019–2023 a baixar só para a qualidade do campo) | `data/raw/externos/inep/microdados_censo_escolar_2024.zip` | público |
| INEP — indicadores educacionais por escola | taxas de rendimento (aprovação, reprovação, abandono) e TDI por etapa | 2024 | baixar (INEP; MANIFEST) [a confirmar disponibilidade de 2024] | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Atraso cedo:** a diferença de distorção aparece nos anos iniciais e se acumula | série de aparecimento entre 1º e 5º ano |
| H2 | **Atraso tardio:** aparece nos anos finais (6º–9º), coerente com o E1 (etapa adequada só diverge aos 15) | série de aparecimento entre 6º e 9º |
| H3 | **Onde se estuda:** a diferença acompanha rede, área e UF | regra A "concentrado em rede/área" |
| H4 | **Entre escolas (ecológico):** escolas mais negras têm mais reprovação/abandono/TDI no mesmo município | β(b2) > 0 com IC excluindo 0 |

## 8. O que refutaria

- H1 refutada se a série de aparecimento for 6º ou depois, ou se não houver; H2 refutada se for antes do 6º ou depois do
  9º.
- H3 refutada se a diferença dentro de rede × área × UF for ≥ 50% da bruta (IC).
- H4 refutada se β(b2) tiver IC incluindo 0 (ou sinal negativo) nas três taxas e duas etapas.
- Se os indicadores por escola de 2024 não estiverem disponíveis, a parte B usa o último ano disponível (com o Censo
  Escolar do mesmo ano, a baixar) e o desvio é registrado; não se combina ano de taxa com ano de matrícula diferentes.

## 9. Armadilhas

- **Falácia ecológica** (parte B): associação entre escolas não é diferença entre alunos.
- **Não declaração de cor/raça** no Censo Escolar varia por rede e UF e pode ser seletiva (declaração mais baixa onde há
  mais negros [HIPÓTESE]); por isso a qualidade vem antes e o filtro tem sensibilidade.
- **Idade da PNADC na data de referência**, não em 31/03: recalculada pela data de nascimento; ignorada quando a data
  não existir (registrar %).
- **Série declarada por proxy** (responsável) pode errar; EJA fica fora (não tem série regular).
- **Corte repetido:** "série de aparecimento" compara alunos diferentes em cada série (coorte e seleção: quem já saiu
  não está na série seguinte — a distorção dos que ficam subestima o atraso total).
- **2020–21** fora das janelas.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Alunos negros reprovam/abandonam mais" a partir da parte B (ecológica).
- "A diferença some dentro da escola" ou "não some": não observável (Desvio 38).
- "Explicado pela rede/pelo território".
- Qualquer menção a discriminação na escola (disciplina, expectativa de professores): não observada; lacuna, não ausência
  (EF5-R6).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
