"""Endpoints de comprobación del sistema."""

from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/api", tags=["sistema"])


@router.get("/ping")
def ping() -> dict:
    """Comprueba que el backend está vivo. Es la primera prueba de la ETAPA 2."""
    return {
        "ok": True,
        "mensaje": "El backend responde correctamente",
        "aplicacion": settings.app_name,
        "version": settings.app_version,
    }
