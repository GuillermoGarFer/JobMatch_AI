import requests
from .config import OLLAMA, LLM, EMBED, SEED, TEMPERATURE

def embed(text):
    r = requests.post(OLLAMA + "/api/embed", json={"model": EMBED, "input": text}, timeout=180)
    r.raise_for_status()
    return r.json()["embeddings"][0]

def chat(system, user, seed=SEED, temperature=TEMPERATURE, structured=False):
    payload = {"model": LLM, "stream": False, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": user}],
        "options": {"seed": seed, "temperature": temperature, "num_predict": 512}}
    if structured:
        payload["format"] = "json"
    r = requests.post(OLLAMA + "/api/chat", json=payload, timeout=300)
    r.raise_for_status()
    return r.json()["message"]["content"]
