"""Endpoints del MÓDULO C: análisis de presencia digital con IA."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.analisis import Analisis
from app.models.negocio import Negocio
from app.schemas.analisis import AnalisisSalida, EstadoIA
from app.services.analista import ErrorAnalisis, analizar_negocio

router = APIRouter(prefix="/api", tags=["análisis"])


def _negocio_o_404(db: Session, negocio_id: int) -> Negocio:
    negocio = db.get(Negocio, negocio_id)
    if not negocio:
        raise HTTPException(
            status_code=404, detail=f"No existe un negocio con id {negocio_id}"
        )
    return negocio


@router.get("/analisis/estado", response_model=EstadoIA, summary="Estado de la IA")
def estado_ia(db: Session = Depends(get_db)) -> EstadoIA:
    """Indica si la clave está configurada y cuántos informes existen."""
    total_analisis = db.scalar(select(func.count()).select_from(Analisis)) or 0
    analizados = (
        db.scalar(
            select(func.count())
            .select_from(Negocio)
            .where(Negocio.estado_analisis == "analizado")
        )
        or 0
    )

    return EstadoIA(
        ia_configurada=bool(settings.gemini_api_key.strip()),
        modelo=settings.ai_model,
        analisis_guardados=total_analisis,
        negocios_analizados=analizados,
    )


@router.get(
    "/negocios/{negocio_id}/analisis",
    response_model=list[AnalisisSalida],
    summary="Historial de informes de un negocio",
)
def historial(negocio_id: int, db: Session = Depends(get_db)) -> list[Analisis]:
    _negocio_o_404(db, negocio_id)
    consulta = (
        select(Analisis)
        .where(Analisis.negocio_id == negocio_id)
        .order_by(Analisis.id.desc())
        .limit(20)
    )
    return list(db.scalars(consulta).all())


@router.post(
    "/negocios/{negocio_id}/analisis",
    response_model=AnalisisSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Analiza un negocio con IA (audita su web y guarda el informe)",
)
async def analizar(negocio_id: int, db: Session = Depends(get_db)) -> Analisis:
    negocio = _negocio_o_404(db, negocio_id)

    try:
        return await analizar_negocio(db, negocio)
    except ErrorAnalisis as error:
        if error.marcar_error:
            negocio.estado_analisis = "error"
            db.commit()
        raise HTTPException(
            status_code=error.codigo, detail={"mensaje": error.mensaje}
        )
