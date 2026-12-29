"""Endpoints de comprobación del sistema."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.negocio import Negocio
from app.models.prospecto import Prospecto

router = APIRouter(prefix="/api", tags=["sistema"])


@router.get("/ping")
def ping() -> dict:
    """Comprueba que el backend está vivo."""
    return {
        "ok": True,
        "mensaje": "El backend responde correctamente",
        "aplicacion": settings.app_name,
        "version": settings.app_version,
        "google_places_configurado": bool(
            settings.google_places_api_key.strip()
        ),
        "tomtom_configurado": bool(settings.tomtom_api_key.strip()),
        "geoapify_configurado": bool(settings.geoapify_api_key.strip()),
    }


@router.get("/salud")
def salud(db: Session = Depends(get_db)) -> dict:
    """Comprueba que la base de datos responde y cuenta los registros."""
    total_negocios = db.scalar(select(func.count()).select_from(Negocio)) or 0
    total_prospectos = db.scalar(select(func.count()).select_from(Prospecto)) or 0

    return {
        "base_datos": "ok",
        "negocios": total_negocios,
        "prospectos": total_prospectos,
    }
