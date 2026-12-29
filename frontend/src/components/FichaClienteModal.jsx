import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from '../api'
import {
  ahoraLocalInput,
  categoriaVisible,
  correoVisible,
  direccionVisible,
  formatearFechaCorta,
  formatearFechaHora,
  latitudVisible,
  longitudVisible,
  mensajeWhatsappInicial,
  sitioWebVisible,
  telefonoVisible,
  textoDiasHasta,
  urlMapaEmbed,
  urlOpenStreetMap,
  urlSitioWeb,
  urlTelefono,
  urlWhatsapp,
} from '../utils/contacto'

const CLASE_CAMPO =
  'mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20'

const ETIQUETAS_FUENTE = {
  openstreetmap: 'OpenStreetMap',
  ejemplo: 'Ejemplo',
  simulacion: 'Simulación',
  manual: 'Manual',
}

const ETIQUETAS_PROVEEDOR = {
  tomtom: 'TomTom',
  geoapify: 'Geoapify',
  tomtom_geoapify: 'TomTom + Geoapify',
}

const ESTADOS_TEMPRANOS = ['nuevo']

function estadoSugerido(estado) {
  return ESTADOS_TEMPRANOS.includes(estado) ? 'contactado' : ''
}

function Campo({ etiqueta, children }) {
  return (
    <label className="block text-xs font-medium text-slate-400">
      {etiqueta}
      {children}
    </label>
  )
}

function Dato({ etiqueta, origenExterno = false, children }) {
  return (
    <div className="grid gap-1 border-b border-slate-800/60 py-2.5 last:border-0 sm:grid-cols-[120px_1fr] sm:gap-3">
      <dt className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
        {etiqueta}
      </dt>
      <dd className="min-w-0 break-words text-sm text-slate-200">
        <span className="inline-flex flex-wrap items-center gap-1.5">
          {children}
          {origenExterno && (
            <span className="inline-flex items-center rounded bg-sky-500/10 px-1.5 py-0.5 text-[10px] font-medium text-sky-300 ring-1 ring-inset ring-sky-500/25">
              Datos externos
            </span>
          )}
        </span>
      </dd>
    </div>
  )
}

function SinDato() {
  return <span className="text-slate-500">Sin dato</span>
}

function IconoEquis({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      className={className}
      aria-hidden="true"
    >
      <path d="M6 6l12 12M18 6L6 18" strokeLinecap="round" />
    </svg>
  )
}

function borradorDesdeNegocio(negocio) {
  return {
    nombre: negocio.nombre || '',
    categoria: negocio.categoria || '',
    telefono: negocio.telefono || '',
    correo: negocio.correo || '',
    direccion: negocio.direccion || '',
    barrio: negocio.barrio || '',
    ciudad: negocio.ciudad || '',
    sitio_web: negocio.sitio_web || '',
    horarios: negocio.horarios || '',
    latitud: negocio.latitud ?? '',
    longitud: negocio.longitud ?? '',
    notas: negocio.notas || '',
  }
}

export default function FichaClienteModal({
  prospecto,
  config,
  tomtomListo = false,
  geoapifyListo = false,
  onCerrar,
  onActualizado,
}) {
  const negocio = prospecto.negocio || {}
  const etiquetas = config?.etiquetas || {}
  const etiquetasCanal = config?.etiquetas_canal || {}
  const etiquetasResultado = config?.etiquetas_resultado || {}
  const estados = config?.estados || []
  const canales = config?.canales || []
  const resultados = config?.resultados || []

  const [borrador, setBorrador] = useState(() => ({
    estado: prospecto.estado,
    precio_propuesto: prospecto.precio_propuesto ?? '',
    ingreso_registrado_usd: prospecto.ingreso_registrado_usd ?? '',
    notas: prospecto.notas ?? '',
    proximo_contacto: prospecto.proximo_contacto ?? '',
  }))
  const [guardando, setGuardando] = useState(false)
  const [errorSeguimiento, setErrorSeguimiento] = useState('')
  const [guardadoSeguimiento, setGuardadoSeguimiento] = useState('')

  const [editandoDatos, setEditandoDatos] = useState(false)
  const [borradorNegocio, setBorradorNegocio] = useState(() =>
    borradorDesdeNegocio(negocio),
  )
  const [guardandoNegocio, setGuardandoNegocio] = useState(false)
  const [errorNegocio, setErrorNegocio] = useState('')
  const [okNegocio, setOkNegocio] = useState('')

  const [actualizandoGratis, setActualizandoGratis] = useState(false)
  const [errorGratis, setErrorGratis] = useState('')
  const [okGratis, setOkGratis] = useState('')
  const [avisosGratis, setAvisosGratis] = useState([])

  const [comunicaciones, setComunicaciones] = useState([])
  const [cargandoHistorial, setCargandoHistorial] = useState(true)
  const [errorHistorial, setErrorHistorial] = useState('')

  const [contacto, setContacto] = useState(() => ({
    canal: 'whatsapp',
    resultado: 'sin_respuesta',
    nota: '',
    fecha: ahoraLocalInput(),
    estado_nuevo: estadoSugerido(prospecto.estado),
  }))
  const [guardandoContacto, setGuardandoContacto] = useState(false)
  const [errorContacto, setErrorContacto] = useState('')
  const [contactoOk, setContactoOk] = useState('')

  const [mensaje, setMensaje] = useState(() => mensajeWhatsappInicial(negocio))
  const [copiado, setCopiado] = useState('') // '' | 'ok' | 'error'

  const panelRef = useRef(null)
  const cerrarRef = useRef(null)
  const onCerrarRef = useRef(onCerrar)
  onCerrarRef.current = onCerrar

  const cargarHistorial = useCallback(async () => {
    setCargandoHistorial(true)
    setErrorHistorial('')
    try {
      const lista = await api.comunicacionesDe(prospecto.id)
      setComunicaciones(lista)
    } catch (fallo) {
      setErrorHistorial(fallo.message)
    } finally {
      setCargandoHistorial(false)
    }
  }, [prospecto.id])

  useEffect(() => {
    cargarHistorial()
  }, [cargarHistorial])

  // Bloquear el fondo, cerrar con Escape y devolver el foco al cerrar.
  useEffect(() => {
    const overflowPrevio = document.body.style.overflow
    const enfocadoPrevio = document.activeElement
    document.body.style.overflow = 'hidden'
    cerrarRef.current?.focus()

    function alTeclear(evento) {
      if (evento.key === 'Escape') onCerrarRef.current?.()
    }

    window.addEventListener('keydown', alTeclear)
    return () => {
      document.body.style.overflow = overflowPrevio
      window.removeEventListener('keydown', alTeclear)
      if (enfocadoPrevio instanceof HTMLElement) enfocadoPrevio.focus()
    }
  }, [])

  function editarBorrador(campo, valor) {
    setBorrador((actual) => ({ ...actual, [campo]: valor }))
    setGuardadoSeguimiento('')
  }

  function editarContacto(campo, valor) {
    setContacto((actual) => ({ ...actual, [campo]: valor }))
    setContactoOk('')
  }

  function editarNegocio(campo, valor) {
    setBorradorNegocio((actual) => ({ ...actual, [campo]: valor }))
    setOkNegocio('')
    setErrorNegocio('')
  }

  async function guardarSeguimiento(evento) {
    evento.preventDefault()
    setGuardando(true)
    setErrorSeguimiento('')
    setGuardadoSeguimiento('')

    const datos = {
      estado: borrador.estado,
      precio_propuesto:
        borrador.precio_propuesto === ''
          ? null
          : Number(borrador.precio_propuesto),
      ingreso_registrado_usd:
        borrador.ingreso_registrado_usd === ''
          ? null
          : Number(borrador.ingreso_registrado_usd),
      notas: borrador.notas,
      proximo_contacto: borrador.proximo_contacto || null,
    }

    if (
      (datos.precio_propuesto !== null &&
        (Number.isNaN(datos.precio_propuesto) || datos.precio_propuesto < 0)) ||
      (datos.ingreso_registrado_usd !== null &&
        (Number.isNaN(datos.ingreso_registrado_usd) ||
          datos.ingreso_registrado_usd < 0))
    ) {
      setErrorSeguimiento('Los importes deben ser números mayores o iguales a 0.')
      setGuardando(false)
      return
    }

    try {
      const actualizado = await api.actualizarProspecto(prospecto.id, datos)
      setBorrador({
        estado: actualizado.estado,
        precio_propuesto: actualizado.precio_propuesto ?? '',
        ingreso_registrado_usd: actualizado.ingreso_registrado_usd ?? '',
        notas: actualizado.notas ?? '',
        proximo_contacto: actualizado.proximo_contacto ?? '',
      })
      onActualizado?.(actualizado)
      setGuardadoSeguimiento('Seguimiento guardado.')
    } catch (fallo) {
      setErrorSeguimiento(fallo.message)
    } finally {
      setGuardando(false)
    }
  }

  async function guardarDatosNegocio(evento) {
    evento.preventDefault()
    setGuardandoNegocio(true)
    setErrorNegocio('')
    setOkNegocio('')

    const nombre = borradorNegocio.nombre.trim()
    if (!nombre) {
      setErrorNegocio('El nombre del negocio no puede estar vacío.')
      setGuardandoNegocio(false)
      return
    }

    const numeroONulo = (texto) => {
      if (texto === '' || texto === null || texto === undefined) return null
      const numero = Number(texto)
      return Number.isNaN(numero) ? NaN : numero
    }
    const latitud = numeroONulo(borradorNegocio.latitud)
    const longitud = numeroONulo(borradorNegocio.longitud)

    if (
      Number.isNaN(latitud) ||
      Number.isNaN(longitud) ||
      (latitud !== null && (latitud < -90 || latitud > 90)) ||
      (longitud !== null && (longitud < -180 || longitud > 180))
    ) {
      setErrorNegocio(
        'La latitud debe estar entre -90 y 90 y la longitud entre -180 y 180.',
      )
      setGuardandoNegocio(false)
      return
    }

    const datos = {
      nombre,
      categoria: borradorNegocio.categoria.trim(),
      telefono: borradorNegocio.telefono.trim(),
      correo: borradorNegocio.correo.trim(),
      direccion: borradorNegocio.direccion.trim(),
      barrio: borradorNegocio.barrio.trim(),
      ciudad: borradorNegocio.ciudad.trim(),
      sitio_web: borradorNegocio.sitio_web.trim(),
      horarios: borradorNegocio.horarios.trim(),
      latitud,
      longitud,
      notas: borradorNegocio.notas.trim(),
    }

    try {
      const actualizado = await api.actualizarNegocio(negocio.id, datos)
      setBorradorNegocio(borradorDesdeNegocio(actualizado))
      onActualizado?.({ ...prospecto, negocio: actualizado })
      setOkNegocio('Datos del negocio guardados.')
      setEditandoDatos(false)
    } catch (fallo) {
      setErrorNegocio(fallo.message)
    } finally {
      setGuardandoNegocio(false)
    }
  }

  async function actualizarGratis() {
    if (!datosGratisListo) return
    setActualizandoGratis(true)
    setErrorGratis('')
    setOkGratis('')
    setAvisosGratis([])
    try {
      const respuesta = await api.actualizarDatosGratis(negocio.id)
      onActualizado?.({ ...prospecto, negocio: respuesta.negocio })
      const usados = respuesta.proveedores?.join(' + ') || 'fuentes gratis'
      setOkGratis(`Datos actualizados desde ${usados}.`)
      setAvisosGratis(respuesta.avisos || [])
    } catch (fallo) {
      setErrorGratis(fallo.message)
    } finally {
      setActualizandoGratis(false)
    }
  }

  async function registrarContacto(evento) {
    evento.preventDefault()
    setGuardandoContacto(true)
    setErrorContacto('')
    setContactoOk('')

    const datos = {
      canal: contacto.canal,
      resultado: contacto.resultado,
      nota: contacto.nota,
    }
    if (contacto.fecha) {
      const fecha = new Date(contacto.fecha)
      if (!Number.isNaN(fecha.getTime())) datos.fecha = fecha.toISOString()
    }
    if (contacto.estado_nuevo) datos.estado_nuevo = contacto.estado_nuevo

    try {
      const creada = await api.crearComunicacion(prospecto.id, datos)
      setComunicaciones((actuales) => [creada, ...actuales])

      if (contacto.estado_nuevo) {
        const nuevoEstado = contacto.estado_nuevo
        setBorrador((actual) => ({ ...actual, estado: nuevoEstado }))
        onActualizado?.({ ...prospecto, estado: nuevoEstado })
      }

      setContacto((actual) => ({
        ...actual,
        resultado: 'sin_respuesta',
        nota: '',
        fecha: ahoraLocalInput(),
        estado_nuevo: estadoSugerido(
          contacto.estado_nuevo || prospecto.estado,
        ),
      }))
      setContactoOk('Contacto guardado en el historial.')
    } catch (fallo) {
      setErrorContacto(fallo.message)
    } finally {
      setGuardandoContacto(false)
    }
  }

  async function eliminarComunicacion(comunicacionId) {
    if (!window.confirm('¿Eliminar este registro del historial?')) return
    setErrorHistorial('')
    try {
      await api.eliminarComunicacion(comunicacionId)
      setComunicaciones((actuales) =>
        actuales.filter((item) => item.id !== comunicacionId),
      )
    } catch (fallo) {
      setErrorHistorial(fallo.message)
    }
  }

  async function copiarMensaje() {
    if (!mensaje.trim()) {
      setCopiado('error')
      return
    }
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error('Portapapeles no disponible')
      }
      await navigator.clipboard.writeText(mensaje)
      setCopiado('ok')
      setTimeout(() => setCopiado(''), 2500)
    } catch {
      setCopiado('error')
    }
  }

  const telefono = telefonoVisible(negocio)
  const categoria = categoriaVisible(negocio)
  const direccion = direccionVisible(negocio)
  const correo = correoVisible(negocio)
  const webVisible = sitioWebVisible(negocio)
  const latitud = latitudVisible(negocio)
  const longitud = longitudVisible(negocio)
  const telefonoEsExterno = !negocio.telefono && Boolean(negocio.telefono_google)
  const direccionEsExterna =
    !negocio.direccion && Boolean(negocio.direccion_google)
  const correoEsExterno = !negocio.correo && Boolean(negocio.correo_google)
  const webEsExterno = !negocio.sitio_web && Boolean(negocio.sitio_web_google)
  const coordsSonExternas =
    negocio.latitud == null && negocio.latitud_google != null
  const horaBase = negocio.horarios || ''
  const horaGoogle = negocio.horarios_google || ''
  const horariosMostrados = horaBase || horaGoogle
  const datosGratisListo = tomtomListo || geoapifyListo
  const proveedor = ETIQUETAS_PROVEEDOR[negocio.proveedor_datos] || ''
  const hayDatosExternos =
    Boolean(negocio.proveedor_datos) ||
    Boolean(negocio.correo_google) ||
    Boolean(negocio.resumen_google) ||
    Boolean(negocio.tipos_google) ||
    Boolean(negocio.horarios_google)

  const enlaceWhatsapp = urlWhatsapp(negocio, mensaje)
  const enlaceMapa = urlOpenStreetMap(negocio)
  const mapaEmbed = urlMapaEmbed(negocio)
  const sitioWeb = urlSitioWeb(webVisible)
  const telefonoUrl = urlTelefono(telefono)
  const diasProximo = textoDiasHasta(borrador.proximo_contacto)
  const fuente = ETIQUETAS_FUENTE[negocio.fuente] || negocio.fuente || 'Sin fuente'

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-slate-950/80 backdrop-blur-sm sm:items-center sm:p-6"
      onMouseDown={(evento) => {
        if (evento.target === evento.currentTarget) onCerrar()
      }}
    >
      <div
        ref={panelRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-ficha-cliente"
        className="flex max-h-[94dvh] w-full max-w-6xl flex-col overflow-hidden rounded-t-3xl border border-slate-700/70 bg-slate-900 shadow-2xl shadow-black/60 sm:max-h-[92vh] sm:rounded-3xl"
      >
        {/* Cabecera */}
        <div className="flex items-start justify-between gap-4 border-b border-slate-800 bg-slate-900 px-4 py-3.5 sm:px-6 sm:py-4">
          <div className="min-w-0">
            <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-indigo-300">
              Ficha de cliente
            </p>
            <h2
              id="titulo-ficha-cliente"
              className="mt-1 truncate text-lg font-semibold text-white sm:text-xl"
            >
              {negocio.nombre || `Negocio ${prospecto.negocio_id}`}
            </h2>
            <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              <span>
                {[categoria || 'Sin categoría', negocio.barrio, negocio.ciudad]
                  .filter(Boolean)
                  .join(' · ')}
              </span>
              <span aria-hidden="true">·</span>
              <span>{etiquetas[borrador.estado] || borrador.estado}</span>
              <span
                className={`inline-flex items-center rounded px-1.5 py-0.5 text-[10px] font-medium ring-1 ring-inset ${
                  negocio.fuente === 'openstreetmap'
                    ? 'bg-sky-500/10 text-sky-300 ring-sky-500/25'
                    : 'bg-slate-500/10 text-slate-400 ring-slate-600/30'
                }`}
              >
                {fuente}
              </span>
            </div>
          </div>

          <button
            ref={cerrarRef}
            type="button"
            onClick={onCerrar}
            aria-label="Cerrar ficha de cliente"
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-slate-700 text-slate-400 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          >
            <IconoEquis />
          </button>
        </div>

        {/* Contenido desplazable */}
        <div className="min-h-0 flex-1 overflow-y-auto bg-slate-950/50 p-4 sm:p-6">
          <div className="grid gap-5 lg:grid-cols-[1.05fr_0.95fr]">
            {/* Columna izquierda: datos del negocio, ubicación y WhatsApp */}
            <div className="min-w-0 space-y-4">
              <section
                aria-labelledby="titulo-info-negocio"
                className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/60"
              >
                <div className="flex flex-wrap items-start justify-between gap-2 p-4 sm:p-5">
                  <div>
                    <h3
                      id="titulo-info-negocio"
                      className="text-base font-semibold text-slate-100"
                    >
                      Información del negocio
                    </h3>
                    <p className="mt-1 text-xs text-slate-400">
                      Datos reales guardados en tu base, con acceso directo a su
                      ubicación exacta en OpenStreetMap.
                    </p>
                  </div>
                  {negocio.potencial && (
                    <span className="inline-flex items-center rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-300 ring-1 ring-inset ring-slate-700">
                      Potencial: {negocio.potencial}
                    </span>
                  )}
                </div>

                {mapaEmbed ? (
                  <div className="relative h-44 overflow-hidden border-y border-slate-800 bg-slate-950/60">
                    <div
                      aria-hidden="true"
                      className="pointer-events-none absolute inset-0 grid place-items-center px-4 text-center text-xs text-slate-500"
                    >
                      Vista del mapa en OpenStreetMap
                    </div>
                    <iframe
                      title={`Mapa de ${negocio.nombre || 'el negocio'} en OpenStreetMap`}
                      src={mapaEmbed}
                      loading="lazy"
                      referrerPolicy="no-referrer-when-downgrade"
                      className="relative h-full w-full border-0"
                    />
                  </div>
                ) : (
                  <div className="border-y border-slate-800 bg-slate-950/60 px-4 py-5 text-center text-xs text-slate-500">
                    Sin coordenadas guardadas para mostrar el mapa.
                  </div>
                )}

                <div className="flex flex-wrap gap-2 p-4 pb-1 sm:px-5">
                  {enlaceMapa ? (
                    <a
                      href={enlaceMapa}
                      target="_blank"
                      rel="noreferrer noopener"
                      title="Abrir la ubicación exacta en OpenStreetMap"
                      className="inline-flex items-center gap-1.5 rounded-lg border border-sky-500/30 bg-sky-500/10 px-3 py-2 text-xs font-medium text-sky-200 transition hover:bg-sky-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-300"
                    >
                      Abrir ubicación en OpenStreetMap ↗
                    </a>
                  ) : (
                    <span className="rounded-lg border border-slate-800 px-3 py-2 text-xs text-slate-500">
                      Sin coordenadas para OpenStreetMap
                    </span>
                  )}
                  {telefonoUrl && (
                    <a
                      href={telefonoUrl}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-200 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                    >
                      Llamar
                    </a>
                  )}
                  {sitioWeb && (
                    <a
                      href={sitioWeb}
                      target="_blank"
                      rel="noreferrer noopener"
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-200 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                    >
                      Abrir sitio web ↗
                    </a>
                  )}
                  <button
                    type="button"
                    onClick={() => {
                      if (!editandoDatos) {
                        setBorradorNegocio(borradorDesdeNegocio(negocio))
                        setErrorNegocio('')
                        setOkNegocio('')
                      }
                      setEditandoDatos((valor) => !valor)
                    }}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-500/30 bg-indigo-500/10 px-3 py-2 text-xs font-medium text-indigo-200 transition hover:bg-indigo-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300"
                  >
                    {editandoDatos ? 'Cerrar edición' : 'Editar datos'}
                  </button>
                  <button
                    type="button"
                    onClick={actualizarGratis}
                    disabled={!datosGratisListo || actualizandoGratis}
                    title={
                      datosGratisListo
                        ? 'Traer datos gratis con TomTom y/o Geoapify (sin tarjeta)'
                        : 'Falta TOMTOM_API_KEY y/o GEOAPIFY_API_KEY en backend/.env'
                    }
                    className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-xs font-medium text-emerald-200 transition hover:bg-emerald-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {actualizandoGratis
                      ? 'Consultando fuentes gratis…'
                      : 'Actualizar datos gratis'}
                  </button>
                </div>

                {!datosGratisListo && (
                  <p className="mx-4 mt-2 rounded-xl border border-emerald-500/20 bg-emerald-500/[0.05] px-3 py-2 text-[11px] leading-relaxed text-emerald-100/80 sm:mx-5">
                    Para actualizar gratis (sin tarjeta), agregá{' '}
                    <code className="mx-1 rounded bg-slate-900 px-1 py-0.5 text-emerald-100">
                      TOMTOM_API_KEY
                    </code>{' '}
                    y/o{' '}
                    <code className="mx-1 rounded bg-slate-900 px-1 py-0.5 text-emerald-100">
                      GEOAPIFY_API_KEY
                    </code>{' '}
                    en <code>backend/.env</code> y reiniciá el backend. TomTom
                    aporta teléfono, web, horarios y ubicación; Geoapify aporta
                    correo y completa datos.
                  </p>
                )}
                {errorGratis && (
                  <p
                    role="alert"
                    className="mx-4 mt-2 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-200 sm:mx-5"
                  >
                    {errorGratis}
                  </p>
                )}
                {okGratis && (
                  <p
                    role="status"
                    className="mx-4 mt-2 rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-200 sm:mx-5"
                  >
                    {okGratis}
                  </p>
                )}
                {avisosGratis.length > 0 && (
                  <ul className="mx-4 mt-2 space-y-1 rounded-xl border border-amber-500/20 bg-amber-500/[0.06] px-3 py-2 text-[11px] leading-relaxed text-amber-200/90 sm:mx-5">
                    {avisosGratis.map((aviso, indice) => (
                      <li key={`${indice}-${aviso}`}>• {aviso}</li>
                    ))}
                  </ul>
                )}
                <dl className="px-4 pb-3 pt-1 sm:px-5">
                  <Dato etiqueta="Dirección" origenExterno={direccionEsExterna}>
                    {direccion || <SinDato />}
                  </Dato>
                  <Dato etiqueta="Barrio / Ciudad">
                    {[negocio.barrio, negocio.ciudad].filter(Boolean).join(', ') || (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Teléfono" origenExterno={telefonoEsExterno}>
                    {telefono ? (
                      <a
                        href={telefonoUrl}
                        className="text-indigo-300 underline decoration-indigo-500/40 underline-offset-4 hover:text-indigo-100"
                      >
                        {telefono}
                      </a>
                    ) : (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Correo" origenExterno={correoEsExterno}>
                    {correo ? (
                      <a
                        href={`mailto:${correo}`}
                        className="break-all text-indigo-300 underline decoration-indigo-500/40 underline-offset-4 hover:text-indigo-100"
                      >
                        {correo}
                      </a>
                    ) : (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Sitio web" origenExterno={webEsExterno}>
                    {webVisible ? (
                      <a
                        href={sitioWeb}
                        target="_blank"
                        rel="noreferrer noopener"
                        className="break-all text-indigo-300 underline decoration-indigo-500/40 underline-offset-4 hover:text-indigo-100"
                      >
                        {webVisible}
                      </a>
                    ) : (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Horarios">
                    {horariosMostrados ? (
                      <span className="whitespace-pre-line">
                        {horariosMostrados}
                      </span>
                    ) : (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Ubicación" origenExterno={coordsSonExternas}>
                    {typeof latitud === 'number' &&
                    typeof longitud === 'number' ? (
                      <span className="font-mono text-xs text-slate-300">
                        {latitud.toFixed(6)}, {longitud.toFixed(6)}
                      </span>
                    ) : (
                      <SinDato />
                    )}
                  </Dato>
                  <Dato etiqueta="Fuente">
                    <span className="text-xs text-slate-400">
                      {fuente}
                      {negocio.fuente_id ? ` · ${negocio.fuente_id}` : ''}
                      {negocio.fecha_recopilacion
                        ? ` · Recopilado: ${formatearFechaHora(
                            negocio.fecha_recopilacion,
                          )}`
                        : ''}
                    </span>
                  </Dato>
                  {negocio.notas && (
                    <Dato etiqueta="Notas del negocio">
                      <span className="whitespace-pre-line">{negocio.notas}</span>
                    </Dato>
                  )}
                </dl>

                {editandoDatos && (
                  <form
                    onSubmit={guardarDatosNegocio}
                    className="space-y-3 border-t border-slate-800 p-4 sm:p-5"
                  >
                    <div>
                      <h4 className="text-sm font-semibold text-slate-100">
                        Editar datos del negocio
                      </h4>
                      <p className="mt-1 text-xs text-slate-400">
                        Completá teléfono, correo, dirección, ubicación y demás.
                        Si dejás un campo vacío y los datos externos
                        (TomTom/Geoapify) tienen el dato, se seguirá mostrando
                        el externo.
                      </p>
                    </div>

                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="sm:col-span-2">
                        <Campo etiqueta="Nombre">
                          <input
                            className={CLASE_CAMPO}
                            value={borradorNegocio.nombre}
                            onChange={(evento) =>
                              editarNegocio('nombre', evento.target.value)
                            }
                            maxLength={200}
                            required
                          />
                        </Campo>
                      </div>
                      <Campo etiqueta="Categoría">
                        <input
                          className={CLASE_CAMPO}
                          value={borradorNegocio.categoria}
                          onChange={(evento) =>
                            editarNegocio('categoria', evento.target.value)
                          }
                          maxLength={120}
                          placeholder="Restaurante, barbería..."
                        />
                      </Campo>
                      <Campo etiqueta="Teléfono">
                        <input
                          className={CLASE_CAMPO}
                          value={borradorNegocio.telefono}
                          onChange={(evento) =>
                            editarNegocio('telefono', evento.target.value)
                          }
                          maxLength={60}
                          placeholder="+598 99 123 456"
                        />
                      </Campo>
                      <Campo etiqueta="Correo">
                        <input
                          className={CLASE_CAMPO}
                          type="email"
                          value={borradorNegocio.correo}
                          onChange={(evento) =>
                            editarNegocio('correo', evento.target.value)
                          }
                          maxLength={200}
                          placeholder="contacto@negocio.com"
                        />
                      </Campo>
                      <Campo etiqueta="Sitio web">
                        <input
                          className={CLASE_CAMPO}
                          value={borradorNegocio.sitio_web}
                          onChange={(evento) =>
                            editarNegocio('sitio_web', evento.target.value)
                          }
                          maxLength={300}
                          placeholder="https://..."
                        />
                      </Campo>
                      <div className="sm:col-span-2">
                        <Campo etiqueta="Dirección">
                          <input
                            className={CLASE_CAMPO}
                            value={borradorNegocio.direccion}
                            onChange={(evento) =>
                              editarNegocio('direccion', evento.target.value)
                            }
                            maxLength={300}
                          />
                        </Campo>
                      </div>
                      <Campo etiqueta="Barrio">
                        <input
                          className={CLASE_CAMPO}
                          value={borradorNegocio.barrio}
                          onChange={(evento) =>
                            editarNegocio('barrio', evento.target.value)
                          }
                          maxLength={120}
                        />
                      </Campo>
                      <Campo etiqueta="Ciudad">
                        <input
                          className={CLASE_CAMPO}
                          value={borradorNegocio.ciudad}
                          onChange={(evento) =>
                            editarNegocio('ciudad', evento.target.value)
                          }
                          maxLength={120}
                        />
                      </Campo>
                      <Campo etiqueta="Latitud">
                        <input
                          className={CLASE_CAMPO}
                          type="number"
                          step="any"
                          value={borradorNegocio.latitud}
                          onChange={(evento) =>
                            editarNegocio('latitud', evento.target.value)
                          }
                          placeholder="-34.905"
                        />
                      </Campo>
                      <Campo etiqueta="Longitud">
                        <input
                          className={CLASE_CAMPO}
                          type="number"
                          step="any"
                          value={borradorNegocio.longitud}
                          onChange={(evento) =>
                            editarNegocio('longitud', evento.target.value)
                          }
                          placeholder="-56.155"
                        />
                      </Campo>
                      <div className="sm:col-span-2">
                        <Campo etiqueta="Horarios">
                          <textarea
                            className={`${CLASE_CAMPO} min-h-16 resize-y`}
                            value={borradorNegocio.horarios}
                            onChange={(evento) =>
                              editarNegocio('horarios', evento.target.value)
                            }
                            maxLength={1000}
                            placeholder="Lun a Vie 09:00-18:00"
                          />
                        </Campo>
                      </div>
                      <div className="sm:col-span-2">
                        <Campo etiqueta="Notas del negocio">
                          <textarea
                            className={`${CLASE_CAMPO} min-h-16 resize-y`}
                            value={borradorNegocio.notas}
                            onChange={(evento) =>
                              editarNegocio('notas', evento.target.value)
                            }
                            maxLength={4000}
                          />
                        </Campo>
                      </div>
                    </div>

                    {errorNegocio && (
                      <p
                        role="alert"
                        className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-200"
                      >
                        {errorNegocio}
                      </p>
                    )}

                    <div className="flex flex-wrap items-center justify-end gap-2 border-t border-slate-800 pt-3">
                      <button
                        type="button"
                        onClick={() => {
                          setEditandoDatos(false)
                          setErrorNegocio('')
                        }}
                        disabled={guardandoNegocio}
                        className="rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 disabled:opacity-60"
                      >
                        Cancelar
                      </button>
                      <button
                        type="submit"
                        disabled={guardandoNegocio}
                        className="rounded-lg bg-indigo-500 px-4 py-2 text-xs font-semibold text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-wait disabled:opacity-60"
                      >
                        {guardandoNegocio
                          ? 'Guardando…'
                          : 'Guardar datos del negocio'}
                      </button>
                    </div>
                  </form>
                )}

                {okNegocio && !editandoDatos && (
                  <p
                    role="status"
                    className="mx-4 mb-3 rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-200 sm:mx-5"
                  >
                    {okNegocio}
                  </p>
                )}
              </section>

              {hayDatosExternos && (
                <section
                  aria-labelledby="titulo-datos-externos"
                  className="rounded-2xl border border-sky-500/20 bg-sky-500/[0.04] p-4 sm:p-5"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h3
                        id="titulo-datos-externos"
                        className="text-base font-semibold text-sky-100"
                      >
                        Datos adicionales
                      </h3>
                      <p className="mt-1 text-xs text-slate-400">
                        Información de fuentes públicas (TomTom, Geoapify y la
                        web del negocio).
                      </p>
                    </div>
                    <div className="flex flex-col items-end gap-1">
                      {proveedor && (
                        <span className="inline-flex items-center rounded-md bg-sky-500/10 px-2 py-0.5 text-[11px] font-medium text-sky-200 ring-1 ring-inset ring-sky-500/25">
                          {proveedor}
                        </span>
                      )}
                      {negocio.actualizado_google_en && (
                        <span className="text-[11px] text-slate-500">
                          Actualizado:{' '}
                          {formatearFechaHora(negocio.actualizado_google_en)}
                        </span>
                      )}
                    </div>
                  </div>

                  {negocio.resumen_google && (
                    <p className="mt-3 text-sm leading-relaxed text-slate-300">
                      {negocio.resumen_google}
                    </p>
                  )}

                  {negocio.tipos_google && (
                    <div className="mt-3">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                        Categorías
                      </p>
                      <div className="mt-1.5 flex flex-wrap gap-1.5">
                        {negocio.tipos_google
                          .split(',')
                          .map((tipo) => tipo.trim())
                          .filter(Boolean)
                          .slice(0, 8)
                          .map((tipo) => (
                            <span
                              key={tipo}
                              className="rounded-md bg-slate-800/80 px-2 py-0.5 text-[11px] text-slate-300 ring-1 ring-inset ring-slate-700"
                            >
                              {tipo}
                            </span>
                          ))}
                      </div>
                    </div>
                  )}

                  {horaBase && horaGoogle && (
                    <div className="mt-3">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                        Horarios según datos externos
                      </p>
                      <p className="mt-1 whitespace-pre-line text-xs text-slate-300">
                        {horaGoogle}
                      </p>
                    </div>
                  )}

                  {(negocio.proveedor_datos?.includes('tomtom') ||
                    negocio.proveedor_datos?.includes('geoapify')) && (
                    <p className="mt-4 border-t border-slate-800 pt-2 text-[10px] leading-relaxed text-slate-500">
                      {negocio.proveedor_datos?.includes('tomtom') && (
                        <>
                          Datos de mapas:{' '}
                          <a
                            href="https://www.tomtom.com/"
                            target="_blank"
                            rel="noreferrer noopener"
                            className="underline hover:text-slate-300"
                          >
                            TomTom
                          </a>
                          .{' '}
                        </>
                      )}
                      {negocio.proveedor_datos?.includes('geoapify') && (
                        <>
                          <a
                            href="https://www.geoapify.com/"
                            target="_blank"
                            rel="noreferrer noopener"
                            className="underline hover:text-slate-300"
                          >
                            Powered by Geoapify
                          </a>
                          . © OpenStreetMap contributors.
                        </>
                      )}
                    </p>
                  )}
                </section>
              )}

              <section
                aria-labelledby="titulo-whatsapp"
                className="rounded-2xl border border-emerald-500/20 bg-emerald-500/[0.04] p-4 sm:p-5"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <h3
                      id="titulo-whatsapp"
                      className="text-base font-semibold text-emerald-100"
                    >
                      Contacto rápido por WhatsApp
                    </h3>
                    <p className="mt-1 text-xs text-slate-400">
                      Abre el chat con el mensaje ya escrito. Lo revisás y lo
                      enviás vos.
                    </p>
                  </div>
                  {negocio.whatsapp ? (
                    <span className="inline-flex items-center rounded-md bg-emerald-500/10 px-2 py-0.5 text-[11px] font-medium text-emerald-200 ring-1 ring-inset ring-emerald-500/25">
                      +{negocio.whatsapp}
                    </span>
                  ) : (
                    <span className="inline-flex items-center rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-400 ring-1 ring-inset ring-slate-700">
                      Sin teléfono
                    </span>
                  )}
                </div>

                <label className="mt-3 block text-xs font-medium text-slate-400">
                  Mensaje para WhatsApp
                  <textarea
                    rows={4}
                    maxLength={1200}
                    value={mensaje}
                    onChange={(evento) => {
                      setMensaje(evento.target.value)
                      setCopiado('')
                    }}
                    className={`${CLASE_CAMPO} resize-y leading-relaxed`}
                    placeholder="Escribí el mensaje que querés enviar..."
                  />
                </label>

                <div className="mt-3 flex flex-wrap items-center gap-2">
                  {enlaceWhatsapp ? (
                    <a
                      href={enlaceWhatsapp}
                      target="_blank"
                      rel="noreferrer noopener"
                      className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-emerald-950 transition hover:bg-emerald-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-200"
                    >
                      Abrir WhatsApp
                    </a>
                  ) : (
                    <span
                      aria-disabled="true"
                      className="inline-flex cursor-not-allowed items-center justify-center rounded-xl border border-slate-700 px-4 py-2.5 text-sm text-slate-500"
                    >
                      Sin teléfono para WhatsApp
                    </span>
                  )}
                  <button
                    type="button"
                    onClick={copiarMensaje}
                    className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-slate-700 px-4 py-2.5 text-xs font-medium text-slate-200 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                  >
                    {copiado === 'ok' ? 'Mensaje copiado' : 'Copiar mensaje'}
                  </button>
                </div>

                {!enlaceWhatsapp && (
                  <p className="mt-2 text-xs leading-relaxed text-amber-300/90">
                    Este negocio no tiene un teléfono válido guardado. Podés
                    agregarlo con «Editar datos» o contactarlo por correo.
                  </p>
                )}
                {copiado === 'error' && (
                  <p role="status" className="mt-2 text-xs text-amber-300">
                    {mensaje.trim()
                      ? 'No se pudo copiar automático. Seleccioná el texto y copialo.'
                      : 'El mensaje está vacío.'}
                  </p>
                )}
              </section>
            </div>

            {/* Columna derecha: proceso, registro de contacto e historial */}
            <div className="min-w-0 space-y-4">
              <form
                onSubmit={guardarSeguimiento}
                className="space-y-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-4 sm:p-5"
              >
                <div>
                  <h3 className="text-base font-semibold text-slate-100">
                    Cómo va el proceso
                  </h3>
                  <p className="mt-1 text-xs text-slate-400">
                    Estado, próximo contacto, importes y notas del seguimiento.
                  </p>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <Campo etiqueta="Estado del proceso">
                    <select
                      className={CLASE_CAMPO}
                      value={borrador.estado}
                      onChange={(evento) =>
                        editarBorrador('estado', evento.target.value)
                      }
                    >
                      {estados.map((estado) => (
                        <option key={estado} value={estado}>
                          {etiquetas[estado] || estado}
                        </option>
                      ))}
                    </select>
                  </Campo>
                  <Campo etiqueta="Próximo contacto">
                    <input
                      className={CLASE_CAMPO}
                      type="date"
                      value={borrador.proximo_contacto}
                      onChange={(evento) =>
                        editarBorrador('proximo_contacto', evento.target.value)
                      }
                    />
                  </Campo>
                </div>

                {diasProximo && (
                  <p className="text-xs text-slate-400">
                    {formatearFechaCorta(borrador.proximo_contacto)} · {diasProximo}
                  </p>
                )}

                <div className="grid gap-3 sm:grid-cols-2">
                  <Campo etiqueta="Presupuesto (USD)">
                    <input
                      className={CLASE_CAMPO}
                      type="number"
                      min="0"
                      step="0.01"
                      inputMode="decimal"
                      value={borrador.precio_propuesto}
                      onChange={(evento) =>
                        editarBorrador('precio_propuesto', evento.target.value)
                      }
                      placeholder="Sin definir"
                    />
                  </Campo>
                  <Campo etiqueta="Ingreso cobrado (USD)">
                    <input
                      className={CLASE_CAMPO}
                      type="number"
                      min="0"
                      step="0.01"
                      inputMode="decimal"
                      value={borrador.ingreso_registrado_usd}
                      onChange={(evento) =>
                        editarBorrador(
                          'ingreso_registrado_usd',
                          evento.target.value,
                        )
                      }
                      placeholder="Todavía sin cobrar"
                    />
                  </Campo>
                </div>

                <Campo etiqueta="Notas del seguimiento">
                  <textarea
                    className={`${CLASE_CAMPO} min-h-20 resize-y`}
                    value={borrador.notas}
                    onChange={(evento) =>
                      editarBorrador('notas', evento.target.value)
                    }
                    maxLength={4000}
                    placeholder="Anotá el contexto para el próximo contacto"
                  />
                </Campo>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-3">
                  <p
                    role={errorSeguimiento ? 'alert' : 'status'}
                    aria-live="polite"
                    className={`text-xs ${
                      errorSeguimiento ? 'text-rose-300' : 'text-emerald-300'
                    }`}
                  >
                    {errorSeguimiento || guardadoSeguimiento}
                  </p>
                  <button
                    type="submit"
                    disabled={guardando}
                    className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-wait disabled:opacity-60"
                  >
                    {guardando ? 'Guardando…' : 'Guardar seguimiento'}
                  </button>
                </div>
              </form>

              <form
                onSubmit={registrarContacto}
                className="space-y-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-4 sm:p-5"
              >
                <div>
                  <h3 className="text-base font-semibold text-slate-100">
                    Registrar contacto
                  </h3>
                  <p className="mt-1 text-xs text-slate-400">
                    Anotá qué pasó para llevar el historial y actualizar el
                    proceso.
                  </p>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <Campo etiqueta="Canal">
                    <select
                      className={CLASE_CAMPO}
                      value={contacto.canal}
                      onChange={(evento) =>
                        editarContacto('canal', evento.target.value)
                      }
                    >
                      {canales.map((canal) => (
                        <option key={canal} value={canal}>
                          {etiquetasCanal[canal] || canal}
                        </option>
                      ))}
                    </select>
                  </Campo>
                  <Campo etiqueta="Resultado">
                    <select
                      className={CLASE_CAMPO}
                      value={contacto.resultado}
                      onChange={(evento) =>
                        editarContacto('resultado', evento.target.value)
                      }
                    >
                      {resultados.map((resultado) => (
                        <option key={resultado} value={resultado}>
                          {etiquetasResultado[resultado] || resultado}
                        </option>
                      ))}
                    </select>
                  </Campo>
                  <Campo etiqueta="Fecha y hora">
                    <input
                      className={CLASE_CAMPO}
                      type="datetime-local"
                      value={contacto.fecha}
                      onChange={(evento) =>
                        editarContacto('fecha', evento.target.value)
                      }
                    />
                  </Campo>
                  <Campo etiqueta="Estado después del contacto">
                    <select
                      className={CLASE_CAMPO}
                      value={contacto.estado_nuevo}
                      onChange={(evento) =>
                        editarContacto('estado_nuevo', evento.target.value)
                      }
                    >
                      <option value="">No cambiar el estado</option>
                      {estados.map((estado) => (
                        <option key={estado} value={estado}>
                          {etiquetas[estado] || estado}
                        </option>
                      ))}
                    </select>
                  </Campo>
                </div>

                <Campo etiqueta="Nota (opcional)">
                  <textarea
                    className={`${CLASE_CAMPO} min-h-16 resize-y`}
                    value={contacto.nota}
                    onChange={(evento) =>
                      editarContacto('nota', evento.target.value)
                    }
                    maxLength={2000}
                    placeholder="Ej: Le escribí por WhatsApp y quedó en responder."
                  />
                </Campo>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-3">
                  <p
                    role={errorContacto ? 'alert' : 'status'}
                    aria-live="polite"
                    className={`text-xs ${
                      errorContacto ? 'text-rose-300' : 'text-emerald-300'
                    }`}
                  >
                    {errorContacto || contactoOk}
                  </p>
                  <button
                    type="submit"
                    disabled={guardandoContacto}
                    className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-emerald-950 transition hover:bg-emerald-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-200 disabled:cursor-wait disabled:opacity-60"
                  >
                    {guardandoContacto ? 'Guardando…' : 'Guardar contacto'}
                  </button>
                </div>
              </form>

              <section
                aria-labelledby="titulo-historial"
                className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 sm:p-5"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3
                      id="titulo-historial"
                      className="text-base font-semibold text-slate-100"
                    >
                      Historial de contactos
                    </h3>
                    <p className="mt-1 text-xs text-slate-400">
                      Fecha, canal, resultado y nota de cada contacto.
                    </p>
                  </div>
                  <span className="rounded-full border border-slate-700 px-2.5 py-0.5 text-xs tabular-nums text-slate-400">
                    {comunicaciones.length}
                  </span>
                </div>

                {cargandoHistorial ? (
                  <div
                    role="status"
                    aria-label="Cargando historial"
                    className="mt-3 space-y-2"
                  >
                    {[0, 1].map((item) => (
                      <div
                        key={item}
                        className="h-16 animate-pulse rounded-xl border border-slate-800 bg-slate-950/40"
                      />
                    ))}
                  </div>
                ) : errorHistorial ? (
                  <div
                    role="alert"
                    className="mt-3 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-rose-500/30 bg-rose-950/30 p-3 text-xs text-rose-200"
                  >
                    <span>{errorHistorial}</span>
                    <button
                      type="button"
                      onClick={cargarHistorial}
                      className="rounded-lg border border-rose-400/40 px-2.5 py-1 hover:bg-rose-500/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-300"
                    >
                      Reintentar
                    </button>
                  </div>
                ) : comunicaciones.length === 0 ? (
                  <p className="mt-3 rounded-xl border border-dashed border-slate-700 p-4 text-xs text-slate-400">
                    Todavía no registraste contactos con este negocio. Después
                    de escribir por WhatsApp, cargalo acá para tener el
                    historial.
                  </p>
                ) : (
                  <ol className="mt-3 space-y-2">
                    {comunicaciones.map((item) => (
                      <li
                        key={item.id}
                        className="rounded-xl border border-slate-800 bg-slate-950/50 p-3"
                      >
                        <div className="flex flex-wrap items-start justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-1.5 text-xs">
                            <time
                              dateTime={item.fecha}
                              className="text-slate-300"
                            >
                              {formatearFechaHora(item.fecha)}
                            </time>
                            <span className="inline-flex items-center rounded-md bg-sky-500/10 px-1.5 py-0.5 text-[11px] font-medium text-sky-200 ring-1 ring-inset ring-sky-500/25">
                              {etiquetasCanal[item.canal] || item.canal}
                            </span>
                            <span className="inline-flex items-center rounded-md bg-fuchsia-500/10 px-1.5 py-0.5 text-[11px] font-medium text-fuchsia-200 ring-1 ring-inset ring-fuchsia-500/25">
                              {etiquetasResultado[item.resultado] ||
                                item.resultado}
                            </span>
                          </div>
                          <button
                            type="button"
                            onClick={() => eliminarComunicacion(item.id)}
                            className="rounded px-1.5 py-0.5 text-[11px] text-slate-500 transition hover:text-rose-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-300"
                            aria-label="Eliminar este contacto del historial"
                          >
                            Eliminar
                          </button>
                        </div>
                        {item.nota && (
                          <p className="mt-2 whitespace-pre-line break-words text-sm text-slate-300">
                            {item.nota}
                          </p>
                        )}
                      </li>
                    ))}
                  </ol>
                )}
              </section>
            </div>
          </div>
        </div>

        {/* Pie */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 bg-slate-900 px-4 py-3 sm:px-6">
          <p className="text-[11px] leading-relaxed text-slate-500">
            WhatsApp se abre con tu mensaje listo: nada se envía solo. Todo se
            guarda en tu base local.
          </p>
          <button
            type="button"
            onClick={onCerrar}
            className="rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          >
            Cerrar ficha
          </button>
        </div>
      </div>
    </div>
  )
}
