# Agencia Web IA

Plataforma local que encuentra negocios, analiza su presencia digital con IA,
genera webs personalizadas y prepara propuestas comerciales.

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
│   │   ├── models/       tablas
│   │   ├── schemas/      validación
│   │   ├── routers/      endpoints
│   │   └── services/     IA, buscador, generadores
│   ├── requirements.txt
│   └── .env.example
├── frontend/         React + Vite + Tailwind
│   └── src/components/reactbits/  animaciones sin dependencias
├── pruebas/          scripts PowerShell de verificación
├── docs/             constitución y reglas del producto
├── AGENTS.md         guía del agente
├── MEMORY.md         estado entre sesiones
├── datos/            base de datos SQLite
└── verificar-entorno.ps1
```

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

## Configuración y secretos

Copia `backend\.env.example` a `backend\.env` y completa `GEMINI_API_KEY` con tu
clave gratuita de https://aistudio.google.com/apikey. El archivo `.env` nunca se
sube a Git. OpenStreetMap funciona sin claves ni tarjeta. Google Places es un
conector opcional que todavía no está activo (`GOOGLE_PLACES_API_KEY=` vacío).

El país de las búsquedas se controla con `PAIS=Uruguay` (por defecto). La
interfaz arranca en **Montevideo / Pocitos**; cambia la ciudad y el barrio cuando
quieras prospectar otra zona.

## Base de datos

SQLite en `datos\agencia.db`. Se crea sola al arrancar el backend.

- `negocios` → los datos de cada negocio (MÓDULO B).
- `prospectos` → la ficha comercial de cada negocio (MÓDULO F), 1 por negocio.
  Incluye `ingreso_registrado_usd`, que anotás manualmente cuando cobrás; no se
  confunde con `precio_propuesto`.
- `analisis` → historial de informes de IA de cada negocio (MÓDULO C).
- `paginas` → versiones HTML de las páginas de demostración (MÓDULO D).
- `propuestas` → propuesta comercial editable por negocio (MÓDULO E).

**Duplicados:** un negocio se rechaza si coincide el nombre + dirección (sin
tildes ni mayúsculas), el teléfono (normalizado) o el identificador externo de
la fuente. Los ejemplos de prueba se pueden cargar varias veces sin duplicar.

**Migraciones:** si más adelante agregamos una columna, se declara en
`backend/app/migraciones.py` y se aplica sola al arrancar, sin borrar datos.

## API principal

| Método | Ruta | Para qué |
|---|---|---|
| GET | `/api/ping` | Comprobar que el backend vive |
| GET | `/api/salud` | Comprobar base de datos + conteos |
| GET | `/api/negocios` | Listar con filtros (`q`, `sin_web`, `categoria`, `ciudad`, `potencial`, `estado_analisis`) |
| GET | `/api/negocios/exportar.xlsx` | Descargar todos los negocios en Excel (3 hojas) |
| POST | `/api/negocios` | Crear (rechaza duplicados con 409) |
| POST | `/api/negocios/datos-ejemplo` | Cargar 5 negocios de prueba |
| GET | `/api/negocios/{id}` | Detalle |
| PATCH | `/api/negocios/{id}` | Editar |
| DELETE | `/api/negocios/{id}` | Borrar (y su prospecto, análisis y páginas) |
| GET | `/api/prospectos` | Listar prospectos (`?estado=`) |
| GET | `/api/prospectos/estados` | Estados válidos |
| PATCH | `/api/prospectos/{id}` | Cambiar estado, precios, ingreso cobrado, notas y próximo contacto |
| GET | `/api/dashboard/resumen` | Métricas generales para el panel |
| GET | `/api/busqueda/categorias` | Rubros disponibles para buscar |
| POST | `/api/busqueda` | Buscar y guardar (OpenStreetMap o simulación) |
| GET | `/api/analisis/estado` | Saber si la IA está configurada |
| GET | `/api/negocios/{id}/analisis` | Historial de informes del negocio |
| POST | `/api/negocios/{id}/analisis` | Auditar su web y generar un informe con IA |
| GET | `/api/paginas/estado` | Contar las páginas generadas |
| GET | `/api/negocios/{id}/paginas` | Historial de versiones del negocio |
| POST | `/api/negocios/{id}/pagina` | Generar una versión nueva de su página |
| GET | `/api/paginas/{id}/vista` | Ver el HTML de una versión |
| GET | `/api/paginas/{id}/descargar` | Descargar el HTML de una versión |
| GET | `/api/propuestas/estado` | Contar las propuestas generadas |
| GET | `/api/negocios/{id}/propuesta` | Consultar la propuesta de un negocio |
| POST | `/api/negocios/{id}/propuesta` | Generar o regenerar la propuesta del negocio |
| GET | `/api/propuestas/{id}` | Detalle de una propuesta |
| PATCH | `/api/propuestas/{id}` | Guardar precio en USD y mensaje editados |

Todo se puede probar sin escribir código en **http://127.0.0.1:8000/docs**.

## Análisis con IA

Cada informe combina dos partes:

1. **Auditoría real de la web** (sin IA): si responde, HTTPS, velocidad, título y
   descripción para Google, adaptación a celulares, WhatsApp, redes sociales,
   medición de visitas, año de copyright e imágenes sin texto alternativo.
2. **Lectura comercial con Gemini**: resumen, fortalezas, debilidades,
   oportunidades, servicios recomendados, diseño ideal y precio sugerido.

El modelo por defecto es `gemini-flash-lite-latest` (nivel gratuito, sin GPU).
Si Google lo retira, el alias sigue apuntando a un modelo vigente. Los informes
se guardan con historial: podés volver a analizar el mismo negocio cuando
cambie su web. La IA nunca inventa datos: recibe la auditoría y el texto público
de la portada, y si no hay web lo dice explícitamente.

**Limitación conocida:** la auditoría lee el HTML inicial y no ejecuta
JavaScript, así que no ve contenido cargado por scripts ni mide anuncios. Es una
foto rápida y honesta, no una auditoría profesional.

## Páginas web de demostración

El botón **Generar demo** de la tabla (o de las tarjetas en el celular) crea una
página HTML con los datos públicos del negocio. No le pide el HTML a la IA: usa
una plantilla determinística según el rubro (gastronomía, inmobiliaria, barbería,
gimnasio, tienda o servicios) y, si existe, aprovecha el último informe de IA para
los textos comerciales. La vista previa se muestra en un iframe y **nunca se
publica en internet**.

Las demos recorren cuatro composiciones sencillas (editorial, centrada,
asimétrica y panorámica) y cinco paletas coordinadas. Cada negocio usa las
cuatro composiciones antes de repetirlas; la paleta no se repite en dos versiones
seguidas. La inmobiliaria conserva el estilo carbón, salvia y latón como una de
las paletas disponibles. Las ilustraciones son abstractas: no se inventan fotos,
inmuebles ni precios.

- **Generar página** crea la primera versión; **Volver a generar** guarda una
  versión nueva sin borrar la anterior. El negocio apunta siempre a la última.
- **Descargar HTML** baja un archivo autocontenido, responsive y sin JavaScript.
- El aviso **Vista previa** y los textos de ejemplo evitan que se confunda con
  una web ya publicada.
- Si faltan teléfono, horarios o dirección, esos bloques se omiten; no se dejan
  enlaces vacíos.
- Todos los datos se escapan antes de entrar al HTML, incluso un nombre con
  `<script>`.

El historial queda en la tabla `paginas`. Borrar un negocio también borra sus
páginas, análisis y prospecto. La página no se puede editar a mano todavía: eso
queda para una etapa posterior.

## Propuestas comerciales

El botón **Generar propuesta** (o **Ver propuesta**) abre un documento comercial
armado con los datos públicos del negocio, su último informe de IA (si existe) y
el enlace a su última página de demostración (si existe).

- Si no hay informe de IA, genera una propuesta básica con problemas genéricos
  honestos y deja el precio vacío para no inventar cifras.
- Permite editar el **Precio (USD)** y el **Mensaje para el negocio**, guardar
  los cambios y copiar el mensaje al portapapeles para revisión humana.
- Al generar una propuesta, el prospecto pasa a `propuesta_generada` (sin
  bajar estados más avanzados como `contactado`, `interesado` o `cliente`) y se
  sincroniza `precio_propuesto`.
- **Volver a generar** pide confirmación porque reemplaza el precio y el mensaje
  editados. Nada se envía ni se publica automáticamente.
- Para definir paquetes y condiciones antes de usar propuestas con clientes,
  completá la [guía interna de preparación comercial](docs/preparacion-comercial.md).

## Panel y seguimiento

La pestaña **Panel** resume negocios, negocios sin web, oportunidades (potencial
medio o alto), páginas generadas, propuestas pendientes, clientes e ingresos
registrados. El conteo de páginas incluye sus versiones guardadas. Los ingresos
son importes que anotaste como efectivamente cobrados en USD; el precio de una
propuesta no se suma automáticamente.

En **Prospectos** podés filtrar por estado o buscar por nombre, cambiar la etapa,
editar el precio propuesto, anotar dinero cobrado, agregar notas y programar el
próximo contacto. El seguimiento es manual: no envía mensajes ni publica webs.

El panel también organiza esas fechas automáticamente en **atrasados**, **para
hoy** y **próximos 7 días**. Cada aviso abre el prospecto correspondiente para
que decidas cómo seguir. La agenda se recalcula al cargar o actualizar el panel;
no corre con la aplicación cerrada ni manda notificaciones.

## Exportar a Excel

En la pestaña **Negocios**, el botón **Exportar Excel** descarga un archivo
`.xlsx` con todos los negocios de la base:

- **Negocios**: solo negocios reales (OpenStreetMap o carga manual).
- **Datos de prueba**: ejemplos y simulaciones, separados para no confundirlos.
- **Resumen**: conteos, fecha de generación y aclaración de las fuentes.

Incluye teléfono, **correo electrónico**, dirección, web, ubicación, horarios,
fuente, análisis, potencial y estado del prospecto. El correo se toma de las
etiquetas públicas `email` / `contact:email` de OpenStreetMap cuando existen.
El archivo se arma con la librería estándar de Python (sin dependencias nuevas)
y también se puede generar desde la consola:

```powershell
.\.venv\Scripts\python.exe scripts\exportar-negocios.py
```

Eso guarda `datos\negocios.xlsx`. Además, **cada búsqueda o escaneo**:

- completa automáticamente los datos vacíos de negocios que ya existían
  (correo, teléfono, web, dirección, horarios y ubicación), sin pisar los datos
  que ya estaban cargados;
- regenera solo `datos\negocios.xlsx` con todo lo acumulado.

Si el Excel está abierto en Excel y Windows lo bloquea, la búsqueda igual se
guarda y la interfaz te avisa que no se pudo actualizar el archivo.

Para completar correos de negocios de OpenStreetMap ya guardados:

```powershell
.\.venv\Scripts\python.exe scripts\actualizar-correos-osm.py
```

**Google Maps no se raspa:** sus condiciones lo prohíben y `docs/producto.md`
exige APIs oficiales. Google Places sigue como conector opcional: requiere que
el dueño consiga una clave y la ponga en `GOOGLE_PLACES_API_KEY` dentro de
`backend\.env`; además, Google Places no entrega correos electrónicos.

## Pruebas automáticas

Con el backend arrancado:

```powershell
cd C:\Users\Usuario\agencia-web
.\pruebas\prueba-etapa3.ps1
.\pruebas\prueba-etapa4.ps1
.\pruebas\prueba-etapa5.ps1
.\pruebas\prueba-etapa6.ps1
.\pruebas\prueba-etapa7.ps1
.\pruebas\prueba-exportacion.ps1
```

La prueba de automatización no necesita el backend arrancado y usa una base
temporal aislada:

```powershell
.\.venv\Scripts\python.exe pruebas\prueba-automatizacion.py
```

La prueba de la etapa 4 consulta OpenStreetMap de verdad. La de la etapa 5 llama
a Gemini de verdad. Si esos servicios externos están saturados, la comprobación
se marca como **omitida** (no como fallo) y podés reintentarla en un minuto o
usar el modo simulación en la etapa 4. La etapa 6 es local y determinística: no
depende de internet.

## Interfaz

- Tema oscuro `slate` con acento `indigo`, móvil primero y estados de carga,
  vacío, error y resultado.
- Animaciones de **React Bits** copiadas al proyecto en
  `frontend/src/components/reactbits/` (`SpotlightCard`, `StarBorder`,
  `ClickSpark`). Son variantes sin dependencias: no se instaló ninguna librería
  de animación y el build sigue siendo ligero.
- Los datos de usuario nunca se insertan con `innerHTML`.

## Publicación en GitHub Pages

La vitrina con los cuatro modelos de demo está publicada en
<https://matt31101.github.io/agencia-web-ia/> y el recorrido del panel en
<https://matt31101.github.io/agencia-web-ia/recorrido.html>. GitHub Pages solo
sirve archivos estáticos: no ejecuta FastAPI ni SQLite, así que **el panel
privado no está publicado**; el recorrido muestra capturas reales del panel.
La vitrina se arma desde `vitrina/` (incluye `img/`) y los
`frontend/public/preview-*.html`; para actualizarla:

```powershell
.\scripts\publicar-pages.ps1
```

El panel completo también está online como demostración: interfaz en
`https://matt31101.github.io/agencia-web-ia/panel/` y API en Render con datos
de ejemplo. Para actualizarlo:

```powershell
$env:VITE_API_URL = 'https://agencia-web-ia.onrender.com'
.\scripts\publicar-pages.ps1
```

Los pasos, variables y límites del plan gratuito están en
[`docs/despliegue.md`](docs/despliegue.md).

## Etapas

- [x] 1. Entorno instalado y verificado
- [x] 2. Estructura del proyecto y conexión frontend ↔ backend
- [x] 3. Backend y base de datos (tablas `negocios` y `prospectos`)
- [x] 4. Buscador de negocios (OpenStreetMap + modo simulación)
- [x] 5. Inteligencia artificial (auditoría web + informes con Gemini)
- [x] 6. Generador de páginas web
- [x] 7. Generador de propuestas
- [x] 8. Dashboard y seguimiento manual de prospectos
- [x] 9. Recordatorios automáticos de seguimiento (sin contacto saliente)
- [x] 10. Validación aislada de demo y propuesta con un negocio real (sin IA)
- [ ] 11. Preparación comercial

La validación de la etapa 10 usó un registro público de OpenStreetMap y una
SQLite temporal. La página y la propuesta se generaron localmente; no se llamó a
Gemini, no se consultó el sitio del negocio y no se cambió `datos/agencia.db`.
La preparación comercial tiene una guía interna, pero queda pendiente que el
dueño defina los servicios, precios, plazos y condiciones reales.
