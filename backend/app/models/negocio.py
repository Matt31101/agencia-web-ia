"""Tabla de negocios (MÓDULO B del proyecto)."""

import json
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:  # solo para que el editor entienda la relación
    from app.models.analisis import Analisis
    from app.models.pagina import Pagina
    from app.models.propuesta import Propuesta
    from app.models.prospecto import Prospecto


def ahora() -> datetime:
    """Fecha y hora actual (zona horaria UTC)."""
    return datetime.now(timezone.utc)


class Negocio(Base):
    __tablename__ = "negocios"

    id: Mapped[int] = mapped_column(primary_key=True)

    # --- Datos del negocio ---
    nombre: Mapped[str] = mapped_column(String(200), index=True)
    categoria: Mapped[str] = mapped_column(String(120), default="")
    direccion: Mapped[str] = mapped_column(String(300), default="")
    ciudad: Mapped[str] = mapped_column(String(120), default="", index=True)
    barrio: Mapped[str] = mapped_column(String(120), default="")
    telefono: Mapped[str] = mapped_column(String(60), default="")
    correo: Mapped[str] = mapped_column(String(200), default="")
    sitio_web: Mapped[str] = mapped_column(String(300), default="")
    latitud: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitud: Mapped[float | None] = mapped_column(Float, nullable=True)
    horarios: Mapped[str] = mapped_column(Text, default="")

    # --- Origen del dato ---
    fuente: Mapped[str] = mapped_column(String(80), default="manual")
    fuente_id: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)

    # --- Datos externos de fichas (Google Places / TomTom / Geoapify) ---
    # Se guardan aparte de los campos base para no pisar datos de OpenStreetMap
    # ni afectar las claves de duplicados. Los nombres *_google se conservan
    # por compatibilidad aunque también los llenen TomTom y Geoapify.
    proveedor_datos: Mapped[str] = mapped_column(String(40), default="")
    google_place_id: Mapped[str] = mapped_column(String(200), default="")
    google_maps_url: Mapped[str] = mapped_column(String(500), default="")
    telefono_google: Mapped[str] = mapped_column(String(60), default="")
    correo_google: Mapped[str] = mapped_column(String(200), default="")
    sitio_web_google: Mapped[str] = mapped_column(String(300), default="")
    direccion_google: Mapped[str] = mapped_column(String(300), default="")
    categoria_google: Mapped[str] = mapped_column(String(120), default="")
    latitud_google: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitud_google: Mapped[float | None] = mapped_column(Float, nullable=True)
    calificacion_google: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_resenas_google: Mapped[int] = mapped_column(Integer, default=0)
    nivel_precio_google: Mapped[str] = mapped_column(String(40), default="")
    estado_google: Mapped[str] = mapped_column(String(60), default="")
    tipos_google: Mapped[str] = mapped_column(Text, default="")
    resumen_google: Mapped[str] = mapped_column(Text, default="")
    horarios_google: Mapped[str] = mapped_column(Text, default="")
    resenas_google_json: Mapped[str] = mapped_column(Text, default="")
    foto_google: Mapped[str] = mapped_column(Text, default="")
    foto_google_autor: Mapped[str] = mapped_column(String(200), default="")
    actualizado_google_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Análisis ---
    estado_analisis: Mapped[str] = mapped_column(
        String(40), default="pendiente", index=True
    )
    potencial: Mapped[str] = mapped_column(
        String(20), default="desconocido", index=True
    )
    notas: Mapped[str] = mapped_column(Text, default="")

    # --- Datos extra del local (OSM, web pública y edición manual) ---
    instagram: Mapped[str] = mapped_column(String(300), default="")
    facebook: Mapped[str] = mapped_column(String(300), default="")
    redes_extra: Mapped[str] = mapped_column(Text, default="")
    whatsapp_web: Mapped[str] = mapped_column(String(60), default="")
    tipo_cocina: Mapped[str] = mapped_column(String(160), default="")
    medios_pago: Mapped[str] = mapped_column(Text, default="")
    accesibilidad: Mapped[str] = mapped_column(String(200), default="")
    servicios: Mapped[str] = mapped_column(Text, default="")
    etiquetas: Mapped[str] = mapped_column(Text, default="")

    # --- Auditoría técnica de la web pública ---
    web_estado: Mapped[str] = mapped_column(String(30), default="")
    web_auditoria_json: Mapped[str] = mapped_column(Text, default="")
    web_revisada_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Competencia y zona (OpenStreetMap) ---
    competencia_json: Mapped[str] = mapped_column(Text, default="")
    competencia_actualizada_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Búsqueda y control de duplicados (los calcula el sistema) ---
    # Todo el contenido en minúsculas y sin tildes, para buscar rápido.
    texto_busqueda: Mapped[str] = mapped_column(Text, default="", index=True)
    clave_unica: Mapped[str] = mapped_column(String(400), unique=True)
    telefono_normalizado: Mapped[str | None] = mapped_column(
        String(30), unique=True, nullable=True, index=True
    )

    # --- Fechas ---
    fecha_recopilacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=ahora
    )
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=ahora, onupdate=ahora
    )

    # Un negocio tiene un solo prospecto (su ficha de venta).
    prospecto: Mapped["Prospecto | None"] = relationship(
        back_populates="negocio",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # Una propuesta comercial editable por negocio.
    propuesta: Mapped["Propuesta | None"] = relationship(
        back_populates="negocio",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # Historial de informes de IA, del más nuevo al más viejo.
    analisis: Mapped[list["Analisis"]] = relationship(
        back_populates="negocio",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="Analisis.id.desc()",
    )

    # Historial de páginas generadas, de la más nueva a la más vieja.
    paginas: Mapped[list["Pagina"]] = relationship(
        back_populates="negocio",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="Pagina.id.desc()",
    )

    @property
    def puntaje_oportunidad(self) -> int | None:
        """Puntaje del último informe, o None si todavía no se analizó."""
        return self.analisis[0].puntaje if self.analisis else None

    @property
    def fecha_analisis(self) -> datetime | None:
        """Fecha del último informe, o None si todavía no se analizó."""
        return self.analisis[0].creado_en if self.analisis else None

    @property
    def pagina_id(self) -> int | None:
        """Id de la última página generada, o None si todavía no hay."""
        return self.paginas[0].id if self.paginas else None

    @property
    def fecha_pagina(self) -> datetime | None:
        """Fecha de la última página generada, o None si todavía no hay."""
        return self.paginas[0].creado_en if self.paginas else None

    @property
    def whatsapp(self) -> str:
        """Número internacional solo con dígitos para abrir un chat de WhatsApp."""
        from app.config import settings
        from app.services.normalizacion import numero_whatsapp

        telefono = self.telefono or self.telefono_google or self.whatsapp_web
        return numero_whatsapp(telefono, settings.pais)

    @property
    def web_auditoria(self) -> dict:
        """Resultado de la última auditoría técnica de la web."""
        if not self.web_auditoria_json:
            return {}
        try:
            datos = json.loads(self.web_auditoria_json)
        except (TypeError, ValueError):
            return {}
        return datos if isinstance(datos, dict) else {}

    @property
    def competencia(self) -> dict:
        """Resultado del último análisis de competencia de la zona."""
        if not self.competencia_json:
            return {}
        try:
            datos = json.loads(self.competencia_json)
        except (TypeError, ValueError):
            return {}
        return datos if isinstance(datos, dict) else {}

    @property
    def resenas_google_detalle(self) -> list[dict]:
        """Reseñas de Google guardadas como JSON, listas para la API."""
        if not self.resenas_google_json:
            return []
        try:
            datos = json.loads(self.resenas_google_json)
        except (TypeError, ValueError):
            return []
        return datos if isinstance(datos, list) else []

    @property
    def propuesta_id(self) -> int | None:
        """Id de la propuesta comercial, o None si todavía no se generó."""
        return self.propuesta.id if self.propuesta else None

    @property
    def fecha_propuesta(self) -> datetime | None:
        """Fecha de la última actualización de la propuesta, o None."""
        return self.propuesta.actualizado_en if self.propuesta else None

    def __repr__(self) -> str:  # ayuda al depurar
        return f"<Negocio id={self.id} nombre={self.nombre!r}>"
