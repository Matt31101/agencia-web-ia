# MEMORY.md

_Actualizado: 2026-12-08. Reemplazar lo obsoleto; nunca datos sensibles._

## Estado actual
- Etapas 1–4 completas y verificadas: entorno, estructura, tablas, CRUD,
  duplicados, migraciones y buscador OpenStreetMap.
- Base: 27 negocios y 27 prospectos (5 ejemplo, 11 OSM, 11 simulación).
- Pruebas de hoy: `prueba-etapa3` 20/20 y `prueba-etapa4` 12/12, repetidas.
- UI con React Bits sin dependencias nuevas (`SpotlightCard`, `StarBorder`,
  `ClickSpark`) en `frontend/src/components/reactbits/`.
- Documentación del agente: `AGENTS.md`, `docs/`, `specs/_plantilla/`,
  `.opencode/commands/` y `.opencode/skills/diseno-web/`.

## En curso
- Nada bloqueado. Overpass falla a ratos (502); la prueba lo marca como
  omitido y el backend prueba 3 espejos antes de rendirse.

## Siguiente paso
1. Etapa 5 (IA): **PENDIENTE** de la clave de API del usuario.
2. Crear la spec real con `/feature` antes de implementar.

## Decisiones y porqué
- OpenStreetMap (Nominatim + Overpass) en vez de Google Places: gratis, sin
  tarjeta y legal; Google queda como conector opcional.
- SQLite y migraciones propias (`app/migraciones.py`) en vez de Alembic.
- `texto_busqueda` normalizada, porque SQLite no ignora tildes con `LIKE`.
- `PRAGMA foreign_keys=ON` para que el borrado en cascada no deje huérfanos.
- Teléfonos simulados con bloque por categoría: evita falsos duplicados.
- React Bits solo en variantes sin dependencias (CSS/JS), para no engordar el
  frontend.

## Errores a evitar
- Enviar JSON sin UTF-8 desde PowerShell: guardó `PanaderÃ­a` (ya reparado).
- Borrar filas con SQL directo fuera del ORM.
- Arrancar uvicorn sin `--reload` y olvidar reiniciar tras cambiar el backend.
- Confiar en `ilike` para buscar sin tildes.
- Usar conteos absolutos en pruebas: la base acumula datos.

## Deuda técnica
- Pruebas solo en PowerShell con el backend arriba; no hay pytest ni tests de
  interfaz automatizados.
- Quedan 11 filas de simulación de las pruebas.

## Dudas
- ¿Integramos Google Places más adelante?
- ¿Borramos los datos de simulación antes de la etapa 5?
