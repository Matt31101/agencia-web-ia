# Tareas — Generador de páginas web

| # | Tarea | Hecho cuando | Estado |
| --- | --- | --- | --- |
| 1 | Crear modelo `Pagina` y relación con `Negocio` | La tabla `paginas` existe al arrancar y el borrado del negocio la elimina | Hecho |
| 2 | Crear esquemas de salida y `pagina_id` en el negocio | `/api/negocios` devuelve `pagina_id` y `fecha_pagina` | Hecho |
| 3 | Construir el generador HTML por rubro | Genera HTML válido para gastronomía, inmobiliaria, barbería, gimnasio, tienda y servicios | Hecho |
| 4 | Crear endpoints de generar, ver, descargar e historial | `POST` responde 201; `vista` responde `text/html`; `descargar` baja un archivo | Hecho |
| 5 | Integrar el modal de vista previa en React | Se genera y se ve la página desde la interfaz, con estados de carga y error | Hecho |
| 6 | Agregar botón y métrica en el listado | La tabla y las tarjetas muestran Generar/Ver demo; la métrica cuenta páginas | Hecho |
| 7 | Compilar y verificar en navegador | `npm run build` pasa y se ve bien en 360, 768 y escritorio sin errores de consola | Hecho |
| 8 | Crear y ejecutar `prueba-etapa6.ps1` | Todas las comprobaciones pasan, incluido el escapado y la cascada | Hecho — 54/54 |
| 9 | Actualizar README, producto, AGENTS y MEMORY | La etapa 6 figura terminada y la próxima es la 7 | Hecho |
| 10 | Commit y subida automática | `git log origin/main` muestra el commit nuevo sin hacer `git push` a mano | Hecho |
