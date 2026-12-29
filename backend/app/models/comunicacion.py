"""Tabla de comunicaciones: historial de contactos con cada prospecto."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:  # solo para que el editor entienda la relación
    from app.models.prospecto import Prospecto


def ahora() -> datetime:
    """Fecha y hora actual (zona horaria UTC)."""
    return datetime.now(timezone.utc)


class Comunicacion(Base):
    __tablename__ = "comunicaciones"

    id: Mapped[int] = mapped_column(primary_key=True)

    prospecto_id: Mapped[int] = mapped_column(
        ForeignKey("prospectos.id", ondelete="CASCADE"), index=True
    )

    # Fecha en que ocurrió el contacto (puede ser anterior a hoy).
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=ahora, index=True
    )
    canal: Mapped[str] = mapped_column(String(30), default="whatsapp")
    resultado: Mapped[str] = mapped_column(String(40), default="sin_respuesta")
    nota: Mapped[str] = mapped_column(Text, default="")

    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)

    prospecto: Mapped["Prospecto"] = relationship(back_populates="comunicaciones")

    def __repr__(self) -> str:  # ayuda al depurar
        return (
            f"<Comunicacion id={self.id} prospecto_id={self.prospecto_id} "
            f"canal={self.canal!r}>"
        )
