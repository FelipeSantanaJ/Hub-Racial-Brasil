# Ficha de pesquisa — `R8.4.4` · G1 escalonado: Callaway–Sant'Anna como co-principal

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.4` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.4; promove a seção 4(e) do `G1` de sensibilidade a co-principal) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). **Não é pré-registro cego:** o G1 já publicou, só para Y1 e
> com base g−1, média pós-adoção até 2019 de +6,4 (3,1 a 9,7; controle "nunca") e +8,7 (4,3 a 13,1; "ainda não"),
> com efeito máximo 1–3 anos depois da adoção e perto de zero a partir do 6º. Y1b e Y1c nunca foram estimados neste
> desenho.

## 1. Pergunta

Usando a data em que cada instituição passou a ter reserva étnica (e não a data da lei), o efeito médio pós-adoção
sobre os limites [Y1b, Y1c] leva à mesma saída do C3 que o event study da R8.4.1?

## 2. Tipo

`Q` (DiD escalonado; Callaway & Sant'Anna 2021, *Journal of Econometrics* [a confirmar]). O tratamento é medido pelo
dado (reserva informada), com erro.

## 3. Estimando

- **Coorte g:** primeiro ano com `QT_ING_RVETNICO`/`QT_ING` ≥ 5% (a de `painel_g1`); g = 0 se nunca até 2023.
- **ATT(g, t)** com média ponderada pelos ingressantes de 2012 (como o G1).
- **Duas bases:** (i) g−1 (a publicada); (ii) **média pré-adoção** = média de Y nos anos g−3 a g−1 disponíveis
  (consistente com a base média pré-lei da R8.4.1). **Co-principal = (ii)**; (i) ao lado.
- **Agregados:** média pós-adoção com t ≥ g e t ≤ 2019, ponderada pelo tamanho da coorte (o do G1); e por tempo de
  evento e ∈ {−4, …, 6}.
- **Desfechos:** Y1, Y1b, Y1c (para aplicar o C3), Y3 (identidade θ_Y1b − θ_Y1c = θ_Y3).
- **Controles:** "nunca" e "ainda não" (o G1 publicou os dois). **Co-principal = "ainda não"** (usa os 15 controles
  que adotam depois e as tratadas antes de adotar; "nunca" tem só 27 instituições), "nunca" ao lado.

## 4. População

As 157 públicas do painel balanceado (todas as categorias e grupos, inclusive as com reserva prévia: a coorte vem do
dado). Coortes sem ano anterior no painel (g = 2009) saem. Distribuição de coortes entre as 73 tratadas da R8.4.1:
2013 (30), 2014 (16), 2015 (12), 2016–2020 (13), nunca (2); 15 dos 40 controles adotam depois de 2012
[VERIFICADO: `painel_g1`, 14/11/2026].

**Implantação gradual (a documentar na seção 10):** a Lei 12.711/2012, art. 8º, dá 4 anos para o cumprimento integral,
com no mínimo 25% da reserva implantada a cada ano [a confirmar no texto da lei em planalto.gov.br, lido na execução].

## 5. Método

- **Código:** `bloco_g.cs_att`, acrescido da base média pré-adoção e dos desfechos Y1b, Y1c, Y3.
- **EP:** bootstrap por instituição (999, semente do G1) — o do G1.
- **Regra:** a mesma da R8.4.1 (C3), aplicada ao agregado pós-adoção co-principal: A se LI95(Y1b) > 0; B se
  LS95(Y1c) < 2; senão C. A manchete só sai A ou B se R8.4.1 e esta ficha concordarem.
- **Pré-tendência:** ATT(g, t) com e ∈ {−4, …, −2} (base g−1), teste conjunto pela covariância bootstrap.
- **Família de testes (FDR):** {Y1, Y1b, Y1c} × {base média pré-adoção, controle "ainda não"} = 3 testes, BH;
  demais combinações ao lado, fora.
- **Verificação independente (regra 3):** cada ATT(g, t) recalculado como DiD 2×2 por regressão ponderada
  (`statsmodels`, unidade × período só com a coorte e seus controles) — 1e-9; EP: variância analítica pela função de
  influência das médias ponderadas (soma de quadrados por instituição) contra o bootstrap — tolerância 10% (Monte
  Carlo; precedente do Desvio 28).

## 6. Dados

Os do G1 (Censo da Educação Superior 2009–2023). Nada novo.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O desenho escalonado concorda com o event study** | mesma saída C3 que a R8.4.1 |
| H2 | **A data da lei mistura coortes e dilui o efeito** | CS com Y1b ou Y1c acima do event study e saída diferente |
| H3 | **Efeito transitório** (pico 1–3 anos, some depois) | ATT por e com máximo em e ∈ {1, 2, 3} e IC de e ≥ 6 contendo 0 |

## 8. O que refutaria

- H1 refutada se a saída C3 diferir da R8.4.1 (então vale C na manchete, pela regra da R8.4.1).
- H3 refutada se o ATT de e ≥ 6 (média) tiver IC excluindo 0 com o mesmo sinal do pico.

## 9. Armadilhas

- **Tratamento com erro:** a reserva informada oscila (71 instituições ficam abaixo de 5% depois de adotar; G1). A
  coorte é o primeiro ano, não a permanência.
- **Base média pré-adoção** para a coorte 2010 tem 1 ano; para 2011, 2.
- **Coortes pequenas** (2016–2020) têm peso pequeno, mas variância grande no ATT(g, t).
- **"Ainda não"** usa como controle quem vai adotar — antecipação viesaria para zero.
- Y1b e Y1c entram aqui pela primeira vez neste desenho: não há número anterior para comparar.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Ler o ATT escalonado como efeito "da lei" sem dizer que a coorte vem da reserva informada.
- Publicar Y1 sem Y1b e Y1c.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
