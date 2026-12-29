"""Cálculo agregado de métricas para el panel de control."""

from datetime import date, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.constantes import ESTADOS_PROSPECTO, FUENTES_PRUEBA
from app.models.comunicacion import Comunicacion
from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.models.prospecto import Prospecto
from app.schemas.dashboard import (
    AgendaSeguimientos,
    DashboardResumen,
    RecordatorioSeguimiento,
    UltimoContacto,
)


def obtener_resumen(db: Session) -> DashboardResumen:
    """Cuenta resultados desde SQLite sin cargar todas las filas en memoria.

    Los negocios de ejemplo/simulación quedan ocultos y no entran en los
    contadores del panel (sí siguen en la base y en el Excel).
    """
    es_real = ~Negocio.fuente.in_(FUENTES_PRUEBA)

    negocios_total = (
        db.scalar(select(func.count(Negocio.id)).where(es_real)) or 0
    )
    negocios_sin_web = (
        db.scalar(
            select(func.count(Negocio.id)).where(
                es_real,
                func.trim(func.coalesce(Negocio.sitio_web, "")) == "",
                func.trim(func.coalesce(Negocio.sitio_web_google, "")) == "",
            )
        )
        or 0
    )
    oportunidades = (
        db.scalar(
            select(func.count(Negocio.id)).where(
                es_real,
                Negocio.potencial.in_(["medio", "alto"]),
            )
        )
        or 0
    )
    paginas_generadas = (
        db.scalar(
            select(func.count(Pagina.id))
            .join(Negocio, Negocio.id == Pagina.negocio_id)
            .where(es_real)
        )
        or 0
    )
    propuestas_pendientes = (
        db.scalar(
            select(func.count(Prospecto.id))
            .join(Negocio, Negocio.id == Prospecto.negocio_id)
            .where(es_real, Prospecto.estado == "propuesta_generada")
        )
        or 0
    )
    clientes = (
        db.scalar(
            select(func.count(Prospecto.id))
            .join(Negocio, Negocio.id == Prospecto.negocio_id)
            .where(es_real, Prospecto.estado == "cliente")
        )
        or 0
    )
    ingresos = (
        db.scalar(
            select(func.sum(Prospecto.ingreso_registrado_usd))
            .join(Negocio, Negocio.id == Prospecto.negocio_id)
            .where(es_real)
        )
        or 0.0
    )
    negocios_con_web = max(negocios_total - negocios_sin_web, 0)
    negocios_con_telefono = (
        db.scalar(
            select(func.count(Negocio.id)).where(
                es_real,
                or_(
                    func.trim(func.coalesce(Negocio.telefono, "")) != "",
                    func.trim(func.coalesce(Negocio.telefono_google, "")) != "",
                ),
            )
        )
        or 0
    )

    conteo_estados = dict(
        db.execute(
            select(Prospecto.estado, func.count(Prospecto.id))
            .join(Negocio, Negocio.id == Prospecto.negocio_id)
            .where(es_real)
            .group_by(Prospecto.estado)
        ).all()
    )
    prospectos_por_estado = {
        estado: int(conteo_estados.get(estado, 0)) for estado in ESTADOS_PROSPECTO
    }

    comunicaciones_total = (
        db.scalar(
            select(func.count(Comunicacion.id))
            .join(Prospecto, Prospecto.id == Comunicacion.prospecto_id)
            .join(Negocio, Negocio.id == Prospecto.negocio_id)
            .where(es_real)
        )
        or 0
    )
    filas_contactos = db.execute(
        select(Comunicacion, Negocio.nombre)
        .join(Prospecto, Prospecto.id == Comunicacion.prospecto_id)
        .join(Negocio, Negocio.id == Prospecto.negocio_id)
        .where(es_real)
        .order_by(Comunicacion.fecha.desc(), Comunicacion.id.desc())
        .limit(5)
    ).all()
    ultimos_contactos = [
        UltimoContacto(
            id=comunicacion.id,
            prospecto_id=comunicacion.prospecto_id,
            nombre_negocio=nombre_negocio,
            fecha=comunicacion.fecha,
            canal=comunicacion.canal,
            resultado=comunicacion.resultado,
            nota=comunicacion.nota,
        )
        for comunicacion, nombre_negocio in filas_contactos
    ]

    hoy = date.today()
    fecha_limite = hoy + timedelta(days=7)
    filas_agenda = db.execute(
        select(Prospecto, Negocio.nombre)
        .join(Negocio, Negocio.id == Prospecto.negocio_id)
        .where(
            es_real,
            Prospecto.estado != "rechazado",
            Prospecto.proximo_contacto.is_not(None),
            Prospecto.proximo_contacto <= fecha_limite,
        )
        .order_by(Prospecto.proximo_contacto.asc(), Negocio.nombre.asc())
    ).all()

    vencidos: list[RecordatorioSeguimiento] = []
    para_hoy: list[RecordatorioSeguimiento] = []
    proximos: list[RecordatorioSeguimiento] = []
    for prospecto, nombre_negocio in filas_agenda:
        fecha_contacto = prospecto.proximo_contacto
        if fecha_contacto is None:
            continue
        dias_hasta = (fecha_contacto - hoy).days
        recordatorio = RecordatorioSeguimiento(
            prospecto_id=prospecto.id,
            nombre_negocio=nombre_negocio,
            estado=prospecto.estado,
            proximo_contacto=fecha_contacto,
            dias_hasta=dias_hasta,
        )
        if dias_hasta < 0:
            vencidos.append(recordatorio)
        elif dias_hasta == 0:
            para_hoy.append(recordatorio)
        else:
            proximos.append(recordatorio)

    return DashboardResumen(
        negocios_total=negocios_total,
        negocios_sin_web=negocios_sin_web,
        oportunidades_potencial_medio_alto=oportunidades,
        paginas_generadas=paginas_generadas,
        propuestas_pendientes=propuestas_pendientes,
        clientes=clientes,
        ingresos_registrados_usd=ingresos,
        agenda=AgendaSeguimientos(
            vencidos=vencidos,
            hoy=para_hoy,
            proximos=proximos,
        ),
        negocios_con_web=negocios_con_web,
        negocios_con_telefono=negocios_con_telefono,
        prospectos_por_estado=prospectos_por_estado,
        comunicaciones_total=comunicaciones_total,
        ultimos_contactos=ultimos_contactos,
    )
