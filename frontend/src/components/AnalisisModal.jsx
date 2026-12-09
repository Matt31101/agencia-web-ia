import { useEffect, useRef, useState } from 'react'
import { api } from '../api'

const PASOS = [
  'Revisando si su web responde',
  'Midiendo velocidad y adaptación a celulares',
  'Comparando con negocios de su rubro',
  'Redactando el informe con IA',
]

const NIVELES = {
  alto: {
    texto: 'Oportunidad alta',
    clase: 'border-rose-500/30 bg-rose-500/10 text-rose-200',
    anillo: '#fb7185',
  },
  medio: {
    texto: 'Oportunidad media',
    clase: 'border-amber-500/30 bg-amber-500/10 text-amber-200',
    anillo: '#fbbf24',
  },
  bajo: {
    texto: 'Oportunidad baja',
    clase: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200',
    anillo: '#34d399',
  },
}

const TONOS = {
  emerald: {
    caja: 'border-emerald-500/20 bg-emerald-500/[0.06]',
    titulo: 'text-emerald-300',
    punto: 'bg-emerald-400',
  },
  rose: {
    caja: 'border-rose-500/20 bg-rose-500/[0.06]',
    titulo: 'text-rose-300',
    punto: 'bg-rose-400',
  },
  indigo: {
    caja: 'border-indigo-500/20 bg-indigo-500/[0.06]',
    titulo: 'text-indigo-300',
    punto: 'bg-indigo-400',
  },
  amber: {
    caja: 'border-amber-500/20 bg-amber-500/[0.06]',
    titulo: 'text-amber-300',
    punto: 'bg-amber-400',
  },
}

function IconoChispa({ className = 'h-4 w-4' }) {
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
        d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4L12 3z"
        strokeLinejoin="round"
      />
      <path d="M18.5 15.5l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7.7-2z" strokeLinejoin="round" />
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

function Anillo({ puntaje, color }) {
  const radio = 34
  const circunferencia = 2 * Math.PI * radio
  const avance = (Math.max(0, Math.min(100, puntaje)) / 100) * circunferencia

  return (
    <div className="relative grid h-28 w-28 shrink-0 place-items-center">
      <svg viewBox="0 0 84 84" className="h-28 w-28 -rotate-90" aria-hidden="true">
        <circle
          cx="42"
          cy="42"
          r={radio}
          fill="none"
          stroke="rgba(51, 65, 85, 0.65)"
          strokeWidth="7"
        />
        <circle
          cx="42"
          cy="42"
          r={radio}
          fill="none"
          stroke={color}
          strokeWidth="7"
          strokeLinecap="round"
          strokeDasharray={`${avance} ${circunferencia}`}
          className="transition-[stroke-dasharray] duration-700"
        />
      </svg>
      <div className="absolute text-center">
        <p className="text-3xl font-semibold tabular-nums text-white">{puntaje}</p>
        <p className="text-[10px] uppercase tracking-wider text-slate-500">de 100</p>
      </div>
    </div>
  )
}

function BloqueLista({ titulo, elementos, tono }) {
  const color = TONOS[tono]

  return (
    <section className={`rounded-2xl border p-4 ${color.caja}`}>
      <h3
        className={`text-[11px] font-semibold uppercase tracking-wider ${color.titulo}`}
      >
        {titulo}
      </h3>
      <ul className="mt-2.5 space-y-2">
        {elementos.map((elemento) => (
          <li
            key={elemento}
            className="flex gap-2 text-sm leading-relaxed text-slate-300"
          >
            <span
              className={`mt-2 h-1 w-1 shrink-0 rounded-full ${color.punto}`}
              aria-hidden="true"
            />
            {elemento}
          </li>
        ))}
      </ul>
    </section>
  )
}

function Revision({ bien, etiqueta, detalle }) {
  return (
    <li className="flex items-start gap-2.5">
      <span
        className={`mt-0.5 grid h-4 w-4 shrink-0 place-items-center rounded-full text-[10px] font-bold ${
          bien
            ? 'bg-emerald-500/15 text-emerald-300'
            : 'bg-rose-500/15 text-rose-300'
        }`}
        aria-hidden="true"
      >
        {bien ? '✓' : '×'}
      </span>
      <span className="text-sm leading-snug text-slate-300">
        <span className="sr-only">{bien ? 'Cumple: ' : 'Falta: '}</span>
        {etiqueta}
        {detalle && (
          <span className="ml-1 text-xs text-slate-500">({detalle})</span>
        )}
      </span>
    </li>
  )
}

function Revisiones({ datos }) {
  const ahora = new Date().getFullYear()
  const cargaRapida = datos.tiempo_ms != null && datos.tiempo_ms < 2500
  const actualizado =
    !datos.ultimo_ano || datos.ultimo_ano >= ahora - 2

  return (
    <ul className="grid gap-2.5 sm:grid-cols-2">
      <Revision bien={Boolean(datos.https)} etiqueta="Conexión segura (HTTPS)" />
      <Revision bien={Boolean(datos.viewport)} etiqueta="Se adapta a celulares" />
      <Revision
        bien={Boolean(datos.titulo)}
        etiqueta="Título para Google"
        detalle={datos.titulo ? datos.titulo.slice(0, 45) : ''}
      />
      <Revision
        bien={Boolean(datos.descripcion)}
        etiqueta="Descripción para Google"
      />
      <Revision
        bien={cargaRapida}
        etiqueta="Carga en menos de 2,5 s"
        detalle={
          datos.tiempo_ms != null ? `${(datos.tiempo_ms / 1000).toFixed(1)} s` : ''
        }
      />
      <Revision bien={Boolean(datos.whatsapp)} etiqueta="Botón de WhatsApp" />
      <Revision
        bien={Boolean(datos.instagram || datos.facebook)}
        etiqueta="Redes sociales enlazadas"
      />
      <Revision bien={Boolean(datos.analytics)} etiqueta="Mide sus visitas" />
      <Revision
        bien={actualizado}
        etiqueta="Contenido actualizado"
        detalle={datos.ultimo_ano ? `© ${datos.ultimo_ano}` : ''}
      />
      <Revision
        bien={datos.imagenes_sin_alt === 0}
        etiqueta="Imágenes con descripción"
        detalle={
          datos.imagenes
            ? `${datos.imagenes - datos.imagenes_sin_alt}/${datos.imagenes}`
            : ''
        }
      />
    </ul>
  )
}

function FormatearFecha({ valor }) {
  if (!valor) return null
  const fecha = new Date(valor)
  if (Number.isNaN(fecha.getTime())) return null

  return (
    <time dateTime={valor}>
      {fecha.toLocaleString('es-AR', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      })}
    </time>
  )
}

export default function AnalisisModal({ negocio, onCerrar, onActualizado }) {
  const [analisis, setAnalisis] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [analizando, setAnalizando] = useState(false)
  const [paso, setPaso] = useState(0)
  const [error, setError] = useState('')

  const panelRef = useRef(null)
  const cerrarRef = useRef(null)
  const onCerrarRef = useRef(onCerrar)
  onCerrarRef.current = onCerrar

  // Cargar el último informe guardado.
  useEffect(() => {
    let activo = true
    setCargando(true)
    setAnalisis(null)
    setError('')

    api
      .analisisDe(negocio.id)
      .then((lista) => {
        if (activo) setAnalisis(lista[0] ?? null)
      })
      .catch((fallo) => {
        if (activo) setError(fallo.message)
      })
      .finally(() => {
        if (activo) setCargando(false)
      })

    return () => {
      activo = false
    }
  }, [negocio.id])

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

  // Mensajes de progreso mientras la IA trabaja.
  useEffect(() => {
    if (!analizando) return
    setPaso(0)
    const temporizadores = [
      setTimeout(() => setPaso(1), 2500),
      setTimeout(() => setPaso(2), 6000),
      setTimeout(() => setPaso(3), 12000),
    ]
    return () => temporizadores.forEach(clearTimeout)
  }, [analizando])

  // Al abrir un informe, mostrarlo desde el principio.
  useEffect(() => {
    if (!analisis) return
    panelRef.current?.scrollTo({ top: 0, behavior: 'smooth' })
  }, [analisis])

  async function ejecutar() {
    setAnalizando(true)
    setError('')

    try {
      const informe = await api.analizar(negocio.id)
      setAnalisis(informe)
      onActualizado?.(negocio.id)
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setAnalizando(false)
    }
  }

  const nivel = NIVELES[analisis?.nivel_oportunidad] ?? NIVELES.medio
  const datos = analisis?.datos_tecnicos ?? {}
  const webCaida = Boolean(datos.tiene_web && datos.error)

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
        aria-labelledby="titulo-analisis"
        className="relative max-h-[93dvh] w-full max-w-2xl overflow-y-auto rounded-t-3xl border border-slate-700/70 bg-slate-900 shadow-2xl shadow-black/60 sm:max-h-[90vh] sm:rounded-3xl"
      >
        {/* Cabecera fija */}
        <div className="sticky top-0 z-10 flex items-start justify-between gap-4 border-b border-slate-800 bg-slate-900/95 px-5 py-4 backdrop-blur sm:px-6">
          <div className="min-w-0">
            <p className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.2em] text-indigo-300">
              <IconoChispa className="h-3.5 w-3.5" />
              Informe con IA
            </p>
            <h2
              id="titulo-analisis"
              className="mt-1 truncate text-lg font-semibold text-white"
            >
              {negocio.nombre}
            </h2>
            <p className="mt-0.5 truncate text-xs text-slate-500">
              {[negocio.categoria, negocio.barrio, negocio.ciudad]
                .filter(Boolean)
                .join(' · ') || 'Sin categoría'}
              {negocio.sitio_web ? ' · Con web' : ' · Sin web'}
            </p>
          </div>

          <button
            ref={cerrarRef}
            type="button"
            onClick={onCerrar}
            aria-label="Cerrar informe"
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-slate-700 text-slate-400 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
          >
            <IconoEquis className="h-4 w-4" />
          </button>
        </div>

        <div className="space-y-4 px-5 py-5 sm:px-6">
          {/* Error */}
          {error && (
            <div
              role="alert"
              className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
            >
              {error}
            </div>
          )}

          {/* Cargando historial */}
          {cargando && (
            <div className="space-y-3" role="status" aria-live="polite">
              <div className="h-28 animate-pulse rounded-2xl bg-slate-800/40" />
              <div className="h-20 animate-pulse rounded-2xl bg-slate-800/30" />
            </div>
          )}

          {/* Analizando */}
          {analizando && (
            <div
              className="rounded-2xl border border-indigo-500/25 bg-indigo-500/[0.06] p-5"
              role="status"
              aria-live="polite"
            >
              <p className="text-sm font-medium text-slate-100">
                Analizando a {negocio.nombre}…
              </p>
              <p className="mt-1 text-xs text-slate-400">
                Suele tardar entre 3 y 15 segundos. No cierres esta ventana.
              </p>
              <ol className="mt-4 space-y-2.5">
                {PASOS.map((texto, indice) => (
                  <li
                    key={texto}
                    className={`flex items-center gap-2.5 text-sm ${
                      indice < paso
                        ? 'text-emerald-300'
                        : indice === paso
                          ? 'text-slate-100'
                          : 'text-slate-600'
                    }`}
                  >
                    <span className="grid h-4 w-4 shrink-0 place-items-center">
                      {indice < paso ? (
                        '✓'
                      ) : indice === paso ? (
                        <span className="h-3 w-3 animate-spin rounded-full border border-indigo-400 border-t-transparent" />
                      ) : (
                        <span className="h-1.5 w-1.5 rounded-full bg-slate-700" />
                      )}
                    </span>
                    {texto}
                  </li>
                ))}
              </ol>
            </div>
          )}

          {/* Sin informe todavía */}
          {!cargando && !analizando && !analisis && !error && (
            <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-5 text-center">
              <div className="mx-auto grid h-12 w-12 place-items-center rounded-2xl border border-indigo-500/30 bg-indigo-500/10 text-indigo-300">
                <IconoChispa className="h-6 w-6" />
              </div>
              <p className="mt-3 text-sm font-medium text-slate-100">
                Todavía no analizamos este negocio
              </p>
              <p className="mx-auto mt-1 max-w-md text-xs leading-relaxed text-slate-400">
                La IA revisa su web real (velocidad, HTTPS, celulares, WhatsApp,
                redes y Google) y arma un informe con oportunidades, servicios y
                precio sugerido.
              </p>

              {negocio.sitio_web ? (
                <p className="mt-3 truncate text-xs text-slate-500">
                  Web a revisar:{' '}
                  <span className="text-slate-400">{negocio.sitio_web}</span>
                </p>
              ) : (
                <p className="mt-3 text-xs text-rose-300/90">
                  No tiene página web: la oportunidad parte de 90/100.
                </p>
              )}

              <button
                type="button"
                onClick={ejecutar}
                className="mt-4 inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-500 to-fuchsia-500 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-indigo-950/50 transition hover:brightness-110 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
              >
                <IconoChispa />
                Analizar con IA
              </button>
            </div>
          )}

          {/* Informe */}
          {!cargando && analisis && (
            <>
              <section className="flex flex-col gap-5 rounded-2xl border border-slate-800 bg-slate-950/50 p-5 sm:flex-row sm:items-center">
                <Anillo puntaje={analisis.puntaje} color={nivel.anillo} />
                <div className="min-w-0">
                  <span
                    className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${nivel.clase}`}
                  >
                    <span
                      className="h-1.5 w-1.5 rounded-full"
                      style={{ backgroundColor: nivel.anillo }}
                    />
                    {nivel.texto}
                  </span>
                  <p className="mt-2.5 text-sm leading-relaxed text-slate-300">
                    {analisis.resumen}
                  </p>
                </div>
              </section>

              {!datos.tiene_web && (
                <div className="rounded-2xl border border-rose-500/25 bg-rose-500/[0.07] px-4 py-3.5">
                  <p className="text-sm font-medium text-rose-200">
                    No tiene página web
                  </p>
                  <p className="mt-1 text-xs leading-relaxed text-rose-200/70">
                    Toda su presencia depende de Google Maps y del boca en boca.
                    Una web propia con WhatsApp y ubicación es la mejora más
                    directa.
                  </p>
                </div>
              )}

              {webCaida && (
                <div className="rounded-2xl border border-amber-500/25 bg-amber-500/[0.07] px-4 py-3.5">
                  <p className="text-sm font-medium text-amber-200">
                    Su web no está funcionando bien
                  </p>
                  <p className="mt-1 text-xs leading-relaxed text-amber-200/70">
                    {datos.error}
                    {datos.url_final ? ` · ${datos.url_final}` : ''}
                  </p>
                </div>
              )}

              <div className="grid gap-3 sm:grid-cols-2">
                <BloqueLista
                  titulo="Fortalezas"
                  elementos={analisis.fortalezas}
                  tono="emerald"
                />
                <BloqueLista
                  titulo="Debilidades"
                  elementos={analisis.debilidades}
                  tono="rose"
                />
                <BloqueLista
                  titulo="Oportunidades"
                  elementos={analisis.oportunidades}
                  tono="indigo"
                />
                <BloqueLista
                  titulo="Servicios recomendados"
                  elementos={analisis.servicios_recomendados}
                  tono="amber"
                />
              </div>

              <div className="grid gap-3 sm:grid-cols-[0.8fr_1.2fr]">
                <div className="rounded-2xl border border-indigo-500/25 bg-indigo-500/[0.07] p-4">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-indigo-300">
                    Precio sugerido
                  </p>
                  <p className="mt-1 text-2xl font-semibold text-white">
                    {analisis.precio_sugerido}
                  </p>
                  <p className="mt-1 text-[11px] text-slate-500">
                    Editable al generar la propuesta.
                  </p>
                </div>
                <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    Diseño ideal
                  </p>
                  <p className="mt-1 text-sm leading-relaxed text-slate-300">
                    {analisis.diseno_ideal}
                  </p>
                </div>
              </div>

              {datos.tiene_web && !datos.error && (
                <section className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                      Revisión técnica de su web
                    </h3>
                    {datos.url_final && (
                      <a
                        href={datos.url_final}
                        target="_blank"
                        rel="noreferrer noopener"
                        className="text-xs text-indigo-400 underline underline-offset-2 hover:text-indigo-300"
                      >
                        Abrir sitio ↗
                      </a>
                    )}
                  </div>
                  <ul className="sr-only">
                    <li>Datos objetivos medidos por el sistema, no por la IA.</li>
                  </ul>
                  <div className="mt-3">
                    <Revisiones datos={datos} />
                  </div>
                  <p className="mt-3 text-[11px] leading-relaxed text-slate-600">
                    Medición del HTML inicial: no ejecuta JavaScript ni mide
                    anuncios. Sirve como foto rápida, no como auditoría
                    profesional.
                  </p>
                </section>
              )}

              <footer className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-4">
                <p className="text-xs text-slate-500">
                  Generado con {analisis.modelo} ·{' '}
                  <FormatearFecha valor={analisis.creado_en} />
                </p>
                <button
                  type="button"
                  onClick={ejecutar}
                  disabled={analizando}
                  className="inline-flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  <IconoChispa className="h-3.5 w-3.5" />
                  Volver a analizar
                </button>
              </footer>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
