"""Importar los modelos aquí hace que SQLAlchemy cree TODAS las tablas.

Si añades un modelo nuevo en el futuro, impórtalo también en este archivo.
"""

from app.models.analisis import Analisis
from app.models.comunicacion import Comunicacion
from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.models.propuesta import Propuesta
from app.models.prospecto import Prospecto

__all__ = [
    "Analisis",
    "Comunicacion",
    "Negocio",
    "Pagina",
    "Propuesta",
    "Prospecto",
]
