"""Datos de demostración para la versión publicada del panel.

Se ejecuta solo si `SEMBRAR_DEMO` está activo y la base está vacía. En local esa
variable queda apagada, así que la base real del usuario nunca se toca.
No llama a Gemini ni a ningún servicio externo.
"""

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.models.propuesta import Propuesta
from app.models.prospecto import Prospecto
from app.services.datos_ejemplo import cargar_datos_ejemplo
from app.services.generador_web import generar_pagina
from app.services.propuestas import (
    como_json,
    generar_contenido,
    marcar_propuesta_generada,
)

# Rubros que reciben una página de demostración al sembrar.
RUBROS_CON_DEMO = ("Inmobiliaria", "Restaurante", "Barbería")

# Seguimiento de ejemplo: estado, precio y días hasta el próximo contacto.
SEGUIMIENTO = {
    "Inmobiliaria": ("interesado", 450, 2, "Pidió ver la demo en el celular. Coordinar llamada."),
    "Restaurante": ("contactado", None, 1, "Se envió la propuesta. Esperando respuesta."),
    "Barbería": ("propuesta_generada", 350, 4, ""),
    "Gimnasio": ("interesado", None, 5, "Quiere renovar la web antes de fin de año."),
}


def sembrar_demo(db: Session) -> dict:
    """Carga negocios, páginas y una propuesta de ejemplo si la base está vacía."""
    total = db.scalar(select(func.count()).select_from(Negocio)) or 0
    if total > 0:
        return {"sembrado": False, "negocios": total}

    cargar_datos_ejemplo(db)
    negocios = db.scalars(select(Negocio).order_by(Negocio.id)).all()

    paginas = 0
    propuestas = 0

    for negocio in negocios:
        if negocio.categoria in RUBROS_CON_DEMO:
            analisis = negocio.analisis[0] if negocio.analisis else None
            generada = generar_pagina(negocio, analisis, [])
            db.add(
                Pagina(
                    negocio_id=negocio.id,
                    titulo=generada.titulo,
                    slug=generada.slug,
                    rubro=generada.rubro,
                    html=generada.html,
                    usa_analisis=False,
                )
            )
            paginas += 1

    db.commit()

    # Propuesta de ejemplo con la última demo de la inmobiliaria.
    inmobiliaria = next(
        (n for n in negocios if n.categoria == "Inmobiliaria"), None
    )
    if inmobiliaria is not None:
        pagina = db.scalars(
            select(Pagina)
            .where(Pagina.negocio_id == inmobiliaria.id)
            .order_by(Pagina.id.desc())
        ).first()
        contenido = generar_contenido(inmobiliaria, None, pagina)
        propuesta = Propuesta(
            negocio_id=inmobiliaria.id,
            titulo=contenido.titulo,
            problemas=como_json(contenido.problemas),
            solucion=contenido.solucion,
            funcionalidades=como_json(contenido.funcionalidades),
            precio=contenido.precio,
            mensaje=contenido.mensaje,
            usa_analisis=False,
            pagina_id=pagina.id if pagina else None,
        )
        db.add(propuesta)
        marcar_propuesta_generada(db, inmobiliaria, contenido.precio)
        db.commit()
        propuestas += 1

    # Fechas relativas para que la agenda siempre muestre próximos contactos.
    hoy = date.today()
    for negocio in negocios:
        datos = SEGUIMIENTO.get(negocio.categoria)
        if not datos:
            continue
        estado, precio, dias, notas = datos
        prospecto = db.scalars(
            select(Prospecto).where(Prospecto.negocio_id == negocio.id)
        ).first()
        if not prospecto:
            continue
        prospecto.estado = estado
        if precio is not None:
            prospecto.precio_propuesto = precio
        if notas:
            prospecto.notas = notas
        prospecto.proximo_contacto = hoy + timedelta(days=dias)

    db.commit()

    return {
        "sembrado": True,
        "negocios": len(negocios),
        "paginas": paginas,
        "propuestas": propuestas,
    }
