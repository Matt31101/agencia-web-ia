---
description: Reproduce, diagnostica y corrige un error sin ocultarlo
---

Error: $ARGUMENTS

1. **Reproduce** con el comando, la ruta o el clic exacto. Si no se reproduce,
   dilo antes de tocar nada.
2. **Encuentra la causa real** leyendo el código y los datos. Separa el síntoma
   de la causa; no parchees el síntoma.
3. **Explícala** en una frase simple antes de corregir.
4. **Corrige lo mínimo** necesario. No refactorices de paso ni cambies el
   comportamiento de otras funciones.
5. **Comprueba** con la misma reproducción y, si existe, con la prueba
   automatizada.

Reglas:

- Prohibido borrar datos, desactivar pruebas o silenciar el error.
- Si tras **2 intentos** no se resuelve: para, explica qué probaste y qué
  necesitas.
- Si el error viene de un dato de prueba y no de la lógica, dilo claramente.

Devuelve: causa, corrección, evidencia de la comprobación y efectos colaterales.
