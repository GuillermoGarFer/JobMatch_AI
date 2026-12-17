"""CLI: usa identificadores del dataset balanceado o una pareja de ejemplo."""
import argparse
import json
from datetime import datetime
from jobmatch.config import ROOT
from jobmatch.agente import analyze

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--perfil',default='B075'); parser.add_argument('--oferta',default='BOf280')
    args=parser.parse_args()
    def load(name,id):
        rows=json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
        return next((r for r in rows if r['id']==id),None)
    p=load('perfiles_balanceados.json',args.perfil); o=load('ofertas_balanceadas.json',args.oferta)
    if p is None or o is None: parser.error('Identificador de perfil u oferta inexistente')
    result=analyze(p,o)
    out=ROOT/'results'/'agente'; out.mkdir(parents=True,exist_ok=True)
    path=out/f'{datetime.now():%Y%m%d_%H%M%S_%f}.json'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('evidencias','traza')},ensure_ascii=False,indent=2))
    print('Informe completo:',path)
if __name__=='__main__': main()
