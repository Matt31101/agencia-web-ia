"""Valores fijos que comparten la base de datos y la API.

Tenerlos en un solo lugar evita errores de escritura (por ejemplo "contactado"
escrito de tres formas distintas) y facilita cambiarlos en el futuro.
"""

# MÓDULO F: estados visibles del proceso comercial de un prospecto.
# Los valores históricos "analizado" y "propuesta_generada" se retiraron de la
# interfaz y de los datos; los esquemas los aceptan solo por compatibilidad.
ESTADOS_PROSPECTO = [
    "nuevo",
    "contactado",
    "interesado",
    "cliente",
    "rechazado",
]

# Etiquetas legibles para mostrar en el panel.
ETIQUETAS_ESTADO = {
    "nuevo": "Nuevo",
    "contactado": "Contactado",
    "interesado": "Interesado",
    "cliente": "Cliente",
    "rechazado": "Rechazado",
}

# MÓDULO C: estado del análisis de IA de cada negocio.
ESTADOS_ANALISIS = ["pendiente", "analizado", "error"]

# MÓDULO C: oportunidad comercial detectada.
NIVELES_POTENCIAL = ["desconocido", "bajo", "medio", "alto"]

# Fuentes que son datos de prueba (no son negocios reales). Se conservan en la
# base y en el Excel, pero la interfaz las oculta por defecto.
FUENTES_PRUEBA = ("ejemplo", "simulacion")

# Comunicaciones registradas con cada prospecto (historial de contacto).
CANALES_COMUNICACION = [
    "whatsapp",
    "llamada",
    "correo",
    "reunion",
    "presencial",
    "otro",
]

ETIQUETAS_CANAL = {
    "whatsapp": "WhatsApp",
    "llamada": "Llamada",
    "correo": "Correo",
    "reunion": "Reunión",
    "presencial": "Presencial",
    "otro": "Otro",
}

RESULTADOS_COMUNICACION = [
    "sin_respuesta",
    "respondio",
    "interesado",
    "reunion_agendada",
    "cliente_cerrado",
    "no_interesado",
    "otro",
]

ETIQUETAS_RESULTADO = {
    "sin_respuesta": "Sin respuesta",
    "respondio": "Respondió",
    "interesado": "Interesado",
    "reunion_agendada": "Reunión agendada",
    "cliente_cerrado": "Cliente cerrado",
    "no_interesado": "No interesado",
    "otro": "Otro",
}
