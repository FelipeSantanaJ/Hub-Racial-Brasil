"""Rumo ao 8, Fase 8 (tarefa 8.4): nenhum texto público contém frase proibida.

Regras em tests/frases_proibidas.toml; motor em src/auditoria/r8_f8_lint.py.
"""

from pathlib import Path

import pytest

from src.auditoria import r8_f8_lint as lint


@pytest.fixture(scope="module")
def cfg():
    return lint.carregar_regras()


def _md(tmp_path: Path, texto: str) -> Path:
    p = tmp_path / "x.md"
    p.write_text(texto, encoding="utf-8")
    return p


def _ids(tmp_path, cfg, texto):
    return [o.regra for o in lint.lint_md(_md(tmp_path, texto), cfg, tmp_path)]


# --- o lint detecta o que deve (sem isso, "zero ocorrências" não prova nada) ---

@pytest.mark.parametrize(
    "frase, regra",
    [
        ("O hiato caiu em degrau depois da pandemia.", "degrau_2022"),
        ("A queda foi um degrau de 2022.", "degrau_2022"),
        ("O G1 estima +9,0 p.p. de efeito.", "g1_mais9_sem_limites"),
        ("Cerca de 78% do hiato é explicado pelas características.", "explicado_78"),
        ("A comparação do I1 foi validada pelo Censo.", "i1_validado"),
        ("O hiato é explicado pela escolaridade.", "explicado_por_escolaridade"),
        ("A diferença se deve, devido à escolaridade, ao nível.", "explicado_por_escolaridade"),
        ("O resíduo representa discriminação no mercado.", "residuo_discriminacao"),
        ("As cotas aumentaram a participação de negros.", "cotas_sem_dois_limites"),
        ("A Lei de Cotas não tem efeito afirmável.", "cotas_sem_dois_limites"),
        ("6,1 p.p. das pessoas ocupadas mudaram de branca para negra.", "troca_como_deslocamento"),
        ("Muita gente mudou de raça entre 2012 e 2019.", "troca_como_deslocamento"),
        ("O Censo 2022 confirma o hiato da PNADC.", "i1_confirma"),
        ("O hiato bruto caiu em 2022.", "caiu_em_2022"),
        ("A parte não associada é frágil a omitidas.", "fragil_a_omitidas"),
        ("Negra e Indígena desistem de procurar emprego.", "desalento_desistem"),
        # Revisão independente de 22/12/2026, achado 3: frases reais de docs/ANALISE_FASE1.md que passavam no lint.
        ("Só ~7% (6,96% em 2026 T2, com Amarela no total desde a Onda 1) da desigualdade TOTAL vem de diferença "
         "entre raças.", "theil_so_pct"),
        ("A parte não associada é 0,094 log-pontos e **não é robusta** a variáveis omitidas.", "fragil_a_omitidas"),
        ("Idade sozinha quase não muda nada. Escolaridade explica mais da metade do hiato.", "mediadora_explica"),
        ("A ocupação sozinha explica quase tanto quanto idade e escolaridade juntas.", "mediadora_explica"),
        # revisão 3 de 22/12/2026, achado 5: advérbio e quebra de linha indentada entre sujeito e verbo; título
        ("- item: ocupação sozinha já\n  explica 32,5% do hiato.", "mediadora_explica"),
        ("# Plano\n\n### 1.4 Decomposição do hiato: ocupação explica, ou é cor da pele?\n\nTexto.", "mediadora_explica"),
        # revisão 4 de 22/12/2026, melhoria 4: frases reais dos achados 1–3 (versões de 12/10 e 13/10)
        ("## Primeira identificação causal: Leis de Cotas como variação exógena", "identificacao_causal"),
        ("O Centro-Oeste mostrou o efeito mais forte e mais bem-identificado de toda a análise.", "efeito_superlativo"),
        ("Centro-Oeste como região INTEIRA (que contém o DF) mostrou efeito de +5,6%, p=0,030, com folga.",
         "p_nominal_sem_ajuste"),
        ("**Tendências paralelas: sustentadas nos dois pares** (p=0,42 e p=0,86).", "paralelas_sustentadas"),
        ("Coeficiente não significativo — pré-requisito do desenho não é violado.", "paralelas_sustentadas"),
        ('## 11. Afirmações permitidas\n\n- "Se o hiato continuasse caindo no ritmo médio de 2012 a 2026 (0,8 ponto por '
         'ano), chegaria a zero por volta de 2110 — mas desde 2022 ele não cai."', "data_zero_sem_intervalo"),
        # revisão 5 (22/12/2026), A11: regras genéricas — um caso real ou plausível de cada
        ("O efeito da escolaridade sobre o hiato é de 22%.", "efeito_sem_desenho"),
        ("Pessoas negras ganham menos por causa da raça.", "efeito_sem_desenho"),
        ("A parte não explicada do hiato é de 16%.", "parte_explicada"),
        ("Legenda: Explicada (composição) e Não-explicada (retorno).", "parte_explicada"),
        ("Pessoas negras ganham 60% do que ganham pessoas brancas.", "renda_sem_populacao"),
        ("Desde 2012 a população ficou mais negra.", "populacao_mudou_de_cor"),
        ("O resíduo pequeno mostra que não há discriminação.", "residuo_prova_ausencia"),
        ("A Lei de Cotas aumentou a presença negra nas federais.", "cotas_causal"),
        ("A série tem uma mudança de patamar em 2021T2.", "data_quebra_sem_ic"),
        ("O Censo 2022 e a PNADC batem no hiato nacional, o que valida a PNADC.", "censo_pnad_validacao"),
        ("Há 95% de probabilidade de a queda estar entre 2,7 e 14,5 p.p.", "ic_como_probabilidade"),
        ("A mudança não foi significativa, portanto não há mudança no hiato.", "ausencia_de_evidencia"),
        ("Entre 2012 e 2020 o hiato ficou estável.", "estavel_por_nao_deteccao"),
        ("Razão estável desde 2012.", "estavel_por_nao_deteccao"),
        ("Com os controles, sobra o hiato verdadeiro de 16%.", "condicional_como_total"),
    ],
)
def test_detecta(tmp_path, cfg, frase, regra):
    assert regra in _ids(tmp_path, cfg, frase)


@pytest.mark.parametrize(
    "frase",
    [
        "O hiato caiu ao longo de 2021, numa rampa de cerca de um ano.",
        'Nunca diga "explicado pela escolaridade".',
        "O resíduo não é medida de discriminação nem de sua ausência.",
        "Contra a média de 2009–2011 (base), entre −3 e +15 p.p.; +9,0 vinha do ano-base 2012.",
        "Cotas: não é possível afirmar que aumentaram nem que não aumentaram.",
        "O I1 foi refutado pelo critério; não foi validado.",
        "Frase histórica: em degrau em 2022. <!-- lint-ok: registro histórico do CHANGELOG -->",
        "## 12. Afirmações proibidas\n\n- O hiato caiu em degrau em 2022.",
        # revisão 4: as formas corrigidas passam
        "Hiato de renda no Centro-Oeste: +6,0%, p nominal 0,018 e p ajustado (BH) 0,191.",
        "Centro-Oeste: DiD de +6,0%, p=0,018, p_BH=0,191.",
        "Tendências pré-lei não rejeitadas (p=0,42 e p=0,86), com teste de pouco poder.",
        "Chegaria a zero por volta de 2110 (entre 2079 e 2231), só sob a premissa P-a.",
        "Esta é a primeira tentativa de identificação causal do projeto, que ficou exploratória.",
        "O RDD da literatura mede o efeito causal das cotas com nota de vestibular.",
        # revisão 5, A11: formas válidas que as regras genéricas não podem bloquear
        "Quem nasceu depois de 1990 tem efeito de coorte menor (Deaton–Paxson).",
        "Descritivo; nunca como efeito da região.",
        "A parte não associada às características observáveis (antes chamada \"não explicada\") é de 16%.",
        "Entre quem trabalha e tem renda, pessoas negras ganham 60% do que ganham pessoas brancas.",
        "Mais pessoas se declaram pretas: a cor declarada mudou; a população ficou mais negra na declaração.",
        "Não é possível afirmar que a lei aumentou nem que não aumentou a presença negra.",
        "A Lei 12.711 aumentou o ingresso de estudantes negros nas federais?",
        "Mudança de patamar com data mais provável em 2021T2 (IC de 2016T1 a 2021T4).",
        "Pelo critério fixado antes, a validação Censo × PNADC falhou nas UFs.",
        "No Brasil, Censo e PNADC: sem diferença detectada (menor diferença detectável ≈ 6,5 p.p.).",
        "O IC de 95% cobre o valor verdadeiro em 95% das amostras repetidas.",
        "Antes e depois de 2021 não há tendência detectada: o dado não detectaria mudanças menores que ~1 p.p. por ano.",
        "É estável desde 2012 (0,101 → 0,094; mudança não distinguível de zero).",
        "Δ hiato líquido de impostos −1,18 p.p.",
    ],
)
def test_nao_acusa_mencao_ou_forma_permitida(tmp_path, cfg, frase):
    assert _ids(tmp_path, cfg, frase) == []


def test_aspas_nao_isentam_em_afirmacoes_permitidas(tmp_path, cfg):
    texto = '## 11. Afirmações permitidas\n\n- "A queda veio de um degrau em 2022."'
    assert "degrau_2022" in _ids(tmp_path, cfg, texto)
    texto = '## 11. Afirmações permitidas\n\n- "Associado à escolaridade." (nunca "explicado pela escolaridade")'
    assert _ids(tmp_path, cfg, texto) == []


def test_bloco_isento(tmp_path, cfg):
    ok = "<!-- lint-ok-inicio: leitura histórica -->\n| degrau 2022 |\n\nem degrau em 2022\n<!-- lint-ok-fim -->\n"
    assert _ids(tmp_path, cfg, ok) == []
    assert _ids(tmp_path, cfg, ok + "\nO hiato caiu em degrau em 2022.") == ["degrau_2022"]
    assert "lint_ok_bloco_invalido" in _ids(tmp_path, cfg, "<!-- lint-ok-inicio: x -->\nem degrau em 2022")


def test_lint_ok_exige_motivo(tmp_path, cfg):
    assert "lint_ok_sem_motivo" in _ids(tmp_path, cfg, "texto <!-- lint-ok: -->")


# --- o teste de aceite da Fase 8 ---

def test_textos_publicos_sem_frases_proibidas():
    oc = lint.rodar()
    assert not oc, f"{len(oc)} frase(s) proibida(s):\n" + "\n".join(map(str, oc[:80]))
