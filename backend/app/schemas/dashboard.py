"""Respuesta de las métricas agregadas del panel."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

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


class UltimoContacto(BaseModel):
    id: int
    prospecto_id: int
    nombre_negocio: str
    fecha: datetime
    canal: str
    resultado: str
    nota: str


class DashboardResumen(BaseModel):
    negocios_total: int
    negocios_sin_web: int
    oportunidades_potencial_medio_alto: int
    paginas_generadas: int
    propuestas_pendientes: int
    clientes: int
    ingresos_registrados_usd: float
    agenda: AgendaSeguimientos

    # Datos del panel orientado a fichas de clientes y comunicaciones.
    negocios_con_web: int = 0
    negocios_con_telefono: int = 0
    prospectos_por_estado: dict[str, int] = Field(default_factory=dict)
    comunicaciones_total: int = 0
    ultimos_contactos: list[UltimoContacto] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
