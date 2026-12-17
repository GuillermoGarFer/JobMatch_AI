import csv,json,collections
from pathlib import Path
from jobmatch.features import features
D=Path(__file__).resolve().parents[1]
def test_balanceado():
 p={x['id']:x for x in json.loads((D/'data/perfiles_balanceados.json').read_text())}; o={x['id']:x for x in json.loads((D/'data/ofertas_balanceadas.json').read_text())}
 def read(path):
  with (D/path).open(encoding='utf-8') as f:return list(csv.DictReader(f))
 rows=read('data/dataset_ml_balanceado.csv'); parts=read('results/particiones_balanceadas.csv'); key=lambda x:(x['perfil_id'],x['oferta_id']); mapping={key(x):x['split'] for x in parts}
 assert len(rows)==len(mapping)==len(set(map(key,rows)))==900
 assert set(mapping)==set(map(key,rows))
 for col in ['perfil_id','oferta_id']:
  groups=collections.defaultdict(set)
  for x in parts:groups[x[col]].add(x['split'])
  assert all(len(v)==1 for v in groups.values())
 for x in rows:
  assert x['justificacion']
  assert all(float(x[k])==v for k,v in features(p[x['perfil_id']],o[x['oferta_id']]).items())
 assert collections.Counter((mapping[key(x)],x['compatibilidad']) for x in rows)=={(s,c):n for s,n in [('train',180),('validation',60),('test',60)] for c in ['alta','media','baja']}
