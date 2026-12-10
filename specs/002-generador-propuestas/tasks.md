# Tareas — Generador de propuestas comerciales

| # | Tarea | Hecho cuando | Estado |
| --- | --- | --- | --- |
| 1 | Crear modelo `Propuesta`, relación en `Negocio` y esquemas | La tabla se crea al arrancar y `NegocioSalida` trae `propuesta_id` y `fecha_propuesta` | Hecho |
| 2 | Escribir `services/propuestas.py` con el armado y la sincronización | Una prueba directa arma problemas, solución, funcionalidades, precio y mensaje sin FastAPI | Hecho |
| 3 | Crear `routers/propuestas.py` y registrarlo | `POST /api/negocios/{id}/propuesta`, `GET` y `PATCH /api/propuestas/{id}` responden por API | Hecho |
| 4 | Implementar `PATCH` con validaciones | Precio negativo y mensaje largo devuelven 422; id inexistente devuelve 404 | Hecho |
| 5 | Agregar métodos en `frontend/src/api.js` | Generar, obtener y guardar propuesta funcionan desde el frontend | Hecho |
| 6 | Crear `PropuestaModal.jsx` | Documento con problemas, solución, funcionalidades, precio y mensaje editables | Hecho |
| 7 | Conectar botones en tabla y tarjetas | `Generar propuesta` / `Ver propuesta` abren el modal en ambos formatos | Hecho |
| 8 | Agregar métrica y refresco en `Buscador.jsx` | El resumen muestra propuestas generadas y se actualiza al guardar | Hecho |
| 9 | Probar en navegador real | Generar, editar, guardar, reabrir y copiar mensaje a 360, 768 y escritorio sin errores de consola | Hecho |
| 10 | Escribir `pruebas/prueba-etapa7.ps1` | Al menos 40 comprobaciones pasan, incluida la limpieza de datos temporales | Hecho — 59/59 |
| 11 | Ejecutar `npm run build` | La compilación termina sin errores | Hecho |
| 12 | Actualizar documentación | README, `docs/producto.md`, `AGENTS.md` y `MEMORY.md` reflejan la etapa 7 | Hecho |
| 13 | Commit y subida automática | `git log origin/main` muestra el commit nuevo sin hacer `git push` a mano | Pendiente |

## Reglas

- Una tarea no mezcla backend, frontend y datos a la vez.
- "Hecho cuando" nunca dice "funciona": dice qué se ejecuta y qué se ve.
- Las tareas se marcan solo al verificarlas, no al escribirlas.
- Si una tarea se descubre innecesaria, se tacha con el motivo, no se borra.
- Al cerrar la última tarea: actualizar `MEMORY.md`.
