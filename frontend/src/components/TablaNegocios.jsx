import {
  categoriaVisible,
  correoVisible,
  direccionVisible,
  mensajeWhatsappInicial,
  sitioWebVisible,
  telefonoVisible,
  urlOpenStreetMap,
  urlWhatsapp,
} from '../utils/contacto'

const COLORES_POTENCIAL = {
  alto: 'bg-rose-500/15 text-rose-300 ring-rose-500/30',
  medio: 'bg-amber-500/15 text-amber-300 ring-amber-500/30',
  bajo: 'bg-slate-500/15 text-slate-300 ring-slate-500/30',
  desconocido: 'bg-slate-500/10 text-slate-400 ring-slate-600/30',
}

const ETIQUETAS_POTENCIAL = {
  alto: 'Potencial alto',
  medio: 'Potencial medio',
  bajo: 'Potencial bajo',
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
  const etiqueta = ETIQUETAS_POTENCIAL[valor] || valor || 'Sin evaluar'
  return (
    <Etiqueta
      className={COLORES_POTENCIAL[valor] ?? COLORES_POTENCIAL.desconocido}
    >
      {etiqueta}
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

function EnlaceWeb({ url }) {
  if (!url) return null
  const enlace = /^https?:\/\//i.test(url) ? url : `https://${url}`
  return (
    <a
      href={enlace}
      target="_blank"
      rel="noreferrer noopener"
      className="text-xs text-indigo-400 underline underline-offset-2 transition hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
    >
      Abrir sitio ↗
    </a>
  )
}

function EnlaceMapa({ negocio }) {
  const enlace = urlOpenStreetMap(negocio)
  if (!enlace) return null
  return (
    <a
      href={enlace}
      target="_blank"
      rel="noreferrer noopener"
      title="Abrir la ubicación exacta en OpenStreetMap"
      className="text-xs text-sky-400 underline underline-offset-2 transition hover:text-sky-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-400"
    >
      Ver ubicación ↗
    </a>
  )
}

function BotonWhatsapp({ negocio }) {
  const enlace = urlWhatsapp(negocio, mensajeWhatsappInicial(negocio))
  if (!enlace) return null
  return (
    <a
      href={enlace}
      target="_blank"
      rel="noreferrer noopener"
      aria-label={`Abrir WhatsApp con ${negocio.nombre}`}
      className="inline-flex items-center whitespace-nowrap rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-200 transition hover:bg-emerald-500/20 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300"
    >
      WhatsApp
    </a>
  )
}

function BotonFicha({ negocio, onAbrirFicha }) {
  return (
    <button
      type="button"
      onClick={() => onAbrirFicha?.(negocio)}
      aria-label={`Abrir ficha de ${negocio.nombre}`}
      className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-indigo-500/15 px-2.5 py-1.5 text-xs font-medium text-indigo-200 ring-1 ring-inset ring-indigo-500/30 transition hover:bg-indigo-500/25 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
    >
      Ver ficha
    </button>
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

export default function TablaNegocios({ negocios, cargando, onAbrirFicha }) {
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
        <table className="w-full min-w-[940px] text-left text-sm">
          <thead>
            <tr className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-500">
              <th className="py-3 pr-4 font-medium">Negocio</th>
              <th className="py-3 pr-4 font-medium">Ubicación</th>
              <th className="py-3 pr-4 font-medium">Contacto</th>
              <th className="py-3 pr-4 font-medium">Web</th>
              <th className="py-3 pr-4 font-medium">Horarios</th>
              <th className="py-3 font-medium">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {negocios.map((negocio) => {
              const web = sitioWebVisible(negocio)
              const correo = correoVisible(negocio)
              const horarios =
                negocio.horarios || negocio.horarios_google || ''
              return (
              <tr
                key={negocio.id}
                className="align-top transition hover:bg-slate-800/20"
              >
                <td className="py-3.5 pr-4">
                  <p className="font-medium text-slate-100">{negocio.nombre}</p>
                  <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                    <span className="text-xs text-slate-500">
                      {categoriaVisible(negocio) || 'Sin categoría'}
                    </span>
                    <BadgeFuente fuente={negocio.fuente} />
                    <BadgePotencial valor={negocio.potencial} />
                  </div>
                </td>
                <td className="py-3.5 pr-4 text-slate-300">
                  <p>{direccionVisible(negocio) || '—'}</p>
                  <p className="text-xs text-slate-500">
                    {[negocio.barrio, negocio.ciudad]
                      .filter(Boolean)
                      .join(', ')}
                  </p>
                  <div className="mt-1">
                    <EnlaceMapa negocio={negocio} />
                  </div>
                </td>
                <td className="py-3.5 pr-4 text-slate-300">
                  <p>{telefonoVisible(negocio) || '—'}</p>
                  <div className="mt-1 flex flex-col items-start gap-1">
                    <BotonWhatsapp negocio={negocio} />
                    {correo && (
                      <a
                        href={`mailto:${correo}`}
                        className="break-all text-xs text-slate-500 hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                      >
                        {correo}
                      </a>
                    )}
                  </div>
                </td>
                <td className="py-3.5 pr-4">
                  <div className="flex flex-col items-start gap-1.5">
                    <BadgeWeb web={web} />
                    <EnlaceWeb url={web} />
                  </div>
                </td>
                <td className="py-3.5 pr-4">
                  {horarios ? (
                    <p className="line-clamp-2 max-w-[190px] whitespace-pre-line text-xs text-slate-400">
                      {horarios}
                    </p>
                  ) : (
                    <span className="text-xs text-slate-600">—</span>
                  )}
                </td>
                <td className="py-3.5">
                  <BotonFicha negocio={negocio} onAbrirFicha={onAbrirFicha} />
                </td>
              </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Móvil y tablet: tarjetas */}
      <ul className="space-y-3 lg:hidden">
        {negocios.map((negocio) => {
          const telefono = telefonoVisible(negocio)
          const web = sitioWebVisible(negocio)
          const correo = correoVisible(negocio)
          const horarios = negocio.horarios || negocio.horarios_google || ''
          return (
          <li
            key={negocio.id}
            className="rounded-xl border border-slate-800 bg-slate-950/40 p-4 transition hover:border-slate-700"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="font-medium text-slate-100">{negocio.nombre}</p>
                <div className="mt-1 flex flex-wrap items-center gap-1.5">
                  <span className="text-xs text-slate-500">
                    {categoriaVisible(negocio) || 'Sin categoría'}
                  </span>
                  <BadgeFuente fuente={negocio.fuente} />
                </div>
              </div>
              <BadgePotencial valor={negocio.potencial} />
            </div>

            <p className="mt-3 text-sm text-slate-300">
              {direccionVisible(negocio) || '—'}
            </p>
            <div className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              <span>
                {[negocio.barrio, negocio.ciudad].filter(Boolean).join(', ')}
              </span>
              <EnlaceMapa negocio={negocio} />
            </div>

            {horarios && (
              <p className="mt-2 line-clamp-2 whitespace-pre-line text-xs text-slate-500">
                {horarios}
              </p>
            )}

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <BadgeWeb web={web} />
              {telefono && (
                <span className="text-xs text-slate-400">{telefono}</span>
              )}
              <BotonWhatsapp negocio={negocio} />
              {correo && (
                <a
                  href={`mailto:${correo}`}
                  className="break-all text-xs text-slate-400 hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
                >
                  {correo}
                </a>
              )}
              <EnlaceWeb url={web} />
            </div>

            <div className="mt-3 flex justify-end border-t border-slate-800/70 pt-3">
              <BotonFicha negocio={negocio} onAbrirFicha={onAbrirFicha} />
            </div>
          </li>
          )
        })}
      </ul>
    </>
  )
}
