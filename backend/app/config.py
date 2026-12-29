"""Configuración central del proyecto.

Lee las variables de un archivo `.env` (si existe) y define rutas absolutas
para que el proyecto funcione sin importar desde dónde se ejecute.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# agencia-web\  (tres niveles arriba de este archivo)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = BASE_DIR / "backend"
DATA_DIR = BASE_DIR / "datos"

# Nos aseguramos de que exista la carpeta de datos.
DATA_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """Valores de configuración con valores por defecto sensatos."""

    app_name: str = "Agencia Web IA"
    app_version: str = "0.1.0"
    entorno: str = "desarrollo"

    # Si no se indica otra cosa, usamos SQLite dentro de la carpeta datos\.
    database_url: str = ""

    # Versión publicada de demostración: carga datos de ejemplo si la base
    # está vacía. En local se deja apagado para no tocar la base real.
    sembrar_demo: bool = False

    # Orígenes que pueden llamar a la API (el frontend de Vite).
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Inteligencia artificial (ETAPA 5).
    # "flash-lite-latest" es el alias más económico y siempre apunta a un modelo
    # vigente: si Google retira uno, el alias sigue funcionando.
    gemini_api_key: str = ""
    ai_model: str = "gemini-flash-lite-latest"

    # Buscador de negocios (ETAPA 4, opcional).
    google_places_api_key: str = ""

    # Datos gratis para las fichas (opcionales, sin tarjeta).
    # TomTom Places Search API (5.000 fichas/mes gratis) y Geoapify (3.000
    # créditos/día gratis, basado en OpenStreetMap, incluye correo).
    tomtom_api_key: str = ""
    geoapify_api_key: str = ""

    # País que se agrega a las búsquedas de OpenStreetMap. Cambialo si algún
    # día prospectás en otro país (por ejemplo: Argentina).
    pais: str = "Uruguay"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def ruta_base_datos(self) -> str:
        """Devuelve la URL de conexión a la base de datos."""
        if self.database_url.strip():
            return self.database_url.strip()
        archivo = (DATA_DIR / "agencia.db").as_posix()
        return f"sqlite:///{archivo}"

    @property
    def origenes_permitidos(self) -> list[str]:
        return [origen.strip() for origen in self.cors_origins.split(",") if origen.strip()]


# Instancia única que importa el resto del código.
settings = Settings()
