# Plan — Etapa 9

| Archivo | Acción | Propósito |
| --- | --- | --- |
| `backend/app/schemas/dashboard.py` | modificar | Exponer los tres grupos de recordatorios |
| `backend/app/services/dashboard.py` | modificar | Consultar y separar seguimientos por fecha |
| `frontend/src/components/Dashboard.jsx` | modificar | Mostrar recordatorios y navegación al prospecto |
| `frontend/src/components/SeguimientoProspectos.jsx` | modificar | Recibir un nombre inicial para encontrar el prospecto elegido |
| `frontend/src/App.jsx` | modificar | Pasar el nombre elegido desde el panel a seguimiento |
| `docs/producto.md`, `README.md`, `MEMORY.md` | modificar | Documentar alcance manual y estado |

## Secuencia

1. Añadir los esquemas de agenda sin migración de base.
2. Consultar prospectos con fecha hasta 7 días desde hoy y agruparlos.
3. Mostrar vencidos, hoy y próximos en el dashboard.
4. Navegar a Prospectos con el nombre listo para buscar.
5. Actualizar documentación y memoria.
