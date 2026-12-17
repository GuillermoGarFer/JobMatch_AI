# JobMatch AI — inicio
Python 3.11, Docker Desktop, Ollama. Desde esta carpeta en PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d
ollama pull gemma3:4b
ollama pull nomic-embed-text
python check_env.py
python -m pytest -q
python -m jobmatch.rag
python demo.py
python eval_rag.py
python experimentos_prompt.py
```
Datos ficticios mínimos; no sirven aún para entrenar. Falta ampliar y etiquetar dataset, entrenar ML, integrar agente y evaluar. No publicar CV reales. Los resultados se generan al ejecutar; no se incluyen métricas inventadas.
