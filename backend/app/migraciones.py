"""Migraciones ligeras.

Añaden columnas nuevas a una base de datos que ya existe, SIN borrar datos.
Se ejecutan al arrancar el servidor, después de crear las tablas.

Cada vez que en el futuro agregues un campo a un modelo, añade aquí su
instrucción. Es la alternativa sencilla a herramientas como Alembic.
"""

from sqlalchemy import inspect, text

from app.database import engine
from app.services.normalizacion import construir_texto_busqueda

# columnas_nuevas = {"nombre_columna": "definicion SQL"}
COLUMNAS_NEGOCIOS: dict[str, str] = {
    "texto_busqueda": "TEXT NOT NULL DEFAULT ''",
    "correo": "VARCHAR(200) NOT NULL DEFAULT ''",
}
COLUMNAS_PROSPECTOS: dict[str, str] = {
    "ingreso_registrado_usd": "FLOAT",
}


def aplicar_migraciones() -> None:
    inspector = inspect(engine)
    tablas = inspector.get_table_names()

    if "negocios" not in tablas:
        return

    columnas_actuales = {columna["name"] for columna in inspector.get_columns("negocios")}
    columnas_prospectos = (
        {columna["name"] for columna in inspector.get_columns("prospectos")}
        if "prospectos" in tablas
        else set()
    )

    with engine.begin() as conexion:
        for columna, definicion in COLUMNAS_NEGOCIOS.items():
            if columna not in columnas_actuales:
                conexion.execute(
                    text(f"ALTER TABLE negocios ADD COLUMN {columna} {definicion}")
                )

        if "prospectos" in tablas:
            for columna, definicion in COLUMNAS_PROSPECTOS.items():
                if columna not in columnas_prospectos:
                    conexion.execute(
                        text(
                            "ALTER TABLE prospectos "
                            f"ADD COLUMN {columna} {definicion}"
                        )
                    )

        conexion.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_negocios_texto_busqueda "
                "ON negocios (texto_busqueda)"
            )
        )

        # Limpiar prospectos huérfanos (de versiones anteriores o borrados manuales).
        if "prospectos" in tablas:
            conexion.execute(
                text(
                    "DELETE FROM prospectos WHERE negocio_id NOT IN "
                    "(SELECT id FROM negocios)"
                )
            )

        # Rellenar la columna nueva en los negocios que ya existían.
        pendientes = conexion.execute(
            text(
                "SELECT id, nombre, direccion, ciudad, barrio, categoria, telefono, sitio_web, correo "
                "FROM negocios WHERE texto_busqueda IS NULL OR texto_busqueda = ''"
            )
        ).mappings()

        for fila in pendientes:
            texto_normalizado = construir_texto_busqueda(
                nombre=fila["nombre"],
                direccion=fila["direccion"],
                ciudad=fila["ciudad"],
                barrio=fila["barrio"],
                categoria=fila["categoria"],
                telefono=fila["telefono"],
                sitio_web=fila["sitio_web"],
                correo=fila["correo"],
            )
            conexion.execute(
                text("UPDATE negocios SET texto_busqueda = :texto WHERE id = :id"),
                {"texto": texto_normalizado, "id": fila["id"]},
            )
