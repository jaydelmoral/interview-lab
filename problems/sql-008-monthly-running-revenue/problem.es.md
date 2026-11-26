# Ingresos mensuales con acumulado

Finanzas sigue los ingresos por mes, contando los pedidos con estado `paid` o `shipped`, y quiere el acumulado.

**Devuelve:**

- `month` (los primeros 7 caracteres de `order_date`, como `2025-03`), `revenue` (suma de `price * quantity`, 2 decimales) y `running_total` (2 decimales).
- En orden cronológico por `month`.
