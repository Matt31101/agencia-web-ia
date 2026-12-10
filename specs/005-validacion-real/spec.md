# Spec — Validación aislada con un negocio real

> Estado: aprobada por la instrucción del usuario de continuar la etapa 10.
> Etapa: 10

## Objetivo

Comprobar el flujo de generación local de una demo web y una propuesta usando
un negocio público ya presente en la base, sin cambiar la base original ni
contactar al negocio.

## Requisitos

| ID | Requisito | Criterio comprobable |
| --- | --- | --- |
| R1 | Elegir un negocio real existente | El origen del registro es OpenStreetMap y se conserva solo la información pública necesaria |
| R2 | Aislar los cambios | La API de verificación usa una base SQLite temporal, separada de `datos/agencia.db` |
| R3 | Generar demo | `POST /api/negocios/{id}/pagina` guarda una página en la base temporal |
| R4 | Generar propuesta | `POST /api/negocios/{id}/propuesta` produce una propuesta con datos del negocio y sin inventar precio si no hay análisis |
| R5 | Mantener límites externos | No llamar a Gemini ni al sitio web del negocio, no enviar mensajes ni publicar |
| R6 | Limpiar | Al terminar, detener el servidor temporal y borrar solo la base temporal creada para esta verificación |

## Fuera de alcance

- Ejecutar los scripts de etapas 3–7, que pueden escribir datos, hacer llamadas
  a OpenStreetMap/Gemini o editar registros.
- Probar el análisis IA en una empresa real; eso requiere una consulta externa y
  agrega un informe al historial del negocio.
- Cambiar, borrar o crear datos en la base real del usuario.
