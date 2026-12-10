# Panel online (demostración gratuita)

## Estado actual: publicado

- **Panel:** <https://matt31101.github.io/agencia-web-ia/panel/>
- **API:** <https://agencia-web-ia.onrender.com> (documentación en `/docs`)
- **Vitrina y recorrido:** <https://matt31101.github.io/agencia-web-ia/>
- **Código:** <https://github.com/Matt31101/agencia-web-ia>

Arquitectura:

```
GitHub Pages  →  vitrina + panel compilado (React) en /panel/
                        │  fetch a CORS
                        ▼
Render        →  API FastAPI + SQLite temporal, sembrada al arrancar
```

La base real del usuario (`datos/agencia.db`) no se sube ni se toca. La demo se
siembra sola con `SEMBRAR_DEMO=1`: 5 negocios de ejemplo, 3 páginas y
1 propuesta. No usa Gemini ni datos de clientes.

## Cómo se armó (referencia)

1. Cuenta gratuita en <https://render.com> con GitHub (sin tarjeta).
2. Blueprint sobre el repositorio: Render lee `render.yaml` y crea el servicio
   `agencia-web-ia` con `rootDir: backend`.
3. Variables definidas en `render.yaml`:
   - `SEMBRAR_DEMO=1`
   - `CORS_ORIGINS=https://matt31101.github.io,...`
   - `PYTHON_VERSION=3.13.4`
4. Publicación del frontend:

   ```powershell
   $env:VITE_API_URL = 'https://agencia-web-ia.onrender.com'
   .\scripts\publicar-pages.ps1
   ```

   El script compila el panel con base `/agencia-web-ia/panel/`, copia la
   vitrina y sube todo a la rama `gh-pages`.

## Actualizaciones

- **Backend:** cada `git push` a `main` hace que Render vuelva a desplegar y a
  sembrar la demo desde cero.
- **Frontend:** repetir el comando de publicación con `VITE_API_URL`.
- **Cambios de datos de ejemplo:** editar `backend/app/services/demo_publica.py`
  y `backend/app/services/datos_ejemplo.py`.

## Límites del plan gratuito (importante)

- El servicio **se duerme** tras 15 minutos sin visitas. La primera visita
  puede tardar hasta un minuto en despertarlo.
- El disco es **temporal**: al redesplegar o reiniciar, SQLite vuelve a los
  datos de ejemplo.
- No hay `GEMINI_API_KEY`: el botón de análisis con IA muestra el error
  previsto, sin gastar cuota.
- La API es pública y sin contraseña. Es una demostración: no cargar datos de
  clientes reales ni usarla para trabajar.
- Cualquier visitante puede generar páginas y propuestas de ejemplo; todo se
  pierde al reiniciar el servicio.

## Alternativas

PythonAnywhere (gratuito, disco persistente, configuración manual) o
Fly.io/Railway (requieren tarjeta). El proyecto no cambia: solo hay que definir
`DATABASE_URL`, `CORS_ORIGINS` y `SEMBRAR_DEMO`, y arrancar
`uvicorn app.main:app`.
