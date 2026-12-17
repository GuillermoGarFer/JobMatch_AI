"""Generación sintética estratificada; etiquetas de reglas, no de evaluación humana."""
import csv,json,random,collections
from pathlib import Path
from jobmatch.features import features
from jobmatch.criterios_provisionales import assess
ROOT=Path(__file__).resolve().parent
AREAS={'desarrollo':['Python','Java','Git','SQL','REST','Docker','JavaScript','Spring'],'datos':['Python','SQL','Power BI','Excel','Pandas','ETL','Spark','Git'],'soporte':['Windows','Redes','Ticketing','Linux','Office','Active Directory','Hardware','ITIL'],'sistemas':['Linux','Redes','Docker','AWS','Bash','Windows','Ansible','Kubernetes'],'ciberseguridad':['Redes','Linux','SIEM','Python','Firewall','Wireshark','IAM','Respuesta incidentes']}
CITIES=['Madrid','Barcelona','Valencia']; MODES=['presencial','hibrido','remoto']; DEGREES=['DAM','DAW','ASIR','Grado']
def write(path,rows):
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def main():
 r=random.Random(42); profiles=[]; offers=[]; rows=[]; splits=[]
 for split,n,target in [('train',36,180),('validation',20,60),('test',20,60)]:
  pp=[]; oo=[]
  for area,pool in AREAS.items():
   for i in range(n):
    exp=r.choice([0,1,2,3,5,7]); pp.append(dict(id=f'B{len(profiles)+len(pp)+1:03}',area=area,skills=sorted(r.sample(pool,r.randint(4,8))),experiencia=exp,titulacion=r.choice(DEGREES+[None]),ingles=r.choice([None,1,2,3,3]),ciudades=r.sample(CITIES,r.choice([1,2,3])),jornadas=r.choice([['completa'],['parcial'],['completa','parcial']]),modalidades=r.sample(MODES,r.choice([1,2,3])),salario_min=r.choice([None,18000,22000,28000,34000])))
   for i in range(n*2):
    exp=r.choice([0,1,2,3,5,6]); req=r.sample(pool,r.randint(1,4)); oo.append(dict(id=f'BOf{len(offers)+len(oo)+1:03}',area=area,puesto=f'{area.capitalize()} {"junior" if exp<2 else "intermedio" if exp<5 else "senior"}',obligatorias=req,deseables=r.sample([x for x in pool if x not in req],2),experiencia=exp,titulaciones=r.choice([[],[],DEGREES,['Grado']]),ingles=r.choice([0,0,1,2]),ciudad=r.choice(CITIES),jornada=r.choice(['completa','parcial']),modalidad=r.choice(MODES),salario=r.choice([None,24000+exp*4000,30000+exp*4000])))
  buckets=collections.defaultdict(list)
  for p in pp:
   for o in oo:
    label,reason=assess(p,o); buckets[label].append(dict(perfil_id=p['id'],oferta_id=o['id'],**features(p,o),compatibilidad=label,justificacion=reason))
  for label in ['alta','media','baja']:
   assert len(buckets[label])>=target,(split,label,len(buckets[label]))
   chosen=r.sample(buckets[label],target); rows.extend(chosen); splits.extend(dict(perfil_id=x['perfil_id'],oferta_id=x['oferta_id'],split=split,origen='reglas_provisionales') for x in chosen)
  profiles.extend(pp); offers.extend(oo)
 r.shuffle(rows)
 for folder in ['data','results']: (ROOT/folder).mkdir(exist_ok=True)
 for name,data in [('perfiles_balanceados',profiles),('ofertas_balanceadas',offers)]: (ROOT/'data'/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 write(ROOT/'data/dataset_ml_balanceado.csv',rows); write(ROOT/'results/particiones_balanceadas.csv',splits)
 print(len(profiles),len(offers),len(rows),collections.Counter(x['compatibilidad'] for x in rows))
if __name__=='__main__': main()
