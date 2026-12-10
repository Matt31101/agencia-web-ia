# Plan — Etapa 10

1. Consultar negocios existentes con una petición GET y elegir uno cuyo origen
   sea OpenStreetMap.
2. Iniciar el backend actualizado en un puerto secundario con una base temporal.
3. Crear en esa base aislada una ficha mínima basada en campos públicos del
   negocio seleccionado.
4. Generar y leer una página demo y una propuesta desde esa base temporal.
5. Detener el servidor temporal, borrar la base temporal y registrar el
   resultado sin exponer datos personales.

No iniciar servicios externos ni guardar credenciales durante la prueba.
