# MEMORY.md

_Actualizado: 2026-12-29 (4). Reemplazar lo obsoleto; nunca datos sensibles._

## Estado actual
- **Datos extra, auditoría web y competencia sin Google (29-12-2026):**
  implementado lo pedido por el usuario (sin Google). Backend: columnas nuevas
  en `negocios` con migración suave (`instagram`, `facebook`, `redes_extra`,
  `whatsapp_web`, `tipo_cocina`, `medios_pago`, `accesibilidad`, `servicios`,
  `etiquetas`, `web_estado`, `web_auditoria_json`, `web_revisada_en`,
  `competencia_json`, `competencia_actualizada_en`). `services/auditoria_local.py`
  audita la web oficial (solo HTML inicial, máx. 800 KB, sin JS) con puntaje,
  HTTPS, responsive, velocidad, título/descripción, copyright, formulario,
  plataforma, enlaces útiles (reservas/delivery/menú/tienda) y completa redes,
  WhatsApp web, correo y teléfono si faltaban. `services/zona.py` cuenta
  competidores en OpenStreetMap vía Overpass a 300 m/500 m/1 km, lista los 5 más
  cercanos y distancia al centro (Montevideo/Buenos Aires). Endpoints:
  `POST /api/negocios/{id}/auditar-web`, `POST /api/negocios/{id}/analizar-zona`;
  `GET /api/negocios` suma filtros `sin_telefono`, `sin_correo`, `sin_redes`,
  `web_estado`, `sin_zona` (se conservó `sin_web` con su semántica histórica).
  `convertir_elemento` de OSM ahora captura redes, WhatsApp, cocina, pagos,
  accesibilidad y servicios. Excel ampliado con 20 columnas nuevas y resumen de
  Instagram/Facebook/auditorías/zonas. Frontend: ficha con tarjetas «Auditoría de
  la web» y «Competencia en la zona», botones y estados de carga/error; campos
  extra visibles y editables; tarjetas del panel con badges/resumen; filtros por
  datos faltantes/calidad; sección «Actualización masiva» (web, zona o ambas;
  visibles o todas; barra de progreso, resumen y Detener; espera 1,1 s entre
  Overpass). Sin dependencias nuevas.
- **Datos y verificación al 29-12-2026 (cierre):** la base quedó con **91
  negocios reales de OpenStreetMap** y 91 prospectos (0 comunicaciones, 0
  ejemplos/simulación; los 8 restaurantes reales nuevos se agregaron desde OSM a
  las 21:51 y tienen coordenadas). Pruebas: `prueba-datos-extra-local.py` 45/45;
  `prueba-datos-extra.ps1` 20/20; `prueba-clientes-comunicaciones.ps1` 38/38;
  `prueba-ocultar-prueba.ps1` 15/15 (ahora valida contra el total real actual, no
  contra 83 fijo); `prueba-exportacion.ps1` 17/17; `prueba-etapa3.ps1` 21/21
  (se le agregó limpieza de los 5 ejemplos al final); `prueba-datos-gratis-local.py`
  30/30; `prueba-google-places-local.py` 20/20; `npm run build` OK. Navegador
  (5174): auditoría real con `example.com` (82/100), zona real Restaurante
  Montevideo (3/7/43; 13 s), edición de campos extra, actualización masiva
  (1 ficha actualizada), filtros (`sin_zona` 91/91, `web_mejorable` vacío), sin
  errores de consola; negocio temporal eliminado. La clave TomTom/Geoapify sigue
  solo en `backend/.env`; no se usó Google. El test histórico `prueba-etapa3.ps1`
  se ejecutó y limpia sus ejemplos; evitar correr etapas 4–7 sobre la base real.
  `prueba-ocultar-prueba.ps1` y `README.md` actualizados a datos actuales.
- **App de datos y clientes (29-12-2026):** la interfaz quedó solo para datos,
  fichas de clientes, proceso y contacto. Se retiraron de la UI el análisis con
  IA, las páginas demo y las propuestas (botones y modales ya no se muestran).
  El backend y los datos históricos siguen intactos: 104 negocios, 104
  prospectos, 67 páginas y 3 propuestas conservados; la base no perdió datos.
- **Panel de clientes:** pestaña Clientes con resumen (fichas, con teléfono, en
  proceso, clientes, atrasados), búsqueda, filtro por estado y «solo con
  teléfono». Cada ficha (`FichaClienteModal.jsx`) muestra toda la info del
  negocio, mapa incrustado y botón a Google Maps (datos propios + enlace/embed
  oficial, sin scraping ni clave), cómo va el proceso, presupuesto/ingreso USD,
  notas y próximo contacto.
- **WhatsApp e historial:** botón `wa.me` con mensaje editable precargado
  (revisión y envío manual; nada se envía solo). Nueva tabla `comunicaciones`
  (migración automática): fecha, canal, resultado, nota; permite `estado_nuevo`
  opcional en el alta y borrado individual. Endpoints:
  `GET/POST /api/prospectos/{id}/comunicaciones`, `DELETE /api/comunicaciones/{id}`.
  `GET /api/negocios` devuelve `whatsapp` internacional calculado desde
  `telefono` y `PAIS`.
- **Panel y negocios:** Dashboard muestra totales (con/sin web, con teléfono,
  potencial, clientes, contactos, ingresos), distribución por estado, agenda y
  últimos 5 contactos. Buscador y tabla quitan análisis/demo/propuesta; agregan
  «Ver ficha» y botón rápido de WhatsApp. `GET /api/dashboard/resumen` mantiene
  campos viejos y suma `negocios_con_web`, `negocios_con_telefono`,
  `prospectos_por_estado`, `comunicaciones_total`, `ultimos_contactos`.
- **Ficha con Google Maps y edición (29-12-2026):** la ficha ahora tiene
  «Editar datos» (`PATCH /api/negocios/{id}`) para nombre, categoría, teléfono,
  correo, dirección, barrio, ciudad, web, horarios, lat/long y notas. Se agregó
  el conector oficial **Google Places API (New)** (`services/google_places.py`,
  `POST /api/negocios/{id}/google-maps`, `GET /api/negocios/{id}/google-foto`
  proxy para no exponer la clave) que trae teléfono, dirección, web, coordenadas,
  categoría, horarios, calificación, reseñas, precio, estado, categorías,
  resumen y foto. Los datos Google van en 17 columnas `*_google` separadas para
  no pisar los base ni claves de duplicados; la ficha prioriza lo manual y cae a
  Google si falta; WhatsApp usa `telefono` o `telefono_google`. `GOOGLE_PLACES_API_KEY`
  está vacía en `.env`: el botón queda deshabilitado con aviso; para activarlo
  hay que crear clave con facturación en Google Cloud y reiniciar. Google Places
  no devuelve correo: se completa a mano.
- **Modo gratis TomTom + Geoapify (29-12-2026):** nuevo botón «Actualizar datos
  gratis» en la ficha y endpoint `POST /api/negocios/{id}/datos-gratis`
  (`services/datos_gratis.py`). Claves opcionales sin tarjeta:
  `TOMTOM_API_KEY` (Places Search API Orbis, 5.000 fichas/mes gratis; teléfono,
  web, horarios, dirección, coordenadas, categorías) y `GEOAPIFY_API_KEY`
  (3.000 créditos/día gratis, OSM; teléfono, **correo**, web, horarios,
  dirección, coordenadas, categorías; exige atribución Powered by Geoapify +
  OSM). TomTom aplica primero y Geoapify completa lo que falte y el correo; si
  falla uno se guarda el otro y se muestran avisos. Columnas nuevas
  `proveedor_datos` y `correo_google` (migración suave); Google Places sigue
  opcional para estrellas/reseñas/fotos. `TOMTOM_API_KEY` y `GEOAPIFY_API_KEY`
  están cargadas en `backend/.env` y verificadas en vivo (TomTom Discover 200;
  Geoapify geocode 200; prueba completa con temporal: proveedores TomTom +
  Geoapify, sin avisos, teléfono/dirección/web/coordenadas/categoría/horarios).
  Google Places sigue vacía. La clave de Geoapify se compartió en el chat: se
  recomendó rotarla.
- **Solo datos reales y sin Google Maps en la UI (29-12-2026):** se borraron de
  la base los 21 negocios generados (10 `ejemplo` + 11 `simulacion`) y todos los
  restos generados (67 páginas demo, 25 análisis, 3 propuestas). Quedan
  **83 negocios reales de OpenStreetMap**, todos con coordenadas, 83 prospectos,
  0 comunicaciones. Backups previos:
  `datos/agencia-backup-20261229-152908.db` y `...-153630.db`.
  `datos/negocios.xlsx` se regeneró (83 reales, 0 de prueba). La UI usa
  `/api/negocios` y `/api/prospectos` con `incluir_prueba=false`; el backend
  conserva endpoints/parámetro de prueba solo para compatibilidad y pruebas
  históricas.
- **Estados legacy retirados (29-12-2026):** los 3 prospectos que seguían en
  `propuesta_generada` (La Terraza, Jacinto Luna, Monforte Bar & Pizzeria) se
  pasaron a `nuevo`; los 83 quedaron en `nuevo`. `ESTADOS_PROSPECTO` y
  `/api/prospectos/estados` ahora devuelven solo `nuevo`, `contactado`,
  `interesado`, `cliente`, `rechazado`; Dashboard, filtros de Clientes y ficha
  ya no muestran «Analizado» ni «Propuesta generada». El esquema acepta los
  valores viejos solo por compatibilidad interna.
- **Mapas y enlaces:** Google Maps se quitó de la ficha y listas. Ahora usan
  OpenStreetMap: mapa embebido y enlaces directos a coordenadas
  (`openstreetmap.org/?mlat=...&mlon=...#map=19/lat/lon`). En listas se llama
  «Ver ubicación ↗» y en la ficha «Abrir ubicación en OpenStreetMap ↗».
  `GOOGLE_PLACES_API_KEY` y los endpoints Google quedan heredados sin uso en UI.
- **Datos completados en los 83 locales (29-12-2026):** se ejecutó TomTom +
  Geoapify sobre todos los negocios reales; luego se reintentó TomTom con
  consultas más simples y validación de nombre + distancia (para no aceptar
  otro negocio) y se extrajeron correos/resúmenes desde las webs oficiales
  (`scripts/enriquecer-desde-webs.py`, sin redes/agregadores). Cobertura
  visible final: dirección 83/83, teléfono 68/83, correo 10/83, sitio web
  36/83, horarios 48/83, resumen 16/83 (el resto no existe en las fuentes y se
  muestra «Sin dato»). Proveedores: 64 `tomtom_geoapify` + 19 `geoapify`. El
  conector detecta país por ciudad (Uruguay/Argentina) para los 11 locales de
  Buenos Aires. Backups: `datos/agencia-backup-enriquecido-*.db`,
  `...-tomtom-*.db` y `...-webs-*.db`. Las tarjetas de Clientes muestran todos
  los campos (dirección, teléfono, correo, web, categoría, barrio/ciudad,
  ubicación y horarios); la ficha agrega fuente, ID y fecha de recopilación; el
  panel y Buscador cuentan los datos externos y el Excel los incluye.
- **Pulido funcional (29-12-2026):** flujo completo probado en navegador con un
  negocio temporal (luego borrado): recordatorio del panel → abrir ficha,
  editar datos y guardar, guardar seguimiento/estado, registrar y eliminar
  contacto, filtros de Clientes, tarjetas de estado del panel, Negocios,
  búsqueda real en OpenStreetMap (se limpiaron los temporales creados),
  exportación Excel (HTTP 200) y botón «Actualizar datos gratis» en la ficha.
  Se conserva el proveedor previo si falla uno al actualizar, se agregó
  meta descripción y se regeneró el Excel final (83 reales). Backend con
  CORS extra para pruebas en 5174.
- **Paquete para compartir (29-12-2026):** `iniciar.bat` + `iniciar.ps1`
  instalan dependencias la primera vez y abren backend/frontend; guía en
  `docs/como-correrlo.md` y `LEEME-PRIMERO.txt`. ZIP listo para enviar en
  `datos/agencia-web-para-compartir.zip` (ignorado por Git), con código,
  `datos/agencia.db` (actualizado 29-12-2026: 91 reales, con auditoría web y
  competencia incluidas en el código) y Excel, sin `.env`, backups, `.venv` ni
  `node_modules`; verificado extrayéndolo, compilando el backend y contando 91
  negocios. Copia también en el Escritorio del usuario.
- **Verificación:** `prueba-ocultar-prueba.ps1` 15/15;
  panel 83 con web 36 y con teléfono 68; 83 tarjetas de Clientes con todos los
  campos visibles y 70 con algún dato extra; `prueba-clientes-comunicaciones.ps1`
  38/38; `prueba-datos-gratis.ps1` 9/9 (1 omitida); locales 30/30 y 20/20;
  `npm run build` OK; 360/768 px sin desbordes;
  navegador: panel 83, Clientes 83, Negocios 83, enlaces OSM con coordenadas
  reales, sin Google en ficha/listas, sin modo simulación y sin errores de
  consola; `prueba-datos-gratis.ps1` 9/9 (1 omitida por cuota); las claves
  reales de TomTom y Geoapify se verificaron en vivo y se usaron para completar
  los 83 locales.
- **Histórico conservado:** endpoints de análisis, páginas, propuestas y Google
  siguen activos en el backend para no romper pruebas, aunque la UI no los usa.
  Tabla `comunicaciones` se crea sola al arrancar (modelo + `migraciones.py`).
- Repo público: https://github.com/Matt31101/agencia-web-ia (push automático).
  Online: https://matt31101.github.io/agencia-web-ia/ (vitrina + recorrido) y
  /panel/ (demo con API en https://agencia-web-ia.onrender.com) — materiales
  anteriores al cambio de alcance.

## Pendiente
1. Completar `docs/preparacion-comercial.md` con servicios, precios y plazos.
2. Rotar la clave de Gemini compartida por chat (ya no se usa en la UI actual).
3. Datos gratis: TomTom y Geoapify están configurados y probados en vivo. Si
   se rota la clave de Geoapify, actualizarla en `backend/.env` y reiniciar.
   Google Places quedó fuera de la interfaz; los endpoints Google siguen como
   legado para pruebas.
4. Decidir si se eliminan también los endpoints/columnas heredadas de Google y
   los archivos/componentes viejos sin uso (`AnalisisModal.jsx`,
   `PaginaModal.jsx`, `PropuestaModal.jsx`, `SeguimientoProspectos.jsx`) y si se
   actualiza la vitrina publicada.
5. Si se ejecutan pruebas históricas (`prueba-etapa3..7`), pueden volver a crear
   datos de ejemplo/simulación: usar una base temporal o limpiar después.

## Decisiones
- App orientada a datos y clientes; solo datos reales en la base (83 negocios
  OSM). Análisis/demos/propuestas y datos de prueba eliminados con backup.
- Mapas con OpenStreetMap directo a coordenadas reales; Google Maps retirado de
  la interfaz; sin scraping.
- Datos gratis: TomTom (principal) + Geoapify (correo y huecos), ambos en
  columnas externas separadas; sin scraping.
- Correo: solo Geoapify lo aporta automáticamente; si no, se edita a mano.
- Atribución obligatoria del plan gratis de Geoapify en la ficha.
- WhatsApp con `wa.me` y mensaje editable; revisión y envío siempre humanos.
- Historial de contactos en `comunicaciones`, borrado en cascada con el negocio.
- Estados `analizado` y `propuesta_generada` se conservan por compatibilidad.
- OpenStreetMap (Nominatim + Overpass): gratis, legal y sin tarjeta.
- SQLite y migraciones propias; PostgreSQL/Alembic quedan para más adelante.
- Excel propio con zipfile/XML (sin openpyxl en el proyecto); datos de prueba
  separados de negocios reales.
- Páginas con plantillas propias versionadas y propuesta única editable: código
  histórico conservado, tablas vacías y fuera del flujo visible.

## Errores a evitar
- Enviar JSON sin UTF-8 desde PowerShell (corrompe tildes).
- Convertir a JSON respuestas HTML: mirar el `Content-Type`.
- Arrancar uvicorn sin `--reload` y olvidar reiniciarlo tras cambios.
- Abrir dos servidores Vite del mismo proyecto (`vite:command-lock`).
- El puerto 5173 puede estar ocupado por otra app del usuario; no asumir que es
  este proyecto (probar en 5174 con CORS temporal si hace falta).
- Confiar en `ilike` para buscar sin tildes.
- Usar conteos absolutos en pruebas: la base acumula datos.
- Fechas del backend sin zona horaria: interpretarlas como UTC al mostrar.

## Deuda técnica
- Pruebas solo en PowerShell con backend arriba; no hay pytest ni E2E.
- Componentes y funciones del frontend de análisis/demos/propuestas quedaron sin
  uso (no se borraron para no eliminar archivos sin permiso).
- La vitrina pública y capturas antiguas todavía muestran demos/propuestas y
  enlaces/menciones a Google Maps.
