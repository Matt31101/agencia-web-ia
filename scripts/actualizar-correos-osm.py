"""Completa el correo de negocios de OpenStreetMap que ya están en la base.

Consulta OpenStreetMap por el identificador guardado (`fuente_id`) y rellena
solo los correos vacíos con las etiquetas públicas `email` o `contact:email`.
No borra ni pisa datos existentes. Uso desde la raíz:

    .\\.venv\\Scripts\\python.exe scripts\\actualizar-correos-osm.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from sqlalchemy import select  # noqa: E402

from app.database import SessionLocal, crear_tablas  # noqa: E402
from app.migraciones import aplicar_migraciones  # noqa: E402
from app.models.negocio import Negocio  # noqa: E402
from app.services.normalizacion import construir_texto_busqueda  # noqa: E402

CABECERAS = {"User-Agent": "AgenciaWebIA/0.1 (herramienta local de prospeccion)"}
SERVIDORES_OVERPASS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
_RE_CORREO = re.compile(r"^[^@\s;,]+@[^@\s;,]+\.[^@\s;,]+$")


def limpiar_correo(valor: str | None) -> str:
    """Toma el primer correo válido de una etiqueta de OpenStreetMap."""
    if not valor:
        return ""
    for parte in re.split(r"[;,\s]+", valor.strip()):
        candidato = parte.removeprefix("mailto:").strip()
        if _RE_CORREO.match(candidato):
            return candidato
    return ""


def consultar_etiquetas(ids: list[str]) -> dict[str, dict]:
    nodos = [i.split("/", 1)[1] for i in ids if i.startswith("node/")]
    vias = [i.split("/", 1)[1] for i in ids if i.startswith("way/")]
    partes = []
    if nodos:
        partes.append(f"node(id:{','.join(nodos)});")
    if vias:
        partes.append(f"way(id:{','.join(vias)});")
    if not partes:
        return {}
    consulta = f"[out:json][timeout:60];({''.join(partes)});out tags;"

    for servidor in SERVIDORES_OVERPASS:
        try:
            respuesta = httpx.post(
                servidor,
                data={"data": consulta},
                headers=CABECERAS,
                timeout=90,
            )
            respuesta.raise_for_status()
            elementos = respuesta.json().get("elements", [])
            return {
                f"{elemento.get('type', 'node')}/{elemento.get('id')}": elemento.get(
                    "tags"
                )
                or {}
                for elemento in elementos
            }
        except (httpx.HTTPError, ValueError):
            continue

    raise SystemExit(
        "No se pudo consultar OpenStreetMap. Revisa tu internet e intenta de nuevo."
    )


def main() -> None:
    crear_tablas()
    aplicar_migraciones()

    with SessionLocal() as db:
        pendientes = list(
            db.scalars(
                select(Negocio)
                .where(Negocio.fuente == "openstreetmap")
                .where(Negocio.fuente_id.is_not(None))
                .where(Negocio.correo == "")
                .order_by(Negocio.id)
            ).all()
        )
        if not pendientes:
            print("No hay negocios de OpenStreetMap sin correo por revisar.")
            return

        etiquetas = consultar_etiquetas([n.fuente_id for n in pendientes if n.fuente_id])
        actualizados = 0
        for negocio in pendientes:
            tags = etiquetas.get(negocio.fuente_id or "", {})
            correo = limpiar_correo(tags.get("email") or tags.get("contact:email"))
            if not correo:
                continue
            negocio.correo = correo
            negocio.texto_busqueda = construir_texto_busqueda(
                negocio.nombre,
                negocio.direccion,
                negocio.ciudad,
                negocio.barrio,
                negocio.categoria,
                negocio.telefono,
                negocio.sitio_web,
                negocio.correo,
            )
            actualizados += 1

        db.commit()

    print(
        f"Revisados: {len(pendientes)} · Correos encontrados y guardados: {actualizados}"
    )


if __name__ == "__main__":
    main()
