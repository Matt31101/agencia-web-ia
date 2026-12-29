import { useEffect, useState } from 'react'
import { api, API_URL } from '../api'
import {
  correoVisible,
  sitioWebVisible,
  telefonoVisible,
} from '../utils/contacto'
import StarBorder from './reactbits/StarBorder/StarBorder'
import TablaNegocios from './TablaNegocios'
import TarjetaSpotlight from './TarjetaSpotlight'

const RADIOS = [
  { valor: 0.5, texto: '500 m' },
  { valor: 1, texto: '1 km' },
  { valor: 1.5, texto: '1,5 km' },
  { valor: 3, texto: '3 km' },
  { valor: 5, texto: '5 km' },
]

const CANTIDADES = [10, 20, 30, 50]

const FORMULARIO_INICIAL = {
  ciudad: 'Montevideo',
  barrio: 'Pocitos',
  categoria: 'Restaurante',
  radio_km: 1,
  cantidad: 20,
}

function Campo({ etiqueta, children }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-medium uppercase tracking-wider text-slate-400">
        {etiqueta}
      </span>
      {children}
    </label>
  )
}

const CLASE_INPUT =
  'w-full rounded-xl border border-slate-700/80 bg-slate-950/80 px-3.5 py-2.5 text-sm text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/20'

export default function Buscador({ onAbrirFicha }) {
  const [categorias, setCategorias] = useState([])
  const [formulario, setFormulario] = useState(FORMULARIO_INICIAL)
  const [buscando, setBuscando] = useState(false)
  const [resultado, setResultado] = useState(null)
  const [error, setError] = useState('')
  const [negocios, setNegocios] = useState([])
  const [cargandoLista, setCargandoLista] = useState(true)

  async function cargarNegocios() {
    setCargandoLista(true)
    try {
      setNegocios(await api.negocios())
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setCargandoLista(false)
    }
  }

  useEffect(() => {
    api
      .categorias()
      .then((datos) => setCategorias(datos.categorias))
      .catch((fallo) => setError(fallo.message))
    cargarNegocios()
  }, [])

  function cambiar(campo, valor) {
    setFormulario((anterior) => ({ ...anterior, [campo]: valor }))
  }

  async function enviar(evento) {
    evento.preventDefault()
    setBuscando(true)
    setError('')
    setResultado(null)

    try {
      const datos = await api.buscar({
        ...formulario,
        simular: false,
        radio_km: Number(formulario.radio_km),
        cantidad: Number(formulario.cantidad),
      })
      setResultado(datos)
      await cargarNegocios()
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setBuscando(false)
    }
  }

  const sinWeb = negocios.filter(
    (negocio) => !sitioWebVisible(negocio),
  ).length
  const conWeb = negocios.length - sinWeb
  const conTelefono = negocios.filter((negocio) =>
    Boolean(telefonoVisible(negocio)),
  ).length
  const conCorreo = negocios.filter((negocio) =>
    Boolean(correoVisible(negocio)),
  ).length
  const conHorarios = negocios.filter(
    (negocio) => negocio.horarios || negocio.horarios_google,
  ).length

  const estadisticas = [
    { etiqueta: 'En tu base', valor: negocios.length, tono: 'text-slate-100' },
    { etiqueta: 'Sin web', valor: sinWeb, tono: 'text-rose-300' },
    { etiqueta: 'Con web', valor: conWeb, tono: 'text-emerald-300' },
    {
      etiqueta: 'Con teléfono',
      valor: conTelefono,
      tono: 'text-sky-300',
    },
    { etiqueta: 'Con correo', valor: conCorreo, tono: 'text-indigo-300' },
    {
      etiqueta: 'Con horarios',
      valor: conHorarios,
      tono: 'text-violet-300',
    },
  ]

  return (
    <div className="space-y-8">
      {/* ---------- Resumen rápido ---------- */}
      <section
        aria-label="Resumen de tu base de negocios"
        className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6"
      >
        {estadisticas.map((dato) => (
          <div
            key={dato.etiqueta}
            className="rounded-2xl border border-slate-800 bg-slate-900/45 px-4 py-3.5 backdrop-blur transition hover:border-slate-700"
          >
            <p className="text-xs text-slate-500">{dato.etiqueta}</p>
            <p
              className={`mt-1 text-2xl font-semibold tabular-nums ${dato.tono}`}
            >
              {dato.valor}
            </p>
          </div>
        ))}
      </section>

      <p className="-mt-5 text-xs text-slate-500">
        Solo se muestran negocios reales. Los datos de prueba
        (ejemplo/simulación) quedan ocultos; se conservan en la base y en el
        Excel.
      </p>

      {/* ---------- Formulario ---------- */}
      <TarjetaSpotlight>
        <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-slate-100">
              Buscar negocios
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Datos reales y gratuitos de OpenStreetMap. Se guardan solos en tu
              base.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs text-emerald-200">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-300" />
            OpenStreetMap
          </span>
        </div>

        <form
          onSubmit={enviar}
          className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
        >
          <Campo etiqueta="Ciudad">
            <input
              className={CLASE_INPUT}
              value={formulario.ciudad}
              onChange={(e) => cambiar('ciudad', e.target.value)}
              required
              maxLength={120}
            />
          </Campo>

          <Campo etiqueta="Barrio (opcional)">
            <input
              className={CLASE_INPUT}
              value={formulario.barrio}
              onChange={(e) => cambiar('barrio', e.target.value)}
              maxLength={120}
              placeholder="Pocitos, Centro, Malvín..."
            />
          </Campo>

          <Campo etiqueta="Categoría">
            <select
              className={CLASE_INPUT}
              value={formulario.categoria}
              onChange={(e) => cambiar('categoria', e.target.value)}
            >
              {categorias.map((categoria) => (
                <option key={categoria} value={categoria}>
                  {categoria}
                </option>
              ))}
            </select>
          </Campo>

          <Campo etiqueta="Radio">
            <select
              className={CLASE_INPUT}
              value={formulario.radio_km}
              onChange={(e) => cambiar('radio_km', e.target.value)}
            >
              {RADIOS.map((radio) => (
                <option key={radio.valor} value={radio.valor}>
                  {radio.texto}
                </option>
              ))}
            </select>
          </Campo>

          <Campo etiqueta="Cantidad máxima">
            <select
              className={CLASE_INPUT}
              value={formulario.cantidad}
              onChange={(e) => cambiar('cantidad', e.target.value)}
            >
              {CANTIDADES.map((cantidad) => (
                <option key={cantidad} value={cantidad}>
                  {cantidad} negocios
                </option>
              ))}
            </select>
          </Campo>

          <div className="flex flex-col justify-end">
            <StarBorder
              type="submit"
              disabled={buscando}
              backgroundColor="linear-gradient(135deg, #6366f1, #8b5cf6)"
              textColor="#ffffff"
              color="#ddd6fe"
              borderColor="rgba(226, 232, 240, 0.24)"
              radius={10}
              thickness={1}
              duration={5}
              trailLength={0.18}
              glow={0.35}
              hover="brighten"
              className="w-full text-sm font-semibold"
            >
              {buscando ? 'Buscando...' : 'Buscar y guardar'}
            </StarBorder>
          </div>
        </form>

        {buscando && (
          <p className="mt-4 text-xs text-slate-500" role="status">
            Consultando OpenStreetMap. La primera búsqueda puede tardar hasta un
            minuto si el servidor está ocupado.
          </p>
        )}

        {error && (
          <div
            role="alert"
            className="mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
          >
            {error}
          </div>
        )}

        {resultado && (
          <div
            aria-live="polite"
            className="mt-5 overflow-hidden rounded-2xl border border-slate-800/80 bg-slate-950/50"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 px-4 py-3">
              <p className="flex items-center gap-2 text-sm text-slate-300">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                Guardado en tu base
              </p>
              <p className="max-w-[60%] truncate text-xs text-slate-500">
                {resultado.centro.etiqueta.split(',').slice(0, 2).join(',')}
              </p>
            </div>

            <div className="grid grid-cols-3 divide-x divide-slate-800/80">
              <div className="px-4 py-3.5">
                <p className="text-xs text-slate-500">Encontrados</p>
                <p className="mt-0.5 text-2xl font-semibold tabular-nums text-slate-100">
                  {resultado.encontrados}
                </p>
              </div>
              <div className="px-4 py-3.5">
                <p className="text-xs text-slate-500">Nuevos</p>
                <p className="mt-0.5 text-2xl font-semibold tabular-nums text-emerald-300">
                  {resultado.nuevos}
                </p>
              </div>
              <div className="px-4 py-3.5">
                <p className="text-xs text-slate-500">Ya existían</p>
                <p className="mt-0.5 text-2xl font-semibold tabular-nums text-amber-300">
                  {resultado.duplicados}
                </p>
              </div>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 border-t border-slate-800/80 px-4 py-2.5 text-xs text-slate-400">
              <span>
                {resultado.actualizados > 0
                  ? `Datos completados en ${resultado.actualizados} negocio${
                      resultado.actualizados === 1 ? '' : 's'
                    } que ya existía${resultado.actualizados === 1 ? '' : 'n'}.`
                  : 'Sin datos nuevos para completar en existentes.'}
              </span>
              <span
                className={
                  resultado.excel_actualizado
                    ? 'text-emerald-300'
                    : 'text-amber-300'
                }
              >
                {resultado.excel_actualizado
                  ? 'Excel actualizado automáticamente'
                  : 'No se pudo actualizar el Excel (¿está abierto?)'}
              </span>
            </div>
          </div>
        )}
      </TarjetaSpotlight>

      {/* ---------- Negocios guardados ---------- */}
      <TarjetaSpotlight>
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-slate-100">
              Negocios en tu base
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              {negocios.length} guardado{negocios.length === 1 ? '' : 's'}
              {sinWeb > 0 && (
                <span className="text-slate-500"> · {sinWeb} sin web</span>
              )}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Abrí una ficha para ver todos sus datos, el proceso y el botón de
              WhatsApp.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <a
              href={`${API_URL}/api/negocios/exportar.xlsx`}
              className="rounded-lg border border-indigo-500/40 bg-indigo-500/10 px-3 py-1.5 text-xs font-medium text-indigo-200 transition hover:border-indigo-400 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
            >
              Exportar Excel
            </a>
            <button
              type="button"
              onClick={cargarNegocios}
              className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-500 hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-400"
            >
              Actualizar
            </button>
          </div>
        </div>

        <div aria-busy={cargandoLista}>
          <TablaNegocios
            negocios={negocios}
            cargando={cargandoLista}
            onAbrirFicha={onAbrirFicha}
          />
        </div>
      </TarjetaSpotlight>
    </div>
  )
}
