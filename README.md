# Agencia Web IA

Aplicación local **de datos y clientes** para una agencia web: busca negocios
reales en OpenStreetMap, los guarda en SQLite y los organiza en fichas con
ubicación directa, estado del proceso, botón rápido de WhatsApp e historial de
contactos. Además audita gratis la web pública de cada local, extrae redes
sociales y datos extra, y mide la competencia cercana con OpenStreetMap. El
usuario revisa y envía cada mensaje manualmente.

> **Cambio de alcance (diciembre 2026):** el análisis con IA, las páginas web de
> demostración, las propuestas comerciales y Google Maps se retiraron de la
> interfaz. La base actual quedó solo con negocios reales de OpenStreetMap (hoy
> 91, todos con coordenadas); los registros generados se eliminaron (hay copia
> de seguridad en `datos/agencia-backup-*.db`).

## Requisitos ya instalados

- Python 3.13 (entorno aislado en `.venv`)
- Node.js 24
- Git
- VS Code

Comprobar en cualquier momento:

```powershell
.\verificar-entorno.ps1
```

## Estructura

```
agencia-web/
├── backend/          API con Python + FastAPI
│   ├── app/
│   │   ├── main.py       arranque del servidor
│   │   ├── config.py     configuración y rutas
│   │   ├── database.py   conexión SQLite
│   │   ├── migraciones.py cambios suaves sin borrar datos
│   │   ├── models/       tablas (negocio, prospecto, comunicacion y legado)
│   │   ├── schemas/      validación
│   │   ├── routers/      endpoints
│   │   └── services/     buscador, normalización, dashboard, Excel,
│   │                     auditoría web y competencia por zona
│   ├── requirements.txt
│   └── .env.example
├── frontend/         React + Vite + Tailwind
│   └── src/
│       ├── components/   Dashboard, Buscador, PanelClientes, FichaClienteModal
│       └── utils/        enlaces de WhatsApp, OpenStreetMap y fechas
├── pruebas/          scripts PowerShell de verificación
├── docs/             constitución y reglas del producto
├── AGENTS.md         guía del agente
├── MEMORY.md         estado entre sesiones
├── datos/            base de datos SQLite
└── verificar-entorno.ps1
```

## Arranque rápido en Windows

Hacé doble clic en **`iniciar.bat`**. La primera vez instala lo necesario y
luego abre la app en http://localhost:5173. Guía para otra persona:
[`docs/como-correrlo.md`](docs/como-correrlo.md).

## Arrancar el proyecto (2 terminales)

### Terminal 1 — backend

```powershell
cd C:\Users\Usuario\agencia-web
.\.venv\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Documentación interactiva: http://127.0.0.1:8000/docs

### Terminal 2 — frontend

```powershell
cd C:\Users\Usuario\agencia-web\frontend
npm run dev
```

- Web: http://localhost:5173

Debes ver **"Backend conectado"** en verde.

## Configuración

Copia `backend\.env.example` a `backend\.env` si necesitas cambiar valores. El
archivo `.env` nunca se sube a Git.

- `PAIS=Uruguay` define el país de las búsquedas y el prefijo que se agrega a
  los teléfonos locales para armar enlaces de WhatsApp (Uruguay 598 o Argentina
  54).
- OpenStreetMap funciona sin claves ni tarjeta.
- `GEMINI_API_KEY` queda como variable opcional heredada; el flujo visible actual
  no la necesita.
- **Datos gratis (recomendado, sin tarjeta):**
  - `TOMTOM_API_KEY` activa TomTom Places Search API (5.000 fichas/mes gratis):
    teléfono, sitio web, horarios, dirección, ubicación y categorías. Se consigue
    en https://developer.tomtom.com/
  - `GEOAPIFY_API_KEY` activa Geoapify (3.000 créditos/día gratis, basado en
    OpenStreetMap): teléfono, correo, web, horarios, dirección, ubicación y
    categorías. Se consigue en https://myprojects.geoapify.com/ y requiere
    mostrar «Powered by Geoapify» + atribución de OpenStreetMap.
  - Con una o ambas claves funciona el botón **Actualizar datos gratis**. No
    entregan estrellas, reseñas ni fotos.
- `GOOGLE_PLACES_API_KEY` queda como variable histórica sin uso en la interfaz:
  Google Maps se retiró de la app. Los endpoints antiguos de Google siguen en el
  backend solo por compatibilidad y pruebas.

## Base de datos

SQLite en `datos\agencia.db`. Se crea sola al arrancar el backend y las
migraciones nunca borran datos. La base actual tiene **91 negocios reales de
OpenStreetMap**, 91 prospectos (todos en estado `nuevo`) y 0 comunicaciones; no
quedan datos de ejemplo, simulación, páginas demo, análisis ni propuestas
(copias de seguridad previas en `datos/agencia-backup-20261229-*.db`).

- `negocios` → datos de cada negocio (nombre, categoría, dirección, teléfono,
  correo, web, horarios, coordenadas, fuente, potencial, notas), campos extra
  (`instagram`, `facebook`, `redes_extra`, `whatsapp_web`, `tipo_cocina`,
  `medios_pago`, `accesibilidad`, `servicios`, `etiquetas`), auditoría web
  (`web_estado`, `web_auditoria_json`, `web_revisada_en`) y competencia
  (`competencia_json`, `competencia_actualizada_en`), además de las columnas
  externas `*_google` con los datos de TomTom/Geoapify si se sincronizó la ficha
  (teléfono, correo, dirección, coordenadas, horarios, categorías, resumen,
  fecha y `proveedor_datos`).
- `prospectos` → ficha comercial de cada negocio, 1 por negocio: estado del
  proceso, presupuesto, ingreso cobrado, notas y próximo contacto.
- `comunicaciones` → historial de contactos de cada prospecto: fecha, canal,
  resultado y nota.
- `analisis`, `paginas`, `propuestas` → tablas históricas vacías de las
  funciones retiradas; se conservan por compatibilidad.

**Duplicados:** un negocio se rechaza si coincide el nombre + dirección (sin
tildes ni mayúsculas), el teléfono (normalizado) o el identificador externo de
la fuente.

**Migraciones:** si se agrega una columna o tabla, se declara en el modelo y en
`backend/app/migraciones.py`, y se aplica sola al arrancar sin borrar datos.

## API principal

| Método | Ruta | Para qué |
|---|---|---|
| GET | `/api/ping` | Comprobar que el backend vive |
| GET | `/api/salud` | Comprobar base de datos + conteos |
| GET | `/api/negocios` | Listar con filtros (`q`, `sin_web`, `sin_telefono`, `sin_correo`, `sin_redes`, `web_estado`, `sin_zona`, `categoria`, `ciudad`, `potencial`, `incluir_prueba=false`, límite) |
| GET | `/api/negocios/exportar.xlsx` | Descargar todos los negocios en Excel (3 hojas) |
| POST | `/api/negocios` | Crear (rechaza duplicados con 409) |
| POST | `/api/negocios/datos-ejemplo` | Histórico de pruebas: carga 5 negocios de ejemplo (la UI no lo usa) |
| GET | `/api/negocios/{id}` | Detalle (incluye `whatsapp` internacional y campos `*_google`) |
| PATCH | `/api/negocios/{id}` | Editar datos del negocio (teléfono, correo, dirección, ubicación, redes y datos extra) |
| DELETE | `/api/negocios/{id}` | Borrar (y su prospecto, historial y datos heredados) |
| POST | `/api/negocios/{id}/datos-gratis` | Traer datos gratis de TomTom y/o Geoapify (claves gratuitas) |
| POST | `/api/negocios/{id}/auditar-web` | Auditar la web pública (HTTPS, celulares, SEO, redes y contacto) y guardar el resultado |
| POST | `/api/negocios/{id}/analizar-zona` | Contar competidores cercanos a 300 m, 500 m y 1 km con OpenStreetMap |
| POST | `/api/negocios/{id}/google-maps` | Heredado: Google Places ya no se usa en la interfaz |
| GET | `/api/negocios/{id}/google-foto` | Heredado: foto de Google Places (no se usa en la interfaz) |
| GET | `/api/busqueda/categorias` | Rubros disponibles para buscar |
| POST | `/api/busqueda` | Buscar y guardar en OpenStreetMap (la UI siempre usa datos reales) |
| GET | `/api/prospectos` | Listar prospectos (`?estado=`, `?incluir_prueba=false`) con su negocio |
| GET | `/api/prospectos/estados` | Estados, canales, resultados y etiquetas |
| PATCH | `/api/prospectos/{id}` | Cambiar estado, presupuesto, ingreso cobrado, notas y próximo contacto |
| GET | `/api/prospectos/{id}/comunicaciones` | Historial de contactos de una ficha |
| POST | `/api/prospectos/{id}/comunicaciones` | Registrar contacto (canal, resultado, nota, fecha y `estado_nuevo` opcional) |
| DELETE | `/api/comunicaciones/{id}` | Eliminar un registro del historial |
| GET | `/api/dashboard/resumen` | Métricas, estados del proceso, agenda y últimos contactos |

Siguen disponibles por compatibilidad los endpoints históricos de análisis
(`/api/negocios/{id}/analisis`), páginas (`/api/negocios/{id}/pagina`,
`/api/paginas/...`) y propuestas (`/api/negocios/{id}/propuesta`,
`/api/propuestas/...`). La interfaz ya no los muestra.

Todo se puede probar sin escribir código en **http://127.0.0.1:8000/docs**.

## Panel de clientes y ubicación

La pestaña **Clientes** muestra todas las fichas de negocios reales (hoy 91)
con búsqueda por texto, filtro por estado del proceso, «solo con teléfono» y
filtros por **datos faltantes o calidad**: sin teléfono/WhatsApp, sin sitio web,
sin correo, sin redes sociales, web con error, web sin auditar, web mejorable
(menos de 70) o sin análisis de zona. Cada tarjeta muestra todos los campos
disponibles del local: dirección, teléfono, correo, sitio web, categoría,
barrio/ciudad, coordenadas y horarios (o «Sin dato» si la fuente no lo tiene),
además de los campos extra, el estado de la web y la competencia cercana cuando
existen. La base no tiene registros de prueba y la interfaz no ofrece modo
simulación. Cada ficha incluye:

- **Información del negocio:** dirección, barrio/ciudad, teléfono, correo, sitio
  web, horarios, coordenadas, fuente, potencial y notas. El botón **Editar
  datos** permite completar o corregir todos esos campos a mano (incluido el
  correo) y los datos extra: Instagram, Facebook, otras redes, WhatsApp web,
  tipo de cocina, medios de pago, accesibilidad, servicios y etiquetas.
- **Auditoría de la web (gratis):** el botón **Auditar web** descarga solo el
  HTML inicial de la web pública (máximo 800 KB, sin ejecutar JavaScript) y
  calcula un puntaje de 0 a 100 con HTTPS, adaptación a celulares, velocidad,
  título/descripción para Google, antigüedad visible, formulario de contacto,
  plataforma y enlaces útiles (reservas, delivery, menú, tienda). También
  completa Instagram, Facebook, otras redes, WhatsApp web, correo y teléfono si
  faltaban. No raspa Google Maps ni redes sociales.
- **Competencia en la zona (gratis, OpenStreetMap):** el botón **Analizar zona**
  cuenta locales de la misma categoría a 300 m, 500 m y 1 km, lista los cinco
  más cercanos con su distancia y calcula la distancia al centro de la ciudad
  (Montevideo o Buenos Aires) si corresponde.
- **Actualización masiva:** en Clientes se puede auditar la web, analizar la
  competencia o hacer ambas sobre las fichas visibles o todas, con barra de
  progreso, conteo de resultados y botón **Detener**. Procesa de a una ficha y
  espera ~1 segundo entre consultas a Overpass para respetar OpenStreetMap.
- **Ubicación real:** mapa incrustado de **OpenStreetMap** y botón **Abrir
  ubicación en OpenStreetMap** que lleva directamente a las coordenadas del
  negocio. En las listas, **Ver ubicación ↗** abre la misma ubicación exacta.
  Google Maps se retiró de la interfaz.
- **Datos gratis (TomTom + Geoapify):** con `TOMTOM_API_KEY` y/o
  `GEOAPIFY_API_KEY` configuradas, el botón **Actualizar datos gratis** trae
  teléfono, correo (Geoapify), sitio web, dirección, coordenadas, categorías y
  horarios. TomTom aporta los datos principales y Geoapify completa lo que falte
  y el correo; si falla uno, guarda lo del otro y avisa. Incluye la atribución
  exigida por Geoapify/OpenStreetMap.
- **Cómo va el proceso:** estado, próximo contacto, presupuesto en USD, ingreso
  cobrado en USD y notas del seguimiento.
- **Contacto rápido por WhatsApp:** abre `wa.me` con el número internacional y un
  mensaje editable ya escrito. El usuario revisa y envía manualmente; la app no
  envía mensajes sola. También permite copiar el mensaje.
- **Historial de contactos:** formulario para registrar fecha, canal, resultado
  y nota, con opción de actualizar el estado del proceso, y lista de registros
  anteriores que se pueden eliminar.

## Panel y seguimiento

La pestaña **Panel** resume negocios totales, con web, sin web, con teléfono,
potencial medio o alto, clientes, contactos registrados e ingresos cobrados.
Muestra además cuántas fichas hay en cada estado del proceso, los seguimientos
atrasados / de hoy / de los próximos 7 días y los últimos contactos anotados.

Los estados disponibles son: `nuevo` → `contactado` → `interesado` →
`cliente` → `rechazado`. Los estados históricos `analizado` y
`propuesta_generada` se retiraron de la interfaz y los 3 prospectos que los
tenían pasaron a `nuevo`. La agenda solo organiza el trabajo: no contacta al
negocio ni cambia estados por sí sola.

## Exportar a Excel

En la pestaña **Negocios**, el botón **Exportar Excel** descarga un archivo
`.xlsx` con todos los negocios:

- **Negocios**: solo negocios reales (OpenStreetMap o carga manual).
- **Datos de prueba**: hoja separada para ejemplos/simulaciones; en la base
  actual quedó vacía tras la limpieza.
- **Resumen**: conteos, fecha de generación y aclaración de las fuentes.

Incluye teléfono, correo, dirección, web, ubicación, horarios, fuente, análisis
histórico, potencial y estado del prospecto, además de los campos extra
(Instagram, Facebook, otras redes, WhatsApp web, cocina, pagos, accesibilidad,
servicios y etiquetas), el estado y puntaje de la web, y los competidores a
300 m, 500 m y 1 km con la distancia al centro. También se puede generar desde la
consola:

```powershell
.\.venv\Scripts\python.exe scripts\exportar-negocios.py
```

Cada búsqueda o escaneo completa datos vacíos de negocios existentes sin pisar
datos cargados y regenera `datos\negocios.xlsx`.

## Pruebas automáticas

Con el backend arrancado:

```powershell
cd C:\Users\Usuario\agencia-web
.\pruebas\prueba-clientes-comunicaciones.ps1
.\pruebas\prueba-ocultar-prueba.ps1
.\pruebas\prueba-datos-gratis.ps1
.\pruebas\prueba-datos-extra.ps1
.\pruebas\prueba-google-maps.ps1
.\pruebas\prueba-exportacion.ps1
```

`prueba-clientes-comunicaciones.ps1` verifica fichas, número de WhatsApp,
historial, cambios de estado y resumen del panel. `prueba-ocultar-prueba.ps1`
verifica que la base tenga solo negocios reales con coordenadas y sin
páginas/propuestas generadas. `prueba-datos-extra.ps1` verifica los campos
nuevos, filtros, auditoría web sin sitio, errores de zona y exportación.
`prueba-datos-gratis.ps1` verifica el modo TomTom/Geoapify y
`prueba-google-maps.ps1` cubre los campos heredados de Google sin gastar
llamadas reales si hay claves configuradas.

> Las pruebas históricas de las etapas 3–7 (`prueba-etapa3.ps1` a
> `prueba-etapa7.ps1`) pueden crear datos de ejemplo o simulación en la base.
> `prueba-etapa3.ps1` ya limpia sus ejemplos al terminar, pero las demás no:
> no las ejecutes sobre la base real si querés mantenerla solo con datos reales;
> usalas con una base temporal.

Las pruebas locales no usan internet ni claves:

```powershell
.\.venv\Scripts\python.exe pruebas\prueba-automatizacion.py
.\.venv\Scripts\python.exe pruebas\prueba-google-places-local.py
.\.venv\Scripts\python.exe pruebas\prueba-datos-gratis-local.py
.\.venv\Scripts\python.exe pruebas\prueba-datos-extra-local.py
```

Las dos del medio validan el mapeo histórico de Google Places y el de
TomTom/Geoapify; `prueba-datos-extra-local.py` valida el mapeo de etiquetas OSM,
la auditoría web contra un servidor local, la competencia con Overpass simulado
y las columnas del Excel.

## Interfaz

- Tema oscuro `slate` con acento `indigo`, móvil primero y estados de carga,
  vacío, error y resultado.
- Animaciones de **React Bits** copiadas al proyecto en
  `frontend/src/components/reactbits/` (`SpotlightCard`, `StarBorder`,
  `ClickSpark`), sin librerías nuevas.
- Los datos de usuario nunca se insertan con `innerHTML`.
- Compilar el frontend: `cd frontend` → `npm run build`.

## Publicación (histórico)

La vitrina estática y el recorrido del panel siguen en
<https://matt31101.github.io/agencia-web-ia/>. Los pasos de despliegue están en
[`docs/despliegue.md`](docs/despliegue.md); la app local no necesita publicarse
para funcionar.

## Etapas

- [x] 1. Entorno instalado y verificado
- [x] 2. Estructura del proyecto y conexión frontend ↔ backend
- [x] 3. Backend y base de datos (tablas `negocios` y `prospectos`)
- [x] 4. Buscador de negocios (OpenStreetMap + modo simulación)
- [x] 5. Inteligencia artificial (auditoría web + informes con Gemini) — retirada de la interfaz
- [x] 6. Generador de páginas web — retirado de la interfaz
- [x] 7. Generador de propuestas — retirado de la interfaz
- [x] 8. Dashboard y seguimiento manual de prospectos
- [x] 9. Recordatorios automáticos de seguimiento (sin contacto saliente)
- [x] 10. Validación aislada con un negocio real (sin IA)
- [ ] 11. Preparación comercial (guía interna en `docs/preparacion-comercial.md`)
- [x] 12. App de datos y clientes: fichas reales con OpenStreetMap, WhatsApp e historial de contactos
