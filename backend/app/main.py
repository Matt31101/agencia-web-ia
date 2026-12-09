"""Punto de entrada del backend.

Para arrancar el servidor (desde la carpeta backend\ con el entorno activado):

    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import health

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API de la agencia web automatizada con inteligencia artificial.",
)

# Permite que el frontend (http://localhost:5173) llame a esta API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origenes_permitidos,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)


@app.get("/", tags=["sistema"])
def raiz() -> dict:
    """Mensaje de bienvenida. Si abres http://127.0.0.1:8000 verás esto."""
    return {
        "mensaje": f"{settings.app_name} está funcionando",
        "version": settings.app_version,
        "documentacion": "/docs",
        "prueba": "/api/ping",
    }
