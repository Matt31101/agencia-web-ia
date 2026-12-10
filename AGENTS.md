# AGENTS.md
## Proyecto

**Agencia Web IA**: plataforma local de un solo usuario que encuentra negocios,
analiza su presencia digital, genera páginas web y propuestas comerciales.
El dueño es **principiante en programación**: explica en simple, da pasos
comprobables y no des por sabido nada.

- **Tipo:** `web` (React + Vite + Tailwind / FastAPI + SQLite).
- **Reglas de negocio:** `docs/producto.md` → **lectura obligatoria** antes de
  tocar código de la aplicación.

## Fuentes de verdad (manda la de arriba)

1. `docs/constitution.md` (solo cambia con aprobación del usuario).
2. La spec activa en `specs/`.
3. `AGENTS.md`.
4. `MEMORY.md`.

En reglas de negocio y datos manda siempre `docs/producto.md`.

## Stack real

- Python 3.13.17 · FastAPI 0.166.0 · SQLAlchemy 2.1.10 · SQLite (`datos/agencia.db`).
- React 19.3.1 · Vite 8.4.2 · Tailwind 4.3.5 (sin `tailwind.config.js`).
- Node v24.20.0 · entorno aislado `.venv/` en la raíz.

## Estructura

```
backend/app/    main.py · config.py · database.py · migraciones.py · constantes.py
  routers/      health · negocios · prospectos · busqueda · analisis · paginas ·
                propuestas · dashboard
  models/       negocio · prospecto · analisis · pagina · propuesta
  schemas/      validación Pydantic · dashboard
  services/     normalizacion · negocios · buscador · datos_ejemplo ·
                analista · auditoria_web · generador_web · propuestas · dashboard
frontend/src/   App.jsx · api.js · components/ (Dashboard, SeguimientoProspectos)
datos/          agencia.db (no se versiona)
pruebas/        scripts PowerShell de verificación
```

## Comandos (PowerShell, desde la raíz)

- Entorno: `.\verificar-entorno.ps1`
- Backend: activar `.venv` → `cd backend` → `uvicorn app.main:app --reload`
  (sin `--reload`, los cambios no llegan al servidor).
- Frontend: `cd frontend` → `npm run dev` → http://localhost:5173
- Compilar frontend: `cd frontend` → `npm run build`
- Verificar: backend arriba → `.\pruebas\prueba-etapa3.ps1`,
  `prueba-etapa4.ps1`, `prueba-etapa5.ps1`, `prueba-etapa6.ps1` y
  `prueba-etapa7.ps1`.
- Documentación interactiva de la API: http://127.0.0.1:8000/docs

## Flujo

1. Leer `docs/producto.md`, `MEMORY.md` y la spec activa.
2. Explorar el código existente antes de escribir.
3. Planificar si el cambio toca más de 2 archivos, la base o la arquitectura.
4. Implementar en pasos pequeños y ejecutables.
5. Verificar de verdad: arrancar, probar, mostrar evidencia.
6. Actualizar `MEMORY.md` al terminar.

## Programación

- Una responsabilidad por módulo; nombres claros en español.
- Lógica de negocio en `backend/app/services/`; routers y componentes solo
  orquestan y muestran.
- Entrada validada con esquemas Pydantic.
- Cambios de esquema: campo en el modelo + entrada en `app/migraciones.py`.
  Nunca borrar datos para "arreglar" algo.
- Sin abstracciones ni dependencias nuevas sin necesidad y aprobación.
- API y mensajes de error en español, útiles para el usuario.

## Diseño (tipo `web`)

- Seguir el estilo existente: fondo `slate-950`, tarjetas `slate-900/60`,
  acento `indigo`, textos `slate-400`.
- Reutilizar `frontend/src/components/` y `api.js` antes de crear otros.
- Móvil primero; revisar 360 px, 768 px y escritorio.
- Cada vista con estados: cargando, vacío, error y resultado.
- HTML semántico; `button` para acciones, `a` para navegar.
- Foco visible, contraste AA, `label` en cada campo.
- Nunca insertar datos del usuario con `innerHTML`.
- Animaciones: reutilizar `frontend/src/components/reactbits/`; no añadir
  librerías de animación sin necesidad.

## Errores

Reproducir → encontrar la causa real → arreglar → comprobar.
Tras 2 intentos fallidos: parar y explicar qué falló.

## Límites

- Preguntar antes de añadir dependencias, cambiar arquitectura, modificar o
  borrar datos o archivos.
- Nunca guardar secretos en el repo: solo `backend/.env` (no versionado).
- No publicar webs ni enviar mensajes a negocios sin autorización humana.
- No afirmar que algo funciona si no se ejecutó.
- No tocar `.venv/`, `node_modules/`, `frontend/dist/` ni `datos/agencia.db`.
