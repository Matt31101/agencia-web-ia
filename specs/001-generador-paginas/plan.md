# Plan — Generador de páginas web

> Spec: `specs/001-generador-paginas/spec.md`
> Estado: ejecutado (2026-12-09)

## 1. Archivos afectados

| Archivo | Acción | Por qué |
| --- | --- | --- |
| `backend/app/models/pagina.py` | crear | Tabla de versiones de páginas |
| `backend/app/models/negocio.py` | modificar | Relación e id de la última página |
| `backend/app/models/__init__.py` | modificar | Registrar el modelo |
| `backend/app/schemas/pagina.py` | crear | Salida de la API |
| `backend/app/schemas/negocio.py` | modificar | `pagina_id` y `fecha_pagina` |
| `backend/app/services/generador_web.py` | crear | Construir el HTML por rubro |
| `backend/app/routers/paginas.py` | crear | Generar, previsualizar y descargar |
| `backend/app/main.py` | modificar | Registrar el router |
| `frontend/src/api.js` | modificar | Métodos de página |
| `frontend/src/components/PaginaModal.jsx` | crear | Vista previa y acciones |
| `frontend/src/components/TablaNegocios.jsx` | modificar | Botón Generar/Ver demo |
| `frontend/src/components/Buscador.jsx` | modificar | Estado del modal y métrica |
| `frontend/index.html` | modificar | Favicon propio (evita el 404 del navegador) |
| `pruebas/prueba-etapa6.ps1` | crear | Verificación automática |
| `README.md`, `docs/producto.md`, `AGENTS.md`, `MEMORY.md` | modificar | Documentación |

## 2. Arquitectura

- `generador_web.py` concentra las plantillas, la selección de rubro y el
  escapado. No conoce FastAPI ni la base.
- `routers/paginas.py` busca el negocio, llama al generador y guarda la versión.
- El HTML se guarda en la tabla `paginas` (Text), no en archivos sueltos. Así la
  vista previa y la descarga usan la misma fuente de verdad y el borrado en
  cascada funciona.
- El frontend solo pide metadatos y muestra el HTML en un iframe apuntando a
  `/api/paginas/{id}/vista`.
- No se agrega ninguna dependencia: se usa HTML, CSS y Python estándar.

## 3. Decisiones

| Decisión | Alternativa descartada | Porqué |
| --- | --- | --- |
| Plantillas determinísticas por rubro | Pedirle el HTML entero a Gemini | Más rápido, gratis, reproducible y sin riesgo de HTML inválido |
| Guardar versiones en SQLite | Un solo archivo que se sobrescribe | Conserva el trabajo anterior y permite comparar |
| Iframe con URL del backend | Renderizar el HTML con `dangerouslySetInnerHTML` | Aísla estilos/scripts y evita inyección en la app React |
| Contenido de ejemplo marcado | Inventar menús, precios y propiedades | No se presentan datos falsos como reales |
| WhatsApp como contacto | Formulario sin backend | Es lo que el negocio ya usa y funciona sin servidor de correo |

## 4. Riesgos

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| XSS por nombres o notas | alto | `html.escape` en todos los textos y atributos |
| Iframe rompe el diseño | bajo | `sandbox`, ancho completo y altura fija con scroll |
| Categorías no reconocidas | medio | Grupo `servicios` como respaldo |
| HTML demasiado grande | bajo | Plantilla única y textos cortos; se mide en la prueba |
| El usuario cree que ya está publicado | alto | Aviso "Vista previa" y ningún endpoint de publicación |

## 5. Pruebas

- `pruebas/prueba-etapa6.ps1`: crea un negocio temporal, genera, previsualiza,
  descarga, regenera, comprueba el escapado y elimina el negocio (cascada).
- `npm run build` para el frontend.
- Navegador real en 360 px, 768 px y escritorio: generar una página, verla,
  abrirla en pestaña y comprobar que no hay errores de consola.

## 6. Orden de trabajo

1. Modelo, esquema y relación con el negocio.
2. Generador HTML y endpoints.
3. Reiniciar backend y probar con `Invoke-RestMethod`/httpx.
4. Modal, botones y métrica en el frontend.
5. Compilar y verificar en el navegador.
6. Prueba automática de la etapa 6.
7. Documentación, commit y subida automática.
