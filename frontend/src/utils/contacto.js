// Utilidades para construir enlaces de WhatsApp, OpenStreetMap y fechas.

/** Deja solo dígitos y arma un número internacional para wa.me. */
export function numeroWhatsapp(telefono, pais = 'Uruguay') {
  if (!telefono) return ''
  const partes = String(telefono).split(/[;,\n/]| o /)
  const elegido = partes.find((parte) => /\d/.test(parte)) ?? String(telefono)
  let digitos = elegido.replace(/\D/g, '')
  if (!digitos) return ''

  if (digitos.startsWith('598') && digitos.length >= 11) return digitos
  if (digitos.startsWith('54') && digitos.length >= 10) return digitos

  if (digitos.startsWith('0')) digitos = digitos.slice(1)

  const nombrePais = String(pais || '').trim().toLowerCase()
  if (nombrePais === 'argentina' || nombrePais === 'ar') return `54${digitos}`
  return `598${digitos}`
}

/** Valores visibles de la ficha: primero lo editado a mano, luego los datos externos. */
export function telefonoVisible(negocio) {
  return negocio?.telefono || negocio?.telefono_google || ''
}

export function correoVisible(negocio) {
  return negocio?.correo || negocio?.correo_google || ''
}

export function sitioWebVisible(negocio) {
  return negocio?.sitio_web || negocio?.sitio_web_google || ''
}

export function direccionVisible(negocio) {
  return negocio?.direccion || negocio?.direccion_google || ''
}

export function categoriaVisible(negocio) {
  return negocio?.categoria || negocio?.categoria_google || ''
}

export function latitudVisible(negocio) {
  if (typeof negocio?.latitud === 'number') return negocio.latitud
  if (typeof negocio?.latitud_google === 'number') return negocio.latitud_google
  return null
}

export function longitudVisible(negocio) {
  if (typeof negocio?.longitud === 'number') return negocio.longitud
  if (typeof negocio?.longitud_google === 'number') return negocio.longitud_google
  return null
}

/** Resumen corto del estado de la auditoría web para tarjetas y fichas. */
export function textoEstadoWeb(negocio) {
  const auditoria = negocio?.web_auditoria || {}
  if (negocio?.web_estado === 'ok') {
    const puntaje = Number(auditoria.puntaje)
    return Number.isFinite(puntaje) ? `Web ${puntaje}/100` : 'Web revisada'
  }
  if (negocio?.web_estado === 'error') return 'Web con error'
  if (negocio?.web_estado === 'sin_web') return 'Sin web'
  return 'Web sin revisar'
}

export function textoDistancia(metros) {
  const valor = Number(metros)
  if (!Number.isFinite(valor)) return ''
  if (valor >= 1000) return `${(valor / 1000).toFixed(1)} km`
  return `${Math.round(valor)} m`
}

/** Enlace que abre WhatsApp con el mensaje ya escrito para revisar y enviar. */
export function urlWhatsapp(negocio, mensaje = '') {
  const numero =
    negocio?.whatsapp || numeroWhatsapp(telefonoVisible(negocio))
  if (!numero) return ''
  const base = `https://wa.me/${numero}`
  const texto = String(mensaje || '').trim()
  return texto ? `${base}?text=${encodeURIComponent(texto)}` : base
}

/** Texto inicial editable para escribirle al negocio por WhatsApp. */
export function mensajeWhatsappInicial(negocio) {
  const nombre = negocio?.nombre?.trim()
  if (nombre) {
    return `Hola, buen día. Me comunico con ${nombre} para conversar sobre su negocio. ¿Tienen un momento?`
  }
  return 'Hola, buen día. Me gustaría conversar con ustedes sobre su negocio. ¿Tienen un momento?'
}

function consultaMapa(negocio) {
  if (!negocio) return ''
  return [
    negocio.nombre,
    direccionVisible(negocio),
    negocio.barrio,
    negocio.ciudad,
  ]
    .filter(Boolean)
    .join(', ')
}

/** Enlace real a OpenStreetMap: directamente a las coordenadas si existen. */
export function urlOpenStreetMap(negocio) {
  const lat = latitudVisible(negocio)
  const lng = longitudVisible(negocio)
  if (
    typeof lat === 'number' &&
    typeof lng === 'number' &&
    Number.isFinite(lat) &&
    Number.isFinite(lng)
  ) {
    return `https://www.openstreetmap.org/?mlat=${lat}&mlon=${lng}#map=19/${lat}/${lng}`
  }
  const consulta = consultaMapa(negocio)
  if (!consulta) return ''
  return `https://www.openstreetmap.org/search?query=${encodeURIComponent(consulta)}`
}

/** Mapa incrustado de OpenStreetMap (gratis y sin clave). */
export function urlMapaEmbed(negocio) {
  const lat = latitudVisible(negocio)
  const lng = longitudVisible(negocio)
  if (
    typeof lat !== 'number' ||
    typeof lng !== 'number' ||
    !Number.isFinite(lat) ||
    !Number.isFinite(lng)
  ) {
    return ''
  }
  const margen = 0.004
  const bbox = `${lng - margen},${lat - margen},${lng + margen},${lat + margen}`
  return `https://www.openstreetmap.org/export/embed.html?bbox=${encodeURIComponent(
    bbox,
  )}&layer=mapnik&marker=${encodeURIComponent(`${lat},${lng}`)}`
}

function conProtocolo(url) {
  if (!url) return ''
  return /^https?:\/\//i.test(url) ? url : `https://${url}`
}

export function urlSitioWeb(url) {
  return conProtocolo(url)
}

export function urlTelefono(telefono) {
  if (!telefono) return ''
  return `tel:${String(telefono).replace(/[^\d+]/g, '')}`
}

/** Interpreta fechas ISO del backend (sin zona horaria = UTC). */
export function parsearFecha(valor) {
  if (!valor) return null
  let fecha
  if (valor instanceof Date) {
    fecha = valor
  } else {
    const texto = String(valor)
    const conZona = /[zZ]$|[+-]\d{2}:?\d{2}$/.test(texto)
    fecha = new Date(conZona ? texto : `${texto}Z`)
  }
  return Number.isNaN(fecha.getTime()) ? null : fecha
}

export function formatearFechaHora(valor) {
  const fecha = parsearFecha(valor)
  if (!fecha) return ''
  return fecha.toLocaleString('es-UY', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

/** Formatea una fecha tipo "2026-12-29" sin desfase de zona horaria. */
export function formatearFechaCorta(valor) {
  if (!valor) return ''
  const [anio, mes, dia] = String(valor).slice(0, 10).split('-').map(Number)
  if (!anio || !mes || !dia) return String(valor)
  return new Date(anio, mes - 1, dia).toLocaleDateString('es-UY', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

/** Diferencia en días entre hoy y una fecha "YYYY-MM-DD". */
export function diasHastaFecha(valor) {
  if (!valor) return null
  const [anio, mes, dia] = String(valor).slice(0, 10).split('-').map(Number)
  if (!anio || !mes || !dia) return null
  const fecha = new Date(anio, mes - 1, dia)
  const hoy = new Date()
  hoy.setHours(0, 0, 0, 0)
  return Math.round((fecha.getTime() - hoy.getTime()) / 86400000)
}

export function textoDiasHasta(valor) {
  const dias = diasHastaFecha(valor)
  if (dias === null) return ''
  if (dias < 0) {
    const cantidad = Math.abs(dias)
    return `Vencido hace ${cantidad} día${cantidad === 1 ? '' : 's'}`
  }
  if (dias === 0) return 'Vence hoy'
  return `En ${dias} día${dias === 1 ? '' : 's'}`
}

/** Valor para un input datetime-local con la fecha/hora actual local. */
export function ahoraLocalInput() {
  const ahora = new Date()
  const desplazamiento = ahora.getTimezoneOffset() * 60000
  return new Date(ahora.getTime() - desplazamiento).toISOString().slice(0, 16)
}
