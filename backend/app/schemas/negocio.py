"""Esquemas de validación para negocios."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EstadoAnalisis = Literal["pendiente", "analizado", "error"]
NivelPotencial = Literal["desconocido", "bajo", "medio", "alto"]


class NegocioBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    categoria: str = Field(default="", max_length=120)
    direccion: str = Field(default="", max_length=300)
    ciudad: str = Field(default="", max_length=120)
    barrio: str = Field(default="", max_length=120)
    telefono: str = Field(default="", max_length=60)
    correo: str = Field(default="", max_length=200)
    sitio_web: str = Field(default="", max_length=300)
    latitud: float | None = Field(default=None, ge=-90, le=90)
    longitud: float | None = Field(default=None, ge=-180, le=180)
    horarios: str = ""
    fuente: str = Field(default="manual", max_length=80)
    fuente_id: str | None = Field(default=None, max_length=200)
    estado_analisis: EstadoAnalisis = "pendiente"
    potencial: NivelPotencial = "desconocido"
    notas: str = ""


class NegocioCrear(NegocioBase):
    """Datos que se envían para crear un negocio."""


class NegocioActualizar(BaseModel):
    """Todos los campos son opcionales: solo se cambia lo que se envía."""

    nombre: str | None = Field(default=None, min_length=1, max_length=200)
    categoria: str | None = Field(default=None, max_length=120)
    direccion: str | None = Field(default=None, max_length=300)
    ciudad: str | None = Field(default=None, max_length=120)
    barrio: str | None = Field(default=None, max_length=120)
    telefono: str | None = Field(default=None, max_length=60)
    correo: str | None = Field(default=None, max_length=200)
    sitio_web: str | None = Field(default=None, max_length=300)
    latitud: float | None = Field(default=None, ge=-90, le=90)
    longitud: float | None = Field(default=None, ge=-180, le=180)
    horarios: str | None = None
    fuente: str | None = Field(default=None, max_length=80)
    fuente_id: str | None = Field(default=None, max_length=200)
    estado_analisis: EstadoAnalisis | None = None
    potencial: NivelPotencial | None = None
    notas: str | None = None


class NegocioSalida(NegocioBase):
    """Lo que devuelve la API. Incluye id, fechas y el último análisis."""

    id: int
    fecha_recopilacion: datetime
    creado_en: datetime
    actualizado_en: datetime

    # Se calculan desde la relación con los informes de IA.
    puntaje_oportunidad: int | None = None
    fecha_analisis: datetime | None = None

    # Se calculan desde la relación con las páginas generadas.
    pagina_id: int | None = None
    fecha_pagina: datetime | None = None

    # Se calculan desde la relación con la propuesta comercial.
    propuesta_id: int | None = None
    fecha_propuesta: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
