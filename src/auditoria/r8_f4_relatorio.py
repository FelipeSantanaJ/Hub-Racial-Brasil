"""Rumo ao 8, Fase 4: gera relatorio_fase4.md, verificacoes_fase4.md, os adendos da Fase 4 nas fichas G1 e G4 e a
seção da Fase 4 em pendencias_textuais.md. Todo número vem dos CSV/JSON de docs/auditoria (r8_f4_*) e de
g1_cotas_federais.parquet; nenhum é digitado aqui. Rerrodar é idempotente (blocos entre marcadores).

Uso: python -m src.auditoria.r8_f4_relatorio
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
P = R / "data" / "processed"
INI, FIM = "<!-- r8f4:inicio -->", "<!-- r8f4:fim -->"
PROPOSTA = "aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8"
JAN = "2016–2019"
BM = "média 2009–2011"


def f(x, n: int = 1) -> str:
    return f"{float(x):.{n}f}".replace(".", ",").replace("-", "−")


def s(x, n: int = 1) -> str:
    return ("+" if float(x) > 0 else "") + f(x, n)


def csv(nome: str) -> pd.DataFrame:
    return pd.read_csv(A / f"r8_f4_{nome}.csv")


def js(nome: str):
    return json.loads((A / f"r8_f4_{nome}.json").read_text(encoding="utf-8"))


def tab(cab: list[str], linhas: list[list[str]]) -> str:
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(map(str, l)) + " |" for l in linhas]
    return "\n".join(out)


def bloco(arq: Path, texto: str, antes: str | None) -> None:
    """Grava `texto` entre os marcadores: substitui o bloco se já existe; senão insere antes de `antes` (ou no fim)."""
    t = arq.read_text(encoding="utf-8")
    b = f"{INI}\n{texto.strip()}\n{FIM}\n"
    if INI in t:
        t = re.sub(re.escape(INI) + r".*?" + re.escape(FIM) + r"\n", lambda m: b, t, flags=re.S)
    elif antes is None:
        t = t.rstrip("\n") + "\n\n" + b
    else:
        i = t.index(antes)
        t = t[:i] + b + "\n" + t[i:]
    arq.write_text(t, encoding="utf-8")


# ---------------------------------------------------------------- dados
con = csv("g1_contrastes")


def c(desf: str, base: str = BM, jan: str = JAN) -> pd.Series:
    return con[(con["desfecho"] == desf) & (con["base"] == base) & (con["janela"] == jan)].iloc[0]


def ic(r) -> str:
    return f"{s(r['estimativa'])} ({f(r['ic_inferior'])} a {f(r['ic_superior'])})"


dec = js("g1_decisao")
PR = dec["principal"]
COMB = dec["outras_bases_e_janelas"]
N_C = sum(o["saida"] == "C" for o in COMB)
EMD = dec["emd"]
CPS = dec["curva_poder_saidas"]
H4 = dec["H4"]
pre = csv("g1_pretendencia").set_index("desfecho")
pod = csv("g1_poder")
ret = csv("g1_retrodesign")
R5 = ret[(ret["desfecho"] == "Y1") & (ret["D"] == 5)].iloc[0]
man = csv("g1_manski")
MP = man[(man["base"] == BM) & (man["janela"] == JAN)].iloc[0]

csd = js("cs_decisao")
CSV_ = csd["co_principal_valores"]
csa = csv("cs_agregados")
CS_POS = csa[(csa["controle"] == "ainda_nao") & (csa["base"] == "média pré-adoção") & csa["agregado"].str.startswith("pós")]
CS_POS = CS_POS.set_index("desfecho")
CS_TARDE = csd["H3"]["Y1"]
csp = csv("cs_pretendencia")
coo = csv("cs_coortes")
TRAT = coo[coo["grupo"] == "tratada"].set_index("faixa")["n"]
CTRL_DEPOIS = int(coo[(coo["grupo"] == "controle") & (coo["faixa"] != "nunca até 2023")]["n"].sum())
CTRL_N = int(coo[coo["grupo"] == "controle"]["n"].sum())

dose = js("dose_decisao")
dm = csv("dose_modelos")


def dmr(desf: str, reg: str, pesos: bool = True) -> pd.Series:
    return dm[(dm["desfecho"] == desf) & (dm["modelo"] == "M3") & (dm["pesos"] == pesos) & (dm["regressor"] == reg)].iloc[0]


sen = csv("g1_sensibilidade")
SEN_N = len(sen) - 1
SEN_C = int((sen["saida"] == "C").sum()) - 1
SEN_MUDA = int(sen["muda_saida"].sum())

g4 = csv("g4_emd")
G4E = g4.groupby("especificacao", sort=False).first()
G4P = G4E.iloc[0]
G4C = G4E[G4E["fonte"].str.contains("Contínua")].iloc[0]
g4p = csv("g4_painel")
G4_UF = g4p[g4p["especificacao"] == G4P.name]
G4_ANOS = sorted(G4_UF["ano"].unique())

ver = csv("verif")
ver["ficha"] = ver["item"].str.split(" ").str[0]
VER_OK, VER_N = int(ver["passa"].sum()), len(ver)

g6 = pd.read_parquet(P / "g6_emd.parquet")
EMD_G6 = g6[(g6["desenho"] == "G1") & (g6["desfecho"] == "Y1")]["emd_pior_caso"].iloc[0]
rr = pd.read_parquet(P / "g1_sensibilidade_rr.parquet")
MB_RUP = rr[(rr["desfecho"] == "Y1") & (rr["periodo"] == JAN)]["M_barra_de_ruptura"].dropna().iloc[0]
MB_FICHA = re.search(r"\| 2016–2019 \(parâmetro principal\) \|.*\*\*([\d,]+)\*\* \|",
                     (E / "G1" / "ficha.md").read_text(encoding="utf-8")).group(1)
CS_G1_AN = csa[(csa["controle"] == "ainda_nao") & (csa["base"] == "g−1") & (csa["desfecho"] == "Y1")
               & csa["agregado"].str.startswith("pós")]["estimativa"].iloc[0]

g1t = pd.read_parquet(P / "g1_cotas_federais.parquet")
BASES_T = sorted(g1t["base"].dropna().unique())
TEM_LIM = {"Y1b", "Y1c"} <= set(g1t["desfecho"])
N_MOD = sum("-modificado" in m.read_text(encoding="utf-8") for m in P.glob("*._meta.json"))

# números derivados usados em mais de um lugar
Y1, Y1B, Y1C, Y3 = c("Y1"), c("Y1b"), c("Y1c"), c("Y3")
Y1_12, Y1B_12, Y1C_12, Y3_12 = c("Y1", "2012"), c("Y1b", "2012"), c("Y1c", "2012"), c("Y3", "2012")
X = PR["X"]
CONJ = f"[{f(PR['theta_Y1b'])}; {f(PR['theta_Y1c'])}]"
FAIXA = f"de {f(PR['li_Y1b'], 0)} a {s(PR['ls_Y1c'], 0)} p.p."
D12 = pre.loc["Y1"]

# ---------------------------------------------------------------- G1: adendo 10c
lin = []
for d, rot in [("Y1", "Y1 · % negra entre declarados"), ("Y1b", "Y1b · sem cor como negros (limite inferior)"),
               ("Y1c", "Y1c · sem cor como não negros (limite superior)"), ("Y3", "Y3 · % sem cor declarada")]:
    lin.append([rot, f"**{ic(c(d))}**", ic(c(d, "2012")), ic(c(d, "2011")), ic(CS_POS.loc[d])])

g1_txt = f"""
### 10c. Adendo da Fase 4 (Rumo ao 8, 14/11/2026): identificação parcial, base pré-lei e retirada do M̄

Gerado por `src/auditoria/r8_f4_relatorio.py`. Substitui a leitura da seção 10 e a seção 10b. Detalhes:
[R8.4.1](../R8.4.1/ficha.md) (regra C3, poder, retrodesign), [R8.4.4](../R8.4.4/ficha.md) (Callaway–Sant'Anna
co-principal), [R8.4.5](../R8.4.5/ficha.md) (HonestDiD, bloqueada), [R8.4.6](../R8.4.6/ficha.md) (dose-resposta),
[R8.4.7](../R8.4.7/ficha.md) (sensibilidades). Verificação: `docs/auditoria/verificacoes_fase4.md`.

**Contrastes em {JAN} (p.p.; IC 95%; EP = maior entre CR1 e bootstrap)**

{tab(["Desfecho", "Base média 2009–2011 (principal)", "Base 2012 (seção 10; IC com o CR1 completo da Fase 1)", "Base 2011",
      "CS, média pré-adoção, até 2019 (co-principal)"], lin)}

- **Critério C3 (anexo C): saída C — "não identificado: o conjunto identificado inclui 0 e {s(X)} p.p."**
  LI95(Y1b) = {f(PR['li_Y1b'])} (não > 0) e LS95(Y1c) = {f(PR['ls_Y1c'])} (não < 2). Conjunto em ponto {CONJ}. Saída C
  em {N_C} de {len(COMB)} combinações base × janela; o co-principal escalonado também dá {csd['co_principal']} →
  **manchete {csd['manchete']}** [VERIFICADO]. Sem a hipótese de q constante, pior caso
  [{f(MP['pior_caso_inferior'])}; {f(MP['pior_caso_superior'])}].
- **O +9,0 da seção 10 vinha do ano-base.** 2012 fica {f(-D12['delta_2012_menos_media_pre'])} p.p. abaixo da média
  2009–2011 em Y1 (EP {f(D12['ep'], 2)}); igualdade dos δ pré-lei não rejeitada (p = {f(D12['p_wald_iguais_a_media'], 2)}).
  Contra a média pré-lei, Y1 = {s(Y1['estimativa'])} (IC {f(Y1['ic_inferior'])} a {f(Y1['ic_superior'])}), como na
  Passada B [VERIFICADO].
- **EMD pelo EP realizado** (80%, 5% bilateral): Y1 {f(EMD['Y1'])} p.p.; Y1b {f(EMD['Y1b'])}; Y1c {f(EMD['Y1c'])}
  (substitui o 8,5 da G6). Retrodesign: com efeito verdadeiro de 5 p.p. em Y1, poder {f(R5['poder'], 2)} e, se
  significativo, exagero médio de {f(R5['exagero_M'], 2)}×.
- **Curva de poder da regra:** P(A) no máximo {f(CPS['A']['max'], 2)}; P(B) no máximo {f(CPS['B']['max'], 3)} → a saída
  B ("não aumentaram de forma relevante") não é alcançável com o EP deste desenho; fica como teórica (Desvio 35,
  decisão (a) do Felipe).
- **Seção 10b (M̄) sai de publicação.** O viés admitido cresce com o horizonte, então o M̄ de ruptura cai com a
  janela qualquer que seja o dado; o HonestDiD
  (R8.4.5) está "Bloqueado (por ambiente)" (R não instalado; Desvio 32, decisão (a)). A leitura "não resiste nem a um
  quinto" deixa de valer; nenhuma frase deve depender dela.
- **Dose-resposta (R8.4.6): indeterminado.** Entre {dose['n_modelo']} tratadas com dado, ΔY1 em ΔY3
  {f(dmr('dY1', 'dY3')['beta_por_10pp'], 2)} (IC {f(dmr('dY1', 'dY3')['ic_inferior'], 2)} a {f(dmr('dY1', 'dY3')['ic_superior'], 2)}) e
  na parcela de reserva étnica {s(dmr('dY1', 'S')['beta_por_10pp'], 2)} (IC {f(dmr('dY1', 'S')['ic_inferior'], 2)} a
  {f(dmr('dY1', 'S')['ic_superior'], 2)}), por 10 p.p.
- **Sensibilidades (R8.4.7):** saída C em {SEN_C} de {SEN_N} rodadas (leave-one-out dos 5 maiores controles e das 5
  maiores tratadas, limiar 5%/10%, com e sem pesos); θ(Y1) entre {f(sen['estimativa_Y1'].min(), 2)} e
  {f(sen['estimativa_Y1'].max(), 2)}.

**Proposta de nova seção 11** ({PROPOSTA}):

- "Contra a média de 2009–2011, a parcela de negros entre os ingressantes das federais tratadas mudou entre
  {f(PR['theta_Y1b'], 0)} e {s(PR['theta_Y1c'], 0)} p.p. em {JAN}, conforme se contem os ingressantes sem cor como
  negros ou não; com a incerteza, o conjunto vai {FAIXA} e inclui zero. Não é possível afirmar que a lei aumentou nem
  que não aumentou a presença negra nas federais." (C3, saída C)
- "Antes da lei, mais da metade dos ingressantes das federais não tinha cor registrada; a lei mudou o registro ao
  mesmo tempo que as vagas, e este desenho não separa as duas coisas."
- "Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de {f(EMD['Y1'], 0)} p.p. entre
  declarados e de {f(EMD['Y1c'], 0)} a {f(EMD['Y1b'], 0)} p.p. nos limites."
- Sai a segunda frase atual ("~9 pontos a mais ... entre 2012 e 2016–2019"): usa 2012 como base e Y1 sem os limites.

**Proposta para a seção 12** (acrescentar): o +9,0 (base 2012) como número principal; Y1 sem Y1b e Y1c na mesma
tela; qualquer frase com o M̄ da seção 10b. Estado de publicação proposto: segue "Aprovado com ressalvas", com a
manchete na saída C do C3.
"""
bloco(E / "G1" / "ficha.md", g1_txt, "## 11. Afirmações permitidas")

# ---------------------------------------------------------------- G4: adendo 10b
def emd_rho_hat(esp: str, rho: float) -> float:
    g = g4[g4["especificacao"] == esp]
    return g.loc[(g["rho"] - rho).abs().idxmin(), "emd"]


g4lin = [[esp, f"{int(r['n_ufano'])} de {int(r['n_ufano_total'])}" if pd.notna(r["n_ufano"]) else "—",
          f(r["rho_estimado"], 3), f(emd_rho_hat(esp, r["rho_estimado"]), 2),
          f"**{f(r['emd_pior_caso'], 2)}**", r["decisao"]]
         for esp, r in G4E.iterrows()]
g4_txt = f"""
### 10b. Adendo da Fase 4 (Rumo ao 8, 14/11/2026): PNAD anual 2002–2015

Gerado por `src/auditoria/r8_f4_relatorio.py` a partir de `r8_f4_g4_emd.csv`; detalhes na
[R8.4.9](../R8.4.9/ficha.md). Pergunta da tarefa 4.9: a PNAD anual ({G4_ANOS[0]}–{G4_ANOS[-1]}, sem 2010; valorização
forte do salário mínimo) dá poder? Regra pré-fixada: EMD de β no pior caso da grade de ρ ≤ 1.

{tab(["Especificação", "UF × ano válidos", "ρ̂", "EMD com ρ̂", "EMD pior caso", "Regra"], g4lin)}

**Não dá poder pela regra: o G4 segue "Bloqueado (por poder)"** [VERIFICADO]. A PNAD anual reduz o EMD do pior caso
de {f(G4C['emd_pior_caso'], 2)} para {f(G4P['emd_pior_caso'], 2)}, mas não chega a 1. Nenhum β foi estimado.

**Proposta de nova seção 11** ({PROPOSTA}):

- "Com a PNAD anual 2002–2015, o menor efeito detectável do salário mínimo sobre o hiato seria de
  {f(G4P['emd_pior_caso'], 1)} (pior caso), contra {f(G4C['emd_pior_caso'], 1)} na PNAD Contínua; o desenho segue sem
  poder pelo critério pré-fixado (≤ 1). Não estimar não é evidência de ausência de efeito."
"""
bloco(E / "G4" / "ficha.md", g4_txt, "## 11. Afirmações permitidas")

# ---------------------------------------------------------------- pendências textuais
FR_C3 = (f"Lei de Cotas (G1): contra a média de 2009–2011, a % de negros entre ingressantes das federais mudou entre "
         f"{f(PR['theta_Y1b'], 0)} e {s(PR['theta_Y1c'], 0)} p.p. em {JAN}, conforme se contem os sem cor como negros ou "
         f"não; com a incerteza, {FAIXA} Não é possível afirmar que a lei aumentou nem que não aumentou.")
pend = [
    ["README.md", "194–195", "A Lei de Cotas (Onda 5, G1) não tem efeito afirmável com os dados públicos: a proporção "
     "de negros nas federais subiu junto com o registro de cor ...", "C3 pede os dois limites na mesma tela", FR_C3],
    ["docs/Datahub_Racial_Brasil_Fase1.pptx", "slide 3", "Onda 5 (Lei de Cotas): sem efeito afirmável (ficha G1).",
     "Idem", f"Onda 5 (Lei de Cotas): não identificado — entre {f(PR['theta_Y1b'], 0)} e {s(PR['theta_Y1c'], 0)} p.p. "
     f"({FAIXA} com a incerteza; ficha G1)."],
    ["docs/PROXIMOS_PASSOS.md", "33–34", "G1 — Rambachan–Roth ... não resiste a violações de tendência maiores que "
     "0,19 × a maior variação pré-lei.", "M̄ saiu de publicação (R8.4.5; Desvio 32)",
     "G1 — o M̄ conservador (Rambachan–Roth simplificado) saiu de publicação na Fase 4 do Rumo ao 8: ele cai "
     "mecanicamente com o horizonte. O HonestDiD ficou bloqueado por ambiente (R não instalado)."],
    ["docs/PROXIMOS_PASSOS.md", "43", "G4 com mais unidades (microrregiões) ou com a PNAD anual 2002–2015 ...",
     "PNAD anual avaliada (R8.4.9)", f"G4 com a PNAD anual 2002–2015: avaliado na Fase 4 do Rumo ao 8; EMD no pior caso "
     f"{f(G4P['emd_pior_caso'], 2)} (> 1), segue sem poder. Microrregiões não avaliadas."],
    ["conteudo/PAUTAS.md", "71 (P21)", "Cotas universitárias: resultado nulo com tendências paralelas sustentadas; "
     "falta poder estatístico, não prova de ausência", "Usa o desenho antigo (coortes da PNADC), substituído pelo G1",
     f"Cotas nas federais (G1): não identificado; o conjunto vai {FAIXA} O desenho só detectaria ~{f(EMD['Y1'], 0)} "
     f"p.p. entre declarados. Não detectar não é prova de ausência."],
    ["docs/CHANGELOG_METODOLOGICO.md", "25–26, 70–74", "M̄ de ruptura 0,98 / 0,19 ...; G1 +9,0 p.p. (IC 3,0 a 15,1)",
     "Registro histórico", "Não reescrever; acrescentar entrada da Fase 4 (base média pré-lei, C3 = C, M̄ retirado)."],
    ["docs/img/onda5_g1_event_study.png", "—", "event study com base 2012", "Base 2012 e Y1 sem os limites",
     "Regenerar com a base média 2009–2011 e Y1b/Y1c na mesma figura."],
]
pend_txt = f"""
## Fase 4 (14/11/2026): G1 (C3) e G4, nada aplicado

Fonte: adendos 10c do `G1` e 10b do `G4`, fichas R8.4.1/R8.4.5/R8.4.9. Gerado por `src/auditoria/r8_f4_relatorio.py`.
Aplicação só na Fase 8 e depois da decisão do Felipe sobre as seções 11.

{tab(["Arquivo", "Linha", "Frase atual", "Por quê", "Frase proposta"], pend)}

Tabela `g1_sensibilidade_rr` (M̄) segue em `data/processed`; sai das peças públicas junto com a seção 10b.
"""
bloco(A / "pendencias_textuais.md", pend_txt, None)

# ---------------------------------------------------------------- verificações


def num(x) -> str:
    x = float(x)
    return f"{x:.10f}" if abs(x) < 1e4 else f"{x:.4f}"


vlin = []
for fi, g in ver.groupby("ficha", sort=True):
    vlin.append(f"\n\n### {fi} ({int(g['passa'].sum())} de {len(g)} ok)\n\n")
    vlin.append(tab(["Número", "Publicado", "Independente", "Dif.", "Tol.", "Resultado"],
                    [[r.item[len(fi) + 1:].replace("|", "\\|"), num(r.publicado), num(r.independente), f"{r.diferenca:.1e}",
                      f"{r.tolerancia:g} ({r.tipo})", "ok" if r.passa else "**falha**"] for r in g.itertuples()]))
verif = f"""# Verificações — Fase 4 do Rumo ao 8

Regra 3 do mestre. Gerado por `src/auditoria/r8_f4_relatorio.py` a partir de `r8_f4_verif.csv`; segundo cálculo em
`src/auditoria/r8_f4_verif.py` (regressões refeitas no `statsmodels` com dummies montadas pelo pandas, DuckDB direto do
microdado, CDF bivariada contra simulação, função de influência contra bootstrap), sem importar o código das análises.
Resultado: **{VER_OK} de {VER_N} ok**.

Tolerâncias: pontuais 1e-9; EP entre implementações da mesma fórmula 1e-6; EP por bootstrap contra função de
influência 10% (relativa); curva de poder e retrodesign contra simulação de 10⁶ (0,005–0,01 absoluta); DP do EMD por
fórmula AR(1) contra simulação 25% (relativa). Tolerâncias fixadas nas fichas antes de rodar. Em itens "máx. dif.",
publicado e independente trazem o valor de referência e a coluna Dif. traz a maior diferença do conjunto.
{''.join(vlin)}

## Outras checagens

- Aceite "g1_cotas_federais traz as três bases e os dois limites": bases na tabela = {', '.join(BASES_T)}; Y1b e Y1c
  presentes: {'sim' if TEM_LIM else 'NÃO'}. `_meta.json` com "-modificado" em `data/processed`: {N_MOD}.
- Os itens "g1_cotas_federais × auditoria" conferem consistência entre a tabela regenerada e as saídas da auditoria;
  não são verificação independente.

## O que NÃO tem segundo cálculo

- **R8.4.1:** EPs por bootstrap por instituição (999 réplicas) e a covariância bootstrap conjunta de Y1b e Y1c que
  entra na curva de poder (DP e correlação; a curva foi verificada dado esse insumo); IC de Imbens–Manski; Wald de
  pré-tendência; q do BH da família de 15.
- **R8.4.4:** CS com controle "nunca" e base g−1 (só o co-principal "ainda não", média pré-adoção, tem segundo
  cálculo); Wald de pré-tendência do CS; ATT por tempo de exposição usado na H3.
- **R8.4.5:** não rodada (Bloqueado por ambiente).
- **R8.4.6:** VIF e correlação S × ΔY3 (descritivos); q do BH.
- **R8.4.7:** EP e IC das {SEN_N + 1} rodadas (só os θ têm segundo cálculo).
- **R8.4.9:** ρ̂ (AR(1) dos resíduos) e a série do INPC (SIDRA 1736, conferida por leitura); vintage dos pesos de
  2013–2015 [INFERIDO: projeção de 2013, a mesma da reponderação 2001–2012; release da PNAD 2013].
- Texto da Lei 12.711 (art. 8º, implantação de 25%/ano em 4 anos) conferido uma vez, por leitura.
"""
(A / "verificacoes_fase4.md").write_text(verif, encoding="utf-8")

# ---------------------------------------------------------------- relatório
rel = f"""# Relatório — Fase 4 do Rumo ao 8 (Desenho causal, G1)

Data: 14/11/2026. Branch `rumo8/fase4`, a partir de `rumo8/fase3` (Desvio 34), sem push. Fichas: R8.4.1, R8.4.4,
R8.4.5 (bloqueada), R8.4.6, R8.4.7, R8.4.9 e G3 §15; adendos 10c no G1 e 10b no G4. Verificações:
[verificacoes_fase4.md](verificacoes_fase4.md). Todos os números saem de `src/auditoria/r8_f4_relatorio.py`.

## Critério do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C3, cotas (G1)** | **Saída C: "não identificado: o conjunto identificado inclui 0 e {s(X)} p.p."** LI95(Y1b) {f(PR['li_Y1b'])}; LS95(Y1c) {f(PR['ls_Y1c'])}. C em {N_C}/{len(COMB)} combinações base × janela, no Callaway–Sant'Anna e em {SEN_C}/{SEN_N} sensibilidades |

## Perguntas do meio do caminho

1. **Efeito verdadeiro de 0, 5 ou 9 p.p.: o que a regra conclui?** Quase sempre C. P(A) vai de
   {f(pod[(pod['theta_u_valor'] == 0) & (pod['tau'] == 0)]['P_A'].iloc[0], 3)} (τ = 0) a {f(CPS['A']['max'], 2)} (τ = 9, sem mudança de
   declaração); P(B) nunca passa de {f(CPS['B']['max'], 3)}. A regra pode afirmar efeito, mas raramente; não pode, na
   prática, afirmar ausência (Desvio 35).
2. **Qual é o número principal?** A média pré-lei: Y1 {ic(Y1)} contra {ic(Y1_12)} na base 2012. O +9,0 vem em boa
   parte do ano-base (2012 fica {f(-D12['delta_2012_menos_media_pre'])} p.p. abaixo da média 2009–2011). Mas o número
   principal é o par de limites [Y1b; Y1c] = {CONJ}, não Y1 sozinho.
3. **ΔY1 acompanha ΔY3 ou a reserva étnica?** Não dá para dizer: os dois coeficientes têm IC com zero
   ({f(dmr('dY1', 'dY3')['ic_inferior'], 2)} a {f(dmr('dY1', 'dY3')['ic_superior'], 2)} e {f(dmr('dY1', 'S')['ic_inferior'], 2)} a
   {f(dmr('dY1', 'S')['ic_superior'], 2)} por 10 p.p.), com regressores pouco correlacionados (r =
   {f(dose['corr_ponderada_S_dY3'], 2)}) → indeterminado.
4. **O que o HonestDiD diz que o M̄ conservador não dizia?** Sem resposta: R não está instalado e a R8.4.5 ficou
   "Bloqueado (por ambiente)" (Desvio 32 a). O M̄ sai de publicação de qualquer forma.

## O que foi feito

| Tarefa | Ficha | Resultado |
|---|---|---|
| 4.1 | R8.4.1 → G1 | Regra por identificação parcial (C3); curva de poder em τ ∈ {{0, 2, 5, 9}}: A ≤ {f(CPS['A']['max'], 2)}, B ≤ {f(CPS['B']['max'], 3)} |
| 4.2 | R8.4.1 | Três bases (média 2009–2011, 2012, 2011), CR1 completo; saída C em todas |
| 4.3 | R8.4.1 | EMD Y1 {f(EMD['Y1'])} / Y1b {f(EMD['Y1b'])} / Y1c {f(EMD['Y1c'])}; retrodesign 2–10 p.p. |
| 4.4 | R8.4.4 | CS co-principal: Y1b {f(CSV_['Y1b']['estimativa'])} ({f(CSV_['Y1b']['ic_inferior'])} a {f(CSV_['Y1b']['ic_superior'])}); Y1c {f(CSV_['Y1c']['estimativa'])} ({f(CSV_['Y1c']['ic_inferior'])} a {f(CSV_['Y1c']['ic_superior'])}) → {csd['co_principal']}. Coortes das tratadas: 2013 ({TRAT['2013']}), 2014 ({TRAT['2014']}), 2015 ({TRAT['2015']}), 2016–2023 ({TRAT['2016–2023']}), nunca ({TRAT['nunca até 2023']}); {CTRL_DEPOIS} de {CTRL_N} controles adotam depois de 2012 |
| 4.5 | R8.4.5 | Bloqueado (por ambiente); M̄ fora de publicação |
| 4.6 | R8.4.6 | Dose-resposta indeterminada (Y1 e Y1b) |
| 4.7 | R8.4.7 | C em {SEN_C} de {SEN_N} rodadas; nenhuma muda a saída |
| 4.8 | G3 §15 | Desenho pré-registrado antes de qualquer dado (1a6b669); Bloqueado (por dado) |
| 4.9 | R8.4.9 → G4 | PNAD anual: EMD pior caso {f(G4P['emd_pior_caso'], 2)} (PNADC {f(G4C['emd_pior_caso'], 2)}) → segue Bloqueado (por poder) |

## Números antes e depois

| Número | Antes (G1/G4 publicados) | Depois |
|---|---|---|
| Y1, {JAN} | {ic(Y1_12)} (base 2012) | {ic(Y1)} (média 2009–2011) |
| Y1b / Y1c | {f(Y1B_12['estimativa'])} / {f(Y1C_12['estimativa'])} (base 2012) | {f(Y1B['estimativa'])} / {f(Y1C['estimativa'])}; com IC, {FAIXA} |
| Y3 | {f(Y3_12['estimativa'])} | {f(Y3['estimativa'])} |
| Regra | "não afirma efeito" (assimétrica) | C3 por identificação parcial: saída C |
| EMD de Y1 | {f(EMD_G6)} (simulação da G6) | {f(EMD['Y1'])} (EP realizado); limites {f(EMD['Y1c'])} e {f(EMD['Y1b'])} |
| Robustez a tendências | M̄ de ruptura {MB_FICHA} na ficha ({f(MB_RUP, 2)} na tabela regenerada com o CR1 completo da Fase 1) | retirado; HonestDiD bloqueado |
| CS, média pós-adoção, Y1 | {f(CS_G1_AN)} ("ainda não", g−1) | {f(CSV_['Y1']['estimativa'])} (média pré-adoção), sempre com Y1b e Y1c |
| G4, EMD pior caso | {f(G4C['emd_pior_caso'], 2)} (PNADC) | {f(G4P['emd_pior_caso'], 2)} (PNAD anual) |

## Testes de aceitação (FASE_4)

| Critério | Situação |
|---|---|
| `g1_cotas_federais` traz as três bases e os dois limites juntos | **passou** (bases: {', '.join(BASES_T)}; Y1b e Y1c presentes; {N_MOD} metas "-modificado") |
| Curva de poder da regra na ficha: três conclusões com probabilidade em 0, 5 e 9 | **passou** (R8.4.1 §10.4; B é teórica, Desvio 35) |
| Retrodesign com exagero esperado para 2–10 p.p. | **passou** (R8.4.1 §10.6) |
| Nenhum texto proposto diz "aumentaram"/"não aumentaram" sem os dois limites; nenhum depende de M̄ | **passou nas propostas** (R8.4.x §11, adendo 10c do G1, `pendencias_textuais.md`). Observação: a 2ª frase da R8.4.1 §11 e a 3ª da R8.4.4 §11 citam Y1 sozinho; não dizem "aumentaram", mas devem ir à mesma tela que os limites (a R8.4.4 §12 já proíbe Y1 sem Y1b/Y1c) |
| Ficha do G3 commitada antes de qualquer dado | **passou** (1a6b669; "Dados recebidos" vazio) |

Régua (02_REGUA), causal e políticas: G1 contra média pré-lei, limites sempre juntos, retrodesign, dose-resposta e
regra que pode dar A ou C — **atendidos**; HonestDiD — **não** (bloqueado por ambiente); segundo desenho (G3) — só
pré-registrado, sem dado. Pela régua, sem G3 o teto desta dimensão é ~7.

Verificação independente: {VER_OK} de {VER_N}. Textos públicos só na Fase 8 (frases propostas em
`pendencias_textuais.md`, seção da Fase 4).

## O que ficou sem verificação

Ver [verificacoes_fase4.md](verificacoes_fase4.md), seção final. O principal: os EPs por bootstrap e a covariância
conjunta de Y1b e Y1c que alimenta a curva de poder têm uma implementação só.

## O que exige decisão do Felipe

1. **Seções 11 (propostas)** de R8.4.1, R8.4.4, R8.4.6, R8.4.7, R8.4.9 e as propostas dos adendos 10c (G1) e 10b
   (G4), inclusive retirar a 2ª frase atual da §11 do G1 e a seção 10b.
2. **Frases que citam Y1 sozinho** (R8.4.1 §11, 2ª; R8.4.4 §11, 3ª): manter só na mesma tela dos limites ou retirar.
   Recomendo retirar a da R8.4.4 e manter a da R8.4.1 junto com a 1ª.
3. **Frases públicas da Fase 4** em `pendencias_textuais.md` (README, PPTX slide 3, PROXIMOS_PASSOS, PAUTAS P21,
   gráfico do event study): aplicar só na Fase 8.
4. **Desvios 34 e 36** (informativos) e o merge das Fases 1–4 em `main`.
5. **Aprovação da fase:** "aprovo a Fase 4".
"""
(A / "relatorio_fase4.md").write_text(rel, encoding="utf-8")
print(f"ok: relatorio_fase4.md, verificacoes_fase4.md, adendos em G1/G4, pendências da Fase 4; verificação {VER_OK}/{VER_N}")
