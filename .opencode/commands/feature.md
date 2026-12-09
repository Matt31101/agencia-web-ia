---
description: Planifica una función nueva (spec, plan y tareas) sin tocar código
---

Actúa como arquitecto de producto. Función a planificar: $ARGUMENTS

1. Lee `docs/constitution.md`, `docs/producto.md`, `MEMORY.md` y la estructura
   real del proyecto.
2. Explora el código que se reutiliza o se ve afectado. No supongas que algo no
   existe sin comprobarlo.
3. Crea `specs/<slug>/spec.md`, `plan.md` y `tasks.md` partiendo de
   `specs/_plantilla/`.
4. Incluye requisitos con ID y criterio comprobable, diseño con estados
   (cargando, vacío, error, resultado), casos límite y fuera de alcance.
5. Escribe `PENDIENTE` en todo dato que no conozcas. No inventes rutas,
   versiones ni comandos.

Reglas de este comando:

- **No modifiques código, pruebas ni datos.**
- **No añadas dependencias.**
- Pregunta solo lo que bloquea el diseño; el resto queda como duda abierta.

Devuelve: resumen de la función, archivos creados, dudas y el primer paso.
