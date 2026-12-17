# Integración del agente

El orquestador recupera evidencias, solicita análisis estructurado a Gemma3, valida competencias, ejecuta el clasificador entrenado y solicita una selección de acciones. La validación determinista comprueba claves, competencias y fuentes. Se permite un reintento por etapa; si falla, se aborta. No se permite texto libre de recomendaciones: se renderizan acciones verificables. El clasificador conserva su salida y no se interpreta como probabilidad de contratación.

## RAG
Colección independiente jobmatch_agente_v1, embeddings nomic-embed-text, similitud coseno. Chunking semántico por entidad: tres secciones por perfil y tres por oferta, sin solapamiento. Se indexan bajo demanda seis fragmentos JSON, con identificador de contenido versionado. Se recuperan tres por entidad con filtro exacto de IDs y se comprueba integridad. Esto prioriza cobertura de una pareja conocida, no mide todavía la búsqueda global de ofertas ni discrimina relevancia entre muchos documentos. El RAG inicial permanece intacto. No se requiere reindexarlo. No se ha realizado aún la comparación de tamaños de chunk.

## Ejecución
`python -u ejecutar_agente.py --perfil B075 --oferta BOf280` requiere Ollama, Qdrant y models/mejor_modelo.joblib. Los informes exitosos se guardan en results/agente con fecha, evidencias, puntuaciones y traza. Los fallos abortan con error; no se guardan todavía trazas de ejecuciones fallidas. Las pruebas unitarias usan dobles de servicios; no sustituyen una prueba real de integración. El modelo tiene etiquetas provisionales basadas en reglas. La evaluación humana independiente sigue pendiente.
