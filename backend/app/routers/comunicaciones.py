"""Endpoints del historial de contactos de cada prospecto."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.comunicacion import Comunicacion
from app.models.prospecto import Prospecto
from app.schemas.comunicacion import ComunicacionCrear, ComunicacionSalida

router = APIRouter(prefix="/api", tags=["comunicaciones"])


def obtener_prospecto_o_404(db: Session, prospecto_id: int) -> Prospecto:
    prospecto = db.get(Prospecto, prospecto_id)
    if not prospecto:
        raise HTTPException(
            status_code=404,
            detail=f"No existe un prospecto con id {prospecto_id}",
        )
    return prospecto


@router.get(
    "/prospectos/{prospecto_id}/comunicaciones",
    response_model=list[ComunicacionSalida],
    summary="Historial de contactos de un prospecto",
)
def listar(prospecto_id: int, db: Session = Depends(get_db)) -> list[Comunicacion]:
    obtener_prospecto_o_404(db, prospecto_id)
    consulta = (
        select(Comunicacion)
        .where(Comunicacion.prospecto_id == prospecto_id)
        .order_by(Comunicacion.fecha.desc(), Comunicacion.id.desc())
    )
    return list(db.scalars(consulta).all())


@router.post(
    "/prospectos/{prospecto_id}/comunicaciones",
    response_model=ComunicacionSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Registra un contacto y, si se indica, actualiza el estado",
)
def crear(
    prospecto_id: int,
    datos: ComunicacionCrear,
    db: Session = Depends(get_db),
) -> Comunicacion:
    prospecto = obtener_prospecto_o_404(db, prospecto_id)

    valores = datos.model_dump(exclude={"estado_nuevo"})
    if valores.get("fecha") is None:
        valores.pop("fecha", None)

    comunicacion = Comunicacion(prospecto_id=prospecto.id, **valores)
    db.add(comunicacion)

    if datos.estado_nuevo is not None:
        prospecto.estado = datos.estado_nuevo

    db.commit()
    db.refresh(comunicacion)
    return comunicacion


@router.delete(
    "/comunicaciones/{comunicacion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Elimina un registro del historial",
)
def eliminar(comunicacion_id: int, db: Session = Depends(get_db)) -> Response:
    comunicacion = db.get(Comunicacion, comunicacion_id)
    if not comunicacion:
        raise HTTPException(
            status_code=404,
            detail=f"No existe una comunicación con id {comunicacion_id}",
        )
    db.delete(comunicacion)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
