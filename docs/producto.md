# Producto — Agencia Web IA

Reglas propias de esta aplicación. **Leer antes de tocar código.** Si algo de
aquí choca con `AGENTS.md` o con una spec, manda este documento en todo lo que
sea negocio, datos o uso del sistema.

## 1. Qué es y para quién

Plataforma que se ejecuta **en la computadora del dueño** y lo ayuda a llevar una
agencia web asistida por IA **orientada a datos y clientes**:

1. Buscar negocios por ubicación y categoría.
2. Recopilar información pública y autorizada.
3. Guardarlos en una base de datos.
4. Consultar fichas de clientes con toda la información del negocio y un acceso
   directo a su ubicación real en OpenStreetMap.
5. Gestionar cómo va el proceso comercial de cada ficha y sus seguimientos.
6. Abrir WhatsApp con un mensaje listo para revisar y enviar manualmente.
7. Registrar el historial de contactos (fecha, canal, resultado y nota).
8. Exportar los negocios a Excel.

Objetivo: reducir al mínimo el trabajo manual. El usuario es una sola persona y
es principiante en programación. La prioridad es **gratis o de bajo costo** y
**sin GPU dedicada**.

> **Cambio de alcance (diciembre 2026):** el análisis con IA, el generador de
> páginas web de demostración y las propuestas comerciales se retiraron de la
> interfaz para dejar una aplicación **solo de datos, fichas y contacto**. Los
> datos y endpoints históricos se conservan sin borrar, pero no forman parte del
> flujo visible.

## 2. Módulos y requisitos

### A. Buscador de negocios

- El usuario elige: ciudad, barrio, categoría comercial, radio y cantidad.
- Debe usar **APIs oficiales o fuentes autorizadas**.
- **Prohibido** hacer scraping que incumpla las condiciones de Google Maps o de
  otras plataformas.
- Fuente elegida: **OpenStreetMap** (Nominatim para ubicar + Overpass para
  comercios). Es gratuita, legal y no requiere tarjeta.
- Google Places queda como **conector opcional futuro**; no se implementa sin
  decisión y clave del usuario.
- La aplicación trabaja **solo con datos reales**: la base actual tiene 91
  negocios de OpenStreetMap (todos con coordenadas reales). Los negocios
  `ejemplo` y `simulacion` generados se eliminaron de la base, junto con las
  páginas demo, los análisis y las propuestas históricas. El backend conserva
  el parámetro `simular=true` y el endpoint de ejemplos solo para pruebas
  técnicas; la interfaz no los ofrece ni los muestra.
- Si OpenStreetMap no responde, se devuelve un error claro y se ofrece
  reintentar. Nunca se inventan datos reales.

### B. Base de datos

Campos obligatorios por negocio: nombre, categoría, dirección, teléfono
público, página web, ubicación (latitud y longitud), horarios, fuente de
información, estado de análisis (histórico), potencial comercial y fecha de
recopilación. También se guardan correo y notas cuando existen.

- **Evitar duplicados**: se rechaza un negocio si coincide la clave
  nombre + dirección (normalizados, sin tildes ni mayúsculas), el teléfono
  normalizado o el identificador de la fuente (`fuente` + `fuente_id`).
- Cada negocio genera **automáticamente un prospecto** en estado `nuevo`.
- Cada prospecto puede tener un **historial de comunicaciones** (tabla
  `comunicaciones`, ver §D).
- SQLite ahora; posibilidad de migrar a PostgreSQL sin rehacer la lógica.

### C. Panel de clientes y Google Maps

- Apartado **Clientes** con resumen (fichas totales, con teléfono, en proceso,
  clientes y seguimientos atrasados), búsqueda por texto y filtros por estado
  del proceso y por «solo con teléfono».
- Cada ficha y cada tarjeta del panel de clientes muestra toda la información
  del negocio: nombre, categoría, dirección, barrio y ciudad, teléfono, correo,
  sitio web, horarios, coordenadas, fuente, potencial y notas. Si un dato no
  existe en las fuentes se indica «Sin dato»; no se inventa.
- La ficha incluye un **mapa incrustado de OpenStreetMap** y un botón **Abrir
  ubicación en OpenStreetMap** que lleva directamente a las coordenadas reales
  del negocio (`mlat`/`mlon`). Si no hubiera coordenadas, usa una búsqueda por
  nombre y dirección. Google Maps se retiró de la interfaz porque no aportaba
  datos útiles sin clave; no se raspa ninguna plataforma.
- La ficha permite **editar los datos del negocio** (nombre, categoría,
  teléfono, correo, dirección, barrio, ciudad, sitio web, horarios, latitud,
  longitud y notas) con `PATCH /api/negocios/{id}`. Sirve para completar a mano
  lo que falte, incluido el correo.
- **Modo gratis (recomendado) con TomTom + Geoapify:** el botón **Actualizar
  datos gratis** usa dos APIs oficiales con plan gratuito sin tarjeta:
  - **TomTom Places Search API** (`TOMTOM_API_KEY`): 5.000 fichas/mes gratis;
    aporta teléfono, sitio web, horarios, dirección, coordenadas y categorías.
  - **Geoapify** (`GEOAPIFY_API_KEY`): 3.000 créditos/día gratis (basado en
    OpenStreetMap); aporta teléfono, **correo electrónico**, sitio web,
    horarios, dirección, coordenadas y categorías. Exige atribución
    («Powered by Geoapify» y OpenStreetMap).
  Si están las dos claves, TomTom aporta los datos principales y Geoapify
  completa lo que falte y el correo. Si falla una, se guarda lo de la otra y se
  muestra un aviso. Ninguno de los dos entrega estrellas, reseñas ni fotos.
- El conector de Google Places y el botón **Actualizar desde Google Maps** se
  retiraron de la interfaz. Los endpoints históricos de Google quedan en el
  backend solo por compatibilidad y no se usan desde la app.
- El proveedor que llenó los datos externos se guarda en `proveedor_datos`
  (`tomtom`, `geoapify` o `tomtom_geoapify`) y el correo externo en
  `correo_google`; la ficha muestra de dónde vino cada dato y la atribución de
  OpenStreetMap/Geoapify cuando corresponde. Los nombres internos de columnas
  `*_google` se conservan por compatibilidad aunque ahora las llenan TomTom y
  Geoapify.
- Si el negocio tiene página web se abre en otra pestaña; si tiene teléfono se
  puede llamar o abrir WhatsApp (también usa el teléfono de Google si el base
  está vacío); si tiene correo se puede escribir.
- Los datos mostrados son los propios de la base (OpenStreetMap, carga manual,
  simulación marcada o Google Places oficial); no se completan con datos
  inventados.
- **Campos extra del local:** Instagram, Facebook, otras redes sociales, WhatsApp
  web, tipo de cocina, medios de pago, accesibilidad, servicios y etiquetas
  propias. Se completan al buscar en OpenStreetMap (etiquetas públicas del
  comercio), al auditar la web pública o a mano desde «Editar datos», y se
  guardan en columnas propias (`instagram`, `facebook`, `redes_extra`,
  `whatsapp_web`, `tipo_cocina`, `medios_pago`, `accesibilidad`, `servicios`,
  `etiquetas`).
- **Auditoría técnica de la web (gratis):** `POST /api/negocios/{id}/auditar-web`
  descarga solo el HTML inicial de la web oficial (máximo 800 KB, sin ejecutar
  JavaScript) y guarda en la ficha si usa HTTPS, si se adapta a celulares, el
  tiempo de carga, título, descripción, año visible de copyright, formulario,
  plataforma detectada, un puntaje de 0 a 100, observaciones y enlaces útiles
  (reservas, delivery, menú, tienda). También completa redes sociales, WhatsApp
  web, correo y teléfono si faltaban. No raspa Google Maps, Instagram ni
  Facebook; el resultado se guarda en `web_estado` (`ok`, `error` o `sin_web`),
  `web_auditoria_json` y `web_revisada_en`.
- **Competencia y zona (gratis, OpenStreetMap):**
  `POST /api/negocios/{id}/analizar-zona` consulta Overpass para la categoría del
  local y cuenta competidores a 300 m, 500 m y 1 km, guarda los cinco más
  cercanos con su distancia y calcula la distancia al centro de la ciudad cuando
  se reconoce (Montevideo o Buenos Aires). Requiere coordenadas; si faltan
  devuelve un error claro. Se guarda en `competencia_json` y
  `competencia_actualizada_en`.
- **Filtros y actualización masiva:** Clientes permite filtrar por estado del
  proceso, «solo con teléfono» y por datos faltantes o calidad (sin
  teléfono/WhatsApp, sin web, sin correo, sin redes, web con error, web sin
  auditar, web mejorable con menos de 70 o sin análisis de zona). La sección
  «Actualización masiva» permite auditar webs, analizar competencia o ambas sobre
  las fichas visibles o todas, de a una, con barra de progreso, resumen y botón
  Detener; entre consultas a Overpass espera ~1 segundo para respetar el
  servicio.
- Los endpoints `GET /api/negocios` aceptan además `sin_telefono`, `sin_correo`,
  `sin_redes`, `web_estado` y `sin_zona` como filtros opcionales.

### D. Proceso comercial y contacto por WhatsApp

Estados del proceso, en este orden:

`nuevo` → `contactado` → `interesado` → `cliente` → `rechazado`

Los estados históricos `analizado` y `propuesta_generada` se retiraron de la
interfaz; los prospectos que quedaban en esos estados se pasaron a `nuevo`.

- En cada ficha se puede cambiar el estado, el próximo contacto, el presupuesto
  propuesto en USD, el ingreso cobrado en USD y las notas del seguimiento.
- **Contacto rápido por WhatsApp**: botón que abre `wa.me` con el número
  internacional del negocio y un mensaje editable ya escrito. El usuario revisa
  y envía manualmente; la app **nunca envía mensajes sola**.
- El número para WhatsApp se calcula desde el teléfono guardado: se usa el
  primer número si hay varios, se respeta el prefijo internacional (598
  Uruguay o 54 Argentina) y si es local se agrega el prefijo del país
  configurado con `PAIS`.
- **Historial de comunicaciones**: cada registro guarda fecha, canal, resultado
  y nota. Canales: `whatsapp`, `llamada`, `correo`, `reunion`, `presencial`,
  `otro`. Resultados: `sin_respuesta`, `respondio`, `interesado`,
  `reunion_agendada`, `cliente_cerrado`, `no_interesado`, `otro`.
- Al registrar un contacto se puede indicar un `estado_nuevo` para actualizar el
  proceso en la misma operación. Los registros se pueden eliminar del historial.
- Borrar un negocio borra en cascada su prospecto, su historial y sus datos
  históricos.

### E. Panel de control

Muestra: negocios reales en la base, con página web, sin página web, con
teléfono, potencial medio o alto, clientes, contactos registrados e ingresos
cobrados en USD. Los negocios de prueba (`ejemplo` y `simulacion`) no cuentan en
estas métricas ni en la distribución por estado, agenda o últimos contactos.
También muestra la distribución de fichas por estado del proceso, los
seguimientos vencidos / de hoy / de los próximos 7 días y los últimos 5
contactos registrados. Los avisos de seguimiento solo organizan el trabajo: no
cambian el estado, no reprograman fechas y no contactan al negocio.

La API acepta `incluir_prueba=false` en `/api/negocios` y `/api/prospectos`
para excluir los datos de prueba (la interfaz lo usa siempre). Por defecto la
API los incluye para no romper compatibilidad y pruebas históricas.

### F. Seguimiento y exportación

- La agenda de seguimientos señala automáticamente vencidos, de hoy y de los
  próximos 7 días. Cada aviso abre la ficha correspondiente.
- La exportación a Excel (`GET /api/negocios/exportar.xlsx`) mantiene tres
  hojas: Negocios reales, Datos de prueba y Resumen. Incluye los campos extra,
  el estado y puntaje de la auditoría web (HTTPS, responsive, título) y los
  competidores a 300 m, 500 m y 1 km con la distancia al centro.
- Los ingresos registrados representan dinero realmente cobrado y se guardan
  aparte del presupuesto propuesto; ambos importes se expresan en USD.

## 3. Datos y convenciones reales del sistema

- **Estados de análisis (histórico):** `pendiente`, `analizado`, `error`.
- **Potencial comercial:** `desconocido`, `bajo`, `medio`, `alto`.
- **Fuentes registradas:** `manual`, `ejemplo`, `openstreetmap`, `simulacion`.
- Los datos con `fuente` `ejemplo` o `simulacion` no deben usarse en producción:
  la interfaz los oculta y la base actual ya no tiene ninguno.
- **Heurística de potencial (histórica):** negocio sin web → potencial `alto`;
  con web → `desconocido` hasta el análisis de IA.
- **Tablas históricas conservadas:** `analisis` (informes de IA), `paginas`
  (páginas demo) y `propuestas` (propuestas comerciales). No se borran datos.
- La búsqueda ignora tildes, mayúsculas y el orden de las palabras.
- Los teléfonos se comparan solo por dígitos, quitando el prefijo internacional
  (598 de Uruguay o 54 de Argentina) y el 0 inicial.
- Los datos de ejemplo (`fuente = "ejemplo"`) usan teléfonos con bloque 555 de
  ficción, que no pertenecen a negocios reales.
- El país de las búsquedas y del prefijo de WhatsApp se configura con `PAIS` en
  `backend/.env` (por defecto `Uruguay`).
- Las claves activas se configuran en `backend/.env`: `TOMTOM_API_KEY` y
  `GEOAPIFY_API_KEY` (gratis, sin tarjeta). `GOOGLE_PLACES_API_KEY` queda como
  variable histórica sin uso en la interfaz. Los campos externos `*_google` de
  `negocios` quedan vacíos si no se sincronizó. Los límites gratuitos pueden
  cambiar según cada proveedor.

## 4. Límites legales y éticos (no negociables)

- Solo información pública y autorizada; nada de scraping prohibido.
- Respetar privacidad, protección de datos y normas de comunicaciones
  comerciales.
- Ningún mensaje se envía solo: WhatsApp se abre con el texto listo y siempre
  pasa por revisión y envío humano.
- No se publica ninguna web de un negocio sin su permiso.
- Los mapas y enlaces de ubicación usan OpenStreetMap (© colaboradores, ODbL)
  directamente sobre las coordenadas reales; prohibido raspar Google Maps u
  otras plataformas.
- La auditoría web solo lee el HTML público inicial de la web oficial del
  negocio (sin login, sin ejecutar JavaScript) y la competencia usa la API
  Overpass de OpenStreetMap respetando pausas entre consultas; nada de scraping
  de Google Maps, Instagram o Facebook.
- TomTom y Geoapify se usan solo mediante sus APIs oficiales con clave; si se
  usa el plan gratuito de Geoapify se muestra su atribución y la de
  OpenStreetMap.

## 5. Restricciones técnicas del producto

- Debe funcionar sin GPU dedicada y sin servicios de pago obligatorios.
- Docker **no** se usa; PostgreSQL **no** se usa todavía.
- La IA se consume por API en la nube (no modelos locales); hoy no es necesaria
  para el flujo visible.
- La base y los archivos generados viven en la carpeta `datos/` y no se
  versionan.
- El sistema debe poder crecer por etapas sin rehacer lo anterior.
