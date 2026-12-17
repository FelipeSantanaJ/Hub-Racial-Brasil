"""IR5, S3 — composição racial do topo por grande região no painel do IRPF (Desvio IR5-2).

Lê a coleta mais recente do painel (`painel_perfil.csv`, Brasil, e `painel_perfil_regiao.csv`, por região; as duas de
`python -m src.ingestion.receita_painel_irpf`).

Conferência (fixada no Desvio IR5-2, antes de rodar): no exercício 2026, a soma das regiões (com o exterior) é igual à
coleta nacional em cada raça × faixa. A contagem por região vem da medida do painel, que mostra 9 onde há de 1 a 9
declarantes; por isso a soma pode passar a nacional em até 8 por célula igual a 9, e nunca ficar abaixo. Se falhar, sai
com código 1 e não grava a composição.
Composição: faixa acima de R$ 1,2 mi, 3 grupos, "Não Informado" todo branco (S3a) ou todo negro (S3b), como no IR1.

Saídas: `docs/auditoria/ir5_s3_f1_conferencia.csv` e `docs/auditoria/ir5_s3_f1_composicao.csv`.
"""
from __future__ import annotations

import sys

import pandas as pd

from src.auditoria.ir1_s3_f1 import AUD, GRUPO, PAINEL, TOPO, painel

REGIAO = {"N": "Norte", "NE": "Nordeste", "SE": "Sudeste", "S": "Sul", "CO": "Centro-Oeste", "EX": "Exterior"}


def main() -> int:
    br, data = painel()
    d = pd.read_csv(PAINEL / data / "painel_perfil_regiao.csv", keep_default_na=False)
    d.columns = ["exercicio", "raca_cor", "faixa", "regiao", "n"]
    d["n"] = pd.to_numeric(d.n)
    if d.n.isna().any() or not set(d.regiao) <= set(REGIAO) or not set(d.raca_cor) <= set(GRUPO):
        raise SystemExit("coleta por região com célula vazia, região ou raça/cor desconhecida")
    d, br = d[d.exercicio == 2026], br[br.exercicio == 2026]
    k = ["raca_cor", "faixa"]
    c = br.groupby(k).n.sum().to_frame("brasil").join(d.groupby(k).n.agg(
        soma_regioes="sum", celulas_9=lambda x: int((x == 9).sum())), how="outer").reset_index()
    dif = c.soma_regioes - c.brasil
    c["ok"] = (dif >= 0) & (dif <= 8 * c.celulas_9)
    c = c[k + ["soma_regioes", "ok"]]      # sem a diferença: com ela dá para deduzir a célula que o painel protege
    c.to_csv(AUD / "ir5_s3_f1_conferencia.csv", index=False)
    print(f"painel atualizado em {data}")
    print(c.to_string(index=False))
    if not c.ok.all():
        print("conferência: FALHA")
        return 1
    print("conferência: PASSA")
    out = []
    t = d[d.faixa == TOPO].assign(grupo=lambda x: x.raca_cor.map(GRUPO))
    for sig, nome in REGIAO.items():
        g = t[t.regiao == sig].groupby("grupo").n.sum()
        tot, ni = g.sum(), g.nao_informado
        for S, b, n in (("S3a", g.branca + ni, g.negra), ("S3b", g.branca, g.negra + ni)):
            out.append({"exercicio": 2026, "regiao": nome, "S": S, "declarantes": tot,
                        "pct_nao_informado": 100 * ni / tot, "branca": b / tot, "negra": n / tot,
                        "outra": (tot - b - n) / tot})
    out = pd.DataFrame(out)
    out.to_csv(AUD / "ir5_s3_f1_composicao.csv", index=False, float_format="%.6f")
    print(out.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
