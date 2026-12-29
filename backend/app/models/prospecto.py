"""Tabla de prospectos: la ficha comercial de cada negocio (MÓDULO F)."""

from datetime import date, datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.comunicacion import Comunicacion
    from app.models.negocio import Negocio


def ahora() -> datetime:
    return datetime.now(timezone.utc)


class Prospecto(Base):
    __tablename__ = "prospectos"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Cada negocio tiene exactamente un prospecto (unique=True).
    negocio_id: Mapped[int] = mapped_column(
        ForeignKey("negocios.id", ondelete="CASCADE"), unique=True, index=True
    )

    # nuevo | analizado | propuesta_generada | contactado | interesado | cliente | rechazado
    estado: Mapped[str] = mapped_column(String(40), default="nuevo", index=True)

    precio_propuesto: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Dinero cobrado realmente; no se mezcla con el precio ofrecido.
    ingreso_registrado_usd: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    notas: Mapped[str] = mapped_column(Text, default="")
    proximo_contacto: Mapped[date | None] = mapped_column(Date, nullable=True)

    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=ahora, onupdate=ahora
    )

    negocio: Mapped["Negocio"] = relationship(back_populates="prospecto")

    # Historial de contactos registrados (se borra junto con el prospecto).
    comunicaciones: Mapped[list["Comunicacion"]] = relationship(
        back_populates="prospecto",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Prospecto id={self.id} negocio_id={self.negocio_id} estado={self.estado!r}>"
