import { useEffect, useState } from 'react'
import { api } from '../api'
import { formatearFechaHora } from '../utils/contacto'

const METRICAS = [
  {
    campo: 'negocios_total',
    etiqueta: 'Negocios en la base',
    tono: 'text-slate-100',
  },
  {
    campo: 'negocios_con_web',
    etiqueta: 'Con página web',
    tono: 'text-emerald-300',
  },
  {
    campo: 'negocios_sin_web',
    etiqueta: 'Sin página web',
    tono: 'text-rose-300',
  },
  {
    campo: 'negocios_con_telefono',
    etiqueta: 'Con teléfono',
    tono: 'text-sky-300',
  },
  {
    campo: 'oportunidades_potencial_medio_alto',
    etiqueta: 'Potencial medio o alto',
    tono: 'text-amber-300',
  },
  {
    campo: 'clientes',
    etiqueta: 'Clientes',
    tono: 'text-emerald-300',
  },
  {
    campo: 'comunicaciones_total',
    etiqueta: 'Contactos registrados',
    tono: 'text-indigo-300',
  },
]

const ORDEN_ESTADOS = [
  'nuevo',
  'contactado',
  'interesado',
  'cliente',
  'rechazado',
]

const ETIQUETAS_ESTADO = {
  nuevo: 'Nuevo',
  contactado: 'Contactado',
  interesado: 'Interesado',
  cliente: 'Cliente',
  rechazado: 'Rechazado',
}

const TONOS_ESTADO = {
  nuevo: 'border-slate-700 bg-slate-900/60 text-slate-200',
  contactado: 'border-amber-500/25 bg-amber-500/[0.06] text-amber-200',
  interesado: 'border-fuchsia-500/25 bg-fuchsia-500/[0.06] text-fuchsia-200',
  cliente: 'border-emerald-500/25 bg-emerald-500/[0.06] text-emerald-200',
  rechazado: 'border-rose-500/25 bg-rose-500/[0.06] text-rose-200',
}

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

function EstadosProceso({ porEstado, etiquetas, onFiltrar }) {
  return (
    <section
      aria-labelledby="titulo-estados-proceso"
      className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 sm:p-5"
    >
      <div className="mb-4">
        <h3 id="titulo-estados-proceso" className="text-lg font-semibold">
          Cómo va el proceso
        </h3>
        <p className="mt-1 text-xs text-slate-500">
          Cantidad de fichas en cada estado. Tocá una para verlas en el panel de
          clientes.
        </p>
      </div>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5">
        {ORDEN_ESTADOS.map((estado) => (
          <button
            key={estado}
            type="button"
            onClick={() => onFiltrar(estado)}
            className={`rounded-xl border p-3 text-left transition hover:brightness-125 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 ${
              TONOS_ESTADO[estado] || TONOS_ESTADO.nuevo
            }`}
            aria-label={`Ver fichas en estado ${etiquetas[estado] || estado}`}
          >
            <span className="block text-[11px] font-medium leading-tight opacity-80">
              {etiquetas[estado] || estado}
            </span>
            <span className="mt-1 block text-2xl font-semibold tabular-nums">
              {porEstado?.[estado] ?? 0}
            </span>
          </button>
        ))}
      </div>
    </section>
  )
}

function Recordatorios({ agenda, onAbrirFicha }) {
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
                  {grupo.titulo}{' '}
                  <span className="tabular-nums">({elementos.length})</span>
                </h4>
                {elementos.length ? (
                  <ul className="mt-2 space-y-2">
                    {elementos.map((elemento) => {
                      const fecha = new Date(
                        `${elemento.proximo_contacto}T00:00:00`,
                      )
                      const detalleFecha =
                        elemento.dias_hasta < 0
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
                            {ETIQUETAS_ESTADO[elemento.estado] ||
                              elemento.estado}
                            {' · '}
                            <time dateTime={elemento.proximo_contacto}>
                              {fecha.toLocaleDateString('es-UY')}
                            </time>
                            {' · '}
                            {detalleFecha}
                          </p>
                          <button
                            type="button"
                            onClick={() =>
                              onAbrirFicha(elemento.prospecto_id)
                            }
                            aria-label={`Abrir ficha de ${elemento.nombre_negocio}`}
                            className="mt-2 rounded-md text-xs font-medium text-indigo-300 underline decoration-indigo-500/50 underline-offset-4 hover:text-indigo-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                          >
                            Abrir ficha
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

function UltimosContactos({
  contactos,
  etiquetasCanal,
  etiquetasResultado,
  onAbrirFicha,
}) {
  return (
    <section
      aria-labelledby="titulo-ultimos-contactos"
      className="rounded-2xl border border-slate-800 bg-slate-900/40 p-4 sm:p-5"
    >
      <div className="mb-4">
        <h3 id="titulo-ultimos-contactos" className="text-lg font-semibold">
          Últimos contactos registrados
        </h3>
        <p className="mt-1 text-xs text-slate-500">
          Lo último que anotaste en el historial de cada ficha.
        </p>
      </div>

      {!contactos?.length ? (
        <p className="rounded-xl border border-dashed border-slate-700 p-4 text-sm text-slate-400">
          Todavía no registraste contactos. Abrí una ficha de cliente, escribí
          por WhatsApp y cargá el resultado en su historial.
        </p>
      ) : (
        <ul className="space-y-2">
          {contactos.map((contacto) => (
            <li
              key={contacto.id}
              className="rounded-xl border border-slate-800 bg-slate-950/50 p-3"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-100">
                    {contacto.nombre_negocio}
                  </p>
                  <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-400">
                    <span>
                      {etiquetasCanal[contacto.canal] || contacto.canal}
                    </span>
                    <span aria-hidden="true">·</span>
                    <span>
                      {etiquetasResultado[contacto.resultado] ||
                        contacto.resultado}
                    </span>
                    <span aria-hidden="true">·</span>
                    <time dateTime={contacto.fecha}>
                      {formatearFechaHora(contacto.fecha)}
                    </time>
                  </p>
                  {contacto.nota && (
                    <p className="mt-1.5 line-clamp-2 text-xs text-slate-400">
                      {contacto.nota}
                    </p>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => onAbrirFicha(contacto.prospecto_id)}
                  className="shrink-0 rounded-md text-xs font-medium text-indigo-300 underline decoration-indigo-500/50 underline-offset-4 hover:text-indigo-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  Abrir ficha
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default function Dashboard({
  onIrANegocios,
  onIrAClientes,
  onAbrirFicha,
}) {
  const [resumen, setResumen] = useState(null)
  const [config, setConfig] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  async function cargarResumen() {
    setCargando(true)
    setError('')
    try {
      const [datos, configuracion] = await Promise.all([
        api.resumenDashboard(),
        api.estadosProspectos(),
      ])
      setResumen(datos)
      setConfig(configuracion)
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
            Tus negocios, fichas de clientes, proceso y contactos en un solo
            lugar.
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
          className="grid grid-cols-2 gap-3 md:grid-cols-4"
        >
          {[0, 1, 2, 3, 4, 5, 6, 7].map((item) => (
            <div
              key={item}
              className="h-24 animate-pulse rounded-2xl border border-slate-800 bg-slate-900/40"
            />
          ))}
        </div>
      ) : (
        resumen && (
          <>
            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
              {METRICAS.map((metrica) => (
                <TarjetaMetrica
                  key={metrica.campo}
                  etiqueta={metrica.etiqueta}
                  valor={resumen[metrica.campo] ?? 0}
                  tono={metrica.tono}
                />
              ))}
              <TarjetaMetrica
                etiqueta="Ingresos cobrados · USD"
                valor={dinero}
                tono="text-emerald-300"
              />
            </div>
            <p className="text-xs text-slate-500">
              Oportunidades = negocios con potencial medio o alto. Los ingresos
              solo suman importes que registraste como cobrados; no usan el
              presupuesto propuesto. Los datos de prueba (ejemplo/simulación)
              están ocultos y no cuentan en estas métricas.
            </p>
          </>
        )
      )}

      {!cargando && resumen && (
        <>
          <EstadosProceso
            porEstado={resumen.prospectos_por_estado}
            etiquetas={config?.etiquetas || ETIQUETAS_ESTADO}
            onFiltrar={(estado) => onIrAClientes({ estado })}
          />

          <Recordatorios
            agenda={resumen.agenda}
            onAbrirFicha={onAbrirFicha}
          />

          <UltimosContactos
            contactos={resumen.ultimos_contactos}
            etiquetasCanal={config?.etiquetas_canal || {}}
            etiquetasResultado={config?.etiquetas_resultado || {}}
            onAbrirFicha={onAbrirFicha}
          />
        </>
      )}

      {!cargando && resumen?.negocios_total === 0 && !error && (
        <div className="rounded-2xl border border-dashed border-slate-700 p-6 text-center">
          <p className="text-sm text-slate-300">
            Todavía no hay negocios en tu base.
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Busca negocios para empezar a armar tus fichas de clientes.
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
            Buscar y guardar negocios
          </span>
          <span className="mt-1 block text-sm text-indigo-200/70">
            Abre el buscador de OpenStreetMap y la lista de negocios guardados.
          </span>
        </button>
        <button
          type="button"
          onClick={() => onIrAClientes({})}
          className="rounded-2xl border border-slate-700 bg-slate-900/55 p-4 text-left transition hover:border-slate-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
        >
          <span className="block font-medium text-slate-100">
            Abrir panel de clientes
          </span>
          <span className="mt-1 block text-sm text-slate-400">
            Fichas con datos reales, ubicación directa, proceso, WhatsApp e
            historial de contactos.
          </span>
        </button>
      </div>
    </section>
  )
}
