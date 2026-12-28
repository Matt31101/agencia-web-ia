"""Esquemas del MÓDULO A: buscador de negocios."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.negocio import NegocioSalida


class BusquedaEntrada(BaseModel):
    ciudad: str = Field(default="Montevideo", min_length=1, max_length=120)
    barrio: str = Field(default="", max_length=120)
    categoria: str = Field(default="Restaurante", max_length=120)
    radio_km: float = Field(default=1.5, gt=0, le=20)
    cantidad: int = Field(default=20, ge=1, le=100)
    simular: bool = Field(
        default=False,
        description="Usa datos de prueba en vez de internet (para probar sin conexión).",
    )


class CentroBusqueda(BaseModel):
    lat: float
    lon: float
    etiqueta: str


class ResultadoBusqueda(BaseModel):
    modo: Literal["openstreetmap", "simulacion"]
    lugar: str
    centro: CentroBusqueda
    encontrados: int
    nuevos: int
    duplicados: int
    actualizados: int = 0
    excel_actualizado: bool = False
    negocios: list[NegocioSalida]
