import json
import pytest
from jobmatch.agente import analyze
from jobmatch.rag_agente import fragments

P=dict(id='P',area='datos',skills=['SQL'],experiencia=1,titulacion='DAM',ingles=None,ciudades=['Madrid'],jornadas=['completa'],modalidades=['remoto'],salario_min=None)
O=dict(id='O',area='datos',puesto='Analista',obligatorias=['SQL','Python'],deseables=[],experiencia=1,titulaciones=[],ingles=0,ciudad='Madrid',jornada='completa',modalidad='remoto',salario=None)

def prediction(p,o): return {'compatibilidad':'media','probabilidades':{'media':.8,'alta':.1,'baja':.1}}

def test_agente_retry():
    calls=[]
    def chat(system,user,structured):
        d=json.loads(user); calls.append(d)
        if len(calls)==1: return '{"acciones":["inventada"],"fuentes":[]}'
        if 'acciones_permitidas' not in d: return json.dumps(dict(cumplidas=['SQL'],faltantes=['Python'],fuentes=[x['id'] for x in d['evidencias'] if x['section']=='tecnica']))
        return json.dumps(dict(acciones=['skill:Python'],fuentes=[x['id'] for x in d['evidencias']]))
    r=analyze(P,O,retrieve_fn=fragments,predict_fn=prediction,chat_fn=chat)
    assert r['prediccion']['compatibilidad']=='media'
    assert r['recomendaciones']==['Desarrollar o acreditar Python.']
    assert any(t['estado']=='rechazado' for t in r['traza'])
    assert len(calls)==2
    assert r['analisis']['cumplidas']==['SQL']
    assert r['analisis']['faltantes']==['Python']

def test_agente_rechaza():
    with pytest.raises(ValueError,match='dos respuestas inválidas'):
        analyze(P,O,retrieve_fn=fragments,predict_fn=prediction,chat_fn=lambda *a,**k:'{}')

def test_fragmentos():
    docs=fragments(P,O)
    assert len({d['id'] for d in docs})==6
    assert {d['owner'] for d in docs}=={'P','O'}


def test_perfil_personalizado():
    p={**P,'id':'U123','skills':['Git','Docker','SQL']}
    o={**O,'obligatorias':['Git','Java'],'deseables':['Docker','AWS']}
    def chat(system,user,structured):
        d=json.loads(user)
        assert 'acciones_permitidas' in d
        return json.dumps(dict(acciones=['skill:Java'],fuentes=d['fuentes_requeridas']))
    r=analyze(p,o,retrieve_fn=fragments,predict_fn=prediction,chat_fn=chat)
    assert r['analisis']['cumplidas']==['Git']
    assert r['analisis']['faltantes']==['Java']
    assert any(t.get('metodo')=='python_determinista' for t in r['traza'])
