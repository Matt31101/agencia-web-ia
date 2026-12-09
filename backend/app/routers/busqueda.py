"""Endpoints del MÓDULO A: buscador de negocios."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.busqueda import BusquedaEntrada, ResultadoBusqueda
from app.services.buscador import CATEGORIAS, ErrorBuscador, buscar

router = APIRouter(prefix="/api/busqueda", tags=["buscador"])


@router.get("/categorias", summary="Categorías disponibles para buscar")
def categorias() -> dict:
    return {
        "categorias": sorted(CATEGORIAS.keys()),
        "sugerencia": "Elige una categoría o 'Todos los comercios'.",
    }


@router.post("", response_model=ResultadoBusqueda, summary="Busca negocios y los guarda")
def ejecutar_busqueda(
    datos: BusquedaEntrada, db: Session = Depends(get_db)
) -> dict:
    try:
        return buscar(db, datos)
    except ErrorBuscador as error:
        raise HTTPException(status_code=502, detail={"mensaje": str(error)}) from error
