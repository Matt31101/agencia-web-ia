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
  textoEstadoWeb,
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

function esperar(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function separarLineas(texto) {
  return String(texto || '')
    .split(/\r?\n|;/)
    .map((linea) => linea.trim())
    .filter(Boolean)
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
  const [filtroDatos, setFiltroDatos] = useState('')
  const [soloConTelefono, setSoloConTelefono] = useState(false)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')
  const [seleccionadoId, setSeleccionadoId] = useState(null)
  const [tomtomListo, setTomtomListo] = useState(false)
  const [geoapifyListo, setGeoapifyListo] = useState(false)
  const [accionMasiva, setAccionMasiva] = useState('web')
  const [alcanceMasivo, setAlcanceMasivo] = useState('visibles')
  const [trabajoMasivo, setTrabajoMasivo] = useState(null)
  const [resumenMasivo, setResumenMasivo] = useState('')
  const detenerMasivoRef = useRef(false)
  const enCursoRef = useRef(false)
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
      setFiltroDatos('')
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
      const tieneWeb = Boolean(sitioWebVisible(negocio))
      const tieneCorreo = Boolean(correoVisible(negocio))
      const tieneRedes = Boolean(
        negocio.instagram || negocio.facebook || negocio.redes_extra,
      )
      const coincideTelefono = !soloConTelefono || tieneTelefono

      let coincideDatos = true
      if (filtroDatos === 'sin_telefono') coincideDatos = !tieneTelefono
      else if (filtroDatos === 'sin_web') coincideDatos = !tieneWeb
      else if (filtroDatos === 'sin_correo') coincideDatos = !tieneCorreo
      else if (filtroDatos === 'sin_redes') coincideDatos = !tieneRedes
      else if (filtroDatos === 'web_error') {
        coincideDatos = negocio.web_estado === 'error'
      } else if (filtroDatos === 'web_sin_revisar') {
        coincideDatos = tieneWeb && !negocio.web_estado
      } else if (filtroDatos === 'web_mejorable') {
        const puntaje = Number(negocio.web_auditoria?.puntaje)
        coincideDatos =
          negocio.web_estado === 'ok' &&
          Number.isFinite(puntaje) &&
          puntaje < 70
      } else if (filtroDatos === 'sin_zona') {
        coincideDatos =
          !negocio.competencia_actualizada_en &&
          !negocio.competencia?.actualizado_en
      }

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
          negocio.instagram,
          negocio.facebook,
          negocio.tipo_cocina,
          negocio.medios_pago,
          negocio.accesibilidad,
          negocio.servicios,
          negocio.etiquetas,
        ]
          .filter(Boolean)
          .join(' '),
      )
      const coincideTexto = !consulta || texto.includes(consulta)
      return coincideEstado && coincideTelefono && coincideDatos && coincideTexto
    })
  }, [prospectos, busqueda, filtroEstado, filtroDatos, soloConTelefono])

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

  function actualizarNegocioEnLista(actualizado) {
    setProspectos((actuales) =>
      actuales.map((item) =>
        item.negocio_id === actualizado.id ||
        item.negocio?.id === actualizado.id
          ? { ...item, negocio: actualizado }
          : item,
      ),
    )
  }

  async function ejecutarMasivo() {
    if (enCursoRef.current) return
    const objetivos =
      alcanceMasivo === 'todas' ? [...prospectos] : [...visibles]
    if (!objetivos.length) {
      setResumenMasivo('No hay fichas para actualizar con los filtros actuales.')
      return
    }

    enCursoRef.current = true
    detenerMasivoRef.current = false
    const accion = accionMasiva
    const total = objetivos.length
    let ok = 0
    let errores = 0
    let sinWeb = 0
    let hechos = 0
    let ultimoError = ''
    let detenido = false

    setResumenMasivo('')
    setTrabajoMasivo({
      activo: true,
      accion,
      total,
      hechos: 0,
      ok: 0,
      errores: 0,
      sinWeb: 0,
      actual: '',
    })

    try {
      for (let indice = 0; indice < objetivos.length; indice++) {
        if (detenerMasivoRef.current) {
          detenido = true
          break
        }
        const prospecto = objetivos[indice]
        const negocio = prospecto.negocio || {}
        const nombre = negocio.nombre || `Negocio ${prospecto.negocio_id}`
        setTrabajoMasivo((actual) =>
          actual ? { ...actual, actual: nombre } : actual,
        )

        const hacerWeb = accion === 'web' || accion === 'ambas'
        const hacerZona = accion === 'zona' || accion === 'ambas'
        let huboExito = false
        let huboError = false

        if (hacerWeb) {
          if (!sitioWebVisible(negocio)) {
            sinWeb += 1
          } else {
            try {
              const actualizado = await api.auditarWeb(negocio.id)
              actualizarNegocioEnLista(actualizado)
              huboExito = true
            } catch (fallo) {
              huboError = true
              ultimoError = fallo.message
            }
          }
        }

        if (hacerZona) {
          const lat = latitudVisible(negocio)
          const lon = longitudVisible(negocio)
          if (typeof lat !== 'number' || typeof lon !== 'number') {
            huboError = true
            ultimoError = 'Negocio sin coordenadas para analizar la zona.'
          } else {
            try {
              const actualizado = await api.analizarZona(negocio.id)
              actualizarNegocioEnLista(actualizado)
              huboExito = true
            } catch (fallo) {
              huboError = true
              ultimoError = fallo.message
            }
            if (indice < objetivos.length - 1 && !detenerMasivoRef.current) {
              await esperar(1100)
            }
          }
        }

        if (huboError) errores += 1
        else if (huboExito) ok += 1
        hechos = indice + 1
        setTrabajoMasivo({
          activo: true,
          accion,
          total,
          hechos,
          ok,
          errores,
          sinWeb,
          actual: nombre,
        })
      }
    } finally {
      enCursoRef.current = false
      detenerMasivoRef.current = false
      const partes = []
      if (ok) {
        partes.push(
          `${ok} ficha${ok === 1 ? '' : 's'} actualizada${
            ok === 1 ? '' : 's'
          }.`,
        )
      }
      if (sinWeb) {
        partes.push(`${sinWeb} sin sitio web (se omitió la auditoría web).`)
      }
      if (errores) {
        partes.push(
          `${errores} con error${
            ultimoError ? ` (último: ${ultimoError})` : ''
          }.`,
        )
      }
      if (detenido) partes.push('Se detuvo antes de terminar.')
      if (!partes.length) partes.push('No se actualizó ninguna ficha.')
      setTrabajoMasivo({
        activo: false,
        accion,
        total,
        hechos,
        ok,
        errores,
        sinWeb,
        actual: '',
      })
      setResumenMasivo(partes.join(' '))
    }
  }

  const masivoActivo = Boolean(trabajoMasivo?.activo)
  const progresoMasivo = trabajoMasivo?.total
    ? Math.round((trabajoMasivo.hechos / trabajoMasivo.total) * 100)
    : 0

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

      <div className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900/40 p-4 sm:grid-cols-2 lg:grid-cols-[1.2fr_1fr_1fr_auto] lg:items-end">
        <Campo etiqueta="Buscar negocio">
          <input
            className={CLASE_CAMPO}
            type="search"
            value={busqueda}
            onChange={(evento) => setBusqueda(evento.target.value)}
            placeholder="Nombre, categoría, dirección, cocina, etiquetas..."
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
        <Campo etiqueta="Datos faltantes o calidad">
          <select
            className={CLASE_CAMPO}
            value={filtroDatos}
            onChange={(evento) => setFiltroDatos(evento.target.value)}
          >
            <option value="">Todos los datos</option>
            <option value="sin_telefono">Sin teléfono / WhatsApp</option>
            <option value="sin_web">Sin sitio web</option>
            <option value="sin_correo">Sin correo</option>
            <option value="sin_redes">Sin redes sociales</option>
            <option value="web_error">Web con error</option>
            <option value="web_sin_revisar">Web sin auditar</option>
            <option value="web_mejorable">Web mejorable (menos de 70)</option>
            <option value="sin_zona">Sin análisis de zona</option>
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

      <section
        aria-labelledby="titulo-actualizacion-masiva"
        className="space-y-3 rounded-2xl border border-indigo-500/20 bg-indigo-500/[0.04] p-4"
      >
        <div>
          <h3
            id="titulo-actualizacion-masiva"
            className="text-sm font-semibold text-slate-100"
          >
            Actualización masiva
          </h3>
          <p className="mt-1 text-xs text-slate-400">
            Audita la web y/o analiza la competencia de varias fichas de a una,
            con progreso. Usa los filtros de arriba para elegir «fichas
            visibles».
          </p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_auto] lg:items-end">
          <Campo etiqueta="Qué actualizar">
            <select
              className={CLASE_CAMPO}
              value={accionMasiva}
              onChange={(evento) => setAccionMasiva(evento.target.value)}
              disabled={masivoActivo}
            >
              <option value="web">Auditar webs (gratis)</option>
              <option value="zona">Analizar competencia (OpenStreetMap)</option>
              <option value="ambas">Web + competencia</option>
            </select>
          </Campo>
          <Campo etiqueta="En qué fichas">
            <select
              className={CLASE_CAMPO}
              value={alcanceMasivo}
              onChange={(evento) => setAlcanceMasivo(evento.target.value)}
              disabled={masivoActivo}
            >
              <option value="visibles">
                Fichas visibles con los filtros ({visibles.length})
              </option>
              <option value="todas">Todas las fichas ({prospectos.length})</option>
            </select>
          </Campo>
          <button
            type="button"
            onClick={ejecutarMasivo}
            disabled={masivoActivo || !prospectos.length}
            className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-wait disabled:opacity-60"
          >
            {masivoActivo ? 'Actualizando…' : 'Iniciar actualización'}
          </button>
        </div>

        {masivoActivo && trabajoMasivo && (
          <div className="space-y-2" role="status" aria-live="polite">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
              <span>
                Procesando {trabajoMasivo.hechos} de {trabajoMasivo.total}
                {trabajoMasivo.actual ? (
                  <>
                    {' '}
                    · <span className="text-slate-200">{trabajoMasivo.actual}</span>
                  </>
                ) : null}
              </span>
              <button
                type="button"
                onClick={() => {
                  detenerMasivoRef.current = true
                }}
                className="rounded-lg border border-slate-700 px-2.5 py-1 text-xs font-medium text-slate-300 transition hover:border-rose-400/50 hover:text-rose-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-300"
              >
                Detener
              </button>
            </div>
            <div
              role="progressbar"
              aria-label="Progreso de la actualización masiva"
              aria-valuemin="0"
              aria-valuemax="100"
              aria-valuenow={progresoMasivo}
              className="h-2 overflow-hidden rounded-full bg-slate-800"
            >
              <div
                className="h-full rounded-full bg-indigo-400 transition-[width] duration-300"
                style={{ width: `${progresoMasivo}%` }}
              />
            </div>
            <p className="text-[11px] text-slate-500">
              Correctas: {trabajoMasivo.ok} · Errores: {trabajoMasivo.errores}
              {trabajoMasivo.sinWeb
                ? ` · Sin web: ${trabajoMasivo.sinWeb}`
                : ''}
            </p>
          </div>
        )}

        {resumenMasivo && !masivoActivo && (
          <p
            role="status"
            className="rounded-xl border border-slate-700 bg-slate-950/50 px-3 py-2 text-xs text-slate-300"
          >
            {resumenMasivo}
          </p>
        )}

        <p className="text-[11px] leading-relaxed text-slate-500">
          OpenStreetMap pide no saturar sus servidores: entre negocio y negocio
          se espera un segundo. Podés detener la actualización cuando quieras.
        </p>
      </section>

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

                    <div className="space-y-2 rounded-xl border border-slate-800/80 bg-slate-950/40 p-3 text-xs">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span
                          className={`inline-flex items-center rounded-md px-2 py-0.5 text-[10px] font-medium ring-1 ring-inset ${
                            negocio.web_estado === 'error'
                              ? 'bg-rose-500/10 text-rose-300 ring-rose-500/25'
                              : negocio.web_estado === 'ok'
                                ? 'bg-emerald-500/10 text-emerald-300 ring-emerald-500/25'
                                : 'bg-slate-800/70 text-slate-400 ring-slate-700'
                          }`}
                        >
                          {web ? textoEstadoWeb(negocio) : 'Sin web'}
                        </span>
                        {negocio.competencia?.r1000 != null && (
                          <span className="inline-flex items-center rounded-md bg-sky-500/10 px-2 py-0.5 text-[10px] font-medium text-sky-300 ring-1 ring-inset ring-sky-500/25">
                            Zona: {negocio.competencia.r500 ?? 0} a 500 m
                          </span>
                        )}
                        {negocio.instagram && (
                          <a
                            href={urlSitioWeb(negocio.instagram)}
                            target="_blank"
                            rel="noreferrer noopener"
                            className="text-[11px] text-indigo-300 underline decoration-indigo-500/40 underline-offset-2 hover:text-indigo-100"
                          >
                            Instagram ↗
                          </a>
                        )}
                        {negocio.facebook && (
                          <a
                            href={urlSitioWeb(negocio.facebook)}
                            target="_blank"
                            rel="noreferrer noopener"
                            className="text-[11px] text-indigo-300 underline decoration-indigo-500/40 underline-offset-2 hover:text-indigo-100"
                          >
                            Facebook ↗
                          </a>
                        )}
                        {separarLineas(negocio.redes_extra).map((red) => (
                          <a
                            key={red}
                            href={urlSitioWeb(red)}
                            target="_blank"
                            rel="noreferrer noopener"
                            className="break-all text-[11px] text-indigo-300 underline decoration-indigo-500/40 underline-offset-2 hover:text-indigo-100"
                          >
                            {red}
                          </a>
                        ))}
                      </div>

                      {(negocio.tipo_cocina ||
                        negocio.medios_pago ||
                        negocio.accesibilidad ||
                        negocio.servicios ||
                        negocio.etiquetas ||
                        negocio.whatsapp_web) && (
                        <dl className="grid gap-x-3 gap-y-1.5 sm:grid-cols-2">
                          {negocio.tipo_cocina && (
                            <div>
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                Cocina
                              </dt>
                              <dd className="text-slate-300">{negocio.tipo_cocina}</dd>
                            </div>
                          )}
                          {negocio.medios_pago && (
                            <div>
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                Medios de pago
                              </dt>
                              <dd className="text-slate-300">{negocio.medios_pago}</dd>
                            </div>
                          )}
                          {negocio.accesibilidad && (
                            <div>
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                Accesibilidad
                              </dt>
                              <dd className="text-slate-300">
                                {negocio.accesibilidad}
                              </dd>
                            </div>
                          )}
                          {negocio.servicios && (
                            <div>
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                Servicios
                              </dt>
                              <dd className="whitespace-pre-line text-slate-300">
                                {negocio.servicios}
                              </dd>
                            </div>
                          )}
                          {negocio.whatsapp_web && (
                            <div>
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                WhatsApp web
                              </dt>
                              <dd className="text-slate-300">
                                {negocio.whatsapp_web}
                              </dd>
                            </div>
                          )}
                          {negocio.etiquetas && (
                            <div className="sm:col-span-2">
                              <dt className="text-[10px] uppercase tracking-wider text-slate-500">
                                Etiquetas
                              </dt>
                              <dd className="text-slate-300">{negocio.etiquetas}</dd>
                            </div>
                          )}
                        </dl>
                      )}
                    </div>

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
