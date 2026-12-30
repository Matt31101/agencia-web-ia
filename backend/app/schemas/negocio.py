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
    instagram: str = Field(default="", max_length=300)
    facebook: str = Field(default="", max_length=300)
    redes_extra: str = ""
    whatsapp_web: str = Field(default="", max_length=60)
    tipo_cocina: str = Field(default="", max_length=160)
    medios_pago: str = ""
    accesibilidad: str = Field(default="", max_length=200)
    servicios: str = ""
    etiquetas: str = ""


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
    instagram: str | None = Field(default=None, max_length=300)
    facebook: str | None = Field(default=None, max_length=300)
    redes_extra: str | None = None
    whatsapp_web: str | None = Field(default=None, max_length=60)
    tipo_cocina: str | None = Field(default=None, max_length=160)
    medios_pago: str | None = None
    accesibilidad: str | None = Field(default=None, max_length=200)
    servicios: str | None = None
    etiquetas: str | None = None


class ResenaGoogle(BaseModel):
    autor: str = ""
    calificacion: float | None = None
    texto: str = ""
    fecha_relativa: str = ""
    fecha: str = ""


class NegocioSalida(NegocioBase):
    """Lo que devuelve la API. Incluye id, fechas y el último análisis."""

    id: int
    fecha_recopilacion: datetime
    creado_en: datetime
    actualizado_en: datetime

    # Datos externos (Google Places / TomTom / Geoapify), opcionales.
    proveedor_datos: str = ""
    google_place_id: str = ""
    google_maps_url: str = ""
    telefono_google: str = ""
    correo_google: str = ""
    sitio_web_google: str = ""
    direccion_google: str = ""
    categoria_google: str = ""
    latitud_google: float | None = None
    longitud_google: float | None = None
    calificacion_google: float | None = None
    total_resenas_google: int = 0
    nivel_precio_google: str = ""
    estado_google: str = ""
    tipos_google: str = ""
    resumen_google: str = ""
    horarios_google: str = ""
    resenas_google_detalle: list[ResenaGoogle] = Field(default_factory=list)
    foto_google: str = ""
    foto_google_autor: str = ""
    actualizado_google_en: datetime | None = None

    # Se calculan desde la relación con los informes de IA.
    puntaje_oportunidad: int | None = None
    fecha_analisis: datetime | None = None

    # Se calculan desde la relación con las páginas generadas.
    pagina_id: int | None = None
    fecha_pagina: datetime | None = None

    # Se calculan desde la relación con la propuesta comercial.
    propuesta_id: int | None = None
    fecha_propuesta: datetime | None = None

    # Número internacional listo para wa.me (se calcula desde el teléfono).
    whatsapp: str = ""

    # Auditoría de la web y competencia de la zona (calculadas aparte).
    web_estado: str = ""
    web_auditoria: dict = Field(default_factory=dict)
    web_revisada_en: datetime | None = None
    competencia: dict = Field(default_factory=dict)
    competencia_actualizada_en: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class RespuestaDatosGratis(BaseModel):
    """Resultado de actualizar una ficha con TomTom y/o Geoapify."""

    negocio: NegocioSalida
    proveedores: list[str] = Field(default_factory=list)
    avisos: list[str] = Field(default_factory=list)
