import json
from jobmatch.config import ROOT
from jobmatch.rag import retrieve
from jobmatch.local import chat
cases=json.loads((ROOT / "data/preguntas.json").read_text(encoding="utf-8"))
rows=[]
for c in cases:
    hits=retrieve(c["pregunta"],c["owner"])
    answer=chat((ROOT / "prompts/system.txt").read_text(encoding="utf-8"),json.dumps({"pregunta":c["pregunta"],"evidencias":hits},ensure_ascii=False),structured=True)
    rows.append({**c,"recuperado":any(h["id"]==c["fuente"] for h in hits),"hits":hits,"respuesta":answer,"acierto_generacion":None})
(ROOT / "results/rag.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print("Hit rate:",sum(r["recuperado"] for r in rows)/len(rows),"; revisar generación manualmente")
