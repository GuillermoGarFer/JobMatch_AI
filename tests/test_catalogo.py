from jobmatch.catalogo import filtrar, ranking
from jobmatch.ml import candidates, FEATURES
from jobmatch.config import ROOT
import json
import pandas as pd

def test_catalogo():
    p=json.loads((ROOT/'data/perfiles_balanceados.json').read_text(encoding='utf-8'))[0]
    ofertas=json.loads((ROOT/'data/ofertas_balanceadas.json').read_text(encoding='utf-8'))
    sel=filtrar(ofertas,ciudad='Madrid',incluir_desconocido=False)
    assert sel and all(o['ciudad']=='Madrid' and o['salario'] is not None for o in sel)
    df=pd.read_csv(ROOT/'data/dataset_ml_balanceado.csv')
    m=candidates()['logistica'].fit(df.loc[:539,FEATURES],df.loc[:539,'compatibilidad'])
    r=ranking(p,sel,m)
    assert len(r)==len(sel) and r.ID.is_unique
    assert ((r[['P alta','P media','P baja']].sum(axis=1)-1).abs()<1e-8).all()
    assert ranking(p,[],m).empty
