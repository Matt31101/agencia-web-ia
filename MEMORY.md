# MEMORY.md

_Actualizado: 2026-12-28. Reemplazar lo obsoleto; nunca datos sensibles._

## Estado actual
- Etapas 1–10 implementadas y verificadas; etapa 11 preparada.
- Etapa 7: propuesta editable por negocio (`propuestas`), armada con los datos,
  el último informe de IA y la última demo. Precio USD y mensaje editables,
  prospecto sincronizado, copia al portapapeles y confirmación al regenerar.
  Nada se envía ni se publica solo.
- Etapas 8–9: panel agregado y seguimiento de prospectos con estados, precio,
  próximos contactos, notas e ingreso cobrado; agenda de vencidos, hoy y
  próximos 7 días.
- Etapa 10: validación aislada con un negocio real de OpenStreetMap en backend
  y SQLite temporales; la base real no se tocó. No se llamó a Gemini ni al
  sitio del negocio.
- Etapa 11: checklist comercial interno y avisos de borrador/precio referencial.
  Faltan las decisiones comerciales del dueño.
- Generador web con 4 composiciones y 4 paletas; evita repetir modelo y paleta
  en versiones consecutivas.
- Exportación a Excel (`GET /api/negocios/exportar.xlsx`, botón en Negocios y
  `scripts/exportar-negocios.py` → `datos/negocios.xlsx`): 3 hojas (Negocios
  reales, Datos de prueba, Resumen), sin dependencias nuevas. Campo `correo`
  agregado con migración; 5 correos públicos de OSM completados en la base
  (104 negocios siguen intactos: 83 OSM, 10 ejemplo, 11 simulación).
- Automatización por escaneo: al buscar se completan campos vacíos de negocios
  existentes sin pisar datos ni perder el estado del prospecto, y se regenera
  solo `datos/negocios.xlsx` (la respuesta trae `actualizados` y
  `excel_actualizado`; si el Excel está abierto, la búsqueda igual se guarda).
- Pruebas: exportación 17/17; automatización aislada 14/14; etapa 7 59/59,
  etapa 6 54/54, etapa 5 31/31, etapa 4 12/12 (con OSM real) y etapa 3 20/20.
  `npm run build` OK.
- Revisado a 360, 768 px y escritorio sin desbordes ni errores de consola
  (exportación verificada también con openpyxl en carpeta temporal).
- Repo público: https://github.com/Matt31101/agencia-web-ia (push automático). Online: https://matt31101.github.io/agencia-web-ia/ (vitrina + recorrido) y /panel/ (demo con API en https://agencia-web-ia.onrender.com).

## Pendiente
1. Completar `docs/preparacion-comercial.md` con servicios, precios y plazos.
2. Rotar la clave de Gemini compartida por chat.
3. Decidir si se borran o unifican los 5 ejemplos viejos de Buenos Aires.
4. Google Maps: prohibido raspar; si el dueño quiere, conseguir clave de
   Google Places API (oficial, con facturación) y activar el conector. Places
   no devuelve correos; los correos salen de OSM o de la web pública.

## Decisiones
- OpenStreetMap (Nominatim + Overpass): gratis, legal y sin tarjeta.
- SQLite y migraciones propias; PostgreSQL/Alembic quedan para más adelante.
- Gemini `gemini-flash-lite-latest` por REST con `responseSchema`, sin SDK.
- Páginas con plantillas propias versionadas; nunca HTML generado por IA.
- Propuesta única editable por negocio, sin volver a llamar a Gemini al regenerar.
- `precio_propuesto` (referencia) separado de `ingreso_registrado_usd` (cobrado).
- Nada se publica ni se envía sin revisión humana.
- Excel propio con zipfile/XML (sin openpyxl en el proyecto); datos de prueba
  separados de negocios reales. Correo capturado de `email`/`contact:email`.

## Errores a evitar
- Enviar JSON sin UTF-8 desde PowerShell (corrompe tildes).
- Convertir a JSON respuestas HTML: mirar el `Content-Type`.
- Arrancar uvicorn sin `--reload` y olvidar reiniciarlo tras cambios.
- Abrir dos servidores Vite del mismo proyecto (`vite:command-lock`).
- Confiar en `ilike` para buscar sin tildes.
- Usar conteos absolutos en pruebas: la base acumula datos.

## Deuda técnica
- Pruebas solo en PowerShell con backend arriba; no hay pytest ni E2E.
- La auditoría web lee el HTML inicial y no ejecuta JavaScript.
