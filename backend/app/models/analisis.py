"""Tabla de informes de análisis (MÓDULO C del proyecto).

Cada negocio puede tener varios informes a lo largo del tiempo. Se guarda el
último y el historial completo, para poder comparar cuando la web cambie.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.negocio import ahora

if TYPE_CHECKING:  # solo para que el editor entienda la relación
    from app.models.negocio import Negocio


class Analisis(Base):
    __tablename__ = "analisis"

    id: Mapped[int] = mapped_column(primary_key=True)

    negocio_id: Mapped[int] = mapped_column(
        ForeignKey("negocios.id", ondelete="CASCADE"), index=True
    )

    # --- Resultado comercial ---
    puntaje: Mapped[int] = mapped_column(Integer, default=0)  # 0 a 100
    nivel_oportunidad: Mapped[str] = mapped_column(String(20), default="bajo")
    resumen: Mapped[str] = mapped_column(Text, default="")

    # Listas guardadas como JSON de texto: sirven igual en SQLite y PostgreSQL.
    fortalezas: Mapped[str] = mapped_column(Text, default="[]")
    debilidades: Mapped[str] = mapped_column(Text, default="[]")
    oportunidades: Mapped[str] = mapped_column(Text, default="[]")
    servicios_recomendados: Mapped[str] = mapped_column(Text, default="[]")

    precio_sugerido: Mapped[str] = mapped_column(String(120), default="")
    diseno_ideal: Mapped[str] = mapped_column(Text, default="")

    # --- Datos objetivos de la auditoría (velocidad, HTTPS, etc.) ---
    datos_tecnicos: Mapped[str] = mapped_column(Text, default="{}")
    modelo: Mapped[str] = mapped_column(String(120), default="")
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)

    negocio: Mapped["Negocio"] = relationship(back_populates="analisis")

    def __repr__(self) -> str:  # ayuda al depurar
        return f"<Analisis id={self.id} negocio={self.negocio_id} puntaje={self.puntaje}>"
