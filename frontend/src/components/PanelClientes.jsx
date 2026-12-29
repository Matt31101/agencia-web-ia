import { useEffect, useMemo, useRef, useState } from 'react'
import { api } from '../api'
import {
  categoriaVisible,
  correoVisible,
  diasHastaFecha,
  direccionVisible,
  formatearFechaCorta,
  latitudVisible,
  longitudVisible,
  mensajeWhatsappInicial,
  sitioWebVisible,
  telefonoVisible,
  textoDiasHasta,
  urlOpenStreetMap,
  urlSitioWeb,
  urlWhatsapp,
} from '../utils/contacto'
import FichaClienteModal from './FichaClienteModal'

const CLASE_CAMPO =
  'mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20'

const COLORES_ESTADO = {
  nuevo: 'bg-slate-500/15 text-slate-300 ring-slate-500/30',
  contactado: 'bg-amber-500/15 text-amber-300 ring-amber-500/30',
  interesado: 'bg-fuchsia-500/15 text-fuchsia-300 ring-fuchsia-500/30',
  cliente: 'bg-emerald-500/15 text-emerald-300 ring-emerald-500/30',
  rechazado: 'bg-rose-500/15 text-rose-300 ring-rose-500/30',
}

function Campo({ etiqueta, children }) {
  return (
    <label className="block text-xs font-medium text-slate-400">
      {etiqueta}
      {children}
    </label>
  )
}

function normalizar(texto) {
  return String(texto || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('es-UY')
    .trim()
}

export default function PanelClientes({ objetivo }) {
  const [prospectos, setProspectos] = useState([])
  const [config, setConfig] = useState({
    estados: [],
    etiquetas: {},
    canales: [],
    etiquetas_canal: {},
    resultados: [],
    etiquetas_resultado: {},
  })
  const [busqueda, setBusqueda] = useState('')
  const [filtroEstado, setFiltroEstado] = useState('')
  const [soloConTelefono, setSoloConTelefono] = useState(false)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [seleccionadoId, setSeleccionadoId] = useState(null)
  const [tomtomListo, setTomtomListo] = useState(false)
  const [geoapifyListo, setGeoapifyListo] = useState(false)
  const objetivoAplicadoRef = useRef(0)

  async function cargar() {
    setCargando(true)
    setError('')
    try {
      const [lista, configuracion, ping] = await Promise.all([
        api.prospectos(),
        api.estadosProspectos(),
        api.ping(),
      ])
      setProspectos(lista)
      setConfig(configuracion)
      setTomtomListo(Boolean(ping.tomtom_configurado))
      setGeoapifyListo(Boolean(ping.geoapify_configurado))
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setCargando(false)
    }
  }

  useEffect(() => {
    cargar()
  }, [])

  // Aplica lo que pide el panel o el buscador (abrir una ficha o filtrar).
  useEffect(() => {
    if (!objetivo || objetivo.ts === objetivoAplicadoRef.current) return

    if (objetivo.prospectoId != null) {
      setSeleccionadoId(objetivo.prospectoId)
      objetivoAplicadoRef.current = objetivo.ts
      return
    }

    if (objetivo.negocioId != null) {
      if (!prospectos.length) return
      const encontrado = prospectos.find(
        (item) =>
          item.negocio_id === objetivo.negocioId ||
          item.negocio?.id === objetivo.negocioId,
      )
      if (encontrado) setSeleccionadoId(encontrado.id)
      objetivoAplicadoRef.current = objetivo.ts
      return
    }

    if (objetivo.estado !== undefined) {
      setFiltroEstado(objetivo.estado)
      setBusqueda('')
      setSoloConTelefono(false)
    }
    if (objetivo.busqueda !== undefined) {
      setBusqueda(objetivo.busqueda || '')
    }

    objetivoAplicadoRef.current = objetivo.ts
  }, [objetivo, prospectos])

  const visibles = useMemo(() => {
    const consulta = normalizar(busqueda)
    return prospectos.filter((prospecto) => {
      const negocio = prospecto.negocio || {}
      const coincideEstado =
        !filtroEstado || prospecto.estado === filtroEstado
      const tieneTelefono = Boolean(
        negocio.whatsapp || telefonoVisible(negocio),
      )
      const coincideTelefono = !soloConTelefono || tieneTelefono
      const texto = normalizar(
        [
          negocio.nombre,
          categoriaVisible(negocio),
          direccionVisible(negocio),
          negocio.barrio,
          negocio.ciudad,
          telefonoVisible(negocio),
          correoVisible(negocio),
          sitioWebVisible(negocio),
        ]
          .filter(Boolean)
          .join(' '),
      )
      const coincideTexto = !consulta || texto.includes(consulta)
      return coincideEstado && coincideTelefono && coincideTexto
    })
  }, [prospectos, busqueda, filtroEstado, soloConTelefono])

  const total = prospectos.length
  const conTelefono = prospectos.filter(
    (item) => item.negocio?.whatsapp || telefonoVisible(item.negocio),
  ).length
  const enProceso = prospectos.filter(
    (item) => !['cliente', 'rechazado'].includes(item.estado),
  ).length
  const clientes = prospectos.filter((item) => item.estado === 'cliente').length
  const atrasados = prospectos.filter((item) => {
    if (item.estado === 'rechazado') return false
    const dias = diasHastaFecha(item.proximo_contacto)
    return dias !== null && dias < 0
  }).length

  const resumen = [
    {
      etiqueta: 'Fichas totales',
      valor: total,
      tono: 'text-slate-100',
    },
    {
      etiqueta: 'Con teléfono',
      valor: conTelefono,
      tono: 'text-sky-300',
    },
    {
      etiqueta: 'En proceso',
      valor: enProceso,
      tono: 'text-amber-300',
    },
    {
      etiqueta: 'Clientes',
      valor: clientes,
      tono: 'text-emerald-300',
    },
    {
      etiqueta: 'Seguimientos atrasados',
      valor: atrasados,
      tono: atrasados > 0 ? 'text-rose-300' : 'text-slate-400',
    },
  ]

  function actualizarProspecto(actualizado) {
    setProspectos((actuales) =>
      actuales.map((item) =>
        item.id === actualizado.id
          ? {
              ...item,
              ...actualizado,
              negocio: actualizado.negocio ?? item.negocio,
            }
          : item,
      ),
    )
  }

  const seleccionado =
    seleccionadoId != null
      ? prospectos.find((item) => item.id === seleccionadoId) || null
      : null

  return (
    <section aria-labelledby="titulo-clientes" className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 id="titulo-clientes" className="text-2xl font-semibold">
            Panel de clientes
          </h2>
          <p className="mt-1 max-w-2xl text-sm text-slate-400">
            Ficha de cada negocio real con todos sus datos, ubicación directa a
            sus coordenadas, cómo va el proceso, botón rápido de WhatsApp e
            historial de contactos.
          </p>
        </div>
        <button
          type="button"
          onClick={cargar}
          disabled={cargando}
          className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 transition hover:border-indigo-400 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 disabled:cursor-wait disabled:opacity-60"
        >
          {cargando ? 'Actualizando…' : 'Actualizar fichas'}
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
        {resumen.map((dato) => (
          <div
            key={dato.etiqueta}
            className="rounded-2xl border border-slate-800 bg-slate-900/50 px-4 py-3.5"
          >
            <p className="text-xs text-slate-500">{dato.etiqueta}</p>
            <p
              className={`mt-1 text-2xl font-semibold tabular-nums ${dato.tono}`}
            >
              {dato.valor}
            </p>
          </div>
        ))}
      </div>

      <div className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900/40 p-4 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_auto] lg:items-end">
        <Campo etiqueta="Buscar negocio">
          <input
            className={CLASE_CAMPO}
            type="search"
            value={busqueda}
            onChange={(evento) => setBusqueda(evento.target.value)}
            placeholder="Nombre, categoría, dirección, teléfono..."
          />
        </Campo>
        <Campo etiqueta="Filtrar por estado del proceso">
          <select
            className={CLASE_CAMPO}
            value={filtroEstado}
            onChange={(evento) => setFiltroEstado(evento.target.value)}
          >
            <option value="">Todos los estados</option>
            {config.estados.map((estado) => (
              <option key={estado} value={estado}>
                {config.etiquetas[estado] || estado}
              </option>
            ))}
          </select>
        </Campo>
        <label className="flex items-center gap-2.5 pb-2 text-sm text-slate-300">
          <input
            type="checkbox"
            checked={soloConTelefono}
            onChange={(evento) => setSoloConTelefono(evento.target.checked)}
            className="h-4 w-4 rounded border-slate-600 bg-slate-950 text-indigo-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          />
          Solo con teléfono
        </label>
      </div>

      {error && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-500/30 bg-rose-950/30 p-4 text-sm text-rose-200"
        >
          <p>{error}</p>
          <button
            type="button"
            onClick={cargar}
            className="rounded-lg border border-rose-400/40 px-3 py-1.5 hover:bg-rose-500/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-300"
          >
            Reintentar
          </button>
        </div>
      )}

      {cargando ? (
        <div className="space-y-3" role="status" aria-label="Cargando clientes">
          {[0, 1, 2].map((fila) => (
            <div
              key={fila}
              className="h-32 animate-pulse rounded-2xl border border-slate-800 bg-slate-900/40"
            />
          ))}
        </div>
      ) : visibles.length ? (
        <>
          <p className="text-xs text-slate-500" aria-live="polite">
            Mostrando {visibles.length} de {total} fichas.
          </p>
          <ul className="grid gap-3 md:grid-cols-2">
            {visibles.map((prospecto) => {
              const negocio = prospecto.negocio || {}
              const telefono = telefonoVisible(negocio)
              const categoria = categoriaVisible(negocio)
              const direccion = direccionVisible(negocio)
              const correo = correoVisible(negocio)
              const web = sitioWebVisible(negocio)
              const sitioWeb = urlSitioWeb(web)
              const latitud = latitudVisible(negocio)
              const longitud = longitudVisible(negocio)
              const horarios = negocio.horarios || negocio.horarios_google || ''
              const enlaceWa = urlWhatsapp(
                negocio,
                mensajeWhatsappInicial(negocio),
              )
              const enlaceMapa = urlOpenStreetMap(negocio)
              const dias = diasHastaFecha(prospecto.proximo_contacto)
              const colorDias =
                dias === null
                  ? 'text-slate-500'
                  : dias < 0
                    ? 'text-rose-300'
                    : dias === 0
                      ? 'text-amber-300'
                      : 'text-sky-300'
              const etiquetaEstado =
                config.etiquetas[prospecto.estado] || prospecto.estado

              return (
                <li
                  key={prospecto.id}
                  className="flex flex-col justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/50 p-4 transition hover:border-slate-700 sm:p-5"
                >
                  <div className="min-w-0 space-y-2">
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <h3 className="truncate font-semibold text-slate-100">
                          {negocio.nombre || `Negocio ${prospecto.negocio_id}`}
                        </h3>
                        <p className="mt-0.5 text-xs text-slate-500">
                          {[categoria, negocio.barrio, negocio.ciudad]
                            .filter(Boolean)
                            .join(' · ') || 'Sin categoría ni ubicación'}
                        </p>
                      </div>
                      <span
                        className={`inline-flex shrink-0 items-center rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${
                          COLORES_ESTADO[prospecto.estado] ||
                          'bg-slate-500/10 text-slate-300 ring-slate-600/30'
                        }`}
                      >
                        {etiquetaEstado}
                      </span>
                    </div>

                    <dl className="grid gap-x-4 gap-y-2 rounded-xl border border-slate-800/80 bg-slate-950/40 p-3 text-xs sm:grid-cols-2">
                      <div className="sm:col-span-2">
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Dirección
                        </dt>
                        <dd className="mt-0.5 break-words text-slate-200">
                          {direccion || <span className="text-slate-600">Sin dato</span>}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Teléfono
                        </dt>
                        <dd className="mt-0.5 break-words text-slate-200">
                          {telefono || <span className="text-slate-600">Sin dato</span>}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Correo
                        </dt>
                        <dd className="mt-0.5 break-all text-slate-200">
                          {correo ? (
                            <a
                              href={`mailto:${correo}`}
                              className="text-indigo-300 underline decoration-indigo-500/40 underline-offset-4 hover:text-indigo-100"
                            >
                              {correo}
                            </a>
                          ) : (
                            <span className="text-slate-600">Sin dato</span>
                          )}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Sitio web
                        </dt>
                        <dd className="mt-0.5 break-all text-slate-200">
                          {web ? (
                            <a
                              href={sitioWeb}
                              target="_blank"
                              rel="noreferrer noopener"
                              className="text-indigo-300 underline decoration-indigo-500/40 underline-offset-4 hover:text-indigo-100"
                            >
                              {web}
                            </a>
                          ) : (
                            <span className="text-slate-600">Sin dato</span>
                          )}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Categoría
                        </dt>
                        <dd className="mt-0.5 text-slate-200">
                          {categoria || <span className="text-slate-600">Sin dato</span>}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Barrio / Ciudad
                        </dt>
                        <dd className="mt-0.5 text-slate-200">
                          {[negocio.barrio, negocio.ciudad]
                            .filter(Boolean)
                            .join(', ') || (
                            <span className="text-slate-600">Sin dato</span>
                          )}
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Ubicación
                        </dt>
                        <dd className="mt-0.5 font-mono text-[11px] text-slate-300">
                          {typeof latitud === 'number' &&
                          typeof longitud === 'number' ? (
                            `${latitud.toFixed(5)}, ${longitud.toFixed(5)}`
                          ) : (
                            <span className="font-sans text-slate-600">Sin dato</span>
                          )}
                        </dd>
                      </div>
                      <div className="sm:col-span-2">
                        <dt className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          Horarios
                        </dt>
                        <dd className="mt-0.5 whitespace-pre-line break-words text-slate-200">
                          {horarios || <span className="text-slate-600">Sin dato</span>}
                        </dd>
                      </div>
                    </dl>

                    {prospecto.proximo_contacto && (
                      <p className={`text-xs ${colorDias}`}>
                        Próximo contacto:{' '}
                        {formatearFechaCorta(prospecto.proximo_contacto)} ·{' '}
                        {textoDiasHasta(prospecto.proximo_contacto)}
                      </p>
                    )}
                  </div>

                  <div className="flex flex-wrap items-center gap-2 border-t border-slate-800 pt-3">
                    <button
                      type="button"
                      onClick={() => setSeleccionadoId(prospecto.id)}
                      className="rounded-lg bg-indigo-500 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300"
                    >
                      Abrir ficha
                    </button>
                    {enlaceWa ? (
                      <a
                        href={enlaceWa}
                        target="_blank"
                        rel="noreferrer noopener"
                        className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-xs font-medium text-emerald-200 transition hover:bg-emerald-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300"
                      >
                        WhatsApp
                      </a>
                    ) : (
                      <span className="rounded-lg border border-slate-800 px-3 py-1.5 text-xs text-slate-600">
                        Sin WhatsApp
                      </span>
                    )}
                    {enlaceMapa && (
                      <a
                        href={enlaceMapa}
                        target="_blank"
                        rel="noreferrer noopener"
                        title="Abrir la ubicación exacta en OpenStreetMap"
                        className="rounded-lg border border-sky-500/30 bg-sky-500/10 px-3 py-1.5 text-xs font-medium text-sky-200 transition hover:bg-sky-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-300"
                      >
                        Ver ubicación ↗
                      </a>
                    )}
                  </div>
                </li>
              )
            })}
          </ul>
        </>
      ) : (
        <div className="rounded-2xl border border-dashed border-slate-700 px-4 py-12 text-center">
          <p className="text-sm text-slate-300">
            {prospectos.length
              ? 'No hay fichas que coincidan con esos filtros.'
              : 'Todavía no hay fichas de clientes.'}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {prospectos.length
              ? 'Probá limpiar la búsqueda o cambiar el estado.'
              : 'Cada negocio guardado desde el buscador crea su ficha automáticamente.'}
          </p>
        </div>
      )}

      {seleccionado && (
        <FichaClienteModal
          key={seleccionado.id}
          prospecto={seleccionado}
          config={config}
          tomtomListo={tomtomListo}
          geoapifyListo={geoapifyListo}
          onCerrar={() => setSeleccionadoId(null)}
          onActualizado={actualizarProspecto}
        />
      )}
    </section>
  )
}
