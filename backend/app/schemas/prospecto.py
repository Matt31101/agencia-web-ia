"""Esquemas de validación para prospectos."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.negocio import NegocioSalida

EstadoProspecto = Literal[
    "nuevo",
    "analizado",
    "propuesta_generada",
    "contactado",
    "interesado",
    "cliente",
    "rechazado",
]


class ProspectoCrear(BaseModel):
    negocio_id: int = Field(gt=0)
    estado: EstadoProspecto = "nuevo"
    precio_propuesto: float | None = Field(default=None, ge=0)
    notas: str = ""
    proximo_contacto: date | None = None


class ProspectoActualizar(BaseModel):
    estado: EstadoProspecto | None = None
    precio_propuesto: float | None = Field(default=None, ge=0)
    ingreso_registrado_usd: float | None = Field(default=None, ge=0)
    notas: str | None = None
    proximo_contacto: date | None = None


class ProspectoSalida(BaseModel):
    id: int
    negocio_id: int
    estado: EstadoProspecto
    precio_propuesto: float | None
    ingreso_registrado_usd: float | None
    notas: str
    proximo_contacto: date | None
    creado_en: datetime
    actualizado_en: datetime
    negocio: NegocioSalida | None = None

    model_config = ConfigDict(from_attributes=True)
