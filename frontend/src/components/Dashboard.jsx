import { useEffect, useState } from 'react'
import { api } from '../api'

const METRICAS = [
  {
    campo: 'negocios_total',
    etiqueta: 'Negocios encontrados',
    tono: 'text-slate-100',
  },
  {
    campo: 'negocios_sin_web',
    etiqueta: 'Sin página web',
    tono: 'text-rose-300',
  },
  {
    campo: 'oportunidades_potencial_medio_alto',
    etiqueta: 'Potencial medio o alto',
    tono: 'text-amber-300',
  },
  {
    campo: 'paginas_generadas',
    etiqueta: 'Páginas demo generadas',
    tono: 'text-cyan-300',
  },
  {
    campo: 'propuestas_pendientes',
    etiqueta: 'Propuestas pendientes',
    tono: 'text-fuchsia-300',
  },
  { campo: 'clientes', etiqueta: 'Clientes', tono: 'text-emerald-300' },
]

function TarjetaMetrica({ etiqueta, valor, tono }) {
  return (
    <article className="rounded-2xl border border-slate-800 bg-slate-900/55 p-4 sm:p-5">
      <h3 className="text-sm text-slate-400">{etiqueta}</h3>
      <p className={`mt-2 text-3xl font-semibold tabular-nums ${tono}`}>
        {valor}
      </p>
    </article>
  )
}

const ETIQUETAS_ESTADO = {
  nuevo: 'Nuevo',
  analizado: 'Analizado',
  propuesta_generada: 'Propuesta generada',
  contactado: 'Contactado',
  interesado: 'Interesado',
  cliente: 'Cliente',
  rechazado: 'Rechazado',
}

function Recordatorios({ agenda, onIrAProspecto }) {
  if (!agenda) return null

  const grupos = [
    { campo: 'vencidos', titulo: 'Atrasados', tono: 'text-rose-300' },
    { campo: 'hoy', titulo: 'Para hoy', tono: 'text-amber-300' },
    { campo: 'proximos', titulo: 'Próximos 7 días', tono: 'text-cyan-300' },
  ]

  const hayPendientes = grupos.some((grupo) => agenda[grupo.campo]?.length)

  return (
    <section
      aria-labelledby="titulo-recordatorios"
      className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 sm:p-5"
    >
      <div className="mb-4">
        <h3 id="titulo-recordatorios" className="text-lg font-semibold">
          Seguimientos por fecha
        </h3>
        <p className="mt-1 text-xs text-slate-500">
          Se actualizan al cargar el panel. Tú decides si contactar y cuándo.
        </p>
      </div>

      {!hayPendientes ? (
        <p className="rounded-xl border border-dashed border-slate-700 p-4 text-sm text-slate-400">
          No hay seguimientos vencidos ni programados para los próximos 7 días.
        </p>
      ) : (
        <div className="grid gap-3 md:grid-cols-3">
          {grupos.map((grupo) => {
            const elementos = agenda[grupo.campo] || []
            return (
              <section
                key={grupo.campo}
                aria-label={grupo.titulo}
                className="rounded-xl border border-slate-800 bg-slate-950/50 p-3"
              >
                <h4 className={`text-sm font-semibold ${grupo.tono}`}>
                  {grupo.titulo} <span className="tabular-nums">({elementos.length})</span>
                </h4>
                {elementos.length ? (
                  <ul className="mt-2 space-y-2">
                    {elementos.map((elemento) => {
                      const fecha = new Date(`${elemento.proximo_contacto}T00:00:00`)
                      const detalleFecha = elemento.dias_hasta < 0
                        ? `Venció hace ${Math.abs(elemento.dias_hasta)} días`
                        : elemento.dias_hasta === 0
                          ? 'Vence hoy'
                          : `En ${elemento.dias_hasta} días`
                      return (
                        <li
                          key={elemento.prospecto_id}
                          className="rounded-lg bg-slate-900/80 p-3"
                        >
                          <p className="text-sm font-medium text-slate-100">
                            {elemento.nombre_negocio}
                          </p>
                          <p className="mt-1 text-xs text-slate-400">
                            {ETIQUETAS_ESTADO[elemento.estado] || elemento.estado}
                            {' · '}
                            <time dateTime={elemento.proximo_contacto}>
                              {fecha.toLocaleDateString('es-UY')}
                            </time>
                            {' · '}{detalleFecha}
                          </p>
                          <button
                            type="button"
                            onClick={() => onIrAProspecto(elemento.nombre_negocio)}
                            aria-label={`Abrir seguimiento de ${elemento.nombre_negocio}`}
                            className="mt-2 rounded-md text-xs font-medium text-indigo-300 underline decoration-indigo-500/50 underline-offset-4 hover:text-indigo-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                          >
                            Ver seguimiento
                          </button>
                        </li>
                      )
                    })}
                  </ul>
                ) : (
                  <p className="mt-2 text-xs text-slate-500">Sin pendientes.</p>
                )}
              </section>
            )
          })}
        </div>
      )}
    </section>
  )
}

export default function Dashboard({ onIrANegocios, onIrAProspectos }) {
  const [resumen, setResumen] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  async function cargarResumen() {
    setCargando(true)
    setError('')
    try {
      setResumen(await api.resumenDashboard())
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setCargando(false)
    }
  }

  useEffect(() => {
    cargarResumen()
  }, [])

  const dinero = new Intl.NumberFormat('es-UY', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(resumen?.ingresos_registrados_usd ?? 0)

  return (
    <section aria-labelledby="titulo-dashboard" className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 id="titulo-dashboard" className="text-2xl font-semibold">
            Resumen de la agencia
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Estado actual de tus negocios, propuestas y seguimiento comercial.
          </p>
        </div>
        <button
          type="button"
          onClick={cargarResumen}
          disabled={cargando}
          className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 transition hover:border-indigo-400 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 disabled:cursor-wait disabled:opacity-60"
        >
          {cargando ? 'Actualizando…' : 'Actualizar resumen'}
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-500/30 bg-rose-950/30 p-4 text-sm text-rose-200"
        >
          <p>{error}</p>
          <button
            type="button"
            onClick={cargarResumen}
            className="rounded-lg border border-rose-400/40 px-3 py-1.5 hover:bg-rose-500/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-300"
          >
            Reintentar
          </button>
        </div>
      )}

      {cargando && !resumen ? (
        <div
          role="status"
          aria-label="Cargando resumen"
          className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-4"
        >
          {[0, 1, 2, 3, 4, 5, 6].map((item) => (
            <div
              key={item}
              className="h-24 animate-pulse rounded-2xl border border-slate-800 bg-slate-900/40"
            />
          ))}
        </div>
      ) : (
        resumen && (
          <>
            <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-4">
              {METRICAS.map((metrica) => (
                <TarjetaMetrica
                  key={metrica.campo}
                  etiqueta={metrica.etiqueta}
                  valor={resumen[metrica.campo]}
                  tono={metrica.tono}
                />
              ))}
              <TarjetaMetrica
                etiqueta="Ingresos registrados · USD cobrados"
                valor={dinero}
                tono="text-emerald-300"
              />
            </div>
            <p className="text-xs text-slate-500">
              Oportunidades = negocios con potencial medio o alto. Los ingresos
              solo suman importes que registraste como cobrados; no usan el
              precio propuesto.
            </p>
          </>
        )
      )}

      {!cargando && resumen && (
        <Recordatorios
          agenda={resumen.agenda}
          onIrAProspecto={onIrAProspectos}
        />
      )}

      {!cargando && resumen?.negocios_total === 0 && !error && (
        <div className="rounded-2xl border border-dashed border-slate-700 p-6 text-center">
          <p className="text-sm text-slate-300">
            Todavía no hay negocios en tu base.
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Busca negocios para empezar a preparar propuestas.
          </p>
          <button
            type="button"
            onClick={onIrANegocios}
            className="mt-4 rounded-xl bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300"
          >
            Buscar negocios
          </button>
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-2">
        <button
          type="button"
          onClick={onIrANegocios}
          className="rounded-2xl border border-indigo-500/30 bg-indigo-500/10 p-4 text-left transition hover:border-indigo-400/60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
        >
          <span className="block font-medium text-indigo-100">
            Buscar y analizar negocios
          </span>
          <span className="mt-1 block text-sm text-indigo-200/70">
            Abre el buscador y las acciones para generar demos y propuestas.
          </span>
        </button>
        <button
          type="button"
          onClick={onIrAProspectos}
          className="rounded-2xl border border-slate-700 bg-slate-900/55 p-4 text-left transition hover:border-slate-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
        >
          <span className="block font-medium text-slate-100">
            Revisar seguimiento
          </span>
          <span className="mt-1 block text-sm text-slate-400">
            Actualiza estados, próximos contactos, notas e ingresos cobrados.
          </span>
        </button>
      </div>
    </section>
  )
}
