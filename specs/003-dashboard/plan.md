# Plan — Etapa 8

| Archivo | Acción | Propósito |
| --- | --- | --- |
| `backend/app/models/prospecto.py` | modificar | Ingreso real nullable separado del precio propuesto |
| `backend/app/migraciones.py` | modificar | Agregar la columna a bases ya existentes sin borrar datos |
| `backend/app/schemas/prospecto.py` | modificar | Validar y exponer el ingreso registrado |
| `backend/app/services/dashboard.py` | crear | Consultas agregadas de métricas |
| `backend/app/schemas/dashboard.py` | crear | Respuesta tipada del resumen |
| `backend/app/routers/dashboard.py` | crear | Endpoint `GET /api/dashboard/resumen` |
| `backend/app/main.py` | modificar | Registrar el router |
| `frontend/src/api.js` | modificar | Métodos para resumen y seguimiento |
| `frontend/src/components/Dashboard.jsx` | crear | Panel con métricas y estados de interfaz |
| `frontend/src/components/SeguimientoProspectos.jsx` | crear | Filtros y edición manual de prospectos |
| `frontend/src/App.jsx` | modificar | Navegación entre panel, negocios y prospectos |
| `docs/producto.md`, `README.md`, `AGENTS.md`, `MEMORY.md` | modificar | Registrar el criterio de ingresos y el alcance implementado |

## Secuencia

1. Agregar campo y migración aditiva.
2. Implementar servicio, esquema y endpoint de métricas.
3. Añadir métodos de API y vista de seguimiento.
4. Integrar el dashboard con navegación accesible.
5. Actualizar documentación y memoria sin tocar la base local a mano.
