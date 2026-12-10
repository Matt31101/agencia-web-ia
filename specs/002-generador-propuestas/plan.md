# Plan — Generador de propuestas comerciales

> Spec: `specs/002-generador-propuestas/spec.md`
> Estado: aprobado

## 1. Archivos afectados

| Archivo | Acción | Por qué |
| --- | --- | --- |
| `backend/app/models/propuesta.py` | crear | Tabla de propuestas, una por negocio |
| `backend/app/models/negocio.py` | modificar | Relación uno a uno y `propuesta_id` |
| `backend/app/models/__init__.py` | modificar | Registrar el modelo |
| `backend/app/schemas/propuesta.py` | crear | Salida y edición de la propuesta |
| `backend/app/schemas/negocio.py` | modificar | `propuesta_id` y `fecha_propuesta` |
| `backend/app/services/propuestas.py` | crear | Armar el contenido y sincronizar el prospecto |
| `backend/app/routers/propuestas.py` | crear | Generar, consultar y editar |
| `backend/app/main.py` | modificar | Registrar el router |
| `frontend/src/api.js` | modificar | Métodos y estado de error con código HTTP |
| `frontend/src/components/PropuestaModal.jsx` | crear | Documento editable y vista previa |
| `frontend/src/components/TablaNegocios.jsx` | modificar | Botón Generar/Ver propuesta |
| `frontend/src/components/Buscador.jsx` | modificar | Estado del modal y métrica |
| `pruebas/prueba-etapa7.ps1` | crear | Verificación automática |
| `README.md`, `docs/producto.md`, `AGENTS.md`, `MEMORY.md` | modificar | Documentación al cerrar |

## 2. Arquitectura

- `services/propuestas.py` concentra las reglas: qué problemas mostrar, cómo
  armar la solución y el mensaje, cómo leer el precio sugerido y cómo
  sincronizar el prospecto. No conoce FastAPI.
- `routers/propuestas.py` busca negocio, último análisis y última página, llama
  al servicio y devuelve la propuesta.
- La tabla `propuestas` tiene `negocio_id` único. Regenerar actualiza la misma
  fila; no se guarda historial en esta etapa.
- El precio y el mensaje se editan con `PATCH`. El mensaje no se envía: solo se
  copia al portapapeles.
- La demo se enlaza con `pagina_id`; no se guarda una captura ni se publica.
- Sin dependencias nuevas.

## 3. Decisiones

| Decisión | Alternativa descartada | Porqué |
| --- | --- | --- |
| Una propuesta editable por negocio | Historial de versiones | El producto pide una propuesta individual; regenerar es una acción consciente |
| Contenido determinístico a partir del informe | Pedirle el texto a Gemini otra vez | Usa el análisis ya pagado, es gratis, rápido y reproducible |
| Funcionar sin informe | Exigir análisis previo | Permite preparar una propuesta básica y no bloquea el flujo |
| Precio inicial desde el rango de la IA | Inventar una tabla de precios por rubro | No se inventan cifras; el dueño ajusta |
| Mensaje sin enlace local | Pegar `127.0.0.1` en el mensaje | La demo aún no está publicada; el enlace no serviría al cliente |
| Un modal React | Generar un HTML aparte | Vista previa y edición en el mismo lugar, sin archivos extra |

## 4. Riesgos

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| Perder precio/mensaje al regenerar | medio | Confirmación explícita antes de reemplazar |
| Mensaje con datos inventados | alto | Se arma solo con datos del negocio y del informe; sin informe usa textos genéricos honestos |
| Propuesta desactualizada tras cambiar la demo | bajo | Aviso y botón para regenerar; el enlace usa la última página |
| Prospecto con estado avanzado | medio | Solo se pasa a `propuesta_generada` desde `nuevo` o `analizado` |
| Texto largo rompe el diseño | bajo | Límites de longitud y scroll dentro del modal |
| Copiar al portapapeles falla | bajo | Mensaje de error y texto seleccionable |

## 5. Pruebas

- `pruebas/prueba-etapa7.ps1`: crear negocio temporal, comprobar 404 inicial,
  generar propuesta básica, editar precio y mensaje, verificar prospecto, crear
  demo, regenerar con página, comprobar una sola fila, validar errores y borrar
  en cascada.
- Si Gemini responde, analizar el negocio temporal y verificar que la propuesta
  pasa a `usa_analisis = true` y toma el precio sugerido. Si falla, se marca como
  omitido.
- `npm run build`.
- Navegador real en 360 px, 768 px y escritorio: abrir el modal, generar, editar,
  guardar, reabrir y comprobar que no hay errores de consola.

## 6. Orden de trabajo

1. Modelo, esquema y relación con el negocio.
2. Servicio de propuestas y sincronización del prospecto.
3. Router y prueba directa con la API.
4. API del frontend y modal editable.
5. Botones, métrica y estados en el listado.
6. Compilar y verificar en el navegador.
7. Prueba automática de la etapa 7.
8. Documentación, commit y subida automática.
