def assess(a,b):
    missing=sorted(set(b['obligatorias'])-set(a['skills'])); gap=max(0,b['experiencia']-a['experiencia']); hard=[]; soft=[]; unknown=[]
    if missing:
        msg='No acredita '+', '.join(missing)
        (hard if len(missing)>=2 or len(missing)==len(b['obligatorias']) or (gap>=2 and b['experiencia']>=5) else soft).append(msg)
    if gap: (hard if gap>=3 else soft).append(f'Tiene {a["experiencia"]} años frente a {b["experiencia"]} solicitados')
    if b['titulaciones']:
        if a['titulacion'] is None: unknown.append('No consta la titulación')
        elif a['titulacion'] not in b['titulaciones']: hard.append('La titulación no figura entre las admitidas')
    if b['ingles']:
        if a['ingles'] is None: unknown.append('No consta el nivel de inglés')
        elif a['ingles']<b['ingles']: (hard if b['ingles']-a['ingles']>=2 else soft).append('El nivel de inglés es inferior al solicitado')
    if b['modalidad']!='remoto' and b['ciudad'] not in a['ciudades']: hard.append('La ciudad '+b['ciudad']+' no figura entre las aceptadas')
    if b['jornada'] not in a['jornadas']: hard.append('La jornada '+b['jornada']+' no figura entre las aceptadas')
    if b['modalidad'] not in a['modalidades']: hard.append('La modalidad '+b['modalidad']+' no figura entre las aceptadas')
    if b['salario'] is not None and a['salario_min'] is not None and b['salario']<a['salario_min']: hard.append(f'El salario de {b["salario"]} euros es inferior al mínimo de {a["salario_min"]}')
    elif b['salario'] is None or a['salario_min'] is None: unknown.append('Falta confirmar la compatibilidad salarial')
    label='baja' if hard else 'media' if soft or unknown else 'alta'
    if label=='alta':
        opt=sorted(set(b['deseables'])-set(a['skills'])); reason='Cumple los requisitos obligatorios y las condiciones laborales'+('; no acredita las competencias deseables '+', '.join(opt) if opt else '')
    else: reason='; '.join(hard+soft+unknown)
    return label,reason+'.'
