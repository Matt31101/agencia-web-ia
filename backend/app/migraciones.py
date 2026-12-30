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
    "proveedor_datos": "VARCHAR(40) NOT NULL DEFAULT ''",
    "google_place_id": "VARCHAR(200) NOT NULL DEFAULT ''",
    "google_maps_url": "VARCHAR(500) NOT NULL DEFAULT ''",
    "telefono_google": "VARCHAR(60) NOT NULL DEFAULT ''",
    "correo_google": "VARCHAR(200) NOT NULL DEFAULT ''",
    "sitio_web_google": "VARCHAR(300) NOT NULL DEFAULT ''",
    "direccion_google": "VARCHAR(300) NOT NULL DEFAULT ''",
    "categoria_google": "VARCHAR(120) NOT NULL DEFAULT ''",
    "latitud_google": "FLOAT",
    "longitud_google": "FLOAT",
    "calificacion_google": "FLOAT",
    "total_resenas_google": "INTEGER NOT NULL DEFAULT 0",
    "nivel_precio_google": "VARCHAR(40) NOT NULL DEFAULT ''",
    "estado_google": "VARCHAR(60) NOT NULL DEFAULT ''",
    "tipos_google": "TEXT NOT NULL DEFAULT ''",
    "resumen_google": "TEXT NOT NULL DEFAULT ''",
    "horarios_google": "TEXT NOT NULL DEFAULT ''",
    "resenas_google_json": "TEXT NOT NULL DEFAULT ''",
    "foto_google": "TEXT NOT NULL DEFAULT ''",
    "foto_google_autor": "VARCHAR(200) NOT NULL DEFAULT ''",
    "actualizado_google_en": "DATETIME",
    "instagram": "VARCHAR(300) NOT NULL DEFAULT ''",
    "facebook": "VARCHAR(300) NOT NULL DEFAULT ''",
    "redes_extra": "TEXT NOT NULL DEFAULT ''",
    "whatsapp_web": "VARCHAR(60) NOT NULL DEFAULT ''",
    "tipo_cocina": "VARCHAR(160) NOT NULL DEFAULT ''",
    "medios_pago": "TEXT NOT NULL DEFAULT ''",
    "accesibilidad": "VARCHAR(200) NOT NULL DEFAULT ''",
    "servicios": "TEXT NOT NULL DEFAULT ''",
    "etiquetas": "TEXT NOT NULL DEFAULT ''",
    "web_estado": "VARCHAR(30) NOT NULL DEFAULT ''",
    "web_auditoria_json": "TEXT NOT NULL DEFAULT ''",
    "web_revisada_en": "DATETIME",
    "competencia_json": "TEXT NOT NULL DEFAULT ''",
    "competencia_actualizada_en": "DATETIME",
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

        # Historial de contactos con cada prospecto (tabla nueva, no borra datos).
        conexion.execute(
            text(
                "CREATE TABLE IF NOT EXISTS comunicaciones ("
                "id INTEGER NOT NULL PRIMARY KEY, "
                "prospecto_id INTEGER NOT NULL, "
                "fecha DATETIME NOT NULL, "
                "canal VARCHAR(30) NOT NULL, "
                "resultado VARCHAR(40) NOT NULL, "
                "nota TEXT NOT NULL, "
                "creado_en DATETIME NOT NULL, "
                "FOREIGN KEY(prospecto_id) REFERENCES prospectos (id) "
                "ON DELETE CASCADE)"
            )
        )
        conexion.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_comunicaciones_prospecto_id "
                "ON comunicaciones (prospecto_id)"
            )
        )
        conexion.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_comunicaciones_fecha "
                "ON comunicaciones (fecha)"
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
