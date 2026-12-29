"""Endpoints del MÓDULO F: prospectos y su seguimiento."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.constantes import (
    CANALES_COMUNICACION,
    ESTADOS_PROSPECTO,
    ETIQUETAS_CANAL,
    ETIQUETAS_ESTADO,
    ETIQUETAS_RESULTADO,
    FUENTES_PRUEBA,
    RESULTADOS_COMUNICACION,
)
from app.database import get_db
from app.models.negocio import Negocio
from app.models.prospecto import Prospecto
from app.schemas.prospecto import (
    ProspectoActualizar,
    ProspectoCrear,
    ProspectoSalida,
)

router = APIRouter(prefix="/api/prospectos", tags=["prospectos"])


def obtener_o_404(db: Session, prospecto_id: int) -> Prospecto:
    prospecto = db.get(Prospecto, prospecto_id)
    if not prospecto:
        raise HTTPException(
            status_code=404, detail=f"No existe un prospecto con id {prospecto_id}"
        )
    return prospecto


@router.get("/estados", summary="Estados, canales y resultados del proceso")
def estados() -> dict:
    return {
        "estados": ESTADOS_PROSPECTO,
        "etiquetas": ETIQUETAS_ESTADO,
        "canales": CANALES_COMUNICACION,
        "etiquetas_canal": ETIQUETAS_CANAL,
        "resultados": RESULTADOS_COMUNICACION,
        "etiquetas_resultado": ETIQUETAS_RESULTADO,
    }


@router.get("", response_model=list[ProspectoSalida], summary="Lista prospectos")
def listar(
    estado: str | None = Query(None, description="Filtra por estado"),
    incluir_prueba: bool = Query(
        True, description="Incluir prospectos de negocios de ejemplo y simulación"
    ),
    db: Session = Depends(get_db),
) -> list[Prospecto]:
    consulta = (
        select(Prospecto)
        .options(joinedload(Prospecto.negocio))
        .order_by(Prospecto.actualizado_en.desc())
    )
    if estado:
        consulta = consulta.where(Prospecto.estado == estado)
    if not incluir_prueba:
        reales = select(Negocio.id).where(~Negocio.fuente.in_(FUENTES_PRUEBA))
        consulta = consulta.where(Prospecto.negocio_id.in_(reales))
    return list(db.scalars(consulta).all())


@router.post(
    "",
    response_model=ProspectoSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Crea manualmente el prospecto de un negocio",
)
def crear(datos: ProspectoCrear, db: Session = Depends(get_db)) -> Prospecto:
    if not db.get(Negocio, datos.negocio_id):
        raise HTTPException(
            status_code=404, detail=f"No existe el negocio {datos.negocio_id}"
        )

    existente = db.scalars(
        select(Prospecto).where(Prospecto.negocio_id == datos.negocio_id)
    ).first()
    if existente:
        raise HTTPException(
            status_code=409,
            detail={
                "mensaje": "Ese negocio ya tiene un prospecto.",
                "prospecto_id": existente.id,
            },
        )

    prospecto = Prospecto(**datos.model_dump())
    db.add(prospecto)
    db.commit()
    db.refresh(prospecto)
    return prospecto


@router.get("/{prospecto_id}", response_model=ProspectoSalida)
def detalle(prospecto_id: int, db: Session = Depends(get_db)) -> Prospecto:
    return obtener_o_404(db, prospecto_id)


@router.patch(
    "/{prospecto_id}",
    response_model=ProspectoSalida,
    summary="Cambia estado, precio, notas o próximo contacto",
)
def actualizar(
    prospecto_id: int, datos: ProspectoActualizar, db: Session = Depends(get_db)
) -> Prospecto:
    prospecto = obtener_o_404(db, prospecto_id)

    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(prospecto, campo, valor)

    db.commit()
    db.refresh(prospecto)
    return prospecto


@router.delete("/{prospecto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(prospecto_id: int, db: Session = Depends(get_db)) -> Response:
    prospecto = obtener_o_404(db, prospecto_id)
    db.delete(prospecto)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
