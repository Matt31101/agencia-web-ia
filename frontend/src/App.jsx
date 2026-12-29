import { useEffect, useState } from 'react'
import { api } from './api'
import Buscador from './components/Buscador'
import Dashboard from './components/Dashboard'
import PanelClientes from './components/PanelClientes'
import ClickSpark from './components/reactbits/ClickSpark/ClickSpark'

const SELLOS = [
  'Datos de OpenStreetMap',
  'Fichas de clientes',
  'WhatsApp rápido',
  'Sin envíos automáticos',
]

export default function App() {
  const [conectado, setConectado] = useState(null) // null | true | false
  const [vista, setVista] = useState('panel')
  const [objetivoCliente, setObjetivoCliente] = useState(null)

  function abrirClientes(objetivo = {}) {
    setObjetivoCliente({ ...objetivo, ts: Date.now() })
    setVista('clientes')
  }

  function abrirFichaProspecto(prospectoId) {
    abrirClientes({ prospectoId })
  }

  function abrirFichaNegocio(negocio) {
    abrirClientes({ negocioId: negocio.id })
  }

  useEffect(() => {
    api
      .ping()
      .then(() => setConectado(true))
      .catch(() => setConectado(false))
  }, [])

  return (
    <ClickSpark
      sparkColor="#a5b4fc"
      sparkSize={7}
      sparkRadius={22}
      sparkCount={6}
      duration={420}
      shape="line"
      glow={0.35}
      randomness={0.3}
      className="min-h-screen"
    >
      <div className="relative min-h-screen overflow-x-hidden bg-slate-950 text-slate-100 antialiased">
        {/* Fondo decorativo: solo CSS, sin imágenes ni WebGL. */}
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-0 overflow-hidden"
        >
          <div className="absolute -top-40 left-1/2 h-[520px] w-[820px] -translate-x-1/2 rounded-full bg-indigo-600/20 blur-[120px]" />
          <div className="absolute -left-40 top-1/3 h-[420px] w-[420px] rounded-full bg-fuchsia-600/10 blur-[120px]" />
          <div className="absolute -right-40 bottom-0 h-[380px] w-[380px] rounded-full bg-sky-500/10 blur-[120px]" />
          <div className="absolute inset-0 opacity-20 [background-image:linear-gradient(to_right,rgba(148,163,184,0.12)_1px,transparent_1px),linear-gradient(to_bottom,rgba(148,163,184,0.12)_1px,transparent_1px)] [background-size:64px_64px] [mask-image:radial-gradient(ellipse_at_top,black,transparent_72%)]" />
        </div>

        <div className="relative mx-auto max-w-6xl px-5 py-10 sm:px-6 lg:py-14">
          <header className="mb-10">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="grid h-11 w-11 place-items-center rounded-2xl bg-gradient-to-br from-indigo-400 via-indigo-500 to-fuchsia-500 text-sm font-bold tracking-tight text-white shadow-lg shadow-indigo-950/60">
                  AW
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-[0.28em] text-indigo-300">
                    Agencia Web IA
                  </p>
                  <p className="text-xs text-slate-500">
                    Panel de datos y clientes
                  </p>
                </div>
              </div>

              <div
                role="status"
                aria-live="polite"
                className="flex items-center gap-2 rounded-full border border-slate-800 bg-slate-900/70 px-3.5 py-2 backdrop-blur"
              >
                <span className="relative flex h-2.5 w-2.5">
                  {conectado === true && (
                    <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-50" />
                  )}
                  <span
                    className={`relative inline-flex h-2.5 w-2.5 rounded-full ${
                      conectado === null
                        ? 'bg-slate-500'
                        : conectado
                          ? 'bg-emerald-400'
                          : 'bg-rose-500'
                    }`}
                  />
                </span>
                <span className="text-xs text-slate-400">
                  {conectado === null
                    ? 'Comprobando backend...'
                    : conectado
                      ? 'Backend conectado'
                      : 'Backend apagado'}
                </span>
              </div>
            </div>

            <div className="mt-10 max-w-3xl">
              <h1 className="text-balance text-4xl font-semibold leading-[1.05] tracking-tight sm:text-5xl">
                Tus negocios y clientes,{' '}
                <span className="bg-gradient-to-r from-indigo-300 via-sky-300 to-fuchsia-300 bg-clip-text text-transparent">
                  ordenados.
                </span>
              </h1>
              <p className="mt-4 max-w-2xl text-sm leading-relaxed text-slate-400 sm:text-base">
                Busca negocios reales, revisa su ficha con ubicación directa,
                controla cómo va el proceso y abrí WhatsApp con un clic. Cada
                mensaje lo revisás y lo enviás vos.
              </p>
            </div>

            <ul className="mt-6 flex flex-wrap gap-2 text-xs">
              {SELLOS.map((sello) => (
                <li
                  key={sello}
                  className="flex items-center gap-1.5 rounded-full border border-slate-800 bg-slate-900/50 px-3 py-1.5 text-slate-400 backdrop-blur"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400/80" />
                  {sello}
                </li>
              ))}
            </ul>
          </header>

          <nav
            aria-label="Secciones de la agencia"
            className="flex flex-wrap gap-2 border-b border-slate-800 pb-3"
          >
            {[
              { id: 'panel', texto: 'Panel' },
              { id: 'negocios', texto: 'Negocios' },
              { id: 'clientes', texto: 'Clientes' },
            ].map((seccion) => (
              <button
                key={seccion.id}
                type="button"
                aria-current={vista === seccion.id ? 'page' : undefined}
                onClick={() => setVista(seccion.id)}
                className={`rounded-lg px-4 py-2 text-sm font-medium transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400 ${
                  vista === seccion.id
                    ? 'bg-indigo-500 text-white'
                    : 'text-slate-400 hover:bg-slate-900 hover:text-slate-100'
                }`}
              >
                {seccion.texto}
              </button>
            ))}
          </nav>

          <main className="mt-6">
            {vista === 'panel' ? (
              <Dashboard
                onIrANegocios={() => setVista('negocios')}
                onIrAClientes={abrirClientes}
                onAbrirFicha={abrirFichaProspecto}
              />
            ) : vista === 'negocios' ? (
              <Buscador onAbrirFicha={abrirFichaNegocio} />
            ) : (
              <PanelClientes objetivo={objetivoCliente} />
            )}
          </main>

          <footer className="mt-12 flex flex-col gap-2 border-t border-slate-800/80 pt-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
            <p>
              Datos y mapas: OpenStreetMap © colaboradores · ODbL. Ubicaciones
              directas a coordenadas reales.
            </p>
            <p className="text-slate-600">
              WhatsApp se abre con tu mensaje listo: nada se envía solo.
            </p>
          </footer>
        </div>
      </div>
    </ClickSpark>
  )
}
