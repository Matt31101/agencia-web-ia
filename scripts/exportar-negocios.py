"""Genera un Excel con todos los negocios de la base local.

Uso desde la raíz del proyecto:

    .\\.venv\\Scripts\\python.exe scripts\\exportar-negocios.py

Por defecto guarda en `datos\\negocios.xlsx`. Se puede indicar otra ruta:

    .\\.venv\\Scripts\\python.exe scripts\\exportar-negocios.py C:\\ruta\\salida.xlsx
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import selectinload  # noqa: E402

from app.config import DATA_DIR  # noqa: E402
from app.database import SessionLocal, crear_tablas  # noqa: E402
from app.migraciones import aplicar_migraciones  # noqa: E402
from app.models.negocio import Negocio  # noqa: E402
from app.services.exportacion_excel import generar_excel_negocios  # noqa: E402


def main() -> None:
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA_DIR / "negocios.xlsx"

    # Asegura que la base tenga las columnas nuevas antes de leerla.
    crear_tablas()
    aplicar_migraciones()

    with SessionLocal() as db:
        negocios = list(
            db.scalars(
                select(Negocio)
                .options(selectinload(Negocio.prospecto))
                .order_by(Negocio.id)
            ).all()
        )
        contenido = generar_excel_negocios(negocios)
    destino.write_bytes(contenido)

    reales = sum(
        1 for n in negocios if (n.fuente or "") not in {"ejemplo", "simulacion"}
    )
    print(
        f"Excel generado: {destino}\n"
        f"Negocios: {len(negocios)} ({reales} reales, {len(negocios) - reales} de prueba)"
    )


if __name__ == "__main__":
    main()
