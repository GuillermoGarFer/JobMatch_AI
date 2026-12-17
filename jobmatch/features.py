"""Características reutilizables en entrenamiento e inferencia. -1 = desconocido."""
def features(p, o):
    skills = set(p['skills'])
    mandatory = set(o['obligatorias']); optional = set(o['deseables'])
    def ratio(s): return len(s & skills)/len(s) if s else 1.0
    def match(a,b): return -1 if a is None else int(a in b)
    language = -1 if p['ingles'] is None and o['ingles'] > 0 else int(o['ingles']==0 or p['ingles'] >= o['ingles'])
    salary = -1 if o['salario'] is None or p['salario_min'] is None else int(o['salario'] >= p['salario_min'])
    location = int(o['modalidad']=='remoto' or o['ciudad'] in p['ciudades'])
    degree = match(p['titulacion'],o['titulaciones']) if o['titulaciones'] else 1
    unknown = int(language==-1)+int(degree==-1)
    unmet = len(mandatory-skills)+int(p['experiencia']<o['experiencia'])+int(degree==0)+int(language==0)
    return dict(skills_obligatorias=round(ratio(mandatory),4),skills_deseables=round(ratio(optional),4),experiencia_candidato=p['experiencia'],experiencia_requerida=o['experiencia'],titulacion_compatible=degree,idiomas_compatibles=language,ubicacion_compatible=location,jornada_compatible=int(o['jornada'] in p['jornadas']),modalidad_compatible=int(o['modalidad'] in p['modalidades']),salario_compatible=salary,requisitos_incumplidos=unmet,requisitos_desconocidos=unknown)
