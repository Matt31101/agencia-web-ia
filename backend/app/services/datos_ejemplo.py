"""Negocios de ejemplo para poder probar el sistema sin gastar en APIs.

Son inventados: los teléfonos usan el bloque 555, que no pertenece a negocios
reales. El endpoint que los carga es idempotente (se puede pulsar varias veces).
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
        "direccion": "Av. 18 de Julio 2135",
        "ciudad": "Montevideo",
        "barrio": "Centro",
        "telefono": "+598 99 555 101",
        "sitio_web": "",
        "latitud": -34.9055,
        "longitud": -56.1860,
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
        "direccion": "Mercado del Puerto 25",
        "ciudad": "Montevideo",
        "barrio": "Ciudad Vieja",
        "telefono": "+598 99 555 102",
        "sitio_web": "https://parrilla-donjose.example.com",
        "latitud": -34.9059,
        "longitud": -56.2117,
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
        "direccion": "Av. Brasil 2745",
        "ciudad": "Montevideo",
        "barrio": "Pocitos",
        "telefono": "+598 99 555 103",
        "sitio_web": "",
        "latitud": -34.9110,
        "longitud": -56.1550,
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
        "direccion": "Bulevar España 2310",
        "ciudad": "Montevideo",
        "barrio": "Punta Carretas",
        "telefono": "+598 99 555 104",
        "sitio_web": "https://casasdelsur.example.com",
        "latitud": -34.9160,
        "longitud": -56.1570,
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
        "direccion": "Av. Italia 3450",
        "ciudad": "Montevideo",
        "barrio": "Malvín",
        "telefono": "+598 99 555 105",
        "sitio_web": "",
        "latitud": -34.9000,
        "longitud": -56.1450,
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
