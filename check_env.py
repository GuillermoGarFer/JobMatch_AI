import requests
from jobmatch.local import embed, chat
from jobmatch.config import QDRANT
r = requests.get(QDRANT + "/collections", timeout=10)
r.raise_for_status()
print("Qdrant OK")
print("Dimensiones embedding:", len(embed("Python y SQL")))
print("LLM:", chat("Responde brevemente", "Di OK"))
