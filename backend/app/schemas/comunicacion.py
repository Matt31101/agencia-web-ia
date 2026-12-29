"""Esquemas de validación para el historial de comunicaciones."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.prospecto import EstadoProspecto

CanalComunicacion = Literal[
    "whatsapp",
    "llamada",
    "correo",
    "reunion",
    "presencial",
    "otro",
]

ResultadoComunicacion = Literal[
    "sin_respuesta",
    "respondio",
    "interesado",
    "reunion_agendada",
    "cliente_cerrado",
    "no_interesado",
    "otro",
]


class ComunicacionCrear(BaseModel):
    canal: CanalComunicacion = "whatsapp"
    resultado: ResultadoComunicacion = "sin_respuesta"
    nota: str = Field(default="", max_length=2000)
    fecha: datetime | None = None
    # Opcional: si se envía, actualiza el estado del proceso en la misma operación.
    estado_nuevo: EstadoProspecto | None = None


class ComunicacionSalida(BaseModel):
    id: int
    prospecto_id: int
    fecha: datetime
    canal: CanalComunicacion
    resultado: ResultadoComunicacion
    nota: str
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)
