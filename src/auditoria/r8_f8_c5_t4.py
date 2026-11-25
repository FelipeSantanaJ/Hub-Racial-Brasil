"""Fase 8 · C5-T4 (saída, sub-passo 8.2 v): nenhuma folha do manifesto nem imagem de renda com "Indígena" no
título/legenda; as de indicadores fora da regra continuam com Indígena.

Duas partes:
(1) Manifesto publicado (`docs/arvore_manifest.json`): toda folha cujo título/subtítulo/sub/legenda cita Indígena.
(2) Imagens: roda de novo os 11 geradores em modo aplicar numa pasta temporária, com um gancho em
    `Figure.savefig` que guarda os textos de cada figura (suptitle, textos da figura, título dos eixos, entradas de
    legenda e rótulos de eixo). A nota de rodapé do C5 ("Sem Indígena: critério C5 …") é descontada. Os nomes de
    arquivo da pasta temporária têm de ser os mesmos de `docs/img` regenerados (confere a rodada publicada).
Uma imagem é "de renda" se algum texto cita renda/R$/salário/pobreza/Gini/décimo/percentil/hiato de renda.
Cada imagem com Indígena é listada com a classificação; quem decide se é fonte fora da regra (Censo, SAEB, POF,
indicador sem renda) é FORA_DA_REGRA abaixo, pelas categorias da §"Regra" do desenho do C5. A marca automática
"renda" é ruidosa (o rodapé comum cita "Renda: trabalho principal"), por isso o aceite usa a lista: passa se toda
imagem com Indígena estiver nela e nenhuma folha do manifesto citar Indígena. A lista foi escrita depois da 1ª
passada (25/11/2026), imagem a imagem, pelo indicador de cada uma.

Uso só da classificação (sem refazer as imagens): python -m src.auditoria.r8_f8_c5_t4 --classificar

Uso: python -m src.auditoria.r8_f8_c5_t4   →   docs/auditoria/r8_f8_c5_t4.json
"""
from __future__ import annotations

import json
import re
import shutil
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SAIDA = REPO / "docs" / "auditoria" / "r8_f8_c5_t4.json"
RE_IND = re.compile(r"ind[íi]gen", re.I)
RE_RENDA = re.compile(r"renda|R\$|sal[áa]rio|pobreza|gini|d[ée]cimo|percentil|rendimento", re.I)
FORA_DA_REGRA = {
    "alfabetizacao_60mais.png": "indicador sem renda (alfabetização)",
    "desalento.png": "indicador sem renda (desalento)",
    "apr_desocupacao_escolaridade.png": "indicador sem renda (desocupação)",
    "informalidade_carteira_assinada.png": "indicador sem renda (informalidade)",
    "causal_cohortes_universitaria_indigena.png": "indicador sem renda (superior completo por coorte)",
    "causal_eventstudy_participacao_indigena.png": "indicador sem renda (participação no setor público)",
    "onda6_h34_riqueza_imobiliaria.png": "fonte que não é a PNADC (POF)",
    "onda6_i1_censo_pnadc.png": "Indígena só pelo Censo 2022 (I1)",
    **{f"escolaridade_por_raca_genero{s}.png": "indicador sem renda (escolaridade)"
       for s in ("", "_fundamental_compl", "_fundamental_incompl", "_medio_compl", "_medio_incompl",
                 "_sem_instrucao", "_superior_incompl", "_superior_compl")},
}
NOTA_C5 = "Sem Indígena: critério C5 (renda indígena só pelo Censo 2022)."

TEXTOS: dict[str, list[str]] = {}
_savefig = Figure.savefig


def _textos(fig: Figure) -> list[str]:
    out = []
    if fig._suptitle is not None:
        out.append(fig._suptitle.get_text())
    out += [t.get_text() for t in fig.texts]
    for ax in fig.axes:
        out += [ax.get_title(loc) for loc in ("left", "center", "right")]
        out += [ax.get_xlabel(), ax.get_ylabel()]
        leg = ax.get_legend()
        if leg is not None:
            out += [t.get_text() for t in leg.get_texts()]
            if leg.get_title() is not None:
                out.append(leg.get_title().get_text())
        out += [t.get_text() for t in ax.texts]
        out += [t.get_text() for t in ax.get_xticklabels() + ax.get_yticklabels()]
    for leg in fig.legends:
        out += [t.get_text() for t in leg.get_texts()]
    return [t.replace(NOTA_C5, "").strip() for t in out if t and t.strip()]


def _gancho(self, fname, *a, **k):
    TEXTOS[Path(str(fname)).name] = _textos(self)
    return _savefig(self, fname, *a, **k)


def manifesto() -> list[dict]:
    m = json.loads((REPO / "docs" / "arvore_manifest.json").read_text(encoding="utf-8"))
    achados = []
    for secao in ("extremos", "arvore", "aprofundamentos"):
        for item in m.get(secao, []):
            for f in item["folhas"]:
                txt = " | ".join(str(f.get(c, "")) for c in ("sub", "titulo", "subtitulo", "legenda"))
                txt = txt.replace(NOTA_C5, "")
                if RE_IND.search(txt):
                    achados.append({"secao": secao, "arquivo": f.get("arquivo"), "texto": txt,
                                    "renda": bool(RE_RENDA.search(txt))})
    return achados


def imagens() -> tuple[dict, Path]:
    Figure.savefig = _gancho
    from src.processing import graficos_fase1 as g
    from src.processing import graficos_arvore as arv
    from src.processing import precisao_graficos as pg
    tmp = Path(tempfile.mkdtemp(prefix="c5t4_"))
    man = tmp / "arvore_manifest.json"
    shutil.copy(arv.MANIFESTO, man)
    g.OUTPUT_DIR = arv.OUTPUT_DIR = tmp
    arv.MANIFESTO = man
    from src.processing import graficos_aprofundamentos as apr, graficos_extremos as ext  # noqa: E402
    from src.processing import (graficos_onda1 as o1, graficos_onda2 as o2, graficos_onda3 as o3,  # noqa: E402
                                graficos_onda4 as o4, graficos_onda5 as o5, graficos_onda6 as o6,
                                graficos_causal_cotas as cc)
    apr.MANIFESTO = ext.MANIFESTO = man
    for m in (o1, o2, o3, o4, o5, o6, cc):
        if hasattr(m, "OUTPUT_DIR"):
            m.OUTPUT_DIR = tmp
    # pasta temporária: a imagem do B6 tem de existir para o #11 dos aprofundamentos
    for f in (REPO / "docs" / "img").glob("onda2_b6_*.png"):
        shutil.copy(f, tmp / f.name)
    g.main(["--modo", "aplicar"])
    arv.main(["--modo", "aplicar"])
    for m in (o1, o2, o3, o4, o5, o6, cc, ext):
        m.main()
    apr.main(["--modo", "aplicar"])
    pg.definir_modo("aplicar")
    return dict(TEXTOS), tmp


def classificar(res: dict) -> dict:
    fora = [x["arquivo"] for x in res["imagens_com_indigena"] if x["arquivo"] not in FORA_DA_REGRA]
    res["classificacao"] = {x["arquivo"]: FORA_DA_REGRA.get(x["arquivo"]) for x in res["imagens_com_indigena"]}
    res["imagens_com_indigena_fora_da_lista"] = fora
    res["passou"] = not fora and not res["manifesto_folhas_com_indigena"]
    return res


def main() -> None:
    import sys
    if "--classificar" in sys.argv:
        res = classificar(json.loads(SAIDA.read_text(encoding="utf-8")))
        SAIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print({"passou": res["passou"], "fora_da_lista": res["imagens_com_indigena_fora_da_lista"]})
        return
    folhas = manifesto()
    textos, tmp = imagens()
    publicadas = {p.name for p in (REPO / "docs" / "img").glob("*.png")}
    so_tmp = sorted(set(textos) - publicadas)
    linhas = []
    for nome, ts in sorted(textos.items()):
        cita = [t for t in ts if RE_IND.search(t)]
        if cita:
            linhas.append({"arquivo": nome, "renda": any(RE_RENDA.search(t) for t in ts), "textos_indigena": cita})
    res = {"teste": "C5-T4", "pasta": str(tmp), "imagens_com_texto": len(textos),
           "imagens_fora_de_docs_img": so_tmp,
           "manifesto_folhas_com_indigena": folhas,
           "manifesto_folhas_renda_com_indigena": [f for f in folhas if f["renda"]],
           "imagens_com_indigena": linhas,
           "imagens_renda_com_indigena": [x for x in linhas if x["renda"]]}
    res = classificar(res)
    SAIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}, ensure_ascii=False))
    for x in res["imagens_renda_com_indigena"]:
        print("RENDA+IND", x["arquivo"], x["textos_indigena"][:3])
    for f in res["manifesto_folhas_renda_com_indigena"]:
        print("MANIF", f["arquivo"], f["texto"][:160])


if __name__ == "__main__":
    main()
