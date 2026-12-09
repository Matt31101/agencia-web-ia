# MEMORY.md

_Actualizado: 2026-12-08. Reemplazar lo obsoleto; nunca datos sensibles._

## Estado actual
- Etapas 1–5 completas y verificadas: entorno, estructura, tablas, CRUD,
  duplicados, buscador OpenStreetMap y análisis con IA.
- Base en uso con datos de ejemplo, OpenStreetMap y simulación; los conteos
  cambian con cada búsqueda.
- Pruebas de hoy: etapa 3 20/20, etapa 4 12/12 y etapa 5 31/31, repetidas.
- UI con React Bits sin dependencias (`SpotlightCard`, `StarBorder`,
  `ClickSpark`); `AnalisisModal.jsx` muestra puntaje, checklist y precio.
- Documentación del agente: `AGENTS.md`, `docs/`, `specs/_plantilla/`,
  `.opencode/commands/` y `.opencode/skills/diseno-web/`.

## En curso
- Nada bloqueado. Overpass falla a ratos (502) y Gemini puede dar 503;
  las pruebas lo marcan como omitido donde corresponde.

## Siguiente paso
1. Etapa 6: generador de webs y propuestas (spec con `/feature`).
2. Rotar la clave de Gemini compartida por chat y empezar a prospectar.

## Decisiones y porqué
- OpenStreetMap (Nominatim + Overpass) en vez de Google Places: gratis, sin
  tarjeta y legal; Google queda como conector opcional.
- SQLite y migraciones propias (`app/migraciones.py`) en vez de Alembic.
- `texto_busqueda` normalizada, porque SQLite no ignora tildes con `LIKE`.
- `PRAGMA foreign_keys=ON` para que el borrado en cascada no deje huérfanos.
- Teléfonos: se comparan sin prefijo 598/54; tolera datos de ambos países.
- Gemini `gemini-flash-lite-latest` por REST con `responseSchema`, sin SDK.
- React Bits solo en variantes sin dependencias, para no engordar el frontend.

## Errores a evitar
- Enviar JSON sin UTF-8 desde PowerShell (corrompe tildes).
- Borrar filas con SQL directo fuera del ORM.
- Arrancar uvicorn sin `--reload` y olvidar reiniciar tras cambiar el backend.
- Confiar en `ilike` para buscar sin tildes.
- Usar conteos absolutos en pruebas: la base acumula datos.
- Reiniciar Vite si sirve módulos viejos (caché/HMR).

## Deuda técnica
- Pruebas solo en PowerShell con el backend arriba; no hay pytest ni tests
  de interfaz automatizados.
- Quedan 11 filas de simulación de las pruebas (sirven de ejemplo).
- La auditoría web lee el HTML inicial y no ejecuta JavaScript.

## Dudas
- ¿Integramos Google Places más adelante?
- ¿Borramos los 5 ejemplos viejos cuando haya datos reales?
