import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from '../api'

function IconoDocumento({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <path
        d="M7 3h7l5 5v12a1 1 0 01-1 1H7a2 2 0 01-2-2V5a2 2 0 012-2z"
        strokeLinejoin="round"
      />
      <path d="M14 3v5h5M9 13h6M9 17h4" strokeLinecap="round" />
    </svg>
  )
}

function IconoCopiar({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <rect x="9" y="9" width="11" height="11" rx="2" />
      <path
        d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1"
        strokeLinecap="round"
      />
    </svg>
  )
}

function IconoExterno({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <path
        d="M14 4h6v6M20 4l-9 9"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"
        strokeLinecap="round"
      />
    </svg>
  )
}

function IconoRefrescar({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <path
        d="M20 11a8 8 0 10-2.3 5.7M20 4v7h-7"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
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

function Fecha({ valor }) {
  if (!valor) return null
  const fecha = new Date(valor)
  if (Number.isNaN(fecha.getTime())) return null

  return (
    <time dateTime={valor}>
      {fecha.toLocaleString('es-UY', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      })}
    </time>
  )
}

function Cargando() {
  return (
    <div
      className="grid gap-5 lg:grid-cols-[1.15fr_0.85fr]"
      role="status"
      aria-label="Cargando propuesta comercial"
    >
      <div className="space-y-4">
        <div className="h-24 animate-pulse rounded-2xl bg-slate-800/40" />
        <div className="h-32 animate-pulse rounded-2xl bg-slate-800/35" />
        <div className="h-28 animate-pulse rounded-2xl bg-slate-800/30" />
      </div>
      <div className="h-72 animate-pulse rounded-2xl bg-slate-800/35" />
    </div>
  )
}

function Vacio({ negocio, onGenerar, onAnalizar, generando }) {
  const sinInforme = negocio.puntaje_oportunidad == null

  return (
    <div className="grid min-h-[320px] place-items-center py-6">
      <div className="w-full max-w-md text-center">
        <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl border border-slate-700 bg-slate-900 text-indigo-300">
          <IconoDocumento className="h-7 w-7" />
        </div>
        <h3 className="mt-4 text-base font-semibold text-slate-100">
          Todavía no generaste una propuesta para este negocio
        </h3>
        <p className="mt-1.5 text-sm text-slate-400">
          Se arma con los datos públicos de {negocio.nombre}
          {!sinInforme && ', su último informe de IA'}
          {negocio.pagina_id != null && ' y su página de demostración'}.
        </p>

        {sinInforme && (
          <div className="mt-4 rounded-2xl border border-amber-500/25 bg-amber-500/[0.07] p-3.5 text-left">
            <p className="text-xs font-medium text-amber-200">
              Todavía no tiene informe de IA
            </p>
            <p className="mt-1 text-xs leading-relaxed text-amber-200/75">
              Podés generar una propuesta básica ahora (sin precios inventados)
              o analizar su web primero para incluir oportunidades y un precio
              sugerido.
            </p>
            {onAnalizar && (
              <button
                type="button"
                onClick={() => onAnalizar(negocio)}
                className="mt-2.5 inline-flex items-center gap-1.5 rounded-lg border border-amber-400/30 bg-amber-500/15 px-3 py-1.5 text-xs font-medium text-amber-100 transition hover:bg-amber-500/25 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-300"
              >
                Analizar con IA
              </button>
            )}
          </div>
        )}

        <button
          type="button"
          onClick={onGenerar}
          disabled={generando}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-indigo-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <IconoDocumento />
          {generando ? 'Generando propuesta…' : 'Generar propuesta'}
        </button>
      </div>
    </div>
  )
}

export default function PropuestaModal({
  negocio,
  onCerrar,
  onActualizado,
  onAbrirAnalisis,
  onAbrirPagina,
}) {
  const [propuesta, setPropuesta] = useState(null)
  const [precio, setPrecio] = useState('')
  const [mensaje, setMensaje] = useState('')
  const [cargando, setCargando] = useState(true)
  const [generando, setGenerando] = useState(false)
  const [guardando, setGuardando] = useState(false)
  const [errorCarga, setErrorCarga] = useState('')
  const [errorAccionCarga, setErrorAccionCarga] = useState('cargar')
  const [errorEdicion, setErrorEdicion] = useState('')
  const [hayCambios, setHayCambios] = useState(false)
  const [guardadoOk, setGuardadoOk] = useState(false)
  const [copiado, setCopiado] = useState('') // '' | 'ok' | 'error'
  const [confirmarRegenerar, setConfirmarRegenerar] = useState(false)

  const panelRef = useRef(null)
  const cerrarRef = useRef(null)
  const onCerrarRef = useRef(onCerrar)
  onCerrarRef.current = onCerrar

  const sincronizarCampos = useCallback((datos) => {
    setPropuesta(datos)
    setPrecio(datos?.precio != null ? String(datos.precio) : '')
    setMensaje(datos?.mensaje ?? '')
    setHayCambios(false)
    setErrorEdicion('')
  }, [])

  const cargar = useCallback(async () => {
    setCargando(true)
    setErrorCarga('')
    try {
      const datos = await api.propuestaDe(negocio.id)
      sincronizarCampos(datos)
    } catch (fallo) {
      if (fallo.status === 404) {
        setPropuesta(null)
      } else {
        setPropuesta(null)
        setErrorCarga(fallo.message)
        setErrorAccionCarga('cargar')
      }
    } finally {
      setCargando(false)
    }
  }, [negocio.id, sincronizarCampos])

  useEffect(() => {
    cargar()
  }, [cargar])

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

  async function generar() {
    setGenerando(true)
    setErrorCarga('')
    setErrorEdicion('')
    setGuardadoOk(false)
    setConfirmarRegenerar(false)

    try {
      const nueva = await api.generarPropuesta(negocio.id)
      sincronizarCampos(nueva)
      onActualizado?.()
    } catch (fallo) {
      if (propuesta) {
        setErrorEdicion(fallo.message)
      } else {
        setErrorCarga(fallo.message)
        setErrorAccionCarga('generar')
      }
    } finally {
      setGenerando(false)
    }
  }

  async function guardar(evento) {
    evento?.preventDefault()
    if (!propuesta) return

    setErrorEdicion('')
    setGuardadoOk(false)

    let precioNumerico = null
    const textoPrecio = precio.trim()
    if (textoPrecio !== '') {
      precioNumerico = Number(textoPrecio)
      if (Number.isNaN(precioNumerico) || precioNumerico < 0) {
        setErrorEdicion('El precio en USD debe ser un número mayor o igual a 0.')
        return
      }
      if (precioNumerico > 1_000_000) {
        setErrorEdicion('El precio no puede superar USD 1.000.000.')
        return
      }
    }

    setGuardando(true)
    try {
      const actualizada = await api.actualizarPropuesta(propuesta.id, {
        precio: precioNumerico,
        mensaje,
      })
      sincronizarCampos(actualizada)
      setGuardadoOk(true)
      onActualizado?.()
    } catch (fallo) {
      setErrorEdicion(fallo.message)
    } finally {
      setGuardando(false)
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

  function reintentar() {
    if (errorAccionCarga === 'generar') {
      generar()
    } else {
      cargar()
    }
  }

  const paginaDemoId = negocio.pagina_id ?? propuesta?.pagina_id ?? null
  const demoDesactualizada = Boolean(
    propuesta &&
      negocio.pagina_id &&
      propuesta.pagina_id !== negocio.pagina_id,
  )
  const analisisDisponibleSinUsar = Boolean(
    propuesta && !propuesta.usa_analisis && negocio.puntaje_oportunidad != null,
  )
  const ocupado = cargando || generando || guardando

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
        aria-labelledby="titulo-propuesta"
        aria-busy={ocupado}
        className="flex max-h-[94dvh] w-full max-w-5xl flex-col overflow-hidden rounded-t-3xl border border-slate-700/70 bg-slate-900 shadow-2xl shadow-black/60 sm:max-h-[90vh] sm:rounded-3xl"
      >
        {/* Cabecera */}
        <div className="flex items-start justify-between gap-4 border-b border-slate-800 bg-slate-900 px-4 py-3.5 sm:px-6 sm:py-4">
          <div className="min-w-0">
            <p className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.2em] text-indigo-300">
              <IconoDocumento className="h-3.5 w-3.5" />
              Propuesta comercial
            </p>
            <h2
              id="titulo-propuesta"
              className="mt-1 truncate text-lg font-semibold text-white"
            >
              {negocio.nombre}
            </h2>
            <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              <span>
                {[negocio.categoria || 'Sin categoría', negocio.barrio, negocio.ciudad]
                  .filter(Boolean)
                  .join(' · ')}
              </span>
              {propuesta && (
                <>
                  <span aria-hidden="true">·</span>
                  <Fecha valor={propuesta.actualizado_en} />
                  <span
                    className={`inline-flex items-center rounded px-1.5 py-0.5 text-[10px] font-medium ring-1 ring-inset ${
                      propuesta.usa_analisis
                        ? 'bg-indigo-500/10 text-indigo-300 ring-indigo-500/25'
                        : 'bg-slate-500/10 text-slate-400 ring-slate-600/30'
                    }`}
                  >
                    {propuesta.usa_analisis ? 'Con informe IA' : 'Propuesta básica'}
                  </span>
                </>
              )}
            </div>
          </div>

          <button
            ref={cerrarRef}
            type="button"
            onClick={onCerrar}
            aria-label="Cerrar propuesta"
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-slate-700 text-slate-400 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          >
            <IconoEquis />
          </button>
        </div>

        {/* Contenido */}
        <div className="min-h-0 flex-1 overflow-y-auto bg-slate-950/50 p-4 sm:p-6">
          {errorCarga ? (
            <div className="grid min-h-[260px] place-items-center px-4 py-8">
              <div className="max-w-md text-center">
                <div className="mx-auto grid h-12 w-12 place-items-center rounded-2xl border border-rose-500/30 bg-rose-500/10 text-rose-300">
                  <IconoDocumento className="h-6 w-6" />
                </div>
                <p role="alert" className="mt-4 text-sm text-rose-200">
                  {errorCarga}
                </p>
                <button
                  type="button"
                  onClick={reintentar}
                  disabled={generando}
                  className="mt-4 inline-flex items-center gap-2 rounded-xl border border-slate-700 px-4 py-2 text-sm font-medium text-slate-200 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 disabled:opacity-60"
                >
                  <IconoRefrescar />
                  Reintentar
                </button>
              </div>
            </div>
          ) : cargando ? (
            <Cargando />
          ) : !propuesta ? (
            <Vacio
              negocio={negocio}
              onGenerar={generar}
              onAnalizar={onAbrirAnalisis}
              generando={generando}
            />
          ) : (
            <div className="grid gap-5 lg:grid-cols-[1.15fr_0.85fr]">
              {/* Columna izquierda: documento de propuesta */}
              <div className="min-w-0 space-y-4">
                <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 sm:p-5">
                  <h3 className="text-base font-semibold text-slate-100">
                    {propuesta.titulo}
                  </h3>
                  <p className="mt-1 text-xs text-slate-400">
                    Vista previa del documento comercial. Nada se envía ni se
                    publica sin tu revisión.
                  </p>
                </div>

                {!propuesta.usa_analisis && (
                  <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-500/25 bg-amber-500/[0.07] px-4 py-3">
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-medium text-amber-200">
                        {analisisDisponibleSinUsar
                          ? 'Ya tenés un informe de IA nuevo para este negocio'
                          : 'Propuesta armada sin informe de IA'}
                      </p>
                      <p className="mt-0.5 text-xs text-amber-200/75">
                        {analisisDisponibleSinUsar
                          ? 'Podés volver a generar la propuesta para tomar sus oportunidades y precio sugerido.'
                          : 'Usa puntos generales honestos. Analizá el negocio si querés datos específicos de su web.'}
                      </p>
                    </div>
                    {!analisisDisponibleSinUsar && onAbrirAnalisis && (
                      <button
                        type="button"
                        onClick={() => onAbrirAnalisis(negocio)}
                        className="shrink-0 rounded-lg border border-amber-400/30 bg-amber-500/15 px-3 py-1.5 text-xs font-medium text-amber-100 transition hover:bg-amber-500/25 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-300"
                      >
                        Analizar con IA
                      </button>
                    )}
                  </div>
                )}

                <section className="rounded-2xl border border-rose-500/20 bg-rose-500/[0.05] p-4">
                  <h4 className="text-[11px] font-semibold uppercase tracking-wider text-rose-300">
                    Problemas detectados
                  </h4>
                  <ul className="mt-2.5 space-y-2">
                    {propuesta.problemas.map((problema, indice) => (
                      <li
                        key={`${indice}-${problema}`}
                        className="flex gap-2 text-sm leading-relaxed text-slate-300"
                      >
                        <span
                          className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-rose-400"
                          aria-hidden="true"
                        />
                        <span>{problema}</span>
                      </li>
                    ))}
                  </ul>
                </section>

                <section className="rounded-2xl border border-indigo-500/20 bg-indigo-500/[0.06] p-4">
                  <h4 className="text-[11px] font-semibold uppercase tracking-wider text-indigo-300">
                    Borrador de solución
                  </h4>
                  <p className="mt-2 text-sm leading-relaxed text-slate-200">
                    {propuesta.solucion}
                  </p>
                </section>

                <section className="rounded-2xl border border-emerald-500/20 bg-emerald-500/[0.05] p-4">
                  <h4 className="text-[11px] font-semibold uppercase tracking-wider text-emerald-300">
                    Funcionalidades a evaluar
                  </h4>
                  <ul className="mt-2.5 space-y-2">
                    {propuesta.funcionalidades.map((funcionalidad, indice) => (
                      <li
                        key={`${indice}-${funcionalidad}`}
                        className="flex gap-2 text-sm leading-relaxed text-slate-300"
                      >
                        <span
                          className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400"
                          aria-hidden="true"
                        />
                        <span>{funcionalidad}</span>
                      </li>
                    ))}
                  </ul>
                </section>

                <p className="rounded-xl border border-amber-500/25 bg-amber-500/[0.07] px-3.5 py-2.5 text-xs leading-relaxed text-amber-100/90">
                  Borrador interno: confirmá servicios, alcance, moneda, precio,
                  plazos y condiciones con la guía comercial antes de compartirlo.
                </p>

                {/* Bloque de página demo */}
                <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="min-w-0">
                      <h4 className="text-[11px] font-semibold uppercase tracking-wider text-cyan-300">
                        Página web de demostración
                      </h4>
                      <p className="mt-1 text-xs text-slate-400">
                        {paginaDemoId
                          ? demoDesactualizada
                            ? 'Hay una versión más nueva de la demo. El enlace apunta a la última.'
                            : 'Ya hay una demo lista para mostrarle al cliente.'
                          : 'Todavía no generaste una página demo para este negocio.'}
                      </p>
                    </div>

                    {paginaDemoId ? (
                      <a
                        href={api.urlVistaPagina(paginaDemoId)}
                        target="_blank"
                        rel="noreferrer noopener"
                        className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-2 text-xs font-medium text-cyan-200 transition hover:bg-cyan-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
                      >
                        <IconoExterno />
                        Ver página demo
                      </a>
                    ) : (
                      onAbrirPagina && (
                        <button
                          type="button"
                          onClick={() => onAbrirPagina(negocio)}
                          className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-2 text-xs font-medium text-cyan-200 transition hover:bg-cyan-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
                        >
                          Generar demo
                        </button>
                      )
                    )}
                  </div>
                </section>
              </div>

              {/* Columna derecha: precio y mensaje editables */}
              <form
                onSubmit={guardar}
                className="flex min-w-0 flex-col justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/70 p-4 sm:p-5 lg:sticky lg:top-0 lg:self-start"
              >
                <div className="space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="text-sm font-semibold text-slate-100">
                      Precio y mensaje
                    </h3>
                    <span
                      role="status"
                      aria-live="polite"
                      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${
                        hayCambios
                          ? 'border-amber-500/30 bg-amber-500/10 text-amber-200'
                          : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200'
                      }`}
                    >
                      <span
                        className={`h-1.5 w-1.5 rounded-full ${
                          hayCambios ? 'bg-amber-400' : 'bg-emerald-400'
                        }`}
                      />
                      {hayCambios ? 'Cambios sin guardar' : 'Guardado'}
                    </span>
                  </div>

                  <label htmlFor="precio-propuesta" className="block">
                    <span className="mb-1.5 block text-xs font-medium uppercase tracking-wider text-slate-400">
                      Precio (USD)
                    </span>
                    <input
                      id="precio-propuesta"
                      type="number"
                      min="0"
                      max="1000000"
                      step="any"
                      value={precio}
                      onChange={(evento) => {
                        setPrecio(evento.target.value)
                        setHayCambios(true)
                        setGuardadoOk(false)
                      }}
                      placeholder="Ej: 350 (opcional)"
                      className="w-full rounded-xl border border-slate-700/80 bg-slate-950/80 px-3.5 py-2.5 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20"
                    />
                    <span className="mt-1 block text-[11px] text-slate-500">
                      {propuesta.usa_analisis
                        ? 'Parte del rango sugerido por la IA. Podés ajustarlo o dejarlo vacío.'
                        : 'Sin informe de IA queda vacío para que definas el valor.'}
                    </span>
                  </label>

                  <div>
                    <div className="mb-1.5 flex items-center justify-between gap-2">
                      <label
                        htmlFor="mensaje-propuesta"
                        className="text-xs font-medium uppercase tracking-wider text-slate-400"
                      >
                        Mensaje para el negocio
                      </label>
                      {!mensaje.trim() ? (
                        <span className="rounded bg-amber-500/15 px-1.5 py-0.5 text-[11px] font-medium text-amber-200">
                          Mensaje vacío
                        </span>
                      ) : (
                        <span className="text-[11px] tabular-nums text-slate-500">
                          {mensaje.length}/4000
                        </span>
                      )}
                    </div>
                    <textarea
                      id="mensaje-propuesta"
                      rows={9}
                      maxLength={4000}
                      value={mensaje}
                      onChange={(evento) => {
                        setMensaje(evento.target.value)
                        setHayCambios(true)
                        setGuardadoOk(false)
                      }}
                      placeholder="Escribí o ajustá el mensaje que vas a copiar para este negocio..."
                      className="w-full resize-y rounded-xl border border-slate-700/80 bg-slate-950/80 px-3.5 py-2.5 text-sm leading-relaxed text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20"
                    />
                  </div>

                  {errorEdicion && (
                    <div
                      role="alert"
                      className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200"
                    >
                      {errorEdicion}
                    </div>
                  )}

                  {copiado === 'error' && (
                    <p
                      role="status"
                      className="text-xs text-amber-300"
                    >
                      {mensaje.trim()
                        ? 'No se pudo copiar automático. Seleccioná el texto del cuadro y copialo.'
                        : 'El mensaje está vacío.'}
                    </p>
                  )}
                </div>

                <div className="space-y-2.5 border-t border-slate-800 pt-4">
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={copiarMensaje}
                      className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl border border-slate-700 px-3 py-2.5 text-xs font-medium text-slate-200 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                    >
                      <IconoCopiar />
                      {copiado === 'ok' ? 'Mensaje copiado' : 'Copiar mensaje'}
                    </button>

                    <button
                      type="submit"
                      disabled={ocupado}
                      className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-indigo-500 px-3 py-2.5 text-xs font-semibold text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      {guardando ? 'Guardando…' : 'Guardar cambios'}
                    </button>
                  </div>

                  <p className="text-[11px] leading-relaxed text-slate-500">
                    Este botón solo guarda en tu base. Copiá el mensaje para
                    enviarlo manualmente por WhatsApp o correo.
                  </p>
                </div>
              </form>
            </div>
          )}
        </div>

        {/* Pie con acciones */}
        <div className="border-t border-slate-800 bg-slate-900 px-4 py-3 sm:px-6">
          {confirmarRegenerar ? (
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-xs text-amber-200">
                ¿Volver a generar? Se reemplazarán el precio y el mensaje editados.
              </p>
              <div className="flex items-center gap-2">
                <button
                  key="cancelar-regenerar"
                  type="button"
                  onClick={() => setConfirmarRegenerar(false)}
                  disabled={generando}
                  className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  Cancelar
                </button>
                <button
                  key="confirmar-regenerar"
                  type="button"
                  onClick={generar}
                  disabled={generando}
                  className="rounded-lg bg-amber-500 px-3 py-1.5 text-xs font-semibold text-slate-950 transition hover:bg-amber-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-300 disabled:opacity-60"
                >
                  {generando ? 'Regenerando…' : 'Sí, regenerar'}
                </button>
              </div>
            </div>
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-xs text-slate-500">
                {propuesta
                  ? 'Una propuesta editable por negocio · Nada se envía solo'
                  : 'Armado local con datos públicos · Sin envío automático'}
              </p>

              <div className="flex flex-wrap items-center gap-2">
                {propuesta && (
                  <button
                    key="volver-regenerar"
                    type="button"
                    onClick={() => setConfirmarRegenerar(true)}
                    disabled={ocupado}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    <IconoRefrescar />
                    Volver a generar
                  </button>
                )}
                <button
                  key="cerrar-propuesta"
                  type="button"
                  onClick={onCerrar}
                  className="rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  Cerrar
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
