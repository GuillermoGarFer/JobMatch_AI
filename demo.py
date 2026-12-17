import json
from jobmatch.config import ROOT
from jobmatch.rag import retrieve
from jobmatch.local import chat
q = "¿Qué competencias técnicas tiene P01?"
context = retrieve(q, "P01")
print(chat((ROOT / "prompts/system.txt").read_text(encoding="utf-8"), json.dumps({"pregunta":q,"evidencias":context},ensure_ascii=False), structured=True))
