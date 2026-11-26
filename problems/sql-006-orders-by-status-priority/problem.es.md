# Pedidos en orden de trabajo

Soporte atiende los pedidos en un orden fijo de estado que no es alfabético: `pending`, luego `paid`, luego `shipped` y al final `cancelled`.

**Devuelve:**

- `id` y `status` de cada pedido.
- En ese orden de estado; dentro de un estado, primero el `order_date` más antiguo y luego `id`.
