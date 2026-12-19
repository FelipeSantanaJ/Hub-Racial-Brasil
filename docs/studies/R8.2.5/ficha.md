# Ficha de pesquisa — `R8.2.5` · Vintage de pesos: distribuição entre grupos

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.5` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.5; Fase 0, tarefa 0.6) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. A Fase 0 concluiu **uma vintage** (15/08/2025 + republicações pontuais de 2015T4, 2019T2, 2020T2, 2024T2)
> e deixou em aberto a distribuição dos pesos entre grupos.

## 1. Pergunta

As republicações pontuais e a calibração mudam a distribuição dos pesos entre grupos raciais de um modo que mexa no hiato?

## 2. Tipo

`D`. **Limite:** só existem os pesos atuais; os anteriores às republicações não ficaram guardados (não há vintage antiga local) e
o IBGE publica só o arquivo vigente [VERIFICADO em parte: o FTP só lista a versão em vigor e o histórico de atualizações registra substituição de arquivos, 22/11/2017 e nova ponderação em 15/08/2025]. **O "refaça com vintage única" da fase não tem o que comparar:** a série já está em uma; o que se testa é a evidência indireta.

## 3. Estimando

- R_g,q = Σ V1028 / Σ V1027 do grupo g no trimestre q (fator de calibração). Saltos nas 4 datas republicadas.
- Q(V1027) = hiato calculado com V1027 (antes da calibração) em 2012T1, 2020T3, 2021T4, 2026T2; diferença contra V1028 e na queda 2012T1→2026T2 e 2020T3→2021T4.
- % Negra e % Branca em P1 e 18+ por trimestre, em V1028 e sem peso.

## 4. População

18+ e P1.

## 5. Método

- **Saltos:** D_q = (R_g,q − R_g,q−1) − média sazonal de 2013–2019, como em R8.2.2; datas {2015T4, 2019T2, 2020T2, 2024T2}.
- **Decisão:** "vintage fechada" (nada muda em C1) se (a) nenhuma data republicada mostrar |D_q| > máximo de |D| nos placebos e (b) |Δ queda (V1027 × V1028)| < 1 p.p. nas duas janelas. Se falhar, o relatório diz qual data e a faixa do C1 inclui a diferença.
- **Incerteza:** Rao-Wu 200 réplicas; razões R são descritivas, sem EP.
- **Família FDR:** não se aplica; a regra é por limiar e placebo.
- **EMD:** não se aplica; o limiar de 1 p.p. é prático.
- **Supressão:** não se aplica aos totais.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | V1027, V1028, V2009, V2010, VD4002, VD4016, UPA, Estrato, deflator | 2012T1–2026T2 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Vintage não mexe no hiato** | sem saltos; Δ queda < 1 p.p. |
| H2 | **Calibração mexe na composição racial** | saltos em R por raça ou Δ queda ≥ 1 p.p. |

## 8. O que refutaria

H1, se (a) ou (b) falhar. H2, se os dois passarem.

## 9. Armadilhas

- V1027 é peso sem pós-estratificação; não é uma "vintage antiga". É sensibilidade, não reprodução.
- Pós-estratificação por idade × sexo × UF não inclui raça: o efeito sobre raça é indireto.
- Só 4 datas: outras revisões nos zips de 2025+ não são detectáveis.

## 10. Resultados

**Regra: não fechada.** (a) falha: há salto do fator de calibração em 2020T2, 2024T2, com D parecido entre grupos (−0,034 a −0,028 em 2020T2). (b) passa: Δ queda V1027 × V1028 = 0,28 p.p. (2012T1→2026T2) e 0,52 p.p. (2020T3→2021T4), < 1. H1 refutada pela letra da regra; o tamanho do efeito no hiato é pequeno. O C1 inclui V1027 no pior caso. [VERIFICADO]

Não há vintage anterior guardada: V1027 é sensibilidade, não reprodução da série antiga.

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- Os pesos sem calibração mudam pouco a queda do hiato. Isso é evidência indireta: não há vintage anterior para comparar.

## 12. Afirmações proibidas

- "A série não tem efeito de vintage" (o dado só permite evidência indireta).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-19 | Claude Code | Marca "a confirmar" retirada (F2b das marcas restantes): listagem do FTP dos microdados trimestrais e `atualizacoes_divulgacao_trimestral_20261118.txt`; não há declaração geral do IBGE, por isso "em parte" |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
