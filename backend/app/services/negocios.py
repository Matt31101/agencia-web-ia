"""Lógica de guardado de negocios: normalizar datos y evitar duplicados."""

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.models.negocio import Negocio
from app.models.prospecto import Prospecto
from app.schemas.negocio import NegocioActualizar, NegocioCrear
from app.services.normalizacion import (
    construir_clave_unica,
    construir_texto_busqueda,
    normalizar_telefono,
)

CAMPOS_EXTRA = (
    "instagram",
    "facebook",
    "redes_extra",
    "whatsapp_web",
    "tipo_cocina",
    "medios_pago",
    "accesibilidad",
    "servicios",
    "etiquetas",
)


def _extras_texto(valores: dict) -> str:
    return " ".join(
        str(valores.get(campo) or "").strip() for campo in CAMPOS_EXTRA
    )


def recalcular_texto_busqueda(negocio: Negocio) -> None:
    """Actualiza el texto usado por la búsqueda con los campos extra."""
    negocio.texto_busqueda = construir_texto_busqueda(
        negocio.nombre,
        negocio.direccion,
        negocio.ciudad,
        negocio.barrio,
        negocio.categoria,
        negocio.telefono,
        negocio.sitio_web,
        negocio.correo,
        extras=_extras_texto(
            {campo: getattr(negocio, campo, "") for campo in CAMPOS_EXTRA}
        ),
    )


def preparar_valores(datos: NegocioCrear) -> dict:
    """Convierte los datos recibidos en columnas listas para guardar."""
    valores = datos.model_dump()

    telefono = normalizar_telefono(valores.get("telefono"))
    # None (y no "") para que el índice único permita varios negocios sin teléfono.
    valores["telefono_normalizado"] = telefono or None

    valores["clave_unica"] = construir_clave_unica(
        valores["nombre"],
        valores.get("direccion", ""),
        valores.get("ciudad", ""),
        valores.get("telefono", ""),
    )
    valores["texto_busqueda"] = construir_texto_busqueda(
        nombre=valores.get("nombre", ""),
        direccion=valores.get("direccion", ""),
        ciudad=valores.get("ciudad", ""),
        barrio=valores.get("barrio", ""),
        categoria=valores.get("categoria", ""),
        telefono=valores.get("telefono", ""),
        sitio_web=valores.get("sitio_web", ""),
        correo=valores.get("correo", ""),
        extras=_extras_texto(valores),
    )

    if not valores.get("fuente_id"):
        valores["fuente_id"] = None

    return valores


def buscar_duplicado(db: Session, valores: dict) -> Negocio | None:
    """Busca un negocio ya guardado con la misma clave, teléfono o id externo."""
    condiciones = [Negocio.clave_unica == valores["clave_unica"]]

    if valores.get("telefono_normalizado"):
        condiciones.append(
            Negocio.telefono_normalizado == valores["telefono_normalizado"]
        )

    if valores.get("fuente_id"):
        condiciones.append(
            and_(
                Negocio.fuente == valores["fuente"],
                Negocio.fuente_id == valores["fuente_id"],
            )
        )

    return db.scalars(select(Negocio).where(or_(*condiciones))).first()


def crear_negocio(db: Session, datos: NegocioCrear) -> Negocio:
    """Guarda el negocio y le crea automáticamente su prospecto en estado 'nuevo'."""
    negocio = Negocio(**preparar_valores(datos))
    db.add(negocio)
    db.flush()  # obtiene el id sin confirmar la transacción

    db.add(Prospecto(negocio_id=negocio.id, estado="nuevo"))

    db.commit()
    db.refresh(negocio)
    return negocio


def completar_datos_faltantes(
    db: Session, negocio: Negocio, datos: NegocioCrear
) -> bool:
    """Completa campos vacíos con datos nuevos sin pisar lo que ya existe.

    Devuelve True si hubo cambios guardados. Si completar un dato choca con
    otro negocio (por ejemplo, un teléfono repetido), no se aplica nada.
    """
    valores = preparar_valores(datos)
    cambios = False

    if not negocio.telefono and valores.get("telefono"):
        telefono_norm = valores.get("telefono_normalizado")
        conflicto = None
        if telefono_norm:
            conflicto = db.scalars(
                select(Negocio).where(
                    Negocio.telefono_normalizado == telefono_norm,
                    Negocio.id != negocio.id,
                )
            ).first()
        if conflicto is None:
            negocio.telefono = valores["telefono"]
            negocio.telefono_normalizado = telefono_norm or None
            cambios = True

    for campo in (
        "direccion",
        "ciudad",
        "barrio",
        "correo",
        "sitio_web",
        "horarios",
        "instagram",
        "facebook",
        "redes_extra",
        "whatsapp_web",
        "tipo_cocina",
        "medios_pago",
        "accesibilidad",
        "servicios",
        "etiquetas",
    ):
        valor_nuevo = (valores.get(campo) or "").strip()
        if not (getattr(negocio, campo) or "").strip() and valor_nuevo:
            setattr(negocio, campo, valor_nuevo)
            cambios = True

    for campo in ("latitud", "longitud"):
        if getattr(negocio, campo) is None and valores.get(campo) is not None:
            setattr(negocio, campo, valores[campo])
            cambios = True

    if not cambios:
        return False

    negocio.clave_unica = construir_clave_unica(
        negocio.nombre, negocio.direccion, negocio.ciudad, negocio.telefono
    )
    negocio.texto_busqueda = construir_texto_busqueda(
        negocio.nombre,
        negocio.direccion,
        negocio.ciudad,
        negocio.barrio,
        negocio.categoria,
        negocio.telefono,
        negocio.sitio_web,
        negocio.correo,
        extras=_extras_texto(
            {campo: getattr(negocio, campo) for campo in CAMPOS_EXTRA}
        ),
    )

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False

    db.refresh(negocio)
    return True


def aplicar_cambios(negocio: Negocio, datos: NegocioActualizar) -> None:
    """Actualiza solo los campos enviados y recalcula la clave de duplicado."""
    cambios = datos.model_dump(exclude_unset=True)

    campos_simples = {
        "nombre",
        "categoria",
        "direccion",
        "ciudad",
        "barrio",
        "sitio_web",
        "horarios",
        "fuente",
        "latitud",
        "longitud",
        "estado_analisis",
        "potencial",
        "notas",
        "instagram",
        "facebook",
        "redes_extra",
        "whatsapp_web",
        "tipo_cocina",
        "medios_pago",
        "accesibilidad",
        "servicios",
        "etiquetas",
    }
    for campo in campos_simples:
        if campo in cambios:
            setattr(negocio, campo, cambios[campo])

    if "telefono" in cambios:
        negocio.telefono = cambios["telefono"] or ""

    if "correo" in cambios:
        negocio.correo = cambios["correo"] or ""

    if "fuente_id" in cambios:
        negocio.fuente_id = cambios["fuente_id"] or None

    # Recalcular con los valores definitivos del negocio.
    negocio.telefono_normalizado = normalizar_telefono(negocio.telefono) or None
    negocio.clave_unica = construir_clave_unica(
        negocio.nombre, negocio.direccion, negocio.ciudad, negocio.telefono
    )
    recalcular_texto_busqueda(negocio)
