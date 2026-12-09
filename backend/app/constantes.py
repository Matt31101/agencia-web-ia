"""Valores fijos que comparten la base de datos y la API.

Tenerlos en un solo lugar evita errores de escritura (por ejemplo "contactado"
escrito de tres formas distintas) y facilita cambiarlos en el futuro.
"""

# MÓDULO F: estados del proceso comercial de un prospecto.
ESTADOS_PROSPECTO = [
    "nuevo",
    "analizado",
    "propuesta_generada",
    "contactado",
    "interesado",
    "cliente",
    "rechazado",
]

# Etiquetas legibles para mostrar en el panel.
ETIQUETAS_ESTADO = {
    "nuevo": "Nuevo",
    "analizado": "Analizado",
    "propuesta_generada": "Propuesta generada",
    "contactado": "Contactado",
    "interesado": "Interesado",
    "cliente": "Cliente",
    "rechazado": "Rechazado",
}

# MÓDULO C: estado del análisis de IA de cada negocio.
ESTADOS_ANALISIS = ["pendiente", "analizado", "error"]

# MÓDULO C: oportunidad comercial detectada.
NIVELES_POTENCIAL = ["desconocido", "bajo", "medio", "alto"]
