# Plan — <nombre de la función>

> Spec: `specs/<slug>/spec.md`
> Estado: borrador | aprobado

## 1. Archivos afectados

| Archivo              | Acción              | Por qué                  |
| -------------------- | ------------------- | ------------------------ |
| <ruta real>          | crear / modificar   | <motivo>                 |

## 2. Arquitectura

<Qué módulo asume la responsabilidad. Recordatorio: la lógica de negocio va en
`backend/app/services/`; routers y componentes solo orquestan y muestran.>

## 3. Decisiones

| Decisión            | Alternativa descartada | Porqué                       |
| ------------------- | ---------------------- | ---------------------------- |
| <qué se eligió>     | <qué no>               | <razón breve>                |

## 4. Riesgos

| Riesgo                          | Impacto        | Mitigación              |
| ------------------------------- | -------------- | ----------------------- |
| <qué puede fallar>              | alto/medio/bajo| <cómo se evita>         |

## 5. Pruebas

<Cómo se comprobará de verdad. Comandos exactos, rutas y datos esperados.
Si algo no se puede probar, decirlo explícitamente.>

## 6. Orden de trabajo

1. <paso pequeño y ejecutable>
2. <paso pequeño y ejecutable>
3. <verificación>

> Si aparece una dependencia nueva, un cambio de arquitectura o un borrado de
> datos, se pide aprobación antes de continuar.
