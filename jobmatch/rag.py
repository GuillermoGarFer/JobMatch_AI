import json
from qdrant_client import QdrantClient, models
from .config import ROOT, QDRANT, COLLECTION, TOP_K
from .local import embed

def index():
    docs = json.loads((ROOT / "data/documentos.json").read_text(encoding="utf-8"))
    client = QdrantClient(url=QDRANT)
    vectors = [embed(d["text"]) for d in docs]
    # Colección exclusiva de demostración: se reconstruye al indexar.
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(COLLECTION, vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE))
    client.upsert(COLLECTION, [models.PointStruct(id=i, vector=v, payload=d) for i,(v,d) in enumerate(zip(vectors,docs))])
    print("Fragmentos indexados:", len(docs))

def retrieve(question, owner, k=TOP_K):
    client = QdrantClient(url=QDRANT)
    filt = models.Filter(must=[models.FieldCondition(key="owner", match=models.MatchValue(value=owner))])
    hits = client.query_points(COLLECTION, query=embed(question), query_filter=filt, limit=k).points
    return [{**h.payload, "score":h.score} for h in hits]

if __name__ == "__main__":
    index()
    print(retrieve("¿Qué lenguajes conoce?", "P01"))
