# Spec — Generador de propuestas comerciales

> Estado: aprobada
> Etapa: 7
> Spec anterior: `specs/001-generador-paginas/spec.md`

## 1. Objetivo

Armar una propuesta comercial individual para cada negocio, usando sus datos
públicos, el último informe de IA y la demo web si existe. El dueño puede revisar
la propuesta, editar el precio y el mensaje, y copiar el mensaje para enviarlo a
mano. Nada se envía ni se publica automáticamente.

Se considera resuelto cuando, desde la tabla de negocios, se puede abrir
**Generar propuesta**, ver el contenido, guardar un precio y un mensaje propios, y
volver a abrir la propuesta sin perder esos cambios.

## 2. Usuarios

- **Dueño de la agencia** (principiante): prepara la propuesta y decide cuándo y
  cómo contactar al negocio.
- **Negocio prospecto** (indirecto): recibe una propuesta clara, todavía revisada
  por una persona.

## 3. Requisitos

| ID  | Requisito | Criterio comprobable |
| --- | --- | --- |
| R1  | Generar una propuesta desde los datos del negocio | `POST /api/negocios/{id}/propuesta` responde 200 con `id`, `titulo`, `problemas`, `solucion`, `funcionalidades`, `precio` y `mensaje` |
| R2  | Usar el último informe de IA cuando existe | Con informe, `usa_analisis = true`, `analisis_id` no es nulo y los problemas salen de sus debilidades |
| R3  | Funcionar sin informe de IA | Sin informe, `usa_analisis = false` y la propuesta usa problemas genéricos honestos; no inventa datos |
| R4  | Vincular la demo web cuando existe | Con página, `pagina_id` apunta a la última versión; sin página, queda nulo y la propuesta lo indica |
| R5  | Permitir editar precio y mensaje | `PATCH /api/propuestas/{id}` guarda `precio` y `mensaje`; al reabrir se ven los valores guardados |
| R6  | Mantener una sola propuesta por negocio | Dos generaciones seguidas devuelven el mismo `id` y no crean filas duplicadas |
| R7  | Sincronizar el prospecto | Al generar, un prospecto `nuevo` o `analizado` pasa a `propuesta_generada` y el precio se copia en `precio_propuesto` |
| R8  | No enviar ni publicar nada | No hay endpoint de envío; el mensaje solo se copia al portapapeles para revisión humana |
| R9  | Mostrar la propuesta en la interfaz | Modal con problemas, solución, funcionalidades, precio editable, mensaje editable y enlace a la demo |
| R10 | Respetar móvil y escritorio | Se ve bien a 360 px, 768 px y escritorio, sin desbordes ni errores de consola |
| R11 | Borrar en cascada | Al borrar el negocio desaparecen su propuesta, su página y su prospecto |
| R12 | Validar entradas y errores | Negocio inexistente: 404; propuesta inexistente: 404; precio negativo: 422; mensaje demasiado largo: 422 |

## 4. Diseño

### Pantallas o mecánicas

- **Listado de negocios:** en **Acciones** aparece `Generar propuesta` o
  `Ver propuesta`, tanto en la tabla como en las tarjetas.
- **Modal de propuesta:** cabecera con nombre, rubro, ubicación y fecha. Cuerpo
  con problemas detectados, solución, funcionalidades incluidas y enlace **Ver
  página demo** si existe. Columna derecha con precio en USD editable, mensaje
  editable, botón **Copiar mensaje** y botón **Guardar cambios**.
- **Propuesta generada:** se muestra como documento de vista previa dentro del
  modal. No se genera un PDF ni un archivo aparte en esta etapa.
- **Regenerar:** reemplaza el contenido y vuelve a calcular el precio sugerido;
  pide confirmación porque descarta el precio y el mensaje editados.

### Estados

- **Cargando:** esqueleto del documento.
- **Vacío:** "Todavía no generaste una propuesta para este negocio" con botón
  **Generar propuesta**. Si no hay informe de IA, avisa que será una propuesta
  básica y ofrece **Analizar con IA**.
- **Error:** mensaje en español y botón **Reintentar**.
- **Resultado:** documento con precio y mensaje editables, estado **Guardado** y
  enlace a la demo.
- **Sin demo:** aviso dentro de la propuesta con botón **Generar demo**.

### Controles

- `Generar propuesta` / `Ver propuesta` en tabla y tarjetas.
- `Generar propuesta`, `Guardar cambios`, `Copiar mensaje`, `Volver a generar`,
  `Ver página demo`, `Generar demo`, `Analizar con IA`, `Cerrar`.
- Campo numérico **Precio (USD)** y textarea **Mensaje para el negocio**.

## 5. Casos límite

- Negocio sin informe: propuesta básica, sin precios inventados; el precio queda
  vacío para que lo defina el dueño.
- Negocio sin demo: se omite el enlace y se muestra el aviso para generarla.
- Informe con precio en formato inesperado: el precio queda vacío; no se rompe.
- Mensaje vacío: se permite guardar, pero la interfaz lo marca como vacío.
- Propuesta existente y regeneración: se conserva el mismo `id`, se reemplazan
  los textos y el precio vuelve al sugerido.
- Prospecto ya contactado, interesado o cliente: no se baja su estado; solo se
  actualiza el precio si se guardó uno.
- Negocio o propuesta inexistente: 404 con mensaje claro.

## 6. Fuera de alcance

- Enviar correos, WhatsApp o mensajes automáticamente.
- Publicar la propuesta o la demo en internet.
- Generar PDF, firma digital o presupuesto contable.
- Historial de versiones de propuestas: hay una propuesta editable por negocio.
- Editar problemas, solución o funcionalidades a mano; solo precio y mensaje.
- Cambiar la moneda: se usa USD, igual que el precio sugerido por la IA.
- Dashboard y automatizaciones (etapas 8 y 9).

## 7. Dudas abiertas

- Ninguna que bloquee la implementación. El envío real y la publicación se
  resolverán en etapas posteriores.
