# Gasto por cliente

Finanzas quiere el total que pagó cada cliente, contando solo los pedidos con estado `paid`. Una línea de pedido vale `price * quantity`.

**Devuelve:**

- `name` y `total` (la suma, redondeada a 2 decimales), solo de clientes con al menos un pedido pagado.
- Primero el que más gastó; en empate, por `name`.
