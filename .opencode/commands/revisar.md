---
description: Revisa un cambio y reporta hallazgos sin modificar nada
---

Revisa: $ARGUMENTS

**No modifiques archivos. Solo informa.**

Revisa en este orden:

1. **Spec y producto:** cumple lo pedido y no rompe `docs/producto.md`.
2. **Errores:** casos límite sin cubrir, validación de entrada, estados de
   error.
3. **Claridad:** duplicación, nombres confusos, responsabilidades mezcladas.
4. **Datos:** duplicados, migraciones, borrados, secretos expuestos.
5. **Interfaz:** estados (cargando, vacío, error, resultado), móvil,
   accesibilidad, textos en español.
6. **Pruebas:** qué se ejecutó de verdad y qué falta.

Devuelve los hallazgos agrupados por severidad:

- **Bloqueante:** no se puede integrar.
- **Importante:** debería corregirse antes de cerrar.
- **Menor:** mejora opcional.

Para cada hallazgo: archivo, línea aproximada, qué pasa y cómo comprobarlo.
Cierra con una recomendación: integrar, corregir o replantear.
