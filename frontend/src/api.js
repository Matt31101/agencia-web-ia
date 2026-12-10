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
  negocios: (limite = 100) => pedir(`/api/negocios?limite=${limite}`),
  estadoIa: () => pedir('/api/analisis/estado'),
  analisisDe: (negocioId) => pedir(`/api/negocios/${negocioId}/analisis`),
  analizar: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/analisis`, { method: 'POST' }),
  estadoPaginas: () => pedir('/api/paginas/estado'),
  paginasDe: (negocioId) => pedir(`/api/negocios/${negocioId}/paginas`),
  generarPagina: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/pagina`, { method: 'POST' }),
  urlVistaPagina: (paginaId) => `${API_URL}/api/paginas/${paginaId}/vista`,
  urlDescargaPagina: (paginaId) =>
    `${API_URL}/api/paginas/${paginaId}/descargar`,
  estadoPropuestas: () => pedir('/api/propuestas/estado'),
  resumenDashboard: () => pedir('/api/dashboard/resumen'),
  estadosProspectos: () => pedir('/api/prospectos/estados'),
  prospectos: () => pedir('/api/prospectos'),
  actualizarProspecto: (prospectoId, datos) =>
    pedir(`/api/prospectos/${prospectoId}`, {
      method: 'PATCH',
      body: JSON.stringify(datos),
    }),
  propuestaDe: (negocioId) => pedir(`/api/negocios/${negocioId}/propuesta`),
  generarPropuesta: (negocioId) =>
    pedir(`/api/negocios/${negocioId}/propuesta`, { method: 'POST' }),
  actualizarPropuesta: (propuestaId, datos) =>
    pedir(`/api/propuestas/${propuestaId}`, {
      method: 'PATCH',
      body: JSON.stringify(datos),
    }),
}
