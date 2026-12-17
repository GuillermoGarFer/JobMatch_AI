import json
from jobmatch.config import ROOT

def test_ids():
    docs=json.loads((ROOT/"data/documentos.json").read_text(encoding="utf-8"))
    assert len({d["id"] for d in docs})==len(docs)
    assert all(d["text"] and d["owner"] for d in docs)
