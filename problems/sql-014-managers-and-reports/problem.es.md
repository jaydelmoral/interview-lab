# Jefes y sus reportes directos

Cada fila de empleado apunta a su jefe mediante `manager_id`. Recursos Humanos quiere el número de reportes directos por jefe.

**Devuelve:**

- `manager` (el nombre del jefe) y `reports`, solo de quienes tienen al menos un reporte directo.
- Primero quien tiene más reportes; en empate, por `manager`.
