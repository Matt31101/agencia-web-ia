# Cómo correr Agencia Web IA

Aplicación local de datos y clientes: negocios reales de OpenStreetMap, fichas
completas con ubicación directa, proceso comercial, WhatsApp e historial de
contactos. También audita gratis la web pública, extrae redes y datos extra y
analiza la competencia cercana con OpenStreetMap.

## Requisitos (una sola vez)

En Windows necesitás:

1. **Python 3.13 o superior** — https://www.python.org/downloads/
   (al instalar, marcá **«Add Python to PATH»**).
2. **Node.js 24 o superior** — https://nodejs.org/

No hace falta crear cuentas ni pagar nada para arrancar. Las claves de TomTom y
Geoapify son opcionales (solo activan «Actualizar datos gratis»).

## Arrancar (doble clic)

1. Descomprimí la carpeta `agencia-web` (o descargá el repositorio).
2. Si venís del ZIP para compartir, ya incluye `datos\agencia.db` con los
   **negocios reales de OpenStreetMap** cargados (hoy 91).
3. Hacé doble clic en **`iniciar.bat`**.
4. La primera vez crea el entorno de Python, instala dependencias y abre dos
   ventanas (backend y frontend). Puede tardar un par de minutos.
5. Se abre el navegador en **http://localhost:5173**.

Para cerrar la app, cerrá las dos ventanas nuevas (backend y frontend).

## Claves opcionales

Si querés que funcione el botón **«Actualizar datos gratis»** en cada ficha:

1. Creá una cuenta gratis en https://developer.tomtom.com/ y copiá tu clave.
2. Creá una cuenta gratis en https://myprojects.geoapify.com/ y copiá tu clave.
3. Pegalas en `backend\.env` (se crea solo la primera vez):
   ```env
   TOMTOM_API_KEY=tu_clave
   GEOAPIFY_API_KEY=tu_clave
   ```
4. Cerrá y volvé a abrir con `iniciar.bat`.

Sin claves la app funciona igual: podés buscar negocios en OpenStreetMap,
editar los datos a mano, usar WhatsApp, el proceso y el historial.

> Las claves son personales: no las compartas ni las subas a GitHub. El archivo
> `backend\.env` no se incluye en el ZIP para compartir.

## Si preferís arrancarlo a mano (2 terminales)

```powershell
# Terminal 1 - backend
cd C:\ruta\a\agencia-web
.\.venv\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --reload

# Terminal 2 - frontend
cd C:\ruta\a\agencia-web\frontend
npm install
npm run dev
```

Abrí http://localhost:5173. La API está en http://127.0.0.1:8000.

## Notas

- La base vive en `datos\agencia.db`. Si falta, se crea vacía al arrancar.
- La app no envía mensajes sola: WhatsApp se abre con el texto listo y vos
  revisás y enviás.
- Los datos de ejemplo/simulación no se muestran; solo se usan negocios reales.
