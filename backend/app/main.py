r"""Punto de entrada del backend.

Para arrancar el servidor (desde la carpeta backend\ con el entorno activado):

    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import SessionLocal, crear_tablas
from app.migraciones import aplicar_migraciones
from app.routers import (
    analisis,
    busqueda,
    comunicaciones,
    dashboard,
    health,
    negocios,
    paginas,
    propuestas,
    prospectos,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Al arrancar: crea las tablas que falten, aplica migraciones suaves y,
    en la versión publicada de demostración, siembra los datos de ejemplo."""
    crear_tablas()
    aplicar_migraciones()

    if settings.sembrar_demo:
        from app.services.demo_publica import sembrar_demo

        with SessionLocal() as db:
            resultado = sembrar_demo(db)
        print(f"Demo pública: {resultado}")

    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API de la agencia web automatizada con inteligencia artificial.",
    lifespan=lifespan,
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
app.include_router(negocios.router)
app.include_router(prospectos.router)
app.include_router(comunicaciones.router)
app.include_router(busqueda.router)
app.include_router(dashboard.router)
app.include_router(analisis.router)
app.include_router(paginas.router)
app.include_router(propuestas.router)


@app.get("/", tags=["sistema"])
def raiz() -> dict:
    """Mensaje de bienvenida. Si abres http://127.0.0.1:8000 verás esto."""
    return {
        "mensaje": f"{settings.app_name} está funcionando",
        "version": settings.app_version,
        "documentacion": "/docs",
        "prueba": "/api/ping",
    }
