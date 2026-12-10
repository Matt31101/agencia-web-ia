# Spec — Generador de páginas web

> Estado: implementada (2026-12-09)
> Etapa: 6
> Spec anterior: `specs/` (ninguna; etapas 1–5 sin spec formal)

## 1. Objetivo

Generar una página web de demostración para cada negocio, adaptada a su rubro y
a los datos públicos que ya tenemos. El dueño de la agencia puede verla antes de
publicarla y descargarla. No se publica nada automáticamente.

Se considera resuelto cuando, desde la interfaz, se puede pulsar **Generar web**,
ver la página en una vista previa real y volver a generarla sin perder el
historial anterior.

## 2. Usuarios

- **Dueño de la agencia** (principiante): genera y revisa la página antes de
  mostrarla a un cliente.
- **Negocio prospecto** (indirecto): recibe una propuesta visual, todavía no
  publicada.

## 3. Requisitos

| ID  | Requisito | Criterio comprobable |
| --- | --- | --- |
| R1  | Generar una página por negocio desde sus datos, sin llamar a servicios externos | `POST /api/negocios/{id}/pagina` responde 201 con `id`, `titulo`, `slug` y URL de vista |
| R2  | La página es HTML autocontenido, responsive y sin JavaScript | El HTML incluye `<!doctype html>`, `meta viewport` y no contiene `<script>` |
| R3  | Se puede previsualizar antes de publicar | `GET /api/paginas/{id}/vista` devuelve `text/html` y la interfaz la muestra en un iframe |
| R4  | Usa el último análisis de IA si existe, y funciona sin él | `usa_analisis` es `true` con informe y `false` sin informe; en ambos casos responde 201 |
| R5  | Se adapta al rubro | Gastronomía muestra menú/reservas; inmobiliaria, propiedades; barbería, servicios; gimnasio, planes; tienda, catálogo; otro, servicios |
| R6  | Muestra los datos reales del negocio | El HTML contiene nombre, dirección, teléfono, horarios y enlace de WhatsApp/Mapa cuando existen |
| R7  | Marca claramente que es una vista previa con contenido de ejemplo | El HTML incluye un aviso visible de vista previa y no inventa precios ni platos concretos |
| R8  | Guarda historial de versiones y muestra la última | Dos generaciones crean dos filas; el listado del negocio trae `pagina_id` de la última |
| R9  | Permite descargar el HTML | `GET /api/paginas/{id}/descargar` responde con `Content-Disposition: attachment` |
| R10 | Escapa los datos y no publica nada | Un nombre con `<script>` aparece escapado; no existe endpoint de publicación |
| R11 | Las demos alternan composiciones visuales sencillas | Cada negocio recorre los modelos editorial, centrado, asimétrico y panorámico antes de repetir un modelo reciente |
| R12 | Las demos combinan cinco paletas coordinadas | Cada modelo selecciona una paleta al azar; no repite la paleta de la versión inmediatamente anterior |
| R13 | El diseño cambia sin alterar datos del negocio | Cada versión conserva contenido, rubro, navegación y datos; el HTML guarda su modelo y paleta dentro del propio archivo |
| R14 | No inventa inventario inmobiliario para completar el diseño | Las composiciones son abstractas y las fichas inmobiliarias siguen identificadas como espacios de ejemplo sin precios ni propiedades falsas |

## 4. Diseño

### Pantallas o mecánicas

- **Listado de negocios:** en la columna **Web** aparece un botón `Generar demo`
  (si no hay página) o `Ver demo` (si ya existe).
- **Modal de página:** cabecera con nombre, rubro y fecha; iframe grande con la
  página; botones **Abrir en pestaña**, **Descargar HTML**, **Volver a generar**
  y **Cerrar**.
- **Página generada:** barra de vista previa, portada, servicios, sección
  específica del rubro, beneficios, contacto y pie. El CSS propio cambia entre
  composiciones y paletas sin alterar el orden sencillo del contenido.

### Estados

- **Cargando:** esqueleto del iframe y texto "Preparando la vista previa".
- **Vacío:** "Todavía no generaste una página para este negocio" con botón
  **Generar página**.
- **Error:** mensaje en español y botón **Reintentar**.
- **Resultado:** iframe con la página, fecha de generación y botón **Volver a
  generar**.

### Controles

- `Generar demo` / `Ver demo` en la tabla y en las tarjetas.
- `Generar página`, `Volver a generar`, `Abrir en pestaña`, `Descargar HTML`,
  `Cerrar`.

## 5. Casos límite

- Negocio sin teléfono, sin horarios o sin dirección: se omiten esos bloques,
  sin dejar textos vacíos ni enlaces rotos.
- Negocio sin análisis de IA: se usan textos genéricos del rubro y
  `usa_analisis = false`.
- Nombre o notas con caracteres especiales: se escapan con `html.escape`.
- Generar dos veces: se crea una versión nueva; no se borra la anterior.
- Negocio inexistente: 404 con mensaje claro.
- Página inexistente: 404 con mensaje claro.
- Rubro desconocido: plantilla genérica de servicios.

## 6. Fuera de alcance

- Publicar en internet, dominio propio, hosting o DNS.
- Subir fotos, logo o archivos del negocio.
- Editar el texto de la página a mano o con IA dentro de esta etapa.
- Formularios con envío real (se usa WhatsApp; el formulario queda para la
  etapa de publicación).
- Enviar la propuesta o el enlace al negocio automáticamente.
- Generar la propuesta comercial con precio editable (Etapa 7).

## 7. Dudas abiertas

- Ninguna que bloquee la implementación. Las fotos y la publicación se
  resolverán en etapas posteriores.

## 8. Resultado

- Implementada el 2026-12-09.
- `pruebas/prueba-etapa6.ps1`: **54/54** comprobaciones correctas.
- `npm run build`: correcto.
- Navegador real en 360 px, 768 px y escritorio: sin desbordes horizontales ni
  errores de consola; vista previa, regeneración y acciones verificadas.
