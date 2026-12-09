"""Esquemas de validación para los informes de análisis."""

from datetime import datetime
import json

from pydantic import BaseModel, ConfigDict, field_validator


def _como_lista(valor: object) -> list[str]:
    """Convierte el JSON guardado en la base en una lista de textos."""
    if isinstance(valor, list):
        return [str(elemento) for elemento in valor]
    if isinstance(valor, str):
        try:
            datos = json.loads(valor)
        except (TypeError, ValueError):
            return []
        if isinstance(datos, list):
            return [str(elemento) for elemento in datos]
    return []


def _como_diccionario(valor: object) -> dict:
    """Convierte el JSON guardado en la base en un diccionario."""
    if isinstance(valor, dict):
        return valor
    if isinstance(valor, str):
        try:
            datos = json.loads(valor)
        except (TypeError, ValueError):
            return {}
        if isinstance(datos, dict):
            return datos
    return {}


class AnalisisSalida(BaseModel):
    """Informe completo tal como lo consume la interfaz."""

    id: int
    negocio_id: int
    puntaje: int
    nivel_oportunidad: str
    resumen: str
    fortalezas: list[str]
    debilidades: list[str]
    oportunidades: list[str]
    servicios_recomendados: list[str]
    precio_sugerido: str
    diseno_ideal: str
    datos_tecnicos: dict
    modelo: str
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator(
        "fortalezas",
        "debilidades",
        "oportunidades",
        "servicios_recomendados",
        mode="before",
    )
    @classmethod
    def convertir_listas(cls, valor: object) -> list[str]:
        return _como_lista(valor)

    @field_validator("datos_tecnicos", mode="before")
    @classmethod
    def convertir_datos_tecnicos(cls, valor: object) -> dict:
        return _como_diccionario(valor)


class EstadoIA(BaseModel):
    """Si la IA está configurada y cuántos informes existen."""

    ia_configurada: bool
    modelo: str
    analisis_guardados: int
    negocios_analizados: int
