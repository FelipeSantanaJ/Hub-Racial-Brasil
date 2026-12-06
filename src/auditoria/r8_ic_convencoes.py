"""Tarefa 1.6: testa se a divergência do IC do hiato é explicada por convenções nomeadas do Hub
(escrito DEPOIS da comparação, a partir da leitura de pnadc_core/variancia; reimplementado aqui, sem importar src/)."""
import sys, runpy
from pathlib import Path
import numpy as np, polars as pl
from scipy import stats
# Uso (venv da reimplementação): python -I -X utf8 src/auditoria/r8_ic_convencoes.py <raiz_do_repo> <hiato_racial.parquet>
HUB_PARQUET = sys.argv[2]   # antes: caminho absoluto fixo da máquina do autor (Desvio 83, achado C3 da R2.3)
sys.argv = ['x', sys.argv[1], 'r8_out']
M = runpy.run_path(str(Path(__file__).with_name('r8_reimpl.py')), run_name='lib')

def var_total(z, upa, est, lonely):
    """z: n×k. Variância do total; lonely: 'zero' ou 'media_geral'."""
    df = pl.DataFrame({'u': upa, 'e': est}).with_columns([pl.Series(f'z{i}', z[:, i]) for i in range(z.shape[1])])
    zc = [f'z{i}' for i in range(z.shape[1])]
    t = df.group_by('e', 'u').agg([pl.col(c).sum() for c in zc])
    T = t.select(zc).to_numpy()
    s = t.group_by('e').agg(pl.len().alias('n'), *[pl.col(c).mean().alias('m' + c) for c in zc])
    t = t.join(s, on='e')
    n = t['n'].to_numpy(); mh = t.select(['m' + c for c in zc]).to_numpy(); T = t.select(zc).to_numpy()
    d = T - mh
    f = np.where(n == 1, 0.0 if lonely == 'zero' else 1.0, n / np.maximum(n - 1, 1))
    if lonely == 'media_geral':
        d[n == 1] = T[n == 1] - T.mean(axis=0)
    return (d * f[:, None]).T @ d, int((s['n'] == 1).sum())

def ic(full, universo, lonely, critico):
    u = full.filter(universo)
    a = (u['p1'] & (u['raca4'] == 'Branca')).fill_null(False).to_numpy()
    b = (u['p1'] & (u['raca4'] == 'Negra')).fill_null(False).to_numpy()
    w, y = u['w'].to_numpy(), u['y'].fill_null(0).to_numpy()
    ma, mb = (w*y)[a].sum()/w[a].sum(), (w*y)[b].sum()/w[b].sum()
    za = np.where(a, w*(y-ma)/w[a].sum(), 0); zb = np.where(b, w*(y-mb)/w[b].sum(), 0)
    C, nun = var_total(np.column_stack([za, zb]), u['UPA'].to_numpy(), u['Estrato'].to_numpy(), lonely)
    epa, epb = np.sqrt(C[0,0]), np.sqrt(C[1,1]); ep = np.sqrt(C[0,0]+C[1,1]-2*C[0,1])
    if critico == 'z':
        q = 1.96
    else:
        s2 = lambda m_, msk: np.average((y[msk]-m_)**2, weights=w[msk])
        n1, n2 = s2(ma, a)/epa**2, s2(mb, b)/epb**2
        dfw = (epa**2+epb**2)**2/(epa**4/(n1-1)+epb**4/(n2-1))
        q = stats.t.ppf(0.975, dfw)
    return ma-mb-q*ep, ma-mb+q*ep, nun

hub = pl.read_parquet(HUB_PARQUET)
VAR = {'A_minha (desenho completo, UPA única=0, z=1,96)': (None, 'zero', 'z'),
       'B universo P1 B/N, UPA única=0, z': ('sub', 'zero', 'z'),
       'C universo P1 B/N, UPA única=média geral, z': ('sub', 'media_geral', 'z'),
       'D universo P1 B/N, UPA única=média geral, t Welch': ('sub', 'media_geral', 't')}
res = {k: [] for k in VAR}
for ano, tri in M['trimestres']():
    full = M['carregar'](ano, tri).filter(pl.col('idade') >= 14)
    h = hub.filter((pl.col('ano') == ano) & (pl.col('trimestre') == tri))
    for k, (univ, lon, cr) in VAR.items():
        uexpr = pl.lit(True) if univ is None else (pl.col('p1') & pl.col('raca4').is_in(['Branca', 'Negra'])).fill_null(False)
        lo, hi, nun = ic(full, uexpr, lon, cr)
        res[k].append(max(abs(lo-h['ic_inferior'][0])/abs(h['ic_inferior'][0]), abs(hi-h['ic_superior'][0])/abs(h['ic_superior'][0])))
    print(ano, tri, flush=True)
for k, v in res.items():
    v = np.array(v); print(f'{k}: max dif rel {v.max():.3e}; fora de 1e-6: {(v>1e-6).sum()}/{len(v)}')
