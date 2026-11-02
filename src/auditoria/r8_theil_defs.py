"""Tarefa 1.6: variantes de definição do Theil racial (idade, renda, grupos) para explicar 6,67% × 6,96%.
Uso (venv do r8_reimpl): python -I -X utf8 src/auditoria/r8_theil_defs.py <raiz_do_repo>"""
import sys, runpy
from pathlib import Path
import polars as pl
sys.argv=['x', sys.argv[1], 'r8_out']
M=runpy.run_path(str(Path(__file__).with_name('r8_reimpl.py')), run_name='lib')
for ano,tri in [(2026,2),(2026,1),(2025,4)]:
    f=M['carregar'](ano,tri)
    for idade,var,lbl in [(18,'VD4016','P1 (18+, VD4016)'),(14,'VD4019','hist (14+, VD4019)'),(14,'VD4016','14+, VD4016'),(18,'VD4019','18+, VD4019')]:
        for grupos in (['Branca','Negra','Indígena','Amarela'],['Branca','Negra','Indígena']):
            for conc in ('real','nominal'):
                d=f.filter((pl.col('idade')>=idade)&pl.col('ocup')&(pl.col(var)>0)&pl.col('raca4').is_in(grupos))
                e=pl.col(var)*(pl.col('deflator_habitual') if conc=='real' else 1)
                r=M['theil'](d.with_columns(yh=e),'raca4','yh')
                print(f"{ano}T{tri} | {lbl} | {len(grupos)} grupos | {conc} | {r['pct_entre_grupos']:.4f}")
