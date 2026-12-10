"""Esquemas de validación para las propuestas comerciales."""

from datetime import datetime
import json

from pydantic import BaseModel, ConfigDict, Field, field_validator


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


class PropuestaSalida(BaseModel):
    """Propuesta completa tal como la consume la interfaz."""

    id: int
    negocio_id: int
    titulo: str
    problemas: list[str]
    solucion: str
    funcionalidades: list[str]
    precio: float | None
    mensaje: str
    usa_analisis: bool
    analisis_id: int | None
    pagina_id: int | None
    creado_en: datetime
    actualizado_en: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("problemas", "funcionalidades", mode="before")
    @classmethod
    def convertir_listas(cls, valor: object) -> list[str]:
        return _como_lista(valor)


class PropuestaActualizar(BaseModel):
    """Solo se editan el precio y el mensaje."""

    precio: float | None = Field(default=None, ge=0, le=1_000_000)
    mensaje: str | None = Field(default=None, max_length=4000)


class EstadoPropuestas(BaseModel):
    """Resumen para el panel de control."""

    total: int
