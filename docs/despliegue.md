# Publicar el panel online (demostración gratuita)

Objetivo: que cualquier persona abra el panel desde un enlace, con datos de
ejemplo, sin instalar nada. La API se publica en **Render** (plan gratuito, sin
tarjeta) y la interfaz en **GitHub Pages**, que ya está configurado.

```
GitHub Pages  →  vitrina + panel compilado (React)
                        │  llamadas fetch
                        ▼
Render        →  API FastAPI + SQLite temporal, sembrada al arrancar
```

## Qué ya está preparado en el repositorio

- `render.yaml`: crea el servicio web, instala `backend/requirements.txt`,
  arranca `uvicorn` en el puerto que Render asigna y revisa `/api/salud`.
- `SEMBRAR_DEMO=1`: al arrancar con la base vacía carga los 5 negocios de
  ejemplo, 3 páginas demo y 1 propuesta. No usa Gemini ni datos reales.
- `CORS_ORIGINS` incluye `https://matt31101.github.io`.
- `frontend/src/api.js` toma `VITE_API_URL` al compilar.
- `scripts/publicar-pages.ps1` publica el panel en `/panel/` cuando existe
  `VITE_API_URL`.

## Paso 1 — Crear la cuenta en Render (una vez)

1. Entrar en <https://render.com> y elegir **Get Started**.
2. Registrarse con **GitHub** (no pide tarjeta para el plan free).
3. Autorizar el acceso a los repositorios.

## Paso 2 — Desplegar el backend (una vez)

1. Abrir este enlace directo:

   <https://render.com/deploy?repo=https://github.com/Matt31101/agencia-web-ia>

2. Render detecta `render.yaml` y muestra el servicio `agencia-web-ia`.
3. Pulsar **Apply** o **Deploy Blueprint**.
4. Esperar 2–4 minutos. La primera compilación instala Python y las
   dependencias.
5. Copiar la dirección del servicio, con esta forma:

   `https://agencia-web-ia.onrender.com`

   Si el nombre estaba ocupado, Render agrega un sufijo (`-abc1`). Usar la URL
   que muestre el panel de Render.

Comprobación: abrir `https://agencia-web-ia.onrender.com/api/salud` y ver
`"base_datos":"ok"` con `"negocios":5`.

## Paso 3 — Publicar el panel apuntando a esa API

En PowerShell, desde `C:\Users\Usuario\agencia-web`:

```powershell
$env:VITE_API_URL = 'https://agencia-web-ia.onrender.com'
.\scripts\publicar-pages.ps1
```

Reemplazar la URL por la real. El script compila el panel con esa dirección y
sube todo a la rama `gh-pages`.

Resultado:

- Panel online: `https://matt31101.github.io/agencia-web-ia/panel/`
- Vitrina: `https://matt31101.github.io/agencia-web-ia/`

## Actualizaciones

- **Backend:** cada `git push` a `main` hace que Render vuelva a desplegar.
- **Frontend:** volver a ejecutar `.\scripts\publicar-pages.ps1` con
  `VITE_API_URL` definido.

## Límites del plan gratuito (importante)

- El servicio **se duerme** tras 15 minutos sin visitas. La primera visita
  puede tardar hasta un minuto en despertarlo.
- El disco es **temporal**: al redesplegar o reiniciar, SQLite vuelve a
  empezar. Al arrancar se siembran otra vez los datos de ejemplo.
- No se configura `GEMINI_API_KEY`: el botón de análisis con IA muestra el
  error previsto sin gastar cuota.
- La API es pública y sin contraseña. Es una demostración: no cargar datos de
  clientes reales ni usar esa base para trabajar.
- La base real del usuario (`datos/agencia.db`) no se sube ni se toca.

## Si Render cambia las condiciones

Alternativas con Python y SQLite: PythonAnywhere (gratuito, disco persistente,
configuración manual) o Fly.io/Railway (requieren tarjeta). El resto del
proyecto no cambia: solo hay que definir `DATABASE_URL`, `CORS_ORIGINS` y
`SEMBRAR_DEMO`, y arrancar `uvicorn app.main:app`.
