# Ficha de pesquisa — `R8.2.0` · Critério de manchete C1: a queda do hiato de 2012T1 a 2026T2

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.0` (`docs/rumo8/FASE_2_estimando_e_rivais.md`; `ANEXO_C_criterios_manchete.md`, C1) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas **antes** de rodar qualquer análise da Fase 2 (08/11/2026). Esta ficha é a **operacionalização** do
> C1, cujo texto (congelado) não define "faixa identificada". Três escolhas foram decididas pelo Felipe em 08/11/2026,
> antes de qualquer resultado novo: limite inferior **com IC**; reclassificação com **seleção medida**; não resposta
> entre **P10 e P90 da célula**.
>
> **Não é pré-registro cego.** Conheço: H = 74,245 (2012T1, EP 2,37) e 65,7 (2026T2); queda 8,6 p.p.; o cenário da
> Passada A (2,5 p.p. de troca aleatória = −5,9 p.p.); o deslocamento por coorte de −2,75 p.p. em % Branca; a data e a
> forma da queda (R8.1.3).
>
> **Consequência conhecida da escolha "com IC":** só a incerteza amostral de dois trimestres isolados dá meia-largura
> de 5,85 p.p. (`a2_metricas_hiato`: EP 2,37 e 1,82; EP de D = 2,98). Logo, **"mantida sem ressalva" (≥ 4 p.p.) é
> inalcançável com D = 8,6 mesmo sem limite nenhum** (LI ≈ 2,7) [VERIFICADO pela aritmética]. O Felipe decidiu sabendo
> que era "quase impossível" e com a meia-largura descrita como "perto de 5 p.p."; conferido o número exato, foi
> perguntado de novo em 08/11/2026, ainda sem resultado novo, e o Felipe respondeu "Manter com IC".

## 1. Pergunta

Depois de EP validado, reclassificação com taxa medida no painel, não resposta de rendimento e pesos de vintage única,
qual é a faixa da queda do hiato Branca × Negra de 2012T1 a 2026T2, e em qual degrau do C1 ela cai?

## 2. Tipo

`D` com identificação parcial (limites). Não permite atribuir a queda a causa nenhuma.

## 3. Estimando

H_q = 100 × (M_B,q / M_N,q − 1): **razão de médias aritméticas** ponderadas por V1028 de `VD4016` real (deflator
habitual). Negra = Preta + Parda. D = H_2012T1 − H_2026T2, em p.p. do hiato.

## 4. População

- **Universo:** P1 (ocupados 18+ com `VD4016` > 0), mais os ocupados sem resposta de rendimento (R8.2.1) nos limites.
- **Renda:** `VD4016` real. Ignorado e Amarela fora da comparação.
- **Sensibilidade (não decide):** ver seção 5, quadro de sensibilidades.

## 5. Método

**Faixa identificada** (regra que decide):

1. **Não resposta (R8.2.1).** Em cada trimestre, a massa de ocupados sem resposta de cada célula entra com renda no P10
   da célula (L_g) ou no P90 da célula (U_g), onde P10 e P90 vêm de quem respondeu. Célula = raça × sexo × idade (18–29,
   30–39, 40–49, 50–59, 60+) × instrução (VD3004 agrupada em 4) × UF. Com menos de 30 respondentes, a célula troca UF
   por região e, se ainda faltar, região por Brasil. H_q ∈ [L_B/U_N − 1, U_B/L_N − 1].
2. **Reclassificação (R8.2.4).** Só em 2026T2, para medir 2026 com a classificação de 2012. Devolve-se de Negra para
   Branca a massa τ = t × (população de P1), com renda m_s = ρ × M_N, para t ∈ [min(0; IC_inf), max(0; IC_sup)] (IC95 da
   troca líquida acumulada **medida no painel**, em P1) e ρ ∈ [IC_inf; IC_sup] (IC95 da renda relativa **medida** de quem
   troca). H_2026T2 entra pelo mínimo e pelo máximo na grade (t × ρ × limites de não resposta).
3. **Vintage (R8.2.5).** Se a R8.2.5 concluir vintage única, nada muda. Se concluir o contrário, o trimestre afetado usa
   o que ela mandar e a faixa inclui a diferença.
4. **Faixa:** D_L = L_2012T1 − U_2026T2 e D_U = U_2012T1 − L_2026T2.
5. **Incerteza:** EP de cada limite por bootstrap de Rao-Wu Estrato/UPA (`bloco_a.multiplicadores_rao_wu`, 500 réplicas
   por trimestre, sorteios independentes), com t e ρ fixados no ponto da grade que dá o limite (a incerteza deles já
   está na grade). IC de Imbens–Manski (Imbens & Manski 2004, *Econometrica* 72(6), 1845–1857) com `bloco_s.c_imbens_manski`:
   LI = D_L − c·σ_L; LS = D_U + c·σ_U.

**Decisão (só LI decide; texto do C1):**

| LI (p.p.) | Degrau do C1 |
|---|---|
| ≥ 4 | manchete **mantida sem ressalva** |
| > 0 e < 4 | **mantida com par de contexto** na mesma tela: "caiu entre X e Y p.p. dependendo de …" |
| ≤ 0 | **não afirmável**: "não é possível afirmar queda" |

**Cláusula de composição (R8.2.3):** se a estimativa pontual da parcela de composição da queda 2020T3→2021T4 for ≥ 50%, a
frase obrigatória é a do C1. O IC é publicado ao lado; se contiver 50%, isso fica dito, mas a frase vale.

**Quadro de sensibilidades (publicado, nunca decide; se trocar o degrau, o relatório destaca):**
(a) sem IC (D_L pontual); (b) t da estimativa por coorte em vez do painel; (c) não resposta com Manski [0; P99 nacional];
(d) não resposta P25–P75; (e) seleção extrema (quem troca no topo ou na base); (f) janelas anuais (2012 × 2025T3–2026T2).

- **Família FDR:** não se aplica (limites, sem teste de nulidade pontual).
- **EMD:** com EP 2,37 (2012T1) e 1,82 (2026T2), ambos publicados em `a2_metricas_hiato`, a meia-largura do IC sem
  nenhum limite é 5,85 p.p. Uma queda de 8,6 p.p. tem LI ≈ 2,7 **antes** dos limites. Na regra de Imbens–Manski, c fica
  entre 1,645 e 1,96 conforme a largura da faixa.
- **Supressão:** célula sem P10/P90 após o colapso usa o P10/P90 do grupo racial.

**Adendo de 08/11/2026, antes de calcular o C1 (Desvios 20 e 21; decisões do Felipe):** já vi taxas de troca, ρ e a não
resposta residual, mas não a faixa do C1.

- **Critério (iii):** a regra decide sobre o ausente medido, depois da imputação do IBGE. O relatório diz com destaque que a
  não resposta real não é observável. Decisão do Felipe: "Medido + grade à parte".
- **Nova sensibilidade (g), não decide:** parcela s ∈ {5%, 10%, 20%} da renda de P1 de cada grupo tratada como imputada, com
  valor entre P10 e P90 da célula.
- **Soma t:** o número pré-registrado fica na ficha R8.2.4, com o aviso de que não mede deslocamento; a frase pública usa o
  intervalo de 0 a 3 p.p. com a coorte ao lado; a regra do C1 não muda. Decisão do Felipe: "Manter e rebaixar".
- **Sensibilidade (e), ampliada:** quem troca com a média da origem (Branca), além de topo e base, com t = 3 e com t = t_coorte.
- **Vintage (R8.2.5):** a regra (a) falhou, então cada limite também é calculado com V1027, e D_L e D_U ficam com o pior caso.
- **Simplificação do bootstrap:** P10 e P90 das células ficam fixos nas réplicas; a massa ausente é muito pequena.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UPA, Estrato, V1028, V2007, V2009, V2010, VD3004, VD4002, VD4009, V4010, VD4016, UF, deflator | 2012T1, 2026T2 (e 2012, 2025T3–2026T2 na sensibilidade f) | `data/raw/pnadc_extraido_v2` | público |
| Saídas | taxa de troca, ρ, não resposta, vintage, composição | | fichas R8.2.1, R8.2.3, R8.2.4, R8.2.5 | |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A queda é robusta** | LI ≥ 4 |
| H2 | **Há queda, de tamanho incerto** | 0 < LI < 4 |
| H3 | **A queda não é distinguível de ruído e artefatos** | LI ≤ 0 |
| H4 | **Metade da queda de 2021 acompanha composição** | parcela de composição ≥ 50% (R8.2.3) |

## 8. O que refutaria

H1 é refutada por LI < 4; H1 e H2 são refutadas por LI ≤ 0. H3 é refutada por LI > 0. **Limite da regra 1 do mestre:**
com os dados atuais, os degraus realmente alcançáveis são dois ("par de contexto" e "não afirmável"). O degrau "sem
ressalva" só seria alcançável com D ≥ ~9,9 p.p. e faixa estreita. A regra continua podendo confirmar e refutar H3.

## 9. Armadilhas

- **Grades escolhidas:** P10–P90 é suposição, não identificação sem suposição. A frase pública tem de dizer isso.
- **Dois trimestres isolados** são ruidosos; 2012T1 é só um trimestre (sensibilidade f).
- **O painel pode subestimar a troca líquida:** mede a mesma pessoa por até 5 entrevistas, e a resposta pode vir de outro
  morador. A estimativa por coorte (sensibilidade b) tem o viés oposto (mortalidade e migração diferenciais).
- **Reclassificação só em 2026T2:** é convenção (classificação de 2012). Aplicar em 2012 daria hiato diferente, porque a
  razão não é linear; a tabela da R8.2.4 mostra as duas direções.
- Limites de **não resposta** somam com os de **reclassificação** no pior caso conjunto; isso alarga a faixa de propósito.

## 10. Resultados

**Degrau do C1 pela regra: mantida com par de contexto.** D = 8,58 p.p. (EP 3,03). Faixa 8,08 a 12,48; IC de Imbens–Manski 3,09 a 17,39 (c = 1,65). [VERIFICADO: pontuais por SQL; ver `verificacoes_fase2.md`]

**Cláusula de composição: não dispara** (parcela 17,8%; R8.2.3).

| Cenário | Faixa (p.p.) | LI | Degrau com IC | Degrau sem IC |
|---|---|---|---|---|
| REGRA: P10–P90, t medido, ρ medido, V1028 e V1027 | 8,1 a 12,5 | 3,1 | par de contexto | sem ressalva |
| só não resposta P10–P90 (sem troca, V1028) | 8,1 a 9,6 | 2,7 | par de contexto | sem ressalva |
| (só V1028) P10–P90, t medido, ρ medido | 8,1 a 12,3 | 3,1 | par de contexto | sem ressalva |
| (b) t da coorte, ρ medido | 8,1 a 11,4 | 3,0 | par de contexto | sem ressalva |
| (c) Manski [0; P99 nacional] (pontual; sem IC) | −1,6 a 15,4 | — | — | não afirmável |
| (d) P25–P75 | 8,6 a 12,0 | 3,5 | par de contexto | sem ressalva |
| (e) quem troca tem a média da origem (Branca), t = 3 | 1,7 a 9,6 | −3,6 | não afirmável | par de contexto |
| (e) quem troca tem a média da origem (Branca), t da coorte | 1,5 a 9,6 | −3,7 | não afirmável | par de contexto |
| (g) 5% de P1 imputado, entre P10 e P90 | −16,5 a 35,4 | −21,3 | não afirmável | não afirmável |
| (g) 10% de P1 imputado, entre P10 e P90 | −41,1 a 58,9 | −45,7 | não afirmável | não afirmável |
| (g) 20% de P1 imputado, entre P10 e P90 | −91,0 a 108,5 | −95,4 | não afirmável | não afirmável |
| (f) janelas anuais: 2012 × 2025T3–2026T2 | 7,6 a 12,0 | 3,1 | par de contexto | sem ressalva |

Leituras:
- Com a seleção medida, o limite inferior fica em t = 0: a troca medida **não reduz** D_L. A regra não testa a rival "quem troca ganha como a média branca". Esse caso está em (e) e cai para "não afirmável". [INFERIDO]
- O LI da regra (3,09) é maior que o LI sem limites (2,65) porque uma faixa larga reduz o c de Imbens–Manski (1,65 contra 1,96). É propriedade do método, não evidência a mais. [VERIFICADO pela aritmética]
- A não resposta real não é observável (Desvio 20; R8.2.1). A grade (g) mostra que, com 5% de renda imputada nos extremos P10–P90 em sentidos opostos, nenhuma conclusão sobrevive; é pior caso, não estimativa. [INFERIDO]
- As pontas 2012T1 e 2026T2 ficam fora do período de renda repetida, mas a mudança de regime de V2010 fica entre elas (Desvio 23). A regra não trata isso. [HIPÓTESE]

| Saída | Arquivo | `se_metodo` | Commit |
|---|---|---|---|
| faixa e sensibilidades | `docs/auditoria/r8_f2_c1.csv`, `r8_f2_c1_base.json` | Rao-Wu, 500 réplicas | ver `git log` |

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- Entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas supera a de pessoas negras caiu de 74,2% (2012T1) para 65,7% (2026T2). Considerando renda ausente e mudança de classificação, a queda fica entre 8,1 e 12,5 p.p. (IC95% 3,1 a 17,4); o resultado depende de suposições sobre quem muda de classificação e sobre a renda imputada pelo IBGE. A queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2). Entre pessoas pretas não foi detectada (−0,2 p.p.; IC −8,0 a 7,5). <!-- lint-ok: frase aprovada em 13/11/2026 (registro); complemento da Fase R no adendo abaixo -->
- Ressalva obrigatória na mesma tela: razão de médias, população P1, dois trimestres, renda imputada pelo IBGE não observável.

> **Adendo Fase R (25/11/2026), aprovado pelo Felipe em 26/11/2026 ("aprovados").** No texto público, a frase acima vem com: "Em
> cenários mais adversos (quem muda de classificação ganha como a média das pessoas brancas, ou nenhuma suposição sobre
> a renda ausente), o limite inferior da queda fica entre −1,6 e 1,7 p.p., e a queda deixa de ser afirmável." Fonte:
> `docs/auditoria/r8_f2_c1.csv`, cenários (c) e (e) com t = 3. A parte Preta × Parda segue o adendo da R8.2.10.

> **Adendo Fase R, F1 (27/11/2026), aprovado pelo Felipe em 27/11/2026 ("aprovado").** Segundo cálculo independente (`src/auditoria/faseR_f1_c1.py`, sem o código da ficha; EP pelos 200 pesos replicados do IBGE): os limites pontuais de todos os 12 cenários batem a ≤ 4e-12 p.p.; EP réplicas/Rao–Wu de 0,94 a 0,98 (20 de 20 em [0,9; 1,1]); o degrau é o mesmo em todos os cenários. Com o EP das réplicas, o IC da regra é 3,4 a 17,1 (publicado 3,1 a 17,4); pela regra fixada antes, o texto público mantém o mais conservador, 3,1 a 17,4. Com deflator nacional no lugar do por UF, D = 8,1 p.p. (8,6 por UF), diferença pareada de −0,5 p.p. com z = −9,7 (`faseR_f1_deflator.csv`). Relatório: `docs/auditoria/faseR_f1.md`.

> **Adendo R2.4 (06/12/2026), aprovado pelo Felipe em 07/12/2026 ("aprovado").** O README abre com a diferença medida (8,6 p.p.; IC95% 2,7 a 14,5,
> `r8_f2_c1_base.json`), diz que não dá para afirmar quanto dela é mudança real de renda e traz os cenários num quadro,
> com a troca medida nos dois casos de renda (10,7 e −5,9 p.p.; R8.2.4). A regra do C1 e o degrau não mudam. O EP de
> 8,6 varia com o sorteio do bootstrap: 3,03 aqui, 2,72 na R8.2.10 e 2,89 pelas réplicas do IBGE; o texto usa o maior.

> **Adendo da revisão independente (17/12/2026), aprovado pelo Felipe em 17/12/2026 ("aprovado todos, com a frase da data
> da queda").** Achado 10 de `docs/auditoria/revisao_independente_1712.md`: o adendo Fase R de 26/11 punha limites
> **pontuais** (−1,6 em (c), 1,7 em (e) com t = 3) ao lado de um veredito que, em (e), só vale **com IC**. No texto
> público, a frase passa a ser: "Em cenários mais adversos, a queda deixa de ser afirmável: se quem muda de
> classificação ganha como a média das pessoas brancas (troca de 3 p.p.), o limite inferior com IC é −3,6 p.p. (pontual
> 1,7); sem nenhuma suposição sobre a renda ausente, o limite pontual já é −1,6 p.p." Fonte: `r8_f2_c1.csv`, colunas
> `LI` e `D_L` dos cenários (e) t = 3 e (c). Números lidos por `faseR_numeros_readme` (`adverso_origem_LI`,
> `adverso_max`, `adverso_min`). A regra do C1 e o degrau não mudam.

## 12. Afirmações proibidas

- "A queda foi causada por …" (nenhuma parte desta ficha é causal).
- Citar a faixa sem dizer que P10–P90 e a seleção medida são suposições.
- Citar o hiato sem dizer o estimando (razão de médias) e a população (P1).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code (decisões do Felipe em 08/11/2026) | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
