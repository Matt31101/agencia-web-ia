---
description: Implementa una tarea concreta siguiendo la spec activa
---

Implementa: $ARGUMENTS

Antes de escribir:

1. Lee `docs/producto.md`, `MEMORY.md` y la spec, plan y tareas que
   correspondan.
2. Localiza en el código lo que ya existe y reutilízalo.
3. Si falta una decisión que cambia el comportamiento, pregunta antes de
   asumirla.

Mientras implementas:

- Pasos pequeños; un cambio coherente por vez.
- Lógica de negocio en `backend/app/services/`; routers y componentes solo
  orquestan y muestran.
- Cambios de base de datos: campo en el modelo + entrada en
  `app/migraciones.py`, sin borrar datos.
- Respeta el estilo visual y los componentes existentes.
- Nada de dependencias nuevas sin aprobación.

Al terminar:

- Ejecuta la verificación real que corresponda y muestra la evidencia.
- Marca la tarea como hecha solo si se comprobó.
- Actualiza `MEMORY.md`.

Devuelve: qué cambió, cómo se probó, qué queda pendiente y qué riesgo ves.
