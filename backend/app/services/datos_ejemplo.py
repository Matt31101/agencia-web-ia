"""Negocios de ejemplo para poder probar el sistema sin gastar en APIs.

Son inventados: los teléfonos usan el prefijo 5555, que no existe en Argentina.
El endpoint que los carga es idempotente (se puede pulsar varias veces).
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.negocio import Negocio
from app.models.prospecto import Prospecto
from app.schemas.negocio import NegocioCrear
from app.services.negocios import buscar_duplicado, crear_negocio, preparar_valores

DATOS_EJEMPLO: list[dict] = [
    {
        "nombre": "Barbería El Corte",
        "categoria": "Barbería",
        "direccion": "Av. Santa Fe 3421",
        "ciudad": "Buenos Aires",
        "barrio": "Palermo",
        "telefono": "+54 11 5555-1001",
        "sitio_web": "",
        "latitud": -34.5889,
        "longitud": -58.4117,
        "horarios": "Lun a Sáb 10:00-20:00",
        "fuente": "ejemplo",
        "estado_analisis": "analizado",
        "potencial": "alto",
        "notas": "Solo tiene Instagram. No tiene página web ni sistema de turnos.",
        "estado_prospecto": "nuevo",
    },
    {
        "nombre": "Restaurante La Parrilla de Don José",
        "categoria": "Restaurante",
        "direccion": "Defensa 1180",
        "ciudad": "Buenos Aires",
        "barrio": "San Telmo",
        "telefono": "+54 11 5555-1002",
        "sitio_web": "https://parrilla-donjose.example.com",
        "latitud": -34.6157,
        "longitud": -58.3731,
        "horarios": "Mar a Dom 12:00-00:00",
        "fuente": "ejemplo",
        "estado_analisis": "analizado",
        "potencial": "alto",
        "notas": "Web de 2014, no se ve bien en celulares y no tiene el menú.",
        "estado_prospecto": "contactado",
    },
    {
        "nombre": "Gimnasio Fuerza Total",
        "categoria": "Gimnasio",
        "direccion": "Av. Cabildo 2210",
        "ciudad": "Buenos Aires",
        "barrio": "Belgrano",
        "telefono": "+54 11 5555-1003",
        "sitio_web": "",
        "latitud": -34.5621,
        "longitud": -58.4563,
        "horarios": "Lun a Vie 07:00-22:00, Sáb 09:00-18:00",
        "fuente": "ejemplo",
        "estado_analisis": "analizado",
        "potencial": "medio",
        "notas": "Publica planes en Facebook. Necesita web con planes y horarios.",
        "estado_prospecto": "interesado",
    },
    {
        "nombre": "Inmobiliaria Casas del Sur",
        "categoria": "Inmobiliaria",
        "direccion": "Av. Rivadavia 5100",
        "ciudad": "Buenos Aires",
        "barrio": "Caballito",
        "telefono": "+54 11 5555-1004",
        "sitio_web": "https://casasdelsur.example.com",
        "latitud": -34.6197,
        "longitud": -58.4407,
        "horarios": "Lun a Vie 09:00-18:00",
        "fuente": "ejemplo",
        "estado_analisis": "pendiente",
        "potencial": "alto",
        "notas": "Tiene web con listado fijo, sin filtros ni formulario de contacto.",
        "estado_prospecto": "propuesta_generada",
    },
    {
        "nombre": "Tienda de Mascotas Huellitas",
        "categoria": "Pet shop",
        "direccion": "Av. Corrientes 4800",
        "ciudad": "Buenos Aires",
        "barrio": "Villa Crespo",
        "telefono": "+54 11 5555-1005",
        "sitio_web": "",
        "latitud": -34.5993,
        "longitud": -58.4372,
        "horarios": "Lun a Sáb 09:00-20:00",
        "fuente": "ejemplo",
        "estado_analisis": "pendiente",
        "potencial": "medio",
        "notas": "Vende por WhatsApp. Podría tener catálogo con precios.",
        "estado_prospecto": "nuevo",
    },
]


def cargar_datos_ejemplo(db: Session) -> dict:
    """Inserta los ejemplos que falten y devuelve cuántos se crearon."""
    creados = 0
    existentes = 0

    for registro in DATOS_EJEMPLO:
        item = dict(registro)
        estado_prospecto = item.pop("estado_prospecto", "nuevo")

        datos = NegocioCrear(**item)

        if buscar_duplicado(db, preparar_valores(datos)):
            existentes += 1
            continue

        negocio = crear_negocio(db, datos)
        creados += 1

        if estado_prospecto != "nuevo":
            prospecto = db.scalars(
                select(Prospecto).where(Prospecto.negocio_id == negocio.id)
            ).first()
            if prospecto:
                prospecto.estado = estado_prospecto
                db.commit()

    total = db.scalar(select(func.count()).select_from(Negocio)) or 0

    return {
        "creados": creados,
        "ya_existian": existentes,
        "total_negocios": total,
    }
