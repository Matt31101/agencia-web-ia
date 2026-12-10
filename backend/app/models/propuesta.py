"""Tabla de propuestas comerciales (MÓDULO E del proyecto).

Hay una sola propuesta editable por negocio. Se arma con los datos públicos del
negocio, su último informe de IA y su última página de demostración. El dueño
puede cambiar el precio y el mensaje; nada se envía automáticamente.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.negocio import ahora

if TYPE_CHECKING:  # solo para que el editor entienda la relación
    from app.models.negocio import Negocio


class Propuesta(Base):
    __tablename__ = "propuestas"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Cada negocio tiene exactamente una propuesta (unique=True).
    negocio_id: Mapped[int] = mapped_column(
        ForeignKey("negocios.id", ondelete="CASCADE"), unique=True, index=True
    )

    titulo: Mapped[str] = mapped_column(String(200), default="")
    # Listas guardadas como JSON de texto: sirven igual en SQLite y PostgreSQL.
    problemas: Mapped[str] = mapped_column(Text, default="[]")
    solucion: Mapped[str] = mapped_column(Text, default="")
    funcionalidades: Mapped[str] = mapped_column(Text, default="[]")

    # El dueño puede cambiar el precio; si la IA no dio un rango, queda vacío.
    precio: Mapped[float | None] = mapped_column(Float, nullable=True)
    mensaje: Mapped[str] = mapped_column(Text, default="")

    # Origen del contenido, para mostrarlo en la interfaz.
    usa_analisis: Mapped[bool] = mapped_column(Boolean, default=False)
    analisis_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("analisis.id", ondelete="SET NULL"), nullable=True
    )
    pagina_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("paginas.id", ondelete="SET NULL"), nullable=True
    )

    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=ahora, onupdate=ahora
    )

    negocio: Mapped["Negocio"] = relationship(back_populates="propuesta")

    def __repr__(self) -> str:  # ayuda al depurar
        return f"<Propuesta id={self.id} negocio={self.negocio_id} precio={self.precio}>"
