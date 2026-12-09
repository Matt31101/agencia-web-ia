# MEMORY.md

_Actualizado: 2026-12-09. Reemplazar lo obsoleto; nunca datos sensibles._

## Estado actual
- Etapas 1–6 completas y verificadas: entorno, CRUD, duplicados, buscador
  OpenStreetMap, análisis con IA y generador de páginas.
- Etapa 6: plantillas determinísticas por rubro, HTML versionado en SQLite,
  vista previa en iframe, descarga y modal responsive. Nada se publica.
- Pruebas: etapa 6 54/54; etapas 3, 4 y 5 siguen pasando. `npm run build` OK.
- Navegador real en 360, 768 y escritorio: sin desbordes ni errores de consola.
- La base tiene 100 negocios y páginas demo creadas por el usuario; los conteos
  cambian con cada búsqueda y generación.

## En curso
- Nada bloqueado. Overpass falla a ratos (502) y Gemini puede dar 503; las
  pruebas lo marcan como omitido donde corresponde.

## Siguiente paso
1. Etapa 7: propuesta comercial con precio editable y mensaje personalizado.
2. Rotar la clave de Gemini compartida por chat y empezar a prospectar.

## Decisiones y porqué
- OpenStreetMap (Nominatim + Overpass) en vez de Google Places: gratis, sin
  tarjeta y legal; Google queda como conector opcional.
- SQLite y migraciones propias (`app/migraciones.py`) en vez de Alembic.
- `texto_busqueda` normalizada, porque SQLite no ignora tildes con `LIKE`.
- `PRAGMA foreign_keys=ON` para que el borrado en cascada no deje huérfanos.
- Gemini `gemini-flash-lite-latest` por REST con `responseSchema`, sin SDK.
- Páginas con plantillas HTML/CSS propias, no generadas por IA: rápidas, gratis,
  reproducibles y sin riesgo de HTML inválido.
- Cada regeneración guarda una versión nueva; la última se marca en el negocio.

## Errores a evitar
- Enviar JSON sin UTF-8 desde PowerShell (corrompe tildes).
- Convertir a JSON respuestas HTML en las pruebas: mirar el `Content-Type`.
- Arrancar uvicorn sin `--reload` y olvidar reiniciar tras cambiar el backend.
- Abrir dos servidores Vite del mismo proyecto: el segundo falla con
  `vite:command-lock`. Usar uno solo.
- Confiar en `ilike` para buscar sin tildes.
- Usar conteos absolutos en pruebas: la base acumula datos.

## Deuda técnica
- Pruebas solo en PowerShell con el backend arriba; no hay pytest ni tests de
  interfaz automatizados.
- La auditoría web lee el HTML inicial y no ejecuta JavaScript.

## Dudas
- ¿Integramos Google Places más adelante?
- ¿Unificamos o borramos los 5 ejemplos viejos duplicados de Buenos Aires?
