# Clientes por encima del promedio

Ventas llama a los clientes cuyo gasto pagado supera el promedio de los clientes con pedidos pagados. Calcula los totales una vez con una cláusula `WITH` y reutilízalos.

**Devuelve:**

- `name` y `total` (gasto pagado, `price * quantity` sumado, 2 decimales) de los clientes por encima de ese promedio.
- Primero el mayor; en empate, por `name`.
