import json
from jobmatch.config import ROOT
from jobmatch.local import chat
q='Evidencia: el candidato conoce SQL. No consta Python. ¿Conoce Python?'
rows=[]
for name,system,seed,temp in [("base","Responde",42,0),("control",(ROOT/"prompts/system.txt").read_text(encoding="utf-8"),42,0),("repeticion",(ROOT/"prompts/system.txt").read_text(encoding="utf-8"),42,0),("seed",(ROOT/"prompts/system.txt").read_text(encoding="utf-8"),123,0),("temperatura",(ROOT/"prompts/system.txt").read_text(encoding="utf-8"),42,0.7)]:
    rows.append(dict(nombre=name,system=system,seed=seed,temperature=temp,input=q,respuesta=chat(system,q,seed,temp)))
    (ROOT/"results/prompt.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    print(name,rows[-1]["respuesta"])
