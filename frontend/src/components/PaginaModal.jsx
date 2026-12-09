import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from '../api'

const RUBROS = {
  gastronomia: 'Gastronomía',
  inmobiliaria: 'Inmobiliaria',
  barberia: 'Barbería',
  gimnasio: 'Gimnasio',
  tienda: 'Tienda',
  servicios: 'Servicios',
}

function IconoVentana({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <rect x="3" y="4" width="18" height="16" rx="2.5" />
      <path d="M3 9h18M7 6.5h.01M10 6.5h.01" strokeLinecap="round" />
    </svg>
  )
}

function IconoDescarga({ className = 'h-4 w-4' }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      className={className}
      aria-hidden="true"
    >
      <path d="M12 3v11m0 0l-4-4m4 4l4-4M4 17v2a2 2 0 002 2h12a2 2 0 002-2v-2" strokeLinecap="round" strokeLinejoin="round" />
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
      <path d="M14 4h6v6M20 4l-9 9" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5" strokeLinecap="round" />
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
      <path d="M20 11a8 8 0 10-2.3 5.7M20 4v7h-7" strokeLinecap="round" strokeLinejoin="round" />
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

function Cargando({ texto }) {
  return (
    <div
      className="grid h-full place-items-center overflow-y-auto px-4 py-10"
      role="status"
      aria-live="polite"
    >
      <div className="w-full max-w-3xl">
        <div className="mx-auto mb-5 flex w-fit items-center gap-2 rounded-full border border-indigo-500/25 bg-indigo-500/10 px-3 py-1.5 text-xs text-indigo-200">
          <span className="h-2 w-2 animate-pulse rounded-full bg-indigo-400" />
          {texto}
        </div>
        <div className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-950/60">
          <div className="h-9 border-b border-slate-800 bg-slate-900/80" />
          <div className="h-32 animate-pulse bg-gradient-to-br from-slate-800/70 to-slate-900" />
          <div className="grid gap-3 p-4 sm:grid-cols-3">
            <div className="h-20 animate-pulse rounded-xl bg-slate-800/50" />
            <div className="h-20 animate-pulse rounded-xl bg-slate-800/40" />
            <div className="h-20 animate-pulse rounded-xl bg-slate-800/30" />
          </div>
        </div>
      </div>
    </div>
  )
}

function Vacio({ onGenerar, negocio }) {
  return (
    <div className="grid h-full place-items-center overflow-y-auto px-4 py-10">
      <div className="max-w-md text-center">
        <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl border border-slate-700 bg-slate-900 text-indigo-300">
          <IconoVentana className="h-7 w-7" />
        </div>
        <h3 className="mt-4 text-base font-semibold text-slate-100">
          Todavía no generaste una página para este negocio
        </h3>
        <p className="mt-1.5 text-sm text-slate-400">
          Se arma con los datos públicos de {negocio.nombre} y, si existe, con su
          último informe de IA. No se publica en internet.
        </p>
        <button
          type="button"
          onClick={onGenerar}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-indigo-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300"
        >
          <IconoVentana />
          Generar página
        </button>
      </div>
    </div>
  )
}

export default function PaginaModal({ negocio, onCerrar, onActualizado }) {
  const [versiones, setVersiones] = useState([])
  const [cargando, setCargando] = useState(true)
  const [generando, setGenerando] = useState(false)
  const [error, setError] = useState('')
  const [errorAccion, setErrorAccion] = useState('cargar')

  const panelRef = useRef(null)
  const cerrarRef = useRef(null)
  const onCerrarRef = useRef(onCerrar)
  onCerrarRef.current = onCerrar

  const cargar = useCallback(async () => {
    setCargando(true)
    setError('')
    try {
      setVersiones(await api.paginasDe(negocio.id))
    } catch (fallo) {
      setVersiones([])
      setError(fallo.message)
      setErrorAccion('cargar')
    } finally {
      setCargando(false)
    }
  }, [negocio.id])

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
    setError('')

    try {
      const nueva = await api.generarPagina(negocio.id)
      setVersiones((anteriores) => [nueva, ...anteriores])
      onActualizado?.()
    } catch (fallo) {
      setError(fallo.message)
      setErrorAccion('generar')
    } finally {
      setGenerando(false)
    }
  }

  function reintentar() {
    if (errorAccion === 'generar') {
      generar()
    } else {
      cargar()
    }
  }

  const pagina = versiones[0] ?? null
  const rubro = RUBROS[pagina?.rubro] ?? 'Servicios'
  const total = versiones.length
  const ocupado = cargando || generando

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
        aria-labelledby="titulo-pagina"
        aria-busy={ocupado}
        className="flex h-[94dvh] w-full max-w-6xl flex-col overflow-hidden rounded-t-3xl border border-slate-700/70 bg-slate-900 shadow-2xl shadow-black/60 sm:h-[90vh] sm:rounded-3xl"
      >
        {/* Cabecera */}
        <div className="flex items-start justify-between gap-4 border-b border-slate-800 bg-slate-900 px-4 py-3.5 sm:px-6 sm:py-4">
          <div className="min-w-0">
            <p className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.2em] text-cyan-300">
              <IconoVentana className="h-3.5 w-3.5" />
              Página web de demostración
            </p>
            <h2
              id="titulo-pagina"
              className="mt-1 truncate text-lg font-semibold text-white"
            >
              {negocio.nombre}
            </h2>
            <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              <span>
                {[negocio.categoria, negocio.barrio, negocio.ciudad]
                  .filter(Boolean)
                  .join(' · ') || 'Sin categoría'}
              </span>
              {pagina && (
                <>
                  {rubro !== negocio.categoria && (
                    <>
                      <span aria-hidden="true">·</span>
                      <span className="text-slate-400">{rubro}</span>
                    </>
                  )}
                  <span
                    className={`inline-flex items-center rounded px-1.5 py-0.5 text-[10px] font-medium ring-1 ring-inset ${
                      pagina.usa_analisis
                        ? 'bg-indigo-500/10 text-indigo-300 ring-indigo-500/25'
                        : 'bg-slate-500/10 text-slate-400 ring-slate-600/30'
                    }`}
                  >
                    {pagina.usa_analisis ? 'Con informe IA' : 'Sin informe IA'}
                  </span>
                </>
              )}
            </div>
          </div>

          <button
            ref={cerrarRef}
            type="button"
            onClick={onCerrar}
            aria-label="Cerrar vista previa"
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-slate-700 text-slate-400 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          >
            <IconoEquis />
          </button>
        </div>

        {/* Contenido */}
        <div className="min-h-0 flex-1 overflow-hidden bg-slate-950/50 p-2.5 sm:p-4">
          {error ? (
            <div className="grid h-full place-items-center overflow-y-auto px-4 py-8">
              <div className="max-w-md text-center">
                <div className="mx-auto grid h-12 w-12 place-items-center rounded-2xl border border-rose-500/30 bg-rose-500/10 text-rose-300">
                  <IconoVentana className="h-6 w-6" />
                </div>
                <p role="alert" className="mt-4 text-sm text-rose-200">
                  {error}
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
            <Cargando texto="Preparando la vista previa…" />
          ) : !pagina ? (
            <Vacio onGenerar={generar} negocio={negocio} />
          ) : (
            <div className="relative h-full">
              <iframe
                key={pagina.id}
                title={`Vista previa de la página de ${negocio.nombre}`}
                src={api.urlVistaPagina(pagina.id)}
                sandbox="allow-popups allow-popups-to-escape-sandbox"
                className="h-full w-full rounded-xl border border-slate-800 bg-white"
              />
              {generando && (
                <div
                  className="absolute inset-0 grid place-items-center rounded-xl bg-slate-950/65 backdrop-blur-sm"
                  role="status"
                  aria-live="polite"
                >
                  <div className="rounded-2xl border border-indigo-500/30 bg-slate-900/95 px-5 py-4 text-center shadow-xl">
                    <p className="flex items-center justify-center gap-2 text-sm font-medium text-slate-100">
                      <span className="h-2 w-2 animate-pulse rounded-full bg-indigo-400" />
                      Generando una versión nueva…
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      La versión anterior queda guardada.
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Pie con acciones */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 bg-slate-900 px-4 py-3 sm:px-6">
          <div className="min-w-0">
            {pagina ? (
              <>
                <p className="text-xs text-slate-400">
                  Última versión: <Fecha valor={pagina.creado_en} />
                </p>
                <p className="mt-0.5 text-[11px] text-slate-500">
                  {total} {total === 1 ? 'versión guardada' : 'versiones guardadas'}{' '}
                  · Nada se publica automáticamente
                </p>
              </>
            ) : (
              <p className="text-xs text-slate-500">
                Nada se publica: solo se previsualiza y se descarga.
              </p>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {pagina && (
              <>
                <a
                  href={api.urlDescargaPagina(pagina.id)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  <IconoDescarga />
                  Descargar HTML
                </a>
                <a
                  href={api.urlVistaPagina(pagina.id)}
                  target="_blank"
                  rel="noreferrer noopener"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  <IconoExterno />
                  Abrir en pestaña
                </a>
                <button
                  type="button"
                  onClick={generar}
                  disabled={ocupado}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-500 px-3 py-2 text-xs font-semibold text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <IconoRefrescar />
                  {generando ? 'Generando…' : 'Volver a generar'}
                </button>
              </>
            )}
            <button
              type="button"
              onClick={onCerrar}
              className="rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
            >
              Cerrar
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
