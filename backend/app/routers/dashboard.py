"""Endpoint del panel de control."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.dashboard import DashboardResumen
from app.services.dashboard import obtener_resumen

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/resumen", response_model=DashboardResumen)
def resumen(db: Session = Depends(get_db)) -> DashboardResumen:
    """Devuelve métricas actuales de negocios, páginas y seguimiento."""
    return obtener_resumen(db)
