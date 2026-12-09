"""Conexión a la base de datos (SQLite ahora, PostgreSQL en el futuro)."""

from collections.abc import Generator
import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

URL_BASE_DATOS = settings.ruta_base_datos

# SQLite necesita este ajuste para funcionar con el servidor de FastAPI.
argumentos_conexion = (
    {"check_same_thread": False} if URL_BASE_DATOS.startswith("sqlite") else {}
)

engine = create_engine(URL_BASE_DATOS, connect_args=argumentos_conexion, echo=False)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@event.listens_for(Engine, "connect")
def _activar_claves_foraneas(conexion_dbapi, _registro_conexion) -> None:
    """SQLite ignora las claves foráneas por defecto: hay que activarlas.

    Gracias a esto, al borrar un negocio se borra su prospecto también a nivel
    de base de datos (ON DELETE CASCADE), sin dejar registros huérfanos.
    """
    if isinstance(conexion_dbapi, sqlite3.Connection):
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


class Base(DeclarativeBase):
    """Clase base de la que heredarán todas las tablas."""


def crear_tablas() -> None:
    """Crea las tablas que falten. Se ejecuta al arrancar el servidor.

    Es seguro ejecutarlo muchas veces: solo crea lo que no existe y nunca borra
    datos.
    """
    from app import models  # noqa: F401  (registra las tablas)

    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Entrega una sesión de base de datos y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
