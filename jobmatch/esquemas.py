"""Contratos estrictos de salida del LLM."""
from pydantic import BaseModel, ConfigDict

class Analisis(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    cumplidas:list[str]
    faltantes:list[str]
    fuentes:list[str]

class Recomendacion(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    acciones:list[str]
    fuentes:list[str]
