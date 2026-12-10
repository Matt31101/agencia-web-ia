"""Armado de propuestas comerciales a partir de datos reales.

Reglas:
- Se usa el último informe de IA si existe; si no, se muestran problemas
  genéricos y honestos (sin inventar datos del negocio).
- El precio inicial sale del rango sugerido por la IA. Si el formato no se
  entiende, queda vacío para que el dueño lo escriba.
- Nada se envía: el mensaje solo se copia al portapapeles para revisarlo.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analisis import Analisis
from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.models.prospecto import Prospecto

PROBLEMAS_SIN_WEB = [
    "No tiene un sitio web propio donde mostrar sus servicios y su propuesta.",
    "Su información depende de redes sociales o directorios de terceros.",
    "No hay un botón de contacto por WhatsApp dentro de una página propia.",
]

PROBLEMAS_CON_WEB = [
    "Todavía no se revisó su web actual: falta medir velocidad, seguridad y uso en celulares.",
    "La web no fue pensada para convertir visitas en consultas por WhatsApp.",
    "No hay una página de demostración adaptada a sus servicios y a su ciudad.",
]

FUNCIONALIDADES_BASE = [
    "Evaluar diseño adaptado a celulares",
    "Evaluar un botón de contacto por WhatsApp",
    "Definir si se incluirán horarios, ubicación y datos de contacto",
    "Revisar rendimiento y seguridad antes de acordar el alcance",
]


@dataclass
class ContenidoPropuesta:
    """Texto calculado antes de guardarse en la base."""

    titulo: str
    problemas: list[str]
    solucion: str
    funcionalidades: list[str]
    precio: float | None
    mensaje: str
    usa_analisis: bool


def _lista_json(valor: str | None) -> list[str]:
    """Convierte el JSON guardado en el informe en una lista de textos."""
    if not valor:
        return []
    try:
        datos = json.loads(valor)
    except (TypeError, ValueError):
        return []
    if not isinstance(datos, list):
        return []
    return [str(elemento).strip() for elemento in datos if str(elemento).strip()]


def _texto_precio(valor: float) -> str:
    """Formatea el precio para el mensaje: USD 1.200 o USD 350,50."""
    if float(valor).is_integer():
        return f"USD {int(valor):,}".replace(",", ".")
    return (
        f"USD {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )


def precio_desde_texto(texto: str | None) -> float | None:
    """Lee el primer número de un texto como "USD 350 - 600".

    Si el formato es raro, devuelve None: nunca se inventa un precio.
    """
    if not texto or not texto.strip():
        return None

    coincidencia = re.search(r"\d[\d.,]*", texto)
    if not coincidencia:
        return None

    numero = coincidencia.group(0).rstrip(".,")
    if not numero:
        return None

    if "." in numero and "," in numero:
        numero = numero.replace(".", "").replace(",", ".")
    elif "," in numero:
        partes = numero.split(",")
        numero = (
            numero.replace(",", ".")
            if len(partes) == 2 and len(partes[1]) <= 2
            else numero.replace(",", "")
        )
    elif "." in numero:
        partes = numero.split(".")
        if len(partes) > 2 or (len(partes) == 2 and len(partes[1]) == 3):
            numero = numero.replace(".", "")

    try:
        valor = float(numero)
    except ValueError:
        return None

    return valor if valor >= 0 else None


def _solucion(negocio: Negocio, analisis: Analisis | None, pagina: Pagina | None) -> str:
    if pagina:
        inicio = (
            f"Hay una página de demostración de {negocio.nombre} preparada con "
            "datos disponibles, para revisar como referencia. No está publicada "
            "ni confirma el alcance final del servicio."
        )
    else:
        inicio = (
            f"Se puede evaluar una página web para {negocio.nombre}, con sus "
            "servicios y datos de contacto. El alcance queda pendiente de acordar."
        )

    partes = [
        inicio,
        "Las funcionalidades, costos externos, plazos y mantenimiento deben "
        "confirmarse antes de presentar una oferta.",
    ]

    if analisis and analisis.diseno_ideal.strip():
        partes.append(f"Diseño recomendado: {analisis.diseno_ideal.strip()[:400]}")
    elif not analisis:
        partes.append(
            "Antes de publicar, conviene medir su presencia actual con una "
            "auditoría automática para ajustar el contenido."
        )

    return " ".join(partes)


def _mensaje(
    negocio: Negocio,
    analisis: Analisis | None,
    pagina: Pagina | None,
    problemas: list[str],
    precio: float | None,
) -> str:
    parrafos = [f"Hola, equipo de {negocio.nombre}:", ""]

    if analisis:
        parrafos.append(
            f"Estuve revisando la presencia digital de {negocio.nombre} y preparé "
            "una propuesta con mejoras concretas para su rubro."
        )
        if problemas:
            ejemplo = problemas[0].rstrip(".")
            parrafos.append(f"El informe detectó puntos para mejorar, por ejemplo: {ejemplo}.")
    elif negocio.sitio_web:
        parrafos.append(
            f"Estuve viendo la presencia digital de {negocio.nombre} y preparé una "
            "propuesta para ordenar la información y facilitar el contacto."
        )
    else:
        parrafos.append(
            f"Estuve viendo la presencia digital de {negocio.nombre} y noté que "
            "todavía no tienen una web propia que reúna sus servicios, horarios y "
            "contacto."
        )

    if pagina:
        parrafos.append(
            "Ya tengo una página de demostración armada con sus datos, para que "
            "vean cómo quedaría."
        )
    else:
        parrafos.append(
            "Preparé una idea inicial de sitio web. El alcance, las "
            "funcionalidades, el precio y los plazos quedan sujetos a revisión "
            "y acuerdo antes de presentar una oferta."
        )

    if precio is not None:
        parrafos.append(
            f"La referencia de precio es {_texto_precio(precio)}; debe confirmarse "
            "junto con el alcance antes de considerarla una oferta."
        )

    parrafos.extend(
        [
            "Cualquier ajuste lo podemos ver juntos. ¿Les parece si coordinamos una "
            "llamada breve?",
            "",
            "Saludos.",
        ]
    )
    return "\n".join(parrafos)


def generar_contenido(
    negocio: Negocio,
    analisis: Analisis | None,
    pagina: Pagina | None,
) -> ContenidoPropuesta:
    """Arma todos los textos de la propuesta sin tocar la base de datos."""
    debilidades = _lista_json(analisis.debilidades) if analisis else []
    servicios = _lista_json(analisis.servicios_recomendados) if analisis else []

    problemas = [texto[:300] for texto in debilidades][:4]
    if not problemas:
        problemas = list(PROBLEMAS_SIN_WEB if not negocio.sitio_web else PROBLEMAS_CON_WEB)

    funcionalidades = [texto[:160] for texto in servicios][:5]
    if not funcionalidades:
        funcionalidades = list(FUNCIONALIDADES_BASE)

    precio = precio_desde_texto(analisis.precio_sugerido) if analisis else None

    return ContenidoPropuesta(
        titulo=f"Propuesta web para {negocio.nombre}",
        problemas=problemas,
        solucion=_solucion(negocio, analisis, pagina),
        funcionalidades=funcionalidades,
        precio=precio,
        mensaje=_mensaje(negocio, analisis, pagina, problemas, precio),
        usa_analisis=analisis is not None,
    )


def obtener_prospecto(db: Session, negocio: Negocio) -> Prospecto:
    """Devuelve el prospecto del negocio y lo crea si todavía no existe."""
    prospecto = db.scalar(
        select(Prospecto).where(Prospecto.negocio_id == negocio.id)
    )
    if prospecto is None:
        prospecto = Prospecto(negocio_id=negocio.id, estado="nuevo")
        db.add(prospecto)
    return prospecto


def marcar_propuesta_generada(
    db: Session, negocio: Negocio, precio: float | None
) -> Prospecto:
    """Sube el estado comercial sin bajar uno que ya esté más avanzado."""
    prospecto = obtener_prospecto(db, negocio)
    if prospecto.estado in ("nuevo", "analizado"):
        prospecto.estado = "propuesta_generada"
    if precio is not None:
        prospecto.precio_propuesto = precio
    return prospecto


def guardar_precio_prospecto(db: Session, negocio: Negocio, precio: float | None) -> None:
    """Copia el precio editado en la ficha comercial, si se guardó uno."""
    if precio is None:
        return
    prospecto = obtener_prospecto(db, negocio)
    prospecto.precio_propuesto = precio


def como_json(valores: list[str]) -> str:
    """Guarda listas como JSON de texto, igual que los informes de IA."""
    return json.dumps(valores, ensure_ascii=False)
