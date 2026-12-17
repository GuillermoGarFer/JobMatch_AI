"""Orquestación real de recuperación, análisis, ML, recomendación y validación."""
import json
from .config import ROOT
from .local import chat
from .ml import predict_compatibility
from .features import features
from .rag_agente import retrieve_pair
from .esquemas import Analisis, Recomendacion
from .validador import validate_analysis, validate_recommendation

def run_stage(name,schema,payload,validator,trace,chat_fn):
    system=(ROOT/'prompts'/f'{name}.txt').read_text(encoding='utf-8')
    # Alias cortos para evitar errores de copia de identificadores largos.
    aliases={f'E{i}':d['id'] for i,d in enumerate(payload['evidencias'],1)}
    reverse={v:k for k,v in aliases.items()}
    payload={**payload,'evidencias':[dict(d,id=reverse[d['id']],text=json.loads(d['text'])) for d in payload['evidencias']]}
    if name=='analisis':
        payload['evidencias']=[d for d in payload['evidencias'] if d['section']=='tecnica']
        # Proyección de los campos recuperados: sin competencias opcionales ni metadatos distractores.
        perfil=next(d for d in payload['evidencias'] if d['type']=='perfil')
        oferta=next(d for d in payload['evidencias'] if d['type']=='oferta')
        payload={'skills_candidato':perfil['text']['skills'],
                 'requisitos_obligatorios':oferta['text']['obligatorias'],
                 'evidencias':[{'id':d['id'],'section':d['section'],'type':d['type']} for d in payload['evidencias']]}
    if name=='recomendacion':
        payload['analisis']={**payload['analisis'],'fuentes':[reverse[x] for x in payload['analisis']['fuentes']]}
    payload['fuentes_requeridas']=[d['id'] for d in payload['evidencias']]
    for attempt in range(1,3):
        raw=chat_fn(system,json.dumps(payload,ensure_ascii=False),structured=True)
        try:
            parsed=schema.model_validate_json(raw)
            parsed.fuentes=[aliases.get(x,x) for x in parsed.fuentes]
            parsed=validator(parsed)
        except ValueError as exc:
            trace.append(dict(etapa=name,intento=attempt,estado='rechazado',error=str(exc),respuesta=raw))
            print(f'[{name}] intento {attempt} rechazado: {exc}\nRespuesta: {raw}',flush=True)
            payload={**payload,'respuesta_anterior':raw,'error_anterior':str(exc),'instruccion':'Corrige la salida respetando el contrato. En análisis, recorre solo requisitos_obligatorios: cada requisito aparece una vez, en cumplidas si está en skills_candidato, o en faltantes si no está.'}
        else:
            trace.append(dict(etapa=name,intento=attempt,estado='validado',respuesta=raw))
            return parsed
    path=ROOT/'results/agente'
    path.mkdir(parents=True,exist_ok=True)
    from datetime import datetime
    (path/f'error_{datetime.now():%Y%m%d_%H%M%S_%f}.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2),encoding='utf-8')
    raise ValueError(f'{name}: dos respuestas inválidas; no se emite recomendación')

def analyze(p,o,*,retrieve_fn=retrieve_pair,predict_fn=predict_compatibility,chat_fn=chat):
    trace=[]
    evidence=retrieve_fn(p,o)
    trace.append(dict(etapa='rag',estado='recuperado',fuentes=[d['id'] for d in evidence]))
    # La comparación exacta es una herramienta determinista, no una tarea generativa.
    # Comprobamos también que los fragmentos técnicos recuperados respaldan los datos.
    technical=[d for d in evidence if d['section']=='tecnica']
    for kind, obj, key in [('perfil',p,'skills'),('oferta',o,'obligatorias')]:
        docs=[d for d in technical if d['type']==kind and d['owner']==obj['id']]
        if len(docs)!=1 or set(json.loads(docs[0]['text'])[key])!=set(obj[key]):
            raise ValueError('Evidencias técnicas incompletas o inconsistentes')
    required=set(o['obligatorias']); skills=set(p['skills'])
    a=Analisis(cumplidas=sorted(required & skills),faltantes=sorted(required-skills),
               fuentes=[d['id'] for d in technical])
    a=validate_analysis(a,p,o,evidence)
    trace.append(dict(etapa='analisis',estado='validado',metodo='python_determinista',resultado=a.model_dump()))
    f=features(p,o); prediction=predict_fn(p,o)
    trace.append(dict(etapa='ml',estado='predicho',resultado=prediction))
    actions={}
    for skill in sorted(a.faltantes): actions['skill:'+skill]='Desarrollar o acreditar '+skill+'.'
    for skill in sorted(set(o['deseables'])-set(p['skills'])): actions['deseable:'+skill]='Valorar formación opcional en '+skill+'.'
    if p['experiencia']<o['experiencia']: actions['experiencia']=f'Acreditar experiencia adicional: constan {p["experiencia"]} años frente a {o["experiencia"]} solicitados.'
    for key,label in [('titulacion_compatible','titulación'),('idiomas_compatibles','idiomas'),('ubicacion_compatible','ubicación'),('jornada_compatible','jornada'),('modalidad_compatible','modalidad'),('salario_compatible','salario')]:
        if f[key]!=1: actions[key]=('Confirmar ' if f[key]==-1 else 'Revisar incompatibilidad de ')+label+'.'
    actions['revisar']='Revisar los requisitos y condiciones antes de decidir si presentar candidatura.'
    r=run_stage('recomendacion',Recomendacion,{'evidencias':evidence,'analisis':a.model_dump(),'prediccion':prediction,'acciones_permitidas':actions},lambda x:validate_recommendation(x,actions,evidence),trace,chat_fn)
    return dict(perfil_id=p['id'],oferta_id=o['id'],prediccion=prediction,advertencia='Modelo experimental: etiquetas sintéticas basadas en reglas; probabilidades no calibradas, no probabilidad de contratación.',caracteristicas=f,analisis=a.model_dump(),recomendaciones=[actions[k] for k in r.acciones],fuentes=r.fuentes,evidencias=evidence,traza=trace)
