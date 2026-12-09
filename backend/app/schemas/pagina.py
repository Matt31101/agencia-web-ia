"""Esquemas de validación para las páginas web generadas."""

from datetime import datetime

from pydantic import BaseModel


class PaginaSalida(BaseModel):
    """Metadatos de una página. El HTML se pide aparte para no cargarlo dos veces."""

    id: int
    negocio_id: int
    titulo: str
    slug: str
    rubro: str
    usa_analisis: bool
    creado_en: datetime
    url_vista: str
    url_descarga: str


class EstadoPaginas(BaseModel):
    """Resumen para el panel de control."""

    total: int
