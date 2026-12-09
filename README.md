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
sube a Git. OpenStreetMap funciona sin claves ni tarjeta.

El país de las búsquedas se controla con `PAIS=Uruguay` (por defecto). La
interfaz arranca en **Montevideo / Pocitos**; cambia la ciudad y el barrio cuando
quieras prospectar otra zona.

## Base de datos

SQLite en `datos\agencia.db`. Se crea sola al arrancar el backend.

- `negocios` → los datos de cada negocio (MÓDULO B).
- `prospectos` → la ficha comercial de cada negocio (MÓDULO F), 1 por negocio.
- `analisis` → historial de informes de IA de cada negocio (MÓDULO C).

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
| POST | `/api/negocios` | Crear (rechaza duplicados con 409) |
| POST | `/api/negocios/datos-ejemplo` | Cargar 5 negocios de prueba |
| GET | `/api/negocios/{id}` | Detalle |
| PATCH | `/api/negocios/{id}` | Editar |
| DELETE | `/api/negocios/{id}` | Borrar (y su prospecto) |
| GET | `/api/prospectos` | Listar prospectos (`?estado=`) |
| GET | `/api/prospectos/estados` | Estados válidos |
| PATCH | `/api/prospectos/{id}` | Cambiar estado, precio, notas |
| GET | `/api/busqueda/categorias` | Rubros disponibles para buscar |
| POST | `/api/busqueda` | Buscar y guardar (OpenStreetMap o simulación) |
| GET | `/api/analisis/estado` | Saber si la IA está configurada |
| GET | `/api/negocios/{id}/analisis` | Historial de informes del negocio |
| POST | `/api/negocios/{id}/analisis` | Auditar su web y generar un informe con IA |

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

## Pruebas automáticas

Con el backend arrancado:

```powershell
cd C:\Users\Usuario\agencia-web
.\pruebas\prueba-etapa3.ps1
.\pruebas\prueba-etapa4.ps1
.\pruebas\prueba-etapa5.ps1
```

La prueba de la etapa 4 consulta OpenStreetMap de verdad. La de la etapa 5 llama
a Gemini de verdad. Si esos servicios externos están saturados, la comprobación
se marca como **omitida** (no como fallo) y podés reintentarla en un minuto o
usar el modo simulación en la etapa 4.

## Interfaz

- Tema oscuro `slate` con acento `indigo`, móvil primero y estados de carga,
  vacío, error y resultado.
- Animaciones de **React Bits** copiadas al proyecto en
  `frontend/src/components/reactbits/` (`SpotlightCard`, `StarBorder`,
  `ClickSpark`). Son variantes sin dependencias: no se instaló ninguna librería
  de animación y el build sigue siendo ligero.
- Los datos de usuario nunca se insertan con `innerHTML`.

## Etapas

- [x] 1. Entorno instalado y verificado
- [x] 2. Estructura del proyecto y conexión frontend ↔ backend
- [x] 3. Backend y base de datos (tablas `negocios` y `prospectos`)
- [x] 4. Buscador de negocios (OpenStreetMap + modo simulación)
- [x] 5. Inteligencia artificial (auditoría web + informes con Gemini)
- [ ] 6. Generador de páginas web
- [ ] 7. Generador de propuestas
- [ ] 8. Dashboard
- [ ] 9. Automatización
- [ ] 10. Pruebas con negocios reales
- [ ] 11. Preparación comercial
