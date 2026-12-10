"""Endpoints del MÓDULO E: propuestas comerciales."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.negocio import Negocio
from app.models.propuesta import Propuesta
from app.schemas.propuesta import (
    EstadoPropuestas,
    PropuestaActualizar,
    PropuestaSalida,
)
from app.services.propuestas import (
    como_json,
    generar_contenido,
    guardar_precio_prospecto,
    marcar_propuesta_generada,
)

router = APIRouter(prefix="/api", tags=["propuestas"])


def _negocio_o_404(db: Session, negocio_id: int) -> Negocio:
    negocio = db.get(Negocio, negocio_id)
    if not negocio:
        raise HTTPException(
            status_code=404, detail=f"No existe un negocio con id {negocio_id}"
        )
    return negocio


def _propuesta_o_404(db: Session, propuesta_id: int) -> Propuesta:
    propuesta = db.get(Propuesta, propuesta_id)
    if not propuesta:
        raise HTTPException(
            status_code=404,
            detail=f"No existe una propuesta con id {propuesta_id}",
        )
    return propuesta


@router.get(
    "/propuestas/estado",
    response_model=EstadoPropuestas,
    summary="Cuántas propuestas se generaron",
)
def estado_propuestas(db: Session = Depends(get_db)) -> EstadoPropuestas:
    total = db.scalar(select(func.count()).select_from(Propuesta)) or 0
    return EstadoPropuestas(total=total)


@router.get(
    "/negocios/{negocio_id}/propuesta",
    response_model=PropuestaSalida,
    summary="Consulta la propuesta de un negocio",
)
def obtener_propuesta(
    negocio_id: int, db: Session = Depends(get_db)
) -> Propuesta:
    _negocio_o_404(db, negocio_id)
    propuesta = db.scalar(
        select(Propuesta).where(Propuesta.negocio_id == negocio_id)
    )
    if not propuesta:
        raise HTTPException(
            status_code=404,
            detail="Todavía no hay una propuesta para este negocio.",
        )
    return propuesta


@router.post(
    "/negocios/{negocio_id}/propuesta",
    response_model=PropuestaSalida,
    summary="Genera o regenera la propuesta de un negocio",
)
def generar_propuesta(
    negocio_id: int, db: Session = Depends(get_db)
) -> Propuesta:
    negocio = _negocio_o_404(db, negocio_id)

    # Ambas listas vienen ordenadas de lo más nuevo a lo más viejo.
    analisis = negocio.analisis[0] if negocio.analisis else None
    pagina = negocio.paginas[0] if negocio.paginas else None
    contenido = generar_contenido(negocio, analisis, pagina)

    propuesta = db.scalar(
        select(Propuesta).where(Propuesta.negocio_id == negocio.id)
    )
    if propuesta is None:
        propuesta = Propuesta(negocio_id=negocio.id)
        db.add(propuesta)

    propuesta.titulo = contenido.titulo
    propuesta.problemas = como_json(contenido.problemas)
    propuesta.solucion = contenido.solucion
    propuesta.funcionalidades = como_json(contenido.funcionalidades)
    propuesta.precio = contenido.precio
    propuesta.mensaje = contenido.mensaje
    propuesta.usa_analisis = contenido.usa_analisis
    propuesta.analisis_id = analisis.id if analisis else None
    propuesta.pagina_id = pagina.id if pagina else None

    marcar_propuesta_generada(db, negocio, contenido.precio)
    db.commit()
    db.refresh(propuesta)
    return propuesta


@router.get(
    "/propuestas/{propuesta_id}",
    response_model=PropuestaSalida,
    summary="Detalle de una propuesta",
)
def detalle_propuesta(
    propuesta_id: int, db: Session = Depends(get_db)
) -> Propuesta:
    return _propuesta_o_404(db, propuesta_id)


@router.patch(
    "/propuestas/{propuesta_id}",
    response_model=PropuestaSalida,
    summary="Guarda el precio y el mensaje editados",
)
def actualizar_propuesta(
    propuesta_id: int,
    datos: PropuestaActualizar,
    db: Session = Depends(get_db),
) -> Propuesta:
    propuesta = _propuesta_o_404(db, propuesta_id)
    cambios = datos.model_dump(exclude_unset=True)

    if "precio" in cambios:
        propuesta.precio = cambios["precio"]
    if "mensaje" in cambios:
        propuesta.mensaje = cambios["mensaje"] or ""

    # Si se generó una demo después de la propuesta, se vincula al guardar.
    negocio = db.get(Negocio, propuesta.negocio_id)
    if negocio and negocio.paginas:
        propuesta.pagina_id = negocio.paginas[0].id

    if negocio:
        guardar_precio_prospecto(db, negocio, propuesta.precio)

    db.commit()
    db.refresh(propuesta)
    return propuesta
