# Interfaz local

Instalar: `python -m pip install -r requirements.txt`.
Arrancar: `python -m streamlit run app.py`.
Mantener Ollama y Qdrant activos para el análisis. El ranking usa inferencia vectorizada sin LLM. Los perfiles personalizados son de sesión, no modifican el dataset. Los informes y fragmentos pueden persistir localmente. Las ofertas son sintéticas y no se envían candidaturas. Las probabilidades no están calibradas. El modelo no se reentrena desde la interfaz.
