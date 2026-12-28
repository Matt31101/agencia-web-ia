import { useEffect, useMemo, useState } from 'react'
import { api } from '../api'

const CLASE_CAMPO =
  'mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none transition focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20'

function Campo({ etiqueta, children }) {
  return (
    <label className="block text-xs font-medium text-slate-400">
      {etiqueta}
      {children}
    </label>
  )
}

function editarValor(evento, campo, setBorrador) {
  setBorrador((actual) => ({ ...actual, [campo]: evento.target.value }))
}

function TarjetaProspecto({ prospecto, estados, etiquetas, onGuardado }) {
  const [borrador, setBorrador] = useState(() => ({
    estado: prospecto.estado,
    precio_propuesto: prospecto.precio_propuesto ?? '',
    ingreso_registrado_usd: prospecto.ingreso_registrado_usd ?? '',
    notas: prospecto.notas ?? '',
    proximo_contacto: prospecto.proximo_contacto ?? '',
  }))
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')
  const [guardado, setGuardado] = useState('')
  const nombre = prospecto.negocio?.nombre || `Negocio ${prospecto.negocio_id}`

  async function guardar(evento) {
    evento.preventDefault()
    setGuardando(true)
    setError('')
    setGuardado('')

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

    try {
      const actualizado = await api.actualizarProspecto(prospecto.id, datos)
      setBorrador({
        estado: actualizado.estado,
        precio_propuesto: actualizado.precio_propuesto ?? '',
        ingreso_registrado_usd: actualizado.ingreso_registrado_usd ?? '',
        notas: actualizado.notas ?? '',
        proximo_contacto: actualizado.proximo_contacto ?? '',
      })
      onGuardado(actualizado)
      setGuardado('Seguimiento guardado.')
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setGuardando(false)
    }
  }

  return (
    <li>
      <form
        onSubmit={guardar}
        className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/50 p-4 sm:p-5"
      >
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h3 className="font-semibold text-slate-100">{nombre}</h3>
            <p className="mt-1 text-xs text-slate-500">
              {[prospecto.negocio?.categoria, prospecto.negocio?.ciudad]
                .filter(Boolean)
                .join(' · ') || `Prospecto #${prospecto.id}`}
            </p>
          </div>
          {(prospecto.negocio?.telefono || prospecto.negocio?.correo) && (
            <div className="text-right">
              {prospecto.negocio?.telefono && (
                <p className="text-sm text-slate-300">
                  {prospecto.negocio.telefono}
                </p>
              )}
              {prospecto.negocio?.correo && (
                <p className="break-all text-xs text-slate-400">
                  {prospecto.negocio.correo}
                </p>
              )}
            </div>
          )}
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <Campo etiqueta="Estado del seguimiento">
            <select
              className={CLASE_CAMPO}
              value={borrador.estado}
              onChange={(evento) => editarValor(evento, 'estado', setBorrador)}
            >
              {estados.map((estado) => (
                <option key={estado} value={estado}>
                  {etiquetas[estado] || estado}
                </option>
              ))}
            </select>
          </Campo>
          <Campo etiqueta="Precio propuesto (USD)">
            <input
              className={CLASE_CAMPO}
              type="number"
              min="0"
              step="0.01"
              inputMode="decimal"
              value={borrador.precio_propuesto}
              onChange={(evento) =>
                editarValor(evento, 'precio_propuesto', setBorrador)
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
                editarValor(evento, 'ingreso_registrado_usd', setBorrador)
              }
              placeholder="Todavía sin cobrar"
            />
          </Campo>
          <Campo etiqueta="Próximo contacto">
            <input
              className={CLASE_CAMPO}
              type="date"
              value={borrador.proximo_contacto}
              onChange={(evento) =>
                editarValor(evento, 'proximo_contacto', setBorrador)
              }
            />
          </Campo>
          <div className="sm:col-span-2 lg:col-span-3">
            <Campo etiqueta="Notas del seguimiento">
              <textarea
                className={`${CLASE_CAMPO} min-h-20 resize-y`}
                value={borrador.notas}
                onChange={(evento) => editarValor(evento, 'notas', setBorrador)}
                maxLength={4000}
                placeholder="Anota el contexto para el próximo contacto"
              />
            </Campo>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-3">
          <p
            role={error ? 'alert' : 'status'}
            aria-live="polite"
            className={`text-xs ${error ? 'text-rose-300' : 'text-emerald-300'}`}
          >
            {error || guardado}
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
    </li>
  )
}

export default function SeguimientoProspectos({ busquedaInicial = '' }) {
  const [prospectos, setProspectos] = useState([])
  const [estados, setEstados] = useState([])
  const [etiquetas, setEtiquetas] = useState({})
  const [filtroEstado, setFiltroEstado] = useState('')
  const [busqueda, setBusqueda] = useState(busquedaInicial)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  async function cargar() {
    setCargando(true)
    setError('')
    try {
      const [lista, configuracion] = await Promise.all([
        api.prospectos(),
        api.estadosProspectos(),
      ])
      setProspectos(lista)
      setEstados(configuracion.estados)
      setEtiquetas(configuracion.etiquetas)
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setCargando(false)
    }
  }

  useEffect(() => {
    cargar()
  }, [])

  const visibles = useMemo(() => {
    const consulta = busqueda.trim().toLocaleLowerCase('es-UY')
    return prospectos.filter((prospecto) => {
      const coincideEstado = !filtroEstado || prospecto.estado === filtroEstado
      const nombre = prospecto.negocio?.nombre || ''
      const coincideNombre = !consulta ||
        nombre.toLocaleLowerCase('es-UY').includes(consulta)
      return coincideEstado && coincideNombre
    })
  }, [prospectos, filtroEstado, busqueda])

  function actualizarFila(actualizado) {
    setProspectos((actuales) =>
      actuales.map((actual) =>
        actual.id === actualizado.id ? actualizado : actual,
      ),
    )
  }

  return (
    <section aria-labelledby="titulo-seguimiento" className="space-y-5">
      <div>
        <h2 id="titulo-seguimiento" className="text-2xl font-semibold">
          Seguimiento de prospectos
        </h2>
        <p className="mt-1 text-sm text-slate-400">
          Actualiza cada etapa y deja anotado cuándo y cómo continuar. Los
          mensajes siempre los revisas y envías tú.
        </p>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <Campo etiqueta="Filtrar por estado">
          <select
            className={CLASE_CAMPO}
            value={filtroEstado}
            onChange={(evento) => setFiltroEstado(evento.target.value)}
          >
            <option value="">Todos los estados</option>
            {estados.map((estado) => (
              <option key={estado} value={estado}>
                {etiquetas[estado] || estado}
              </option>
            ))}
          </select>
        </Campo>
        <Campo etiqueta="Buscar negocio">
          <input
            className={CLASE_CAMPO}
            type="search"
            value={busqueda}
            onChange={(evento) => setBusqueda(evento.target.value)}
            placeholder="Escribe su nombre"
          />
        </Campo>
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
        <div role="status" aria-label="Cargando prospectos" className="space-y-3">
          {[0, 1, 2].map((fila) => (
            <div
              key={fila}
              className="h-48 animate-pulse rounded-2xl border border-slate-800 bg-slate-900/40"
            />
          ))}
        </div>
      ) : visibles.length ? (
        <ul className="space-y-3">
          {visibles.map((prospecto) => (
            <TarjetaProspecto
              key={prospecto.id}
              prospecto={prospecto}
              estados={estados}
              etiquetas={etiquetas}
              onGuardado={actualizarFila}
            />
          ))}
        </ul>
      ) : (
        <div className="rounded-2xl border border-dashed border-slate-700 px-4 py-12 text-center">
          <p className="text-sm text-slate-300">
            {prospectos.length
              ? 'No hay prospectos que coincidan con esos filtros.'
              : 'Todavía no hay prospectos para seguir.'}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Cada negocio guardado crea su prospecto automáticamente.
          </p>
        </div>
      )}
    </section>
  )
}
