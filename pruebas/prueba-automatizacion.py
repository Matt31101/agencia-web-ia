"""Prueba aislada de la automatización de escaneos.

Usa una copia temporal de la base y una carpeta temporal para el Excel:
no modifica `datos/agencia.db` ni `datos/negocios.xlsx`.

Ejecutar desde la raíz:

    .\\.venv\\Scripts\\python.exe pruebas\\prueba-automatizacion.py
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

tmp = Path(tempfile.mkdtemp(prefix="agencia_auto_"))
try:
    db_path = tmp / "prueba.db"
    real_db = RAIZ / "datos" / "agencia.db"
    if real_db.exists():
        shutil.copy(real_db, db_path)
    os.environ["DATABASE_URL"] = "sqlite:///" + db_path.as_posix()

    from app.database import SessionLocal, crear_tablas, engine  # noqa: E402
    from app.migraciones import aplicar_migraciones  # noqa: E402
    from app.models.negocio import Negocio  # noqa: E402
    from app.schemas.busqueda import BusquedaEntrada  # noqa: E402
    from app.schemas.negocio import NegocioCrear  # noqa: E402
    from app.services import exportacion_excel as exp  # noqa: E402
    from app.services.buscador import buscar, guardar_resultados  # noqa: E402
    from app.services.negocios import crear_negocio  # noqa: E402

    crear_tablas()
    aplicar_migraciones()
    exp.DATA_DIR = tmp / "salida"

    ok = 0

    def comprobar(descripcion: str, condicion: bool, detalle: str = "") -> None:
        global ok
        if not condicion:
            raise AssertionError(f"FALLO: {descripcion} {detalle}")
        ok += 1
        print(f"  [ OK  ] {descripcion}")

    with SessionLocal() as db:
        datos_base = dict(
            nombre="Bar Prueba Automatica",
            categoria="Bar",
            direccion="Calle Uno 123",
            ciudad="Montevideo",
            barrio="Centro",
            fuente="openstreetmap",
            fuente_id="node/999999001",
            telefono="",
            correo="",
            sitio_web="",
            horarios="",
            notas="",
            estado_analisis="pendiente",
            potencial="alto",
        )
        negocio = crear_negocio(db, NegocioCrear(**datos_base))
        negocio.prospecto.estado = "interesado"
        db.commit()
        negocio_id = negocio.id

        nuevo_registro = dict(datos_base)
        nuevo_registro.update(
            {
                "telefono": "+598 99 123 456",
                "correo": "nuevo@example.com",
                "sitio_web": "https://ejemplo.uy",
                "horarios": "Lun-Vie 9-18",
                "latitud": -34.9,
                "longitud": -56.1,
            }
        )
        nuevos, duplicados, actualizados, guardados = guardar_resultados(
            db, [nuevo_registro]
        )
        comprobar("No crea un negocio duplicado", nuevos == 0 and duplicados == 1)
        comprobar(
            "Cuenta el existente como actualizado",
            actualizados == 1 and len(guardados) == 1,
        )

        db.expire_all()
        negocio = db.get(Negocio, negocio_id)
        comprobar("Completa teléfono", negocio.telefono == "+598 99 123 456")
        comprobar("Completa correo", negocio.correo == "nuevo@example.com")
        comprobar(
            "Completa web y horarios",
            negocio.sitio_web == "https://ejemplo.uy"
            and negocio.horarios == "Lun-Vie 9-18",
        )
        comprobar(
            "Completa ubicación",
            negocio.latitud == -34.9 and negocio.longitud == -56.1,
        )
        comprobar(
            "Conserva el estado del prospecto",
            negocio.prospecto.estado == "interesado",
        )
        comprobar(
            "Actualiza el texto de búsqueda",
            "nuevo example com" in negocio.texto_busqueda,
            negocio.texto_busqueda,
        )

        otro = dict(nuevo_registro)
        otro.update(
            {
                "correo": "otro@example.com",
                "sitio_web": "https://otro.uy",
                "horarios": "Otro",
            }
        )
        _, _, actualizados, _ = guardar_resultados(db, [otro])
        db.expire_all()
        negocio = db.get(Negocio, negocio_id)
        comprobar(
            "No pisa datos que ya existían",
            actualizados == 0
            and negocio.correo == "nuevo@example.com"
            and negocio.sitio_web == "https://ejemplo.uy"
            and negocio.horarios == "Lun-Vie 9-18",
        )

        busqueda = BusquedaEntrada(
            ciudad="Montevideo",
            barrio="Pocitos",
            categoria="Gimnasio",
            radio_km=1,
            cantidad=3,
            simular=True,
        )
        res = buscar(db, busqueda)
        comprobar(
            "La búsqueda informa actualizados y Excel actualizado",
            "actualizados" in res and res["excel_actualizado"] is True,
        )
        excel = tmp / "salida" / "negocios.xlsx"
        comprobar(
            "La búsqueda guarda el Excel automáticamente",
            excel.exists() and excel.read_bytes()[:2] == b"PK",
        )
        comprobar(
            "Encontrados = nuevos + duplicados",
            res["encontrados"] == res["nuevos"] + res["duplicados"],
        )

        res2 = buscar(db, busqueda)
        comprobar(
            "Repetir la búsqueda no duplica",
            res2["nuevos"] == 0
            and res2["duplicados"] == 3
            and res2["excel_actualizado"] is True,
        )

        bloqueo = tmp / "bloqueo.txt"
        bloqueo.write_text("x", encoding="utf-8")
        exp.DATA_DIR = bloqueo
        res3 = buscar(db, busqueda)
        comprobar(
            "Si el Excel no se puede escribir, la búsqueda sigue funcionando",
            res3["excel_actualizado"] is False and res3["duplicados"] == 3,
        )

    print(f"\nRESULTADO: {ok}/{ok} comprobaciones OK")
finally:
    try:
        engine.dispose()  # type: ignore[name-defined]
    except Exception:
        pass
    shutil.rmtree(tmp, ignore_errors=True)
