# Spec — Recordatorios automáticos de seguimiento

> Estado: aprobada por la instrucción del usuario de continuar la etapa 9.
> Etapa: 9

## Objetivo

Detectar fechas de próximo contacto que ya vencieron, son hoy o se acercan en
los próximos 7 días y mostrarlas en el panel para que el dueño decida qué hacer.

## Requisitos

| ID | Requisito | Criterio comprobable |
| --- | --- | --- |
| R1 | Detectar seguimientos | El panel separa vencidos, para hoy y próximos 7 días usando `proximo_contacto` |
| R2 | Mantener al usuario al mando | Cada aviso lleva a la ficha de ese prospecto; el sistema no cambia su estado ni sus datos |
| R3 | Excluir descartados | Los prospectos `rechazado` no aparecen en la agenda |
| R4 | Actualizar al consultar | La agenda se recalcula cada vez que se carga o actualiza el resumen |
| R5 | Mostrar nombres y fechas | Cada aviso identifica el negocio, estado y fecha programada |
| R6 | No hacer contacto saliente | No envía mensajes, no publica ni habilita integraciones de envío |
| R7 | Mantener el stack | No se agregan dependencias, tablas ni columnas |

## Reglas

- La fecha de referencia es la fecha local del servidor que ejecuta la agencia.
- Vencido: fecha anterior a hoy. Para hoy: fecha igual a hoy. Próximo: desde
  mañana hasta 7 días después, inclusive.
- Los clientes pueden tener seguimientos posteriores; solo se excluye el estado
  `rechazado`.
- La agenda se consulta dentro del resumen del dashboard y limita los registros
  a los que vencen hasta dentro de 7 días.

## Fuera de alcance

- Enviar correo, WhatsApp, SMS u otro mensaje.
- Notificaciones del sistema, tareas en segundo plano o ejecución con la app
  cerrada.
- Programar, completar o reprogramar contactos automáticamente.
