"""Validación determinista: no confía en afirmaciones libres del LLM."""
def validate_analysis(a,p,o,evidence):
    required=set(o['obligatorias']); skills=set(p['skills'])
    if set(a.cumplidas)!=required & skills or set(a.faltantes)!=required-skills:
        raise ValueError('Competencias incorrectas')
    needed={d['id'] for d in evidence if d['section']=='tecnica'}
    if set(a.fuentes)!=needed: raise ValueError('Fuentes técnicas incorrectas')
    if len(a.cumplidas)!=len(set(a.cumplidas)) or len(a.faltantes)!=len(set(a.faltantes)): raise ValueError('Duplicados')
    return a

def validate_recommendation(r,actions,evidence):
    if not r.acciones or len(r.acciones)!=len(set(r.acciones)) or not set(r.acciones)<=set(actions):
        raise ValueError('Acciones no autorizadas')
    if set(r.fuentes)!={d['id'] for d in evidence}: raise ValueError('Fuentes incompletas o inventadas')
    return r
