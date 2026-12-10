"""Cálculo agregado de métricas para el panel de control."""

from datetime import date, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.models.prospecto import Prospecto
from app.schemas.dashboard import (
    AgendaSeguimientos,
    DashboardResumen,
    RecordatorioSeguimiento,
)


def obtener_resumen(db: Session) -> DashboardResumen:
    """Cuenta resultados desde SQLite sin cargar todas las filas en memoria."""
    negocios_total = db.scalar(select(func.count(Negocio.id))) or 0
    negocios_sin_web = (
        db.scalar(
            select(func.count(Negocio.id)).where(
                or_(Negocio.sitio_web == "", Negocio.sitio_web.is_(None))
            )
        )
        or 0
    )
    oportunidades = (
        db.scalar(
            select(func.count(Negocio.id)).where(
                Negocio.potencial.in_(["medio", "alto"])
            )
        )
        or 0
    )
    paginas_generadas = db.scalar(select(func.count(Pagina.id))) or 0
    propuestas_pendientes = (
        db.scalar(
            select(func.count(Prospecto.id)).where(
                Prospecto.estado == "propuesta_generada"
            )
        )
        or 0
    )
    clientes = (
        db.scalar(
            select(func.count(Prospecto.id)).where(Prospecto.estado == "cliente")
        )
        or 0
    )
    ingresos = (
        db.scalar(select(func.sum(Prospecto.ingreso_registrado_usd))) or 0.0
    )

    hoy = date.today()
    fecha_limite = hoy + timedelta(days=7)
    filas_agenda = db.execute(
        select(Prospecto, Negocio.nombre)
        .join(Negocio, Negocio.id == Prospecto.negocio_id)
        .where(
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
    )
