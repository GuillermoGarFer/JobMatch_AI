"""RAG por pareja: fragmentación semántica, colección separada y filtro de versión."""
import hashlib
import json
from qdrant_client import QdrantClient, models
from .config import QDRANT
from .local import embed

COLLECTION = 'jobmatch_agente_v1'

def fragments(p, o):
    sections = [('perfil','tecnica',p,['skills','area']),('perfil','formacion',p,['experiencia','titulacion','ingles']),('perfil','preferencias',p,['ciudades','jornadas','modalidades','salario_min']),('oferta','tecnica',o,['puesto','area','obligatorias','deseables']),('oferta','formacion',o,['experiencia','titulaciones','ingles']),('oferta','condiciones',o,['ciudad','jornada','modalidad','salario'])]
    result=[]
    for kind, section, obj, keys in sections:
        text=json.dumps({k:obj[k] for k in keys},ensure_ascii=False,sort_keys=True)
        digest=hashlib.sha256(text.encode()).hexdigest()[:16]
        result.append(dict(id=f'{kind}:{obj["id"]}:{section}:{digest}',owner=obj['id'],type=kind,section=section,text=text))
    return result

def retrieve_pair(p,o):
    """Indexa solo los seis fragmentos necesarios; recupera tres por entidad."""
    docs=fragments(p,o)
    vectors=[embed(d['text']) for d in docs]
    client=QdrantClient(url=QDRANT)
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION,vectors_config=models.VectorParams(size=len(vectors[0]),distance=models.Distance.COSINE))
    import uuid
    client.upsert(COLLECTION,[models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL,d['id'])),vector=v,payload=d) for d,v in zip(docs,vectors)],wait=True)
    query=embed('Competencias técnicas, experiencia, formación, idiomas y condiciones laborales')
    hits=[]
    for kind in ('perfil','oferta'):
        ids=[d['id'] for d in docs if d['type']==kind]
        filt=models.Filter(must=[models.FieldCondition(key='id',match=models.MatchAny(any=ids))])
        points=client.query_points(COLLECTION,query=query,query_filter=filt,limit=3).points
        hits.extend([{**h.payload,'score':h.score} for h in points])
    expected={d['id']:d for d in docs}
    if len(hits)!=len(docs) or {h['id'] for h in hits}!=set(expected) or any(any(h.get(k)!=v for k,v in expected[h['id']].items()) for h in hits):
        raise ValueError('Evidencias incompletas o inconsistentes en Qdrant')
    return hits
