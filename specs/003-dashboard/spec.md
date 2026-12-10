# Spec — Dashboard y seguimiento comercial

> Estado: aprobada por la instrucción del usuario de continuar la etapa 8.
> Etapa: 8
> Spec anterior: `specs/002-generador-propuestas/spec.md`

## 1. Objetivo

Mostrar un resumen fiable del negocio y permitir llevar manualmente cada
prospecto desde una vista de seguimiento. No se contacta a negocios ni se
publican páginas automáticamente.

## 2. Requisitos

| ID | Requisito | Criterio comprobable |
| --- | --- | --- |
| R1 | Mostrar las métricas del producto | El dashboard presenta negocios totales, negocios sin web, oportunidades de potencial medio/alto, páginas demo generadas, propuestas pendientes, clientes e ingresos registrados |
| R2 | Contar páginas generadas | Se cuentan las versiones guardadas, de acuerdo con el historial actual de páginas |
| R3 | Separar oferta e ingreso real | `precio_propuesto` conserva el valor ofrecido; `ingreso_registrado_usd` guarda dinero efectivamente cobrado, puede quedar vacío y no cambia al editar la oferta |
| R4 | Registrar ingresos sin borrar datos | Se agrega una columna nullable mediante migración aditiva; los prospectos existentes quedan sin ingreso registrado |
| R5 | Ver y filtrar prospectos | El usuario puede listar todos los prospectos y filtrarlos por estado y nombre del negocio |
| R6 | Editar seguimiento | Se puede guardar estado, precio propuesto, ingreso cobrado, notas y fecha del próximo contacto |
| R7 | Mantener orden de estados | Se usa el orden definido en `docs/producto.md`: nuevo, analizado, propuesta generada, contactado, interesado, cliente y rechazado |
| R8 | Navegar entre secciones | El encabezado permite ir al panel, al buscador existente y al seguimiento de prospectos |
| R9 | Manejar estados de interfaz | Panel y seguimiento muestran cargando, error con reintento, vacío y resultados |
| R10 | Mantener revisión humana | No se añade envío, publicación ni contacto automático |

## 3. Definiciones de las métricas

- **Oportunidades:** negocios con potencial `medio` o `alto`; la tarjeta aclara
  el criterio.
- **Páginas demo generadas:** cantidad de filas de la tabla `paginas`; cada
  regeneración es una nueva versión y suma al historial.
- **Propuestas pendientes:** prospectos cuyo estado actual es
  `propuesta_generada`.
- **Clientes:** prospectos en estado `cliente`.
- **Ingresos registrados:** suma de `ingreso_registrado_usd` informado a mano.
  Es dinero cobrado, no una propuesta ni una venta estimada.

## 4. Arquitectura

- Servicio `services/dashboard.py` calcula métricas mediante consultas
  agregadas; no descarga todos los negocios para contarlos.
- Router `GET /api/dashboard/resumen` expone el resumen.
- La tabla `prospectos` recibe `ingreso_registrado_usd FLOAT NULL` mediante
  `app/migraciones.py`.
- `PATCH /api/prospectos/{id}` ya actualiza seguimiento; se amplía su esquema
  para validar y guardar el ingreso real (valor no negativo).
- La interfaz agrega navegación, un panel y una vista de seguimiento. Reutiliza
  `api.js` y los endpoints de prospectos existentes.
- No se agregan dependencias.

## 5. Fuera de alcance

- Enviar correos, WhatsApp o mensajes desde el sistema.
- Registrar facturas, cuotas, impuestos, gastos o distintos tipos de moneda.
- Cambiar el historial de propuestas, páginas o prospectos.
- Automatizar seguimientos o publicar webs.
