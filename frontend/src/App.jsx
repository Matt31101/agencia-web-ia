import { useEffect, useState } from 'react'

// Dirección del backend. Si algún día lo publicas en internet, cambia esta línea.
const API_URL = 'http://127.0.0.1:8000'

// Estados posibles de la conexión.
const ESTADOS = {
  cargando: { texto: 'Comprobando...', color: 'bg-amber-400', textoColor: 'text-amber-300' },
  ok: { texto: 'Backend conectado', color: 'bg-emerald-400', textoColor: 'text-emerald-300' },
  error: { texto: 'Sin conexión', color: 'bg-rose-500', textoColor: 'text-rose-300' },
}

export default function App() {
  const [estado, setEstado] = useState('cargando')
  const [respuesta, setRespuesta] = useState(null)

  async function probarConexion() {
    setEstado('cargando')
    setRespuesta(null)
    try {
      const res = await fetch(`${API_URL}/api/ping`)
      if (!res.ok) throw new Error(`El servidor respondió con código ${res.status}`)
      const datos = await res.json()
      setRespuesta(datos)
      setEstado('ok')
    } catch (error) {
      setRespuesta({
        error: error.message,
        ayuda: '¿Está arrancado el backend? Ejecuta: uvicorn app.main:app --reload',
      })
      setEstado('error')
    }
  }

  // Comprobamos la conexión automáticamente al abrir la página.
  useEffect(() => {
    probarConexion()
  }, [])

  const visual = ESTADOS[estado]

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 antialiased">
      <div className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center px-6 py-16">
        <p className="mb-3 text-xs font-semibold uppercase tracking-[0.22em] text-indigo-400">
          Etapa 2 · Estructura del proyecto
        </p>

        <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
          Agencia Web IA
        </h1>
        <p className="mt-3 max-w-lg text-sm leading-relaxed text-slate-400">
          Panel de control de la agencia. Por ahora solo comprobamos que el
          frontend (React) y el backend (FastAPI) se comunican correctamente.
        </p>

        <section className="mt-8 rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <span
                className={`h-2.5 w-2.5 rounded-full ${visual.color} ${
                  estado === 'cargando' ? 'animate-pulse' : ''
                }`}
              />
              <span className={`text-sm font-medium ${visual.textoColor}`}>
                {visual.texto}
              </span>
            </div>

            <button
              onClick={probarConexion}
              disabled={estado === 'cargando'}
              className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-400 disabled:cursor-not-allowed disabled:opacity-50"
            >
              Probar conexión
            </button>
          </div>

          <pre className="mt-5 overflow-x-auto rounded-xl bg-slate-950 p-4 text-xs leading-relaxed text-slate-300 ring-1 ring-inset ring-slate-800">
            {respuesta
              ? JSON.stringify(respuesta, null, 2)
              : 'Esperando respuesta del backend...'}
          </pre>
        </section>

        <p className="mt-6 text-xs text-slate-500">
          Backend esperado en{' '}
          <code className="rounded bg-slate-900 px-1.5 py-0.5 text-slate-400">
            {API_URL}
          </code>{' '}
          · Documentación:{' '}
          <a
            href={`${API_URL}/docs`}
            target="_blank"
            rel="noreferrer"
            className="text-indigo-400 underline underline-offset-2 hover:text-indigo-300"
          >
            /docs
          </a>
        </p>
      </div>
    </main>
  )
}
