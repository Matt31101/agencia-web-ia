"""Tabla de páginas web generadas (MÓDULO D del proyecto).

Cada negocio puede tener varias versiones de su página de demostración. Se
guarda el HTML completo en la base para que la vista previa y la descarga usen
siempre la misma fuente de verdad.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.negocio import ahora

if TYPE_CHECKING:  # solo para que el editor entienda la relación
    from app.models.negocio import Negocio


class Pagina(Base):
    __tablename__ = "paginas"

    id: Mapped[int] = mapped_column(primary_key=True)

    negocio_id: Mapped[int] = mapped_column(
        ForeignKey("negocios.id", ondelete="CASCADE"), index=True
    )

    titulo: Mapped[str] = mapped_column(String(200), default="")
    slug: Mapped[str] = mapped_column(String(220), default="", index=True)
    rubro: Mapped[str] = mapped_column(String(40), default="servicios")
    # El HTML es pesado: se carga solo al ver o descargar una página, no al
    # listar negocios con su última versión.
    html: Mapped[str] = mapped_column(Text, default="", deferred=True)

    # True si la página se armó con el último informe de IA del negocio.
    usa_analisis: Mapped[bool] = mapped_column(Boolean, default=False)

    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)

    negocio: Mapped["Negocio"] = relationship(back_populates="paginas")

    def __repr__(self) -> str:  # ayuda al depurar
        return f"<Pagina id={self.id} negocio={self.negocio_id} rubro={self.rubro!r}>"
