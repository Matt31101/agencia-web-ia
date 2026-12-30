// Dirección del backend. Se puede cambiar con VITE_API_URL al compilar o al
// arrancar; por defecto usa el servidor local.
export const API_URL =
  import.meta.env.VITE_API_URL?.trim() || 'http://127.0.0.1:8000'

/** Pide datos al backend y convierte los errores en mensajes en español. */
async function pedir(ruta, opciones = {}) {
  let respuesta
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, {
      headers: { 'Content-Type': 'application/json' },
      ...opciones,
    })
  } catch {
    throw new Error(
      'No se pudo conectar con el backend. ¿Está arrancado? Ejecuta: uvicorn app.main:app',
    )
  }

  if (!respuesta.ok) {
    let mensaje = `Error ${respuesta.status}`
    try {
      const datos = await respuesta.json()
      if (typeof datos.detail === 'string') {
        mensaje = datos.detail
      } else if (datos.detail?.mensaje) {
        mensaje = datos.detail.mensaje
      } else if (Array.isArray(datos.detail)) {
        mensaje = datos.detail.map((e) => e.msg).join(' · ')
      }
    } catch {
      /* respuesta sin cuerpo */
    }
    const fallo = new Error(mensaje)
    fallo.status = respuesta.status
    throw fallo
  }

  if (respuesta.status === 204) return null
  return respuesta.json()
}

export const api = {
  ping: () => pedir('/api/ping'),
  categorias: () => pedir('/api/busqueda/categorias'),
  buscar: (datos) =>
    pedir('/api/busqueda', { method: 'POST', body: JSON.stringify(datos) }),
  negocios: (limite = 500, incluirPrueba = false) =>
    pedir(
      `/api/negocios?limite=${limite}&incluir_prueba=${
        incluirPrueba ? 'true' : 'false'
      }`,
    ),
  actualizarNegocio: (negocioId, datos) =>
    pedir(`/api/negocios/${negocioId}`, {
      method: 'PATCH',
      body: JSON.stringify(datos),
    }),
  actualizarDatosGratis: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/datos-gratis`, { method: 'POST' }),
  auditarWeb: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/auditar-web`, { method: 'POST' }),
  analizarZona: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/analizar-zona`, { method: 'POST' }),
  resumenDashboard: () => pedir('/api/dashboard/resumen'),
  estadosProspectos: () => pedir('/api/prospectos/estados'),
  prospectos: (incluirPrueba = false) =>
    pedir(`/api/prospectos?incluir_prueba=${incluirPrueba ? 'true' : 'false'}`),
  actualizarProspecto: (prospectoId, datos) =>
    pedir(`/api/prospectos/${prospectoId}`, {
      method: 'PATCH',
      body: JSON.stringify(datos),
    }),
  comunicacionesDe: (prospectoId) =>
    pedir(`/api/prospectos/${prospectoId}/comunicaciones`),
  crearComunicacion: (prospectoId, datos) =>
    pedir(`/api/prospectos/${prospectoId}/comunicaciones`, {
      method: 'POST',
      body: JSON.stringify(datos),
    }),
  eliminarComunicacion: (comunicacionId) =>
    pedir(`/api/comunicaciones/${comunicacionId}`, { method: 'DELETE' }),
}
