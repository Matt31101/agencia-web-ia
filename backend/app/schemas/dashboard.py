"""Respuesta de las métricas agregadas del panel."""

from datetime import date

from pydantic import BaseModel, ConfigDict

from app.schemas.prospecto import EstadoProspecto


class RecordatorioSeguimiento(BaseModel):
    prospecto_id: int
    nombre_negocio: str
    estado: EstadoProspecto
    proximo_contacto: date
    dias_hasta: int


class AgendaSeguimientos(BaseModel):
    vencidos: list[RecordatorioSeguimiento]
    hoy: list[RecordatorioSeguimiento]
    proximos: list[RecordatorioSeguimiento]


class DashboardResumen(BaseModel):
    negocios_total: int
    negocios_sin_web: int
    oportunidades_potencial_medio_alto: int
    paginas_generadas: int
    propuestas_pendientes: int
    clientes: int
    ingresos_registrados_usd: float
    agenda: AgendaSeguimientos

    model_config = ConfigDict(from_attributes=True)
