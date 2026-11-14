"""Rumo ao 8, Fase 3, R8.3.2: Oster e Cinelli-Hazlett só com pré-tratamento (docs/studies/R8.3.2/ficha.md).

- PT1 = raça + idade (faixas de 5 anos) + sexo + coorte (década de `V20082`), log-OLS e PPML; universo P1, Branca × Negra.
- PT2 = PT1 + escolaridade de origem (maior `VD3004` entre responsável e cônjuge, 4 grupos do H1), só corresidentes.
- Oster: curto = E0, longo = PT1 (PT2 na subamostra); R²max = min(1,3 R̃, 1) e 1. Cinelli-Hazlett: RV (q = 1) e
  limites para omitida 1–3× tão forte quanto idade e quanto sexo.
- Exploratória (fora do FDR): PT1 + UF de residência (Desvio 24: a PNADC não tem região de nascimento).
- Tabela D8 nova: pré-tratamento × mediadora.

Uso:
    python -m src.auditoria.r8_f3_pretrat
"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.r8_f3_ppml import SAIDA, Z95, Poisson, kish, micro_f3, p1_manchete
from src.processing.bloco_d import (JANELAS, Sistema, _dummies, colunas_independentes, ep_de, limite_ch, montar_x,
                                    oster, valor_robustez)
from src.processing.bloco_eh import ORIGEM

LIMIAR_H1 = 0.90
LIMIAR_H3 = 20.0
CLASSIFICACAO_D8 = [
    ("Idade (faixas de 5 anos)", "idade", "pré-tratamento", "fixada no nascimento", "robustez a omitidas"),
    ("Sexo", "sexo", "pré-tratamento", "fixado no nascimento", "robustez a omitidas"),
    ("Coorte (década de nascimento, V20082)", "coorte", "pré-tratamento", "fixada no nascimento", "robustez a omitidas"),
    ("Escolaridade dos pais (corresidentes)", "origem", "pré-tratamento",
     "anterior à trajetória da pessoa; observada só para quem mora com os pais (viés de corresidência, H1)",
     "robustez a omitidas, só na subamostra"),
    ("Instrução própria (VD3004)", "instrucao", "mediadora", "acesso e permanência escolar dependem de raça e origem",
     "parte associada (decomposição descritiva)"),
    ("Território de residência (UF, urbano, tipo de área)", "territorio", "mediadora",
     "migração e local de moradia dependem de renda e história racial", "parte associada (decomposição descritiva)"),
    ("Horas habituais (ln)", "horas", "mediadora", "escolha e restrição no mercado de trabalho",
     "parte associada (decomposição descritiva)"),
    ("Vínculo (posição, previdência)", "vinculo", "mediadora", "acesso a emprego formal depende de raça",
     "parte associada (decomposição descritiva)"),
    ("Ocupação (VD4011)", "ocupacao", "mediadora", "segregação ocupacional é um dos processos estudados",
     "parte associada (decomposição descritiva)"),
    ("Atividade (VD4010)", "atividade", "mediadora", "segregação setorial", "parte associada (decomposição descritiva)"),
]


def coorte(m: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    a = m["ano_nasc"]
    dec = (a // 10 * 10).where(a.between(1900, 2015))
    return _dummies(dec.astype("Int64").astype(str).where(dec.notna()))


def origem(m: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    return _dummies(m["educ_pais"].astype(str).map(ORIGEM))


def montar(m: pd.DataFrame, blocos_d: list[str], extras: dict) -> tuple[np.ndarray, dict]:
    """`montar_x` (raça = Negra) + blocos extras {nome: (matriz, rótulos)} e remoção de colinearidade na ordem."""
    X, idx = montar_x(m, blocos_d, racas=["Negra"], remover=False)
    cols, k = [X], X.shape[1]
    for nome, (mat, _) in extras.items():
        cols.append(mat)
        idx[nome] = np.arange(k, k + mat.shape[1])
        k += mat.shape[1]
    X = np.column_stack(cols)
    keep = colunas_independentes(X, m["peso"].to_numpy(float))
    nova = np.full(X.shape[1], -1)
    nova[keep] = np.arange(len(keep))
    idx2 = {k_: nova[v][nova[v] >= 0] for k_, v in idx.items()}
    idx2["_n_removidas"] = X.shape[1] - len(keep)
    return X[:, keep], idx2


def _cols(idx: dict, blocos: list[str]) -> np.ndarray:
    return np.concatenate([idx["base"], *[idx[b] for b in blocos]])


def ajustes(u: pd.DataFrame, X: np.ndarray, idx: dict, modelos: dict[str, list[str]], chaves: dict
            ) -> tuple[list[dict], dict]:
    """Coeficiente de Negra (hiato = −β) em log-OLS e PPML para cada modelo (lista de blocos)."""
    renda, w = u["renda"].to_numpy(float), u["peso"].to_numpy(float)
    upa, est = u["upa"].to_numpy(), u["estrato"].to_numpy()
    neg = (u["raca"] == "Negra").to_numpy()
    s, p = Sistema(X, np.log(renda), w), Poisson(X, renda, w)
    linhas, guard = [], {}
    for escala in ("log-OLS", "PPML"):
        for nome, blocos in modelos.items():
            cols = _cols(idx, blocos)
            pos = 1
            if escala == "log-OLS":
                b = s.beta(cols)
                c = np.zeros(len(cols))
                c[pos] = 1.0
                coef, psi, r2 = float(b[1]), s.influencia(cols, c, b), s.r2(b)
            else:
                b = p.beta(cols)
                coef, psi, r2 = float(b[pos]), p.influencia(cols, pos, b), np.nan
            guard[(escala, nome)] = (coef, psi)
            e = ep_de(psi, upa, est)
            linhas.append({**chaves, "escala": escala, "modelo": nome, "blocos": "+".join(blocos) or "—",
                           "hiato_lp": -coef, "ep": e, "ic_inferior": -coef - Z95 * e, "ic_superior": -coef + Z95 * e,
                           "r2": r2, "n": len(u), "n_negra": int(neg.sum()), "n_kish_negra": kish(w[neg])})
    for escala in ("log-OLS", "PPML"):
        c0, psi0 = guard[(escala, "E0")]
        for ln in linhas:
            if ln["escala"] == escala and ln["modelo"] != "E0":
                c1, psi1 = guard[(escala, ln["modelo"])]
                psi_r = psi1 / c0 - c1 * psi0 / c0 ** 2
                ln["razao_e0"] = c1 / c0
                ln["ep_razao"] = ep_de(psi_r, upa, est)
    return linhas, {"s": s, "guard": guard, "upa": upa, "est": est}


def sensibilidade_pt(X: np.ndarray, idx: dict, w: np.ndarray, s: Sistema, curto: list[str], longo: list[str],
                     refs: list[str], chaves: dict) -> list[dict]:
    """Oster (curto × longo) e Cinelli-Hazlett (modelo longo; referências = blocos pré-tratamento)."""
    C, F = _cols(idx, curto), _cols(idx, longo)
    b_c, b_l = s.beta(C), s.beta(F)
    r2c, r2l = s.r2(b_c), s.r2(b_l)
    linhas = []
    for rot, r2max in (("min(1,3·R̃, 1)", min(1.3 * r2l, 1.0)), ("1", 1.0)):
        o = oster(b_c[1], r2c, b_l[1], r2l, r2max)
        linhas.append({**chaves, "metodo": "Oster", "parametro": f"R²max = {rot} = {r2max:.4f}", "beta_curto": b_c[1],
                       "r2_curto": r2c, "beta_longo": b_l[1], "r2_longo": r2l, **o})

    def ssr(sist, cols):
        return float(np.sum(sist.w * sist.residuo(sist.beta(cols)) ** 2))

    sem_d = F[F != 1]
    ssr_y_full, ssr_y_semd = ssr(s, F), ssr(s, sem_d)
    r2yd = (ssr_y_semd - ssr_y_full) / ssr_y_semd
    sd = Sistema(X, X[:, 1], w)
    ssr_d = ssr(sd, sem_d)
    razao = np.sqrt(ssr_y_full / ssr_d)
    linhas.append({**chaves, "metodo": "Cinelli-Hazlett", "parametro": "RV (q = 1)", "beta_longo": b_l[1],
                   "r2_parcial_y_d": r2yd, "rv_q1": valor_robustez(r2yd), "razao_dp": razao})
    for blk in refs:
        J = idx[blk]
        sem_j = np.setdiff1d(sem_d, J)
        r2dxj = (ssr(sd, sem_j) - ssr_d) / ssr(sd, sem_j)
        sem_j_y = np.setdiff1d(F, J)
        r2yxj = (ssr(s, sem_j_y) - ssr_y_full) / ssr(s, sem_j_y)
        for k in (1, 2, 3):
            linhas.append({**chaves, "metodo": "Cinelli-Hazlett", "parametro": f"omitida {k}× tão forte quanto {blk}",
                           "beta_longo": b_l[1], "r2_parcial_d_bloco": r2dxj, "r2_parcial_y_bloco": r2yxj,
                           **limite_ch(r2dxj, r2yxj, k, b_l[1], razao)})
    return linhas


def rodar_janela(m: pd.DataFrame, janela: str) -> tuple[list[dict], list[dict], dict]:
    u = p1_manchete(m)
    u = u[u["raca"].isin(["Branca", "Negra"])].reset_index(drop=True)
    extras = {"coorte": coorte(u), "uf_residencia": _dummies(u["uf"])}
    X, idx = montar(u, ["idade", "sexo"], extras)
    print(f"  {janela}: P1 n = {len(u):,}; colunas removidas: {idx['_n_removidas']}".replace(",", "."), flush=True)
    modelos = {"E0": [], "PT1": ["idade", "sexo", "coorte"],
               "PT1 + UF de residência (exploratória)": ["idade", "sexo", "coorte", "uf_residencia"]}
    ch = {"janela": janela, "amostra": "P1"}
    coef, g = ajustes(u, X, idx, modelos, ch)
    w = u["peso"].to_numpy(float)
    sens = sensibilidade_pt(X, idx, w, g["s"], [], ["idade", "sexo", "coorte"], ["idade", "sexo"], ch)
    # PT2: corresidentes
    cor = u["condicao"].isin(["04", "05", "06"]) & u["educ_pais"].notna()
    v = u[cor.to_numpy()].reset_index(drop=True)
    Xv, idv = montar(v, ["idade", "sexo"], {"coorte": coorte(v), "origem": origem(v)})
    print(f"  {janela}: corresidentes n = {len(v):,}".replace(",", "."), flush=True)
    chv = {"janela": janela, "amostra": "corresidentes"}
    coef_v, gv = ajustes(v, Xv, idv, {"E0": [], "PT1": ["idade", "sexo", "coorte"],
                                      "PT2": ["idade", "sexo", "coorte", "origem"]}, chv)
    sens += sensibilidade_pt(Xv, idv, v["peso"].to_numpy(float), gv["s"], [], ["idade", "sexo", "coorte", "origem"],
                             ["idade", "sexo"], chv)
    # decisões (por escala, log-OLS decide; PPML ao lado)
    dec = {"janela": janela}
    for escala in ("log-OLS", "PPML"):
        pt1 = next(ln for ln in coef if ln["escala"] == escala and ln["modelo"] == "PT1")
        dec[f"razao_pt1_e0_{escala}"] = pt1["razao_e0"]
        dec[f"ep_razao_{escala}"] = pt1["ep_razao"]
        c0, psi0 = gv["guard"][(escala, "E0")]
        c2, psi2 = gv["guard"][(escala, "PT2")]
        red = 100 * (1 - c2 / c0)
        e = ep_de(-100 * (psi2 / c0 - c2 * psi0 / c0 ** 2), gv["upa"], gv["est"])
        h3 = "confirmada" if red - Z95 * e >= LIMIAR_H3 else ("refutada" if red + Z95 * e < LIMIAR_H3 else
                                                              "não distinguível")
        dec[f"reducao_pt2_pct_{escala}"], dec[f"ep_reducao_{escala}"], dec[f"H3_{escala}"] = red, e, h3
    delta13 = next(ln["delta_para_zero"] for ln in sens if ln["amostra"] == "P1" and ln["metodo"] == "Oster"
                   and ln["parametro"].startswith("R²max = min"))
    dec["delta_oster_1_3"] = delta13
    r = dec["razao_pt1_e0_log-OLS"]
    dec["H1_regra_literal"] = "H1" if (r >= LIMIAR_H1 and delta13 > 1) else "H2"
    return coef + coef_v, sens, dec


def main() -> None:
    con = duckdb.connect()
    coef, sens, dec = [], [], []
    for janela, tris in JANELAS.items():
        print(f"{janela}: lendo microdado", flush=True)
        m = micro_f3(con, tris)
        c, s, d = rodar_janela(m, janela)
        coef += c
        sens += s
        dec.append(d)
        del m
    pd.DataFrame(coef).to_csv(SAIDA / "r8_f3_pt_coeficientes.csv", index=False)
    pd.DataFrame(sens).to_csv(SAIDA / "r8_f3_pt_sensibilidade.csv", index=False)
    pd.DataFrame(CLASSIFICACAO_D8, columns=["covariavel", "bloco", "classe", "por_que", "o_que_a_queda_mede"]).to_csv(
        SAIDA / "r8_f3_d8_classificacao.csv", index=False)
    (SAIDA / "r8_f3_pt_decisao.json").write_text(json.dumps(dec, indent=1, default=float, ensure_ascii=False),
                                                 encoding="utf-8")
    print(json.dumps(dec, indent=1, default=float, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
