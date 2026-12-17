"""Filtrado y ranking por lotes, sin llamadas al LLM."""
import pandas as pd
from .ml import FEATURES
from .features import features


def filtrar(ofertas, texto='', area=None, ciudad=None, jornada=None, modalidad=None, salario=0, incluir_desconocido=True):
    return [o for o in ofertas if (not texto or texto.casefold() in ' '.join([o['id'],o['puesto'],*o['obligatorias'],*o['deseables']]).casefold()) and all(v is None or o[k]==v for k,v in [('area',area),('ciudad',ciudad),('jornada',jornada),('modalidad',modalidad)]) and (incluir_desconocido if o['salario'] is None else o['salario']>=salario)]


def ranking(perfil, ofertas, modelo):
    if not ofertas: return pd.DataFrame()
    x=pd.DataFrame([features(perfil,o) for o in ofertas],columns=FEATURES)
    probs=modelo.predict_proba(x)
    clases=list(modelo.classes_)
    rows=[]
    for o,c,p in zip(ofertas,modelo.predict(x),probs):
        d=dict(zip(clases,p))
        rows.append({'ID':o['id'],'Puesto':o['puesto'],'Ciudad':o['ciudad'],'Modalidad':o['modalidad'],'Jornada':o['jornada'],'Salario':o['salario'],'Compatibilidad':c,'P alta':d['alta'],'P media':d['media'],'P baja':d['baja'],'Orden':{'alta':2,'media':1,'baja':0}[c]})
    return pd.DataFrame(rows).sort_values(['Orden','P alta','P media','ID'],ascending=[False,False,False,True]).drop(columns='Orden').reset_index(drop=True)
