# Ficha de pesquisa — `G3` · Lei 12.990/2014 (reserva de 20% em concursos federais) e a composição racial do funcionalismo

| Campo | Valor |
|---|---|
| ID no plano | `G3` (`docs/PLANO_DE_ANALISE.md`, Bloco G) |
| Onda | 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-20 / 2026-11-14 |
| Estado de publicação | **Bloqueado** (por dado; aprovado pelo Felipe em 20/10/2026) |
| PR | `onda5/g` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** comprovado pelo git: as seções 1–9 foram commitadas em 372e951
> (20/10/2026), com a §10 "Nenhum"; o desenho novo (seções 1–9) foi commitado em 1a6b669 (14/11/2026), antes de
> qualquer análise; o estudo não foi rodado.

## 1. Pergunta

A Lei 12.990/2014 aumentou a proporção de pessoas negras entre os ingressantes do Poder Executivo federal?

## 2. Tipo

`Q` (event study com dado de pessoal). Não executado: falta dado público com raça/cor por servidor.

## 3. Estimando

% de negros entre os ingressantes por ano de ingresso, antes e depois de junho de 2014, por órgão/carreira.

## 4. População

Servidores civis ativos do Executivo federal (SIAPE).

## 5. Método

Não se aplica (sem dado). O desenho do Hub com a PNADC (`did_cotas_servico_publico*`) continua **Bloqueado** desde
13/10/2026 (0 de 40 testes sobrevivem ao FDR; a PNADC não identifica servidor federal).

## 6. Dados — verificação feita em 20/10/2026

| Fonte | Tem raça/cor? | Público? | Situação |
|---|---|---|---|
| Painel Estatístico de Pessoal (PEP, `pep.paineis.gov.br`) | Segundo o IPEA (Silva & Lopez 2021, nota de rodapé 8), o painel "não apresenta informações sobre a cor ou raça dos servidores" | painel e exportação CSV públicos | **sem raça/cor** (fonte: nota do IPEA; o painel atual não foi aberto — NÃO VERIFICADO se mudou depois de 2021) |
| SIAPE (microdados por servidor) | sim (cor/raça obrigatória no SIGEPE) | "os dados relativos à cor e raça dos servidores não estão disponíveis para a consulta pública" (Silva & Lopez 2021, p. 1–2) | **não público** |
| Atlas do Estado Brasileiro (IPEA) | sim, agregado por ano de ingresso entre os **ativos** em 2020 | público (gráficos) | agregado; sofre viés de sobrevivência (quem saiu antes de 2020 não aparece); downloadable? NÃO VERIFICADO |
| Informe de Pessoal (ENAP) | sim, agregado | público (PDF) | agregado; sem série por ano de ingresso verificada |

Fonte da verificação: IPEA, Nota Técnica "Cor ou raça do serviço civil ativo do Executivo federal (1999–2020)",
Tatiana Dias Silva e Felix Garcia Lopez, 2021 (lida em 20/10/2026). A nota descreve: entre os ingressantes de 2013,
32,1% negros; de 2014, 41,8% — e alerta que é "precoce associar" a mudança à lei, porque ela é de junho de 2014 e
parte dos empossados veio de concursos anteriores. Descrição de terceiros; não reproduzida aqui.

## 7. Hipóteses concorrentes

Não se aplica (sem estimação).

## 8. O que refutaria

Não se aplica.

## 9. Armadilhas (para quando houver dado)

Sobrevivência (estoque de ativos ≠ fluxo de ingresso); ingresso por concurso aberto antes da lei; declaração de cor
obrigatória só a partir de certa data (subnotificação de 17% em 1999 → 6% em 2020); um único "tratado" (o Executivo
federal) sem grupo de comparação natural.

## 10. Resultados

Nenhum. **Caminho para destravar — PENDENTE (decisão do Felipe em 20/10/2026: não pedir agora; verificar em outro
momento):** pedido via Lei de Acesso à Informação (Fala.BR) ao Ministério da Gestão e da Inovação em Serviços
Públicos de tabela agregada de **ingressantes** do Executivo federal por ano de ingresso × cor/raça × órgão/carreira ×
forma de ingresso (concurso com/sem reserva), 2008–2025 (fluxo, não estoque de ativos). Antes de pedir, conferir se o
Painel Estatístico de Pessoal passou a trazer cor/raça depois de 2021 (NÃO VERIFICADO). Registrado também em
`docs/PLANO_DE_ANALISE.md` ("Ainda abertos", item 5).

## 11. Afirmações permitidas

- "O Hub não avalia a Lei 12.990: não há dado público com cor/raça por servidor."

## 12. Afirmações proibidas

- Qualquer efeito da Lei 12.990 a partir da PNADC.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-20 | Claude Code | criação; verificação de disponibilidade de dado |
| 2026-11-14 | Claude Code | seção 15: pré-registro do desenho (Rumo ao 8, tarefa 4.8), antes de qualquer dado |
| 2026-12-19 | Claude Code | Declaração de pré-registro no cabeçalho (revisão de 17/12/2026, T8, achado 17), conferida no git |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de lei retiradas: Lei 12.990, art. 1º, § 1º (3 vagas) e revogação pela Lei 15.142/2025 (art. 5º, 2 vagas; art. 11; art. 13), lidas em planalto.gov.br; bancas pela ON SEGRT/MP nº 3/2016 e Portaria Normativa nº 4/2018, conferidas em fontes secundárias (LegisWeb, Agência Brasil), texto integral da ON não lido |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)

## 15. Pré-registro do desenho (Rumo ao 8, Fase 4, tarefa 4.8) — escrito em 14/11/2026, **antes de qualquer dado**

> Estado: **Bloqueado (por dado)**. Nenhum dado de servidor foi recebido (ESTADO.md, "Dados recebidos": LAI nº 2 sem
> data de envio). Conheço só a descrição de terceiros da seção 6 (IPEA: 32,1% de negros entre os ingressantes de
> 2013 e 41,8% entre os de 2014, entre os **ativos em 2020**). Quando o dado chegar, a Fase 7 roda esta seção sem
> mudar nada; o que o dado não permitir vira desvio para o Felipe.

### 15.1 Pergunta

A Lei 12.990/2014 (reserva de 20% das vagas de concursos do Executivo federal para pessoas negras quando o concurso
oferece 3 vagas ou mais: art. 1º, § 1º, conferido em planalto.gov.br em 19/12/2026; a lei foi revogada pela
Lei 15.142/2025, que reserva 30% a pessoas pretas e pardas, indígenas e quilombolas a partir de 2 vagas, ressalvados
os editais já publicados) aumentou a % de negros entre os **ingressantes** do Executivo
federal civil?

### 15.2 Dado esperado (pedido P2, Fase P)

Tabela agregada do MGI: ingressantes por ano (2008–2025) × cor/raça (branca, preta, parda, amarela, indígena, não
informada) × órgão × carreira/cargo × (quando houver) ingresso por vaga reservada. Fluxo, não estoque.

### 15.3 Estimando

- **Y1:** % negros (pretos + pardos) entre ingressantes com cor declarada, por ano (e por carreira × ano).
- **Y1b / Y1c:** não informados contados como negros / como não negros (os mesmos limites do G1).
- **Y3:** % sem cor informada.
- **Y_res:** % de ingressantes por vaga reservada (primeiro estágio), se a coluna existir.
- **Parâmetro principal:** média 2016–2019 menos média pré-lei 2008–2013 (2014 é ano de transição: lei de junho;
  posses de concursos anteriores) — em p.p.; 2020–2025 ao lado.

### 15.4 Desenho

- **D1 (principal se a tabela tiver carreira × ano):** DiD entre carreiras **expostas** (com algum ingressante por
  vaga reservada em 2015–2019, ou, sem a coluna de reserva, com ≥ 30 ingressantes por ano em média em 2015–2019,
  aproximação de "concursos com ≥ 3 vagas") e **não expostas** (carreiras com ingresso médio < 5 por ano: concursos
  pequenos ficam fora da reserva). Event study com efeitos fixos de carreira e ano, base média 2008–2013, ponderado
  pelos ingressantes da carreira em 2008–2013; EP CR1 completo por carreira e bootstrap por carreira (o maior).
- **D2 (se só houver série nacional ou por órgão):** série interrompida (nível e inclinação a partir de 2015) com
  tendência linear 2008–2013; EP Newey–West (2 defasagens) e tamanho do teste simulado (regra 6 do mestre). D2 é
  `C`: sem grupo de comparação, não separa a lei de tendência nacional de autodeclaração (B2).
- **Definição de exposição gravada antes do dado:** acima; se a tabela vier com outra granularidade, a definição é
  revista **antes** de olhar Y e registrada como desvio.

### 15.5 Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | **A lei aumentou o ingresso negro** | saída A da regra (15.6) em D1 |
| H2 | **Sem aumento relevante** | saída B |
| H3 | **Reclassificação / declaração** (a autodeclaração cresce no país todo, B2; a lei obriga declarar) | Y3 cai muito; Y1 sobe também nas não expostas; Y1b com IC contendo 0 |
| H4 | **Composição de carreiras** (mudança em quais cargos abrem concurso) | efeito some com efeitos fixos de carreira (D1) e aparece só na série agregada (D2) |

### 15.6 Regra de decisão (espelho do C3, escrita agora)

Em D1, parâmetro 2016–2019 contra 2008–2013: **A — "aumentou"** se LI95(Y1b) > 0; **B — "não aumentou de forma
relevante"** se LS95(Y1c) < 2 p.p.; **C — "não identificado: inclui 0 e +X p.p."** nos demais. Os dois limites sempre
juntos. Em D2, a saída é só descritiva (`C`): nenhuma das frases A ou B.

### 15.7 O que refutaria

H1 refutada por B; H3 não refutada se Y1 sobe nas não expostas tanto quanto nas expostas (DiD com IC contendo 0) e
Y3 cai > 10 p.p.

### 15.8 Poder esperado (antes do dado)

[HIPÓTESE; a recalcular com o dado antes de estimar.] Em D2, com 6 anos pré e 4 pós e desvio-padrão anual residual σ
da série nacional, EP do degrau ≈ σ·√(1/6 + 1/4) ≈ 0,65σ; com σ entre 1 e 3 p.p., EMD (80%, 5%) ≈ 2,80 × 0,65σ ≈ 1,8
a 5,5 p.p. — ignorando autocorrelação, que piora. Em D1, depende do número de carreiras expostas e não expostas com
ingresso suficiente (desconhecido). **Regra:** com o dado, calcular o EMD de D1 pelo método da G6 com só os anos
pré-lei; EMD ≤ 5 → roda; 5 < EMD ≤ 10 → roda e diz "só detecta efeitos ≥ EMD"; EMD > 10 → não roda.
Efeito plausível (pré-registro): reserva de 20% com base de ~30% de negros entre ingressantes [descrição do IPEA, não
reproduzida] → o teto mecânico é ~+14 p.p. se toda vaga reservada fosse acréscimo; com deslocamento, poucos a ~10 p.p.

### 15.9 Armadilhas

Concursos abertos antes de junho/2014 empossando depois (ingresso de 2014–2016 mistura regimes); vagas < 3 sem
reserva; heteroidentificação (bancas a partir de 2016: Orientação Normativa SEGRT/MP nº 3, de 1º/08/2016; depois Portaria Normativa nº 4, de
06/04/2018) muda quem se declara; não informados em queda
(17% em 1999 → 6% em 2020, IPEA); supressão de células pequenas pelo MGI; sobrevivência não afeta (fluxo), salvo se
o MGI mandar estoque.

### 15.10 Família de testes (FDR)

{Y1, Y1b, Y1c, Y3} × {2016–2019, 2020–2025} em D1 = 8 testes, BH. D2 e Y_res fora (descritivos).

### 15.11 Verificação independente (regra 3)

Event study reestimado com `statsmodels` (1e-9 no ponto; 1e-6 no EP); totais da tabela conferidos contra a soma do
arquivo bruto (igualdade exata).
