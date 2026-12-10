# Producto — Agencia Web IA

Reglas propias de esta aplicación. **Leer antes de tocar código.** Si algo de
aquí choca con `AGENTS.md` o con una spec, manda este documento en todo lo que
sea negocio, datos o uso del sistema.

## 1. Qué es y para quién

Plataforma que se ejecuta **en la computadora del dueño** y lo ayuda a llevar una
agencia web asistida por IA:

1. Buscar negocios por ubicación y categoría.
2. Recopilar información pública y autorizada.
3. Guardarlos en una base de datos.
4. Analizar su presencia digital.
5. Detectar oportunidades comerciales.
6. Generar una página web personalizada para cada negocio.
7. Generar una propuesta comercial con vista previa.
8. Preparar un mensaje personalizado.
9. Gestionar el seguimiento de cada potencial cliente.

Objetivo: reducir al mínimo el trabajo manual. El usuario es una sola persona y
es principiante en programación. La prioridad es **gratis o de bajo costo** y
**sin GPU dedicada**.

## 2. Módulos y requisitos

### A. Buscador de negocios

- El usuario elige: ciudad, barrio, categoría comercial, radio y cantidad.
- Debe usar **APIs oficiales o fuentes autorizadas**.
- **Prohibido** hacer scraping que incumpla las condiciones de Google Maps o de
  otras plataformas.
- Fuente elegida: **OpenStreetMap** (Nominatim para ubicar + Overpass para
  comercios). Es gratuita, legal y no requiere tarjeta.
- Google Places queda como **conector opcional futuro**; no se implementa sin
  decisión y clave del usuario.
- Debe existir un **modo simulación** para trabajar sin internet. Los datos
  simulados se marcan como tales (ver §4) y nunca se presentan como reales.
- Si OpenStreetMap no responde, se devuelve un error claro y se ofrece
  reintentar o usar el modo simulación. Nunca se inventan datos reales.

### B. Base de datos

Campos obligatorios por negocio: nombre, categoría, dirección, teléfono
público, página web, ubicación (latitud y longitud), horarios, fuente de
información, estado de análisis, potencial comercial y fecha de recopilación.

- **Evitar duplicados**: se rechaza un negocio si coincide la clave
  nombre + dirección (normalizados, sin tildes ni mayúsculas), el teléfono
  normalizado o el identificador de la fuente (`fuente` + `fuente_id`).
- Cada negocio genera **automáticamente un prospecto** en estado `nuevo`.
- SQLite ahora; posibilidad de migrar a PostgreSQL sin rehacer la lógica.

### C. Analizador con IA

Para cada negocio debe determinar: si tiene página web, si esa web es antigua o
mejorable, si tiene presencia digital, qué funcionalidades necesitaría, qué
diseño es apropiado para su rubro y qué oportunidad comercial representa.
Genera un **informe individual**.

### D. Generador de páginas web

- Una página personalizada por negocio, responsive, moderna y profesional.
- Contenido determinístico por rubro: gastronomía (menú, reservas), inmobiliaria
  (propiedades, filtros, formularios), barbería (servicios, reservas), gimnasio
  (planes, horarios), tienda (catálogo, contacto) y servicios como respaldo.
- La composición visual varía aleatoriamente entre modelos sencillos y paletas
  coordinadas. Por negocio recorre los cuatro modelos sin repetir ninguno de las
  tres versiones anteriores; la paleta tampoco se repite dos veces seguidas.
- Usa los datos públicos del negocio y, si existe, su último informe de IA.
- Cada página debe poder **visualizarse antes de publicarse**.
- La vista previa lleva un aviso visible y contenidos de ejemplo; no se inventan
  precios, platos ni propiedades.
- Cada regeneración crea una versión nueva y conserva las anteriores.
- El HTML se puede descargar. **No existe publicación automática.**

### E. Generador de propuestas

Una propuesta individual por negocio con: nombre del negocio, problemas
digitales detectados, solución propuesta, vista previa (captura o enlace),
funcionalidades recomendadas, **precio editable** y mensaje comercial
personalizado.

### F. Contacto y seguimiento

Panel de prospectos con estos estados, en este orden:

`nuevo` → `analizado` → `propuesta_generada` → `contactado` → `interesado` →
`cliente` → `rechazado`

- Se preparan correos y mensajes personalizados.
- **Prohibido el envío masivo y el contacto automático** sin autorización y
  revisión humana.
- El panel puede señalar automáticamente seguimientos vencidos, de hoy y de
  los próximos 7 días. El aviso solo organiza el trabajo: no cambia el estado,
  no reprograma fechas y no contacta al negocio.

## 3. Panel de control

Debe mostrar: total de negocios encontrados, negocios sin página web,
oportunidades detectadas, páginas generadas, propuestas pendientes, clientes
conseguidos e ingresos registrados. Con botones para ejecutar cada proceso
manualmente. Los ingresos registrados representan dinero realmente cobrado y
se guardan aparte del precio propuesto; ambos importes se expresan en USD.

## 4. Datos y convenciones reales del sistema

- **Estados de análisis:** `pendiente`, `analizado`, `error`.
- **Potencial comercial:** `desconocido`, `bajo`, `medio`, `alto`.
- **Fuentes registradas:** `manual`, `ejemplo`, `openstreetmap`, `simulacion`.
- Todo negocio simulado lleva `fuente = "simulacion"` y una nota que lo declara
  como dato de prueba no real.
- **Heurística provisional (etapas 4–5):** negocio sin web → potencial `alto`;
  con web → `desconocido` hasta el análisis de IA.
- **Rubros de página:** `gastronomia`, `inmobiliaria`, `barberia`, `gimnasio`,
  `tienda` y `servicios` (respaldo). Se detectan desde la categoría del negocio.
- **Versiones de página:** la tabla `paginas` guarda el HTML; el negocio expone
  la última con `pagina_id` y `fecha_pagina`. Borrar el negocio borra sus páginas.
- La generación de páginas no consume IA ni servicios externos: es local y
  gratuita. El contenido se mantiene; composición y paleta se eligen localmente
  al azar con reglas para variar entre versiones.
- La búsqueda ignora tildes, mayúsculas y el orden de las palabras.
- Los teléfonos se comparan solo por dígitos, quitando el prefijo internacional
  (598 de Uruguay o 54 de Argentina) y el 0 inicial.
- Los datos de ejemplo (`fuente = "ejemplo"`) usan teléfonos con bloque 555 de
  ficción, que no pertenecen a negocios reales.
- El país de las búsquedas se configura con `PAIS` en `backend/.env`
  (por defecto `Uruguay`).

## 5. Límites legales y éticos (no negociables)

- Solo información pública y autorizada; nada de scraping prohibido.
- Respetar privacidad, protección de datos y normas de comunicaciones
  comerciales.
- Ningún mensaje se envía solo: siempre pasa por revisión humana.
- No se publica ninguna web de un negocio sin su permiso.

## 6. Restricciones técnicas del producto

- Debe funcionar sin GPU dedicada y sin servicios de pago obligatorios.
- Docker **no** se usa; PostgreSQL **no** se usa todavía.
- La IA se consume por API en la nube (no modelos locales).
- La base y los archivos generados viven en la carpeta `datos/` y no se
  versionan.
- El sistema debe poder crecer por etapas sin rehacer lo anterior.
