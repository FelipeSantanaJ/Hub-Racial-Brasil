"""Roteiro mestre de reprodução (Desvio 83; achado C1 da R2.3): ordem, comandos e flags de tudo o que gera um número
publicado — ingestão, tabelas, gráficos, decks, auditorias do Rumo ao 8, Fase R e Roteiro 2.

Uso:
    python -m src.reproduzir                       # lista o plano (não roda nada)
    python -m src.reproduzir --executar            # roda tudo, em ordem; para no primeiro erro (código de saída ≠ 0)
    python -m src.reproduzir --executar --etapas 3 4   # só as etapas indicadas

As etapas 1 e 2 baixam dados (FTP do IBGE e outras fontes públicas; ~15 GB). As etapas 3 a 8 leem `data/raw` e
`data/processed`; alguns passos de auditoria também baixam dados externos (ver a docstring de cada script).
A ordem é a das fases em que cada passo foi rodado. **NÃO VERIFICADO de ponta a ponta**: a reprodução limpa da Fase R
(faseR_f2) cobriu só a extração de 2026T1–T2 e as tabelas de `agregacoes_pnadc`. O teste `tests/test_reproduzir.py`
garante que todo script de `src/ingestion`, `src/processing` e `src/auditoria` está aqui, ou classificado como
biblioteca ou ferramenta manual (com o motivo).

Requisitos fora do `requirements.lock` (marcados em cada passo):
  - 7-Zip (`7z`/`7za` no PATH, `HUB_7Z`, ou a pasta padrão do Windows): RAIS (`faseR_f3_rais agregar`).
  - venv separado com pyreaddbc (Desvio 39): `datasus_f5`, `datasus_f6`. Caminho em `HUB_VENV_DATASUS` ou, sem ela,
    `~/.venvs/r8_datasus`; o interpretador é `Scripts/python.exe` no Windows e `bin/python` nos outros sistemas.
  - `curl` do sistema: `inep_f5`.
  - `requirements-reimpl.txt` (Polars) num venv separado: reimplementação independente R8.1.6 (ferramenta manual).
"""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Passo:
    modulo: str                       # pacote.módulo (relativo a src)
    args: tuple[str, ...] = ()
    requer: tuple[str, ...] = ()      # requisitos fora do lock: "7z", "venv_datasus", "curl"
    nota: str = ""
    sem_m: bool = False               # roda como arquivo (python -I -X utf8 src/...py <raiz>), não com -m


@dataclass(frozen=True)
class Etapa:
    numero: int
    nome: str
    passos: tuple[Passo, ...] = field(default_factory=tuple)


P = Passo
ETAPAS: tuple[Etapa, ...] = (
    Etapa(1, "Microdados PNAD Contínua (FTP do IBGE)", (
        P("ingestion.extrator_pnadc", (), (), "trimestral 2012T1–2026T2 (teto da série; --ate muda)"),
        P("ingestion.extrator_pnadc_visita_anual", (), (), "anual, Visita 1"),
        P("ingestion.pnadc_visita1_v1", (), (), "extração v1 derivada da v2 (mesmos bytes; r25 A3)"),
        P("ingestion.extrator_pnadc_visita_anual", ("--visita", "5", "--anos", "2020", "2021"), ()),
        P("ingestion.pnadc_visita1_replicados", ("--anos", "2019", "2024"), ()),
        P("ingestion.extrator_pnadc_f5", ("--modulo", "trimestre2"), (), "Fase 5"),
        P("ingestion.extrator_pnadc_f5", ("--modulo", "visita5"), (), "Fase 5"),
        P("ingestion.pnad_anual", (), (), "PNAD anual 2002–2015 (T)"),
        P("ingestion.pnad2014_mobilidade", (), ()),
        P("ingestion.baixar_deflator", (), (), "mantém o deflator versionado (base 2026T2); --atualizar rebaseia tudo"),
        P("ingestion.linhas_pobreza_ppc", (), ()),
        P("ingestion.manifest", ("verificar",), (), "confere data/raw contra o MANIFEST (código ≠ 0 se divergir)"),
    )),
    Etapa(2, "Fontes externas (Censo 2022, INEP, SAEB, DATASUS)", (
        P("ingestion.insumos_externos", ("baixar",), ("curl",),
          "Censo 2022, POF, PNS, INEP, SIDRA: registro insumos_externos.csv, confere SHA-256 (r25 A3/A4)"),
        P("ingestion.censo_2022", (), ()),
        P("ingestion.censo_superior_painel", (), ()),
        P("ingestion.externos_educacao", (), ()),
        P("ingestion.inep_f5", (), ("curl",)),
        P("ingestion.datasus_f5", (), ("venv_datasus",), "Desvio 39: venv separado", sem_m=True),
        P("ingestion.datasus_f6", (), ("venv_datasus",), "reextrai dos .dbc da Fase 5 (confere SHA-256)", sem_m=True),
    )),
    Etapa(3, "Tabelas PNAD Contínua (data/processed)", (
        P("processing.agregacoes_pnadc", (), (), "~1h30"),
        P("processing.analise_causal_cotas", (), ()),
        P("processing.agregacoes_habitacao", (), ()),
        P("processing.checagem_robustez_hiato", (), ()),
        P("processing.tabela_crescimento", (), ()),
    )),
    Etapa(4, "Blocos das Ondas 1–6", (
        P("processing.sensibilidade_populacao", (), (), "Onda 1: S e F"),
        P("processing.bloco_t", (), (), "Onda 1: T"),
        P("processing.bloco_a", (), (), "Onda 1: A"),
        P("processing.bloco_s", (), (), "Onda 1: S0.3, S1.3–S1.5"),
        P("processing.bloco_b", (), (), "Onda 2: B"),
        P("processing.bloco_c", (), (), "Onda 2: C"),
        P("processing.bloco_d", (), (), "Onda 3: D"),
        P("processing.bloco_d_estrutura", (), (), "Onda 3: D3–D6"),
        P("auditoria.d3_permutacoes", (), (), "Desvio 88: valor aleatório da D3.2 com 200 permutações (sensibilidade)"),
        P("processing.bloco_eh", (), (), "Onda 4: E, H"),
        P("processing.bloco_eh_externos", (), (), "Onda 4: INEP, SAEB, POF"),
        P("auditoria.e6_cine_verif", (), (), "Desvio 87: % negra em Medicina (CINE 0912) do E6 em SQL"),
        P("processing.bloco_g", (), (), "Onda 5: G (Censo da Educação Superior)"),
        P("processing.bloco_integracao", (), (), "Onda 6: Censo 2022, I, H4"),
    )),
    # Ordem corrigida em 23/12/2026 (revisão 5, item 7; docs/REPRODUCAO_GRAFO.md): antes, os gráficos rodavam antes
    # dos arquivos que leem (precisao_graficos.parquet, r8_quebra_formas.csv, r8_f4_g1_contrastes.csv) e usavam a
    # versão versionada. Agora: insumos das figuras → registro dos domínios → precisao_graficos → gráficos ('aplicar').
    Etapa(5, "Gráficos e decks", (
        P("auditoria.r8_quebra", (), (), "R8.1.3; antes dos gráficos: graficos_onda2 lê r8_quebra_formas.csv"),
        P("auditoria.r8_f4_g1", (), (), "R8.4.1; antes dos gráficos: graficos_onda5 lê r8_f4_g1_contrastes.csv"),
        P("processing.graficos_fase1", ("--modo", "registro"), (), "anota os domínios; imagens em pasta temporária"),
        P("processing.graficos_arvore", ("--modo", "registro"), ()),
        P("processing.graficos_aprofundamentos", ("--modo", "registro"), ()),
        P("processing.precisao_graficos", (), (), "lê o registro; gera precisao_graficos.parquet e verificacoes_fase8.md"),
        P("processing.precisao_graficos", ("--so-t3",), (),
          "T3 e A3 (a rodada completa só grava T1/T2; sem este passo o JSON de testes perde T3/A3; achado de 23/12)"),
        P("processing.graficos_fase1"), P("processing.graficos_arvore"), P("processing.graficos_extremos"),
        P("processing.graficos_aprofundamentos"), P("processing.graficos_causal_cotas"),
        P("processing.graficos_onda1"), P("processing.graficos_onda2"), P("processing.graficos_onda3"),
        P("processing.graficos_onda4"), P("processing.graficos_onda5"), P("processing.graficos_onda6"),
        P("processing.apresentacao_arvore", (), (), "docs/Datahub_Racial_Brasil_ARVORE.pptx"),
        P("processing.apresentacao_final", ("--publicar",), (), "deck publicado docs/Datahub_Racial_Brasil_Fase1.pptx"),
    )),
    Etapa(6, "Auditoria do Rumo ao 8 (Fases 1–6)", (
        P("auditoria.r8_registro", (), (), "R8.1.4 (o R8.1.3, r8_quebra, roda na etapa 5)"),
        P("auditoria.r8_replicados", ("extrair", "2012", "1", "2019", "4", "2025", "2", "2026", "2"), (),
          "V1028001–200 → pesos_replicados; 2025T2 é da EF1 e da Fase R (r25 A5)"),
        P("auditoria.r8_replicados", ("comparar", "2012", "1", "2019", "4", "2026", "2"), ()),
        P("auditoria.r8_f2_series", ("tudo",), ()), P("auditoria.r8_f2_renda", ("tudo",), ()),
        P("auditoria.r8_f2_painel", ("tudo",), ()), P("auditoria.r8_f2_indigena", ("tudo",), ()),
        P("auditoria.r8_f2_comp", (), ()), P("auditoria.r8_f2_v4033", (), ()),
        P("auditoria.r8_f2_c1", (), (), "C1: faixa e cenários da manchete"),
        P("auditoria.r8_f211_regime", ("tudo",), ()), P("auditoria.r8_f211_verif", (), ()),
        P("auditoria.r8_f2_verif", (), ()), P("auditoria.r8_f2_relatorio"),
        P("auditoria.r8_f3_supressao_inventario"),
        P("auditoria.r8_f3_ppml", (), ()), P("auditoria.r8_f3_pretrat", (), ()),
        P("auditoria.r8_f3_d44", (), ()), P("auditoria.r8_f3_h42", (), ()),
        P("auditoria.r8_f3_i1", (), ()), P("auditoria.r8_f3_pof", ("--correspondencia",), ()),
        P("auditoria.r8_f3_pof", (), ()), P("auditoria.r8_f3_saeb", (), ()),
        P("auditoria.r8_f3_icc_inse", (), ()),
        P("auditoria.r8_f3_verif", (), ()), P("auditoria.r8_f3_relatorio"),
        P("auditoria.r8_f4_cs"), P("auditoria.r8_f4_dose"), P("auditoria.r8_f4_g4"),  # r8_f4_g1 roda na etapa 5
        P("auditoria.r8_f4_verif"), P("auditoria.r8_f4_relatorio"),
        P("auditoria.r8_f5_qualidade_raca", (), ()), P("auditoria.r8_f5_tabnet", (), ()),
        *(P(f"auditoria.r8_f5_{e}", (), ()) for e in ("ef1", "ef1_verif", "ef2", "ef2_verif", "ef3",
                                                                  "ef3_verif", "ef4", "ef4_verif", "ef43", "ef43_verif",
                                                                  "ef5", "ef5_verif", "ef6", "ef6_verif", "ef7",
                                                                  "ef7_verif", "ef8", "ef8_verif")),
        P("auditoria.r8_f5_fichas"), P("auditoria.r8_f5_relatorio"),
        P("auditoria.r8_f6_qualidade", (), ("venv_datasus",)), P("auditoria.r8_f6_qualidade_verif"),
        *(P(f"auditoria.r8_f6_{e}") for e in ("hb0", "hb0_verif", "hb1", "hb1_verif", "hb2", "hb2_verif", "hb3",
                                              "hb3_verif", "sa1", "sa1_verif", "sa2", "sa2_verif", "sa3", "sa3_verif",
                                              "vi1", "vi1_verif", "vi2", "vi2_verif")),
        P("auditoria.r8_f6_fichas"), P("auditoria.r8_f6_relatorio"),
    )),
    Etapa(7, "Fase 8 (publicação) e registros", (
        P("auditoria.r8_f8_c5_t4", ("--classificar",)), P("auditoria.r8_f8_c5_t4"),
        P("auditoria.r8_f8_c5_t3", (), (), "", sem_m=True),
        P("auditoria.r8_f8_status"), P("auditoria.readme_fase6"), P("auditoria.r8_f8_decisoes"), P("auditoria.r8_f8_changelog"),
        P("auditoria.checagem_parquets"), P("auditoria.inventario_parquets"),
    )),
    Etapa(8, "Fase R e Roteiro 2", (
        P("auditoria.faseR_replicados", (), ()), P("auditoria.faseR_replicados", ("--relatorio",)),
        P("auditoria.faseR_d1_shapley", (), (), "~40 min"),
        P("auditoria.faseR_d1_shapley", ("--domestico-dividido",), (), "~40 min"),
        P("auditoria.faseR_g1_boot"), P("auditoria.faseR_passo3b"),
        P("auditoria.faseR_f1_tendencia", (), ()), P("auditoria.faseR_f1_c1", (), ()),
        P("auditoria.faseR_f1_ef42", (), ()), P("auditoria.faseR_f1_deflator", (), ()),
        P("auditoria.faseR_f1_relatorio"),
        P("auditoria.faseR_f2_reproducao", ("--relatorio",), (), "a comparação exige um clone limpo (ferramenta)"),
        P("auditoria.faseR_f3_rais", ("baixar", "2019", "2022"), ()),
        P("ingestion.manifest", ("rais",), (), "seção da RAIS no MANIFEST, dos _fonte.json do download"),
        P("auditoria.faseR_f3_rais", ("agregar", "2019", "2022"), ("7z",)),
        P("auditoria.faseR_f3_rais", ("pnadc",), ()), P("auditoria.faseR_f3_rais", ("resultado",)),
        P("auditoria.faseR_f4_benchmark", (), (), "grava também faseR_f4_benchmark_entrada.csv"),
        P("auditoria.faseR_f4_honestdid"), P("auditoria.faseR_f4_honestdid", ("--relatorio",)),
        P("auditoria.faseR2_r21_quebra", (), ()), P("auditoria.faseR2_r21_quebra", ("--relatorio",)),
        P("auditoria.faseR2_r22_flci"), P("auditoria.faseR2_r22_flci", ("--relatorio",)),
        P("auditoria.faseR2_d80_data"), P("auditoria.faseR2_d80_data", ("--relatorio",)),
        P("auditoria.faseR2_r24_recalculo"),
        P("auditoria.t10_estratos_upa_unica", (), (), "T10 da revisão de 17/12: estratos de UPA única no Rao–Wu"),
        P("auditoria.indice_desvios", (), (), "T8 da revisão de 17/12: índice de desvios (docs/DESVIOS.md)"),
        P("auditoria.b5_t3_desenho", (), (), "T3 da revisão de 17/12: erro de desenho da B5 (antes dos números do README)"),
        P("auditoria.revisao6_f2_mudancas", (), (), "revisão 6, Fase 2 (M1): IC da mudança do hiato da T1, 2012→2025 "
          "(docs/auditoria/revisao6_f2_mudancas.csv; citado no README)"),
        P("auditoria.revisao6_f2_m10_replicados", (), (), "revisão 6, Fase 2 (m10): EP da D1 (E0, E8) por pesos "
          "replicados em 2026T2 (~15 min)"),
        P("auditoria.revisao6_f2_m11_m12", (), (), "revisão 6, Fase 2 (m11, m12): gl de Welch × gl do desenho e "
          "universo da variância"),
        P("auditoria.revisao6_f2_asteriscos", (), (), "revisão 6, Fase 2 (m1): asteriscos com p nominal × FDR por "
          "imagem (não grava imagem)"),
        P("auditoria.faseR_numeros_readme", (), (), "imprime os números do README (conferidos por teste)"),
        P("auditoria.numeros_cotas", (), (), "revisão 4: confere os números do ANALISE_CAUSAL_COTAS nas tabelas de DiD"),
        P("auditoria.inventario_docs", (), (), "revisão 4: inventário dos docs citados (docs/INVENTARIO_DOCS.md; usa o git)"),
        P("auditoria.proveniencia_readme", (), (), "revisão 5: relatório de proveniência dos números do README "
          "(docs/PROVENIENCIA_README.md); --mutacao recalcula os testados (~4 min)"),
        P("auditoria.grafo_dependencias", (), (), "revisão 5: grafo de dependências e cobertura da reprodução "
          "(docs/REPRODUCAO_GRAFO.md)"),
        P("auditoria.roteiros_revisao", (), (), "revisão 5, item 15: roteiros do revisor independente e de outra "
          "máquina (docs/ROTEIRO_REVISOR.md, docs/ROTEIRO_OUTRA_MAQUINA.md)"),
        P("auditoria.revisao5_validacao", (), (), "revisão 5, item 8: cálculo independente (sem src, sem DuckDB)",
          sem_m=True),
        P("auditoria.revisao5_comparar", (), (), "revisão 5, item 8: compara com o Hub (docs/auditoria/revisao5_item8.md)"),
        P("auditoria.revisao5_faseC_g1", (), (), "revisão 5, Fase C: G1 refeito dos zips do INEP (sem src; ~10 min)",
          sem_m=True),
        P("auditoria.revisao5_faseC_g1", ("--diag-y2",), (), "revisão 5, Fase C: diagnóstico da divergência do Y2",
          sem_m=True),
        P("auditoria.revisao5_faseC_ef7", (), ("curl",), "revisão 5, Fase C: EF7 refeita dos zips da PNAD (opção A; "
          "baixar antes os 8 zips, o dicionário e os deflatores para data/raw/faseC_pnadc)", sem_m=True),
        P("auditoria.revisao5_faseC_comparar", (), (), "revisão 5, Fase C: compara com o Hub "
          "(docs/auditoria/revisao5_faseC.md)"),
        P("auditoria.fase6_f3_dbc", (), ("venv_datasus",), "fase 6, F3, bloco 1: confere SHA-256 e descomprime os "
          ".dbc (só pyreaddbc)", sem_m=True),
        P("auditoria.fase6_f3_datasus", (), (), "fase 6, F3, bloco 1: segundo cálculo (DBF próprio, SIDRA 9606 pela "
          "API; sem src)", sem_m=True),
        P("auditoria.fase6_f3_censo", (), (), "fase 6, F3, bloco 2: segundo cálculo do Censo 2022 (HB0, HB2, VI2 "
          "por escolaridade; zips de microdados e agregados Parte 2; sem src)", sem_m=True),
        P("auditoria.fase6_f3_pns", (), (), "fase 6, F3, bloco 4: segundo cálculo da SA3 (PNS 2019; posições do "
          "input .sas, linearização própria; sem src)", sem_m=True),
        P("auditoria.fase6_f3_pof", (), (), "fase 6, F3, bloco 5: segundo cálculo da HB3 (POF 2017-18; posições do "
          "dicionário do IBGE, PPML e OLS próprios; sem src)", sem_m=True),
        P("auditoria.fase6_f3_visita1_baixar", (), ("curl",), "fase 6, F3, bloco 3: baixa os 8 zips da PNADC Visita 1 "
          "(~1,4 GiB) e grava nome, tamanho e SHA-256", sem_m=True),
        P("auditoria.fase6_f3_visita1", (), (), "fase 6, F3, bloco 3: segundo cálculo da HB0 (PNADC) e da HB1 (esgoto "
          "2025); sem src", sem_m=True),
        P("auditoria.fase6_f3_comparar", (), (), "fase 6, F3: compara com o Hub (docs/auditoria/fase6_f3.md)"),
    )),
    Etapa(9, "IR1 — PNADC × IRPF (topo corrigido)", (
        P("ingestion.receita_irpf", (), ("curl",), "planilhas de centis e Grandes Números, AC 2017–2024"),
        P("ingestion.receita_irpf", ("--parquet",), ()),
        P("ingestion.receita_painel_irpf", (), ("curl",), "painel do IRPF com raça/cor (S3; API pública do Power BI)"),
        P("ingestion.manifest", ("receita",), (), "seção do IRPF no MANIFEST, dos _fonte.json do download"),
        P("auditoria.ir1_f1_validacao", (), (), "F1: consistência dos centis e validação (i) da ficha IR1"),
        P("auditoria.ir1_f2_pnadc", (), (), "F2: renda anual da PNADC, validação (iii) e EMD"),
        P("auditoria.ir1_s3_f1", (), (), "S3: conferência do painel e composição racial do topo (Desvio IR1-6)"),
        P("auditoria.ir1_f3_bfm", (), (), "F3: correção BFM, validação (ii), hiato corrigido e Δ"),
        P("auditoria.ir1_t6_spe", (), (), "T6 da revisão de 17/12: onde está a diferença com a Fazenda (IR1 §15)"),
        P("auditoria.ir3_ir4_topo", (), (), "IR3/IR4: alíquota efetiva e capital × trabalho no hiato corrigido"),
        P("auditoria.ir2_reforma", (), (), "IR2: reforma do IRPF de 2026 por raça (alívio, imposto mínimo, hiato)"),
        P("auditoria.ir5_s3_f1", (), (), "IR5, S3: composição racial do topo por região no painel (Desvio IR5-2)"),
        P("auditoria.ir5_regioes", (), (), "IR5: correção do topo pelo IRPF por grande região (AC 2022–2024)"),
    )),
)

# Importados por outros módulos; não rodam sozinhos.
BIBLIOTECAS = {"auditoria.__init__", "auditoria.r8_f2_base", "processing.c5_graficos",
               "processing.legendas_outras",   # T7: lido pelo apresentacao_final
               "processing.legendas_ondas",   # legendas das ONDAS (19/12/2026): lido pelo apresentacao_final
               "processing.figuras_deck"}     # revisão 5 (A1): lista das 61 figuras com versão crua para o deck

# Rodam à mão, com argumento ou ambiente próprio; não geram tabela publicada sozinhos.
FERRAMENTAS = {
    "processing.apresentacao_fase1": "deck antigo, em outro formato; não sobrescreve o publicado",
    "auditoria.antes_depois": "compara com uma pasta de _legado (argumento)",
    "auditoria.revisao5_versoes": "revisão 5, item 9: compara versões publicadas pelas tags; precisa do histórico completo",
    "auditoria.revisao5_relatorio_final": "revisão 5, Fase F: relatório final; precisa do histórico completo",
    "auditoria.revisao6_amostra": "revisão 6, Fase B: sorteio dos 15 números do README (semente 20261224)",
    "auditoria.revisao6_pnadc": "revisão 6, Fase B: recálculo independente na PNADC (sem importar src)",
    "auditoria.revisao6_d1": "revisão 6, Fase B: recálculo independente da D1 (sem importar src)",
    "auditoria.revisao6_pof": "revisão 6, Fase B: recálculo independente na POF (zips do IBGE; sem importar src)",
    "auditoria.revisao6_rais": "revisão 6, Fase B: recálculo independente na RAIS (precisa do 7-Zip; sem importar src)",
    "auditoria.revisao6_sim": "revisão 6, Fase B: recálculo independente no SIM (venv do DATASUS; sem importar src)",
    "auditoria.revisao6_f3_zips": "revisão 6, M5: baixa de novo os 58 zips da PNADC (~13 GB), grava o SHA-256 e compara "
                                  "com o extrato; não gera tabela",
    "auditoria.proveniencia": "consulta a proveniência de um commit (argumento)",
    "auditoria.regenerar_tabela": "regenera uma tabela pelo nome (argumento)",
    "auditoria.validacao_cv": "validação pontual de CV de um trimestre (argumento)",
    "auditoria.r8_comparar": "compara a reimplementação Polars (pastas como argumento)",
    "auditoria.r8_reimpl": "reimplementação independente R8.1.6: venv separado com requirements-reimpl.txt",
    "auditoria.r8_ic_convencoes": "R8.1.6: venv da reimplementação; parquet antigo como argumento",
    "auditoria.r8_theil_defs": "R8.1.6: venv da reimplementação",
    "auditoria.r8_f8_d76_a6": "antes/depois do Desvio 76 (pasta com os parquets anteriores como argumento)",
    "auditoria.r8_f8_lint": "lint de frases proibidas; roda no pytest (tests/test_frases_proibidas.py)",
    "auditoria.r8_f3_regenera_supressao": "regeneração pontual da Fase 3; exige árvore limpa (regra 13); os blocos "
                                          "que ela chama já estão nas etapas 3 e 4 (r25 A6)",
    "auditoria.r8_f3_supressao_antes_depois": "registro da Fase 3: compara com _legado/pre_supressao_fase3, fora do "
                                              "git (r25 A6)",
    "auditoria.r8_f8_estado_atual": "registro da Fase 8: âncoras no README de então; o README foi revisto na R2.4 "
                                    "(r25 A6)",
    "auditoria.r8_f8_relatorio": "registro da Fase 8: rodar hoje reescreve commits e testes da fase; --pytest <arquivo> "
                                 "ou --rodar-pytest (r25 A6)",
}


def todos_os_scripts() -> set[str]:
    return {f"{p.parent.name}.{p.stem}" for d in ("ingestion", "processing", "auditoria")
            for p in (RAIZ / "src" / d).glob("*.py")}


def python_venv_datasus() -> Path:
    """Interpretador do venv do DATASUS (revisão 6, M6): `HUB_VENV_DATASUS` ou `~/.venvs/r8_datasus`, com a pasta
    de executáveis do sistema (`Scripts` no Windows, `bin` nos outros)."""
    base = Path(os.environ.get("HUB_VENV_DATASUS", Path.home() / ".venvs" / "r8_datasus")).expanduser()
    return base / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def comando(p: Passo) -> list[str]:
    if p.sem_m:
        alvo = str(Path("src") / (p.modulo.replace(".", "/") + ".py"))
        exe = str(python_venv_datasus()) if "venv_datasus" in p.requer else sys.executable
        return [exe, "-I", "-X", "utf8", alvo, str(RAIZ), *p.args]
    return [sys.executable, "-m", f"src.{p.modulo}", *p.args]


def plano(etapas=None) -> str:
    L = []
    for e in ETAPAS:
        if etapas and e.numero not in etapas:
            continue
        L.append(f"\n## Etapa {e.numero} — {e.nome}")
        for p in e.passos:
            req = f"  [{', '.join(p.requer)}]" if p.requer else ""
            nota = f"  # {p.nota}" if p.nota else ""
            L.append("  " + " ".join(["python"] + comando(p)[1:]) + req + nota)
    L.append("\nBibliotecas (não rodam sozinhas): " + ", ".join(sorted(BIBLIOTECAS)))
    L.append("Ferramentas manuais:\n" + "\n".join(f"  {k}: {v}" for k, v in sorted(FERRAMENTAS.items())))
    return "\n".join(L)


PASTAS_RASTRO = ("data/processed", "data/raw", "docs")
RASTRO = RAIZ / "docs" / "proveniencia" / "rastro_gravacoes.csv"


def foto(raiz: Path | None = None, pastas=PASTAS_RASTRO) -> dict[str, tuple[int, int]]:
    """caminho relativo → (mtime_ns, tamanho) de todo arquivo sob as pastas (para medir o que cada passo grava)."""
    raiz = RAIZ if raiz is None else raiz
    out = {}
    for d in pastas:
        for dirpath, _, arqs in os.walk(raiz / d):
            for a in arqs:
                f = Path(dirpath) / a
                try:
                    st = f.stat()
                except OSError:
                    continue
                out[f.relative_to(raiz).as_posix()] = (st.st_mtime_ns, st.st_size)
    return out


def diferenca(antes: dict, depois: dict) -> list[tuple[str, str]]:
    ev = [(a, "criado") for a in depois if a not in antes]
    ev += [(a, "alterado") for a in depois if a in antes and depois[a] != antes[a]]
    ev += [(a, "removido") for a in antes if a not in depois]
    return sorted(ev)


def executar(etapas=None, rastrear: bool = False, saida_rastro: Path = RASTRO) -> int:
    """Roda os passos em ordem. Com `rastrear`, grava em `saida_rastro` cada arquivo criado, alterado ou removido
    por passo (por data e tamanho; a própria saída do rastro fica de fora)."""
    linhas, i = [], 0
    for e in ETAPAS:
        for p in e.passos:
            i += 1
            if etapas and e.numero not in etapas:
                continue
            if "venv_datasus" in p.requer:
                print(f"[pulado: venv separado — rode à mão] {' '.join(comando(p))}", flush=True)
                continue
            cmd = comando(p)
            print(f"[etapa {e.numero}] {' '.join(cmd)}", flush=True)
            antes = foto() if rastrear else None
            r = subprocess.run(cmd, cwd=RAIZ)
            if rastrear:
                passo = f"{i:03d} {p.modulo}{' ' + ' '.join(p.args) if p.args else ''}"
                proprio = saida_rastro.relative_to(RAIZ).as_posix() if saida_rastro.is_relative_to(RAIZ) else ""
                linhas += [(passo, e.numero, a, ev) for a, ev in diferenca(antes, foto()) if a != proprio]
                _gravar_rastro(linhas, saida_rastro)
            if r.returncode != 0:
                print(f"ERRO (código {r.returncode}) em {p.modulo}; parado.", file=sys.stderr)
                return r.returncode
    return 0


def _gravar_rastro(linhas, saida: Path) -> None:
    saida.parent.mkdir(parents=True, exist_ok=True)
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["passo", "etapa", "arquivo", "evento"])
        w.writerows(linhas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--executar", action="store_true")
    ap.add_argument("--etapas", type=int, nargs="+")
    ap.add_argument("--rastrear", action="store_true",
                    help="grava o que cada passo cria/altera em docs/proveniencia/rastro_gravacoes.csv")
    a = ap.parse_args()
    if a.executar:
        sys.exit(executar(a.etapas, rastrear=a.rastrear))
    print(plano(a.etapas))
