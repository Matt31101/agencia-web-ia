const COLORES_POTENCIAL = {
  alto: 'bg-rose-500/15 text-rose-300 ring-rose-500/30',
  medio: 'bg-amber-500/15 text-amber-300 ring-amber-500/30',
  bajo: 'bg-slate-500/15 text-slate-300 ring-slate-500/30',
  desconocido: 'bg-slate-500/10 text-slate-400 ring-slate-600/30',
}

const ETIQUETAS_POTENCIAL = {
  alto: 'Alto',
  medio: 'Medio',
  bajo: 'Bajo',
  desconocido: 'Sin evaluar',
}

const FUENTES = {
  openstreetmap: {
    texto: 'OpenStreetMap',
    clase: 'bg-sky-500/10 text-sky-300 ring-sky-500/25',
  },
  ejemplo: {
    texto: 'Ejemplo',
    clase: 'bg-violet-500/10 text-violet-300 ring-violet-500/25',
  },
  simulacion: {
    texto: 'Simulación',
    clase: 'bg-amber-500/10 text-amber-300 ring-amber-500/25',
  },
  manual: {
    texto: 'Manual',
    clase: 'bg-slate-500/10 text-slate-300 ring-slate-600/30',
  },
}

function Etiqueta({ children, className }) {
  return (
    <span
      className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${className}`}
    >
      {children}
    </span>
  )
}

function BadgeWeb({ web }) {
  return web ? (
    <Etiqueta className="bg-emerald-500/15 text-emerald-300 ring-emerald-500/30">
      Con web
    </Etiqueta>
  ) : (
    <Etiqueta className="bg-rose-500/15 text-rose-300 ring-rose-500/30">
      Sin web
    </Etiqueta>
  )
}

function BadgePotencial({ valor }) {
  return (
    <Etiqueta
      className={COLORES_POTENCIAL[valor] ?? COLORES_POTENCIAL.desconocido}
    >
      {ETIQUETAS_POTENCIAL[valor] ?? valor}
    </Etiqueta>
  )
}

function BadgeFuente({ fuente }) {
  const datos = FUENTES[fuente] ?? {
    texto: fuente || 'Sin fuente',
    clase: 'bg-slate-500/10 text-slate-400 ring-slate-600/30',
  }

  return (
    <span
      className={`inline-flex items-center rounded px-1.5 py-0.5 text-[11px] font-medium ring-1 ring-inset ${datos.clase}`}
    >
      {datos.texto}
    </span>
  )
}

function PuntajeOportunidad({ valor }) {
  if (valor == null) {
    return (
      <span className="whitespace-nowrap text-xs text-slate-600">
        Sin analizar
      </span>
    )
  }

  const clase =
    valor >= 70
      ? 'bg-rose-500/15 text-rose-200 ring-rose-500/30'
      : valor >= 40
        ? 'bg-amber-500/15 text-amber-200 ring-amber-500/30'
        : 'bg-emerald-500/15 text-emerald-200 ring-emerald-500/30'

  return (
    <span
      className={`inline-flex items-baseline gap-1 rounded-lg px-2 py-1 text-xs font-semibold ring-1 ring-inset ${clase}`}
      title="Puntaje de oportunidad del último informe"
    >
      <span className="text-sm tabular-nums">{valor}</span>
      <span className="text-[10px] font-normal opacity-70">/100</span>
    </span>
  )
}

function BotonAnalisis({ negocio, onAnalizar }) {
  const tieneInforme = negocio.puntaje_oportunidad != null

  return (
    <button
      type="button"
      onClick={() => onAnalizar?.(negocio)}
      aria-label={
        tieneInforme
          ? `Ver el informe de ${negocio.nombre}`
          : `Analizar ${negocio.nombre} con IA`
      }
      className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg px-2.5 py-1.5 text-xs font-medium transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 ${
        tieneInforme
          ? 'border border-slate-700 text-slate-300 hover:border-slate-500 hover:text-white'
          : 'bg-indigo-500/15 text-indigo-200 ring-1 ring-inset ring-indigo-500/30 hover:bg-indigo-500/25'
      }`}
    >
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        className="h-3.5 w-3.5"
        aria-hidden="true"
      >
        <path
          d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4L12 3z"
          strokeLinejoin="round"
        />
      </svg>
      {tieneInforme ? 'Ver informe' : 'Analizar'}
    </button>
  )
}

function BotonPagina({ negocio, onPagina }) {
  const tienePagina = negocio.pagina_id != null

  return (
    <button
      type="button"
      onClick={() => onPagina?.(negocio)}
      aria-label={
        tienePagina
          ? `Ver la página de demostración de ${negocio.nombre}`
          : `Generar una página de demostración para ${negocio.nombre}`
      }
      className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg px-2.5 py-1.5 text-xs font-medium transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300 ${
        tienePagina
          ? 'border border-emerald-500/30 bg-emerald-500/10 text-emerald-200 hover:bg-emerald-500/20'
          : 'border border-cyan-500/30 bg-cyan-500/10 text-cyan-200 hover:bg-cyan-500/20'
      }`}
    >
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        className="h-3.5 w-3.5"
        aria-hidden="true"
      >
        <rect x="3" y="4" width="18" height="16" rx="2.5" />
        <path d="M3 9h18M7 6.5h.01M10 6.5h.01" strokeLinecap="round" />
      </svg>
      {tienePagina ? 'Ver demo' : 'Generar demo'}
    </button>
  )
}

function BotonPropuesta({ negocio, onPropuesta }) {
  const tienePropuesta = negocio.propuesta_id != null

  return (
    <button
      type="button"
      onClick={() => onPropuesta?.(negocio)}
      aria-label={
        tienePropuesta
          ? `Ver la propuesta comercial de ${negocio.nombre}`
          : `Generar una propuesta comercial para ${negocio.nombre}`
      }
      className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg px-2.5 py-1.5 text-xs font-medium transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-fuchsia-300 ${
        tienePropuesta
          ? 'border border-fuchsia-500/30 bg-fuchsia-500/10 text-fuchsia-200 hover:bg-fuchsia-500/20'
          : 'border border-violet-500/30 bg-violet-500/10 text-violet-200 hover:bg-violet-500/20'
      }`}
    >
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        className="h-3.5 w-3.5"
        aria-hidden="true"
      >
        <path
          d="M7 3h7l5 5v12a1 1 0 01-1 1H7a2 2 0 01-2-2V5a2 2 0 012-2z"
          strokeLinejoin="round"
        />
        <path d="M14 3v5h5M9 13h6M9 17h4" strokeLinecap="round" />
      </svg>
      {tienePropuesta ? 'Ver propuesta' : 'Generar propuesta'}
    </button>
  )
}

function EnlaceWeb({ url }) {
  if (!url) return null
  return (
    <a
      href={url}
      target="_blank"
      rel="noreferrer noopener"
      className="text-xs text-indigo-400 underline underline-offset-2 transition hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
    >
      Abrir sitio ↗
    </a>
  )
}

function Cargando() {
  return (
    <div className="space-y-3" role="status" aria-label="Cargando negocios">
      {[0, 1, 2].map((fila) => (
        <div
          key={fila}
          className="h-16 animate-pulse rounded-xl border border-slate-800/60 bg-slate-800/20"
        />
      ))}
    </div>
  )
}

export default function TablaNegocios({
  negocios,
  cargando,
  onAnalizar,
  onPagina,
  onPropuesta,
}) {
  if (cargando) return <Cargando />

  if (!negocios.length) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-700 px-4 py-12 text-center">
        <div className="mx-auto grid h-11 w-11 place-items-center rounded-full border border-slate-700 bg-slate-900 text-lg text-indigo-300">
          +
        </div>
        <p className="mt-3 text-sm text-slate-300">
          Todavía no hay negocios guardados.
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Usa el buscador de arriba para traer los primeros.
        </p>
      </div>
    )
  }

  return (
    <>
      {/* Escritorio: tabla (desde 1024 px, para que la tablet use tarjetas) */}
      <div className="hidden overflow-x-auto lg:block">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-500">
              <th className="py-3 pr-4 font-medium">Negocio</th>
              <th className="py-3 pr-4 font-medium">Ubicación</th>
              <th className="py-3 pr-4 font-medium">Contacto</th>
              <th className="py-3 pr-4 font-medium">Web</th>
              <th className="py-3 pr-4 font-medium">Potencial</th>
              <th className="py-3 font-medium">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {negocios.map((negocio) => (
              <tr
                key={negocio.id}
                className="align-top transition hover:bg-slate-800/20"
              >
                <td className="py-3.5 pr-4">
                  <p className="font-medium text-slate-100">{negocio.nombre}</p>
                  <div className="mt-1 flex flex-wrap items-center gap-1.5">
                    <span className="text-xs text-slate-500">
                      {negocio.categoria || 'Sin categoría'}
                    </span>
                    <BadgeFuente fuente={negocio.fuente} />
                  </div>
                </td>
                <td className="py-3.5 pr-4 text-slate-300">
                  <p>{negocio.direccion || '—'}</p>
                  <p className="text-xs text-slate-500">
                    {[negocio.barrio, negocio.ciudad].filter(Boolean).join(', ')}
                  </p>
                </td>
                <td className="py-3.5 pr-4 text-slate-300">
                  <p>{negocio.telefono || '—'}</p>
                  {negocio.correo && (
                    <a
                      href={`mailto:${negocio.correo}`}
                      className="mt-1 block break-all text-xs text-slate-500 hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                    >
                      {negocio.correo}
                    </a>
                  )}
                </td>
                <td className="py-3.5 pr-4">
                  <div className="flex flex-col items-start gap-1.5">
                    <BadgeWeb web={negocio.sitio_web} />
                    <EnlaceWeb url={negocio.sitio_web} />
                  </div>
                </td>
                <td className="py-3.5 pr-4">
                  <BadgePotencial valor={negocio.potencial} />
                </td>
                <td className="py-3.5">
                  <div className="flex flex-col items-start gap-2">
                    <div className="flex items-center gap-2">
                      <PuntajeOportunidad valor={negocio.puntaje_oportunidad} />
                      <BotonAnalisis negocio={negocio} onAnalizar={onAnalizar} />
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <BotonPagina negocio={negocio} onPagina={onPagina} />
                      <BotonPropuesta
                        negocio={negocio}
                        onPropuesta={onPropuesta}
                      />
                    </div>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Móvil y tablet: tarjetas */}
      <ul className="space-y-3 lg:hidden">
        {negocios.map((negocio) => (
          <li
            key={negocio.id}
            className="rounded-xl border border-slate-800 bg-slate-950/40 p-4 transition hover:border-slate-700"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="font-medium text-slate-100">{negocio.nombre}</p>
                <div className="mt-1 flex flex-wrap items-center gap-1.5">
                  <span className="text-xs text-slate-500">
                    {negocio.categoria || 'Sin categoría'}
                  </span>
                  <BadgeFuente fuente={negocio.fuente} />
                </div>
              </div>
              <BadgePotencial valor={negocio.potencial} />
            </div>

            <p className="mt-3 text-sm text-slate-300">
              {negocio.direccion || '—'}
            </p>
            <p className="text-xs text-slate-500">
              {[negocio.barrio, negocio.ciudad].filter(Boolean).join(', ')}
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <BadgeWeb web={negocio.sitio_web} />
              {negocio.telefono && (
                <span className="text-xs text-slate-400">
                  {negocio.telefono}
                </span>
              )}
              {negocio.correo && (
                <a
                  href={`mailto:${negocio.correo}`}
                  className="break-all text-xs text-slate-400 hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  {negocio.correo}
                </a>
              )}
              <EnlaceWeb url={negocio.sitio_web} />
            </div>

            <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/70 pt-3">
              <div className="flex items-center gap-2">
                <PuntajeOportunidad valor={negocio.puntaje_oportunidad} />
              </div>
              <div className="flex flex-wrap items-center justify-end gap-2">
                <BotonAnalisis negocio={negocio} onAnalizar={onAnalizar} />
                <BotonPagina negocio={negocio} onPagina={onPagina} />
                <BotonPropuesta
                  negocio={negocio}
                  onPropuesta={onPropuesta}
                />
              </div>
            </div>
          </li>
        ))}
      </ul>
    </>
  )
}
