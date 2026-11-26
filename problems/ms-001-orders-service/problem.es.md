# Servicio de pedidos con idempotencia

Una tienda en línea recibe solicitudes de pedido desde una app móvil con redes inestables, así que la app reintenta. El **servicio de pedidos** nunca debe crear dos pedidos por una misma compra: cada solicitud trae una **llave de idempotencia**.

**Especificaciones:**

- `place(key, customerId, lines)` valida la solicitud y devuelve el pedido nuevo, o el pedido que una solicitud anterior con la **misma llave** ya creó (sin guardar nada ni consumir un id).
- Las solicitudes inválidas lanzan `IllegalArgumentException` y no cambian nada: llave o cliente vacíos, sin líneas, una línea con cantidad `<= 0`, precio negativo o `sku` vacío.
- El total del pedido es la suma de `quantity * unitPriceCents` de sus líneas. El pedido conserva una copia inmutable de las líneas.
- Pueden llegar muchas solicitudes con la misma llave **al mismo tiempo**: todas deben recibir el mismo único pedido.

El proyecto ya está a medias: los archivos de la izquierda vienen dados (solo lectura) y los puertos muestran en qué puedes confiar. Completa `OrderService.java`.

**Ejemplo:**

```java
service.place("k-1", "cust-9", List.of(new OrderLine("pen", 3, 250)));   // Order[id=ord-1, ..., totalCents=750]
service.place("k-1", "cust-9", List.of(new OrderLine("pen", 3, 250)));   // el mismo Order, no se crea nada nuevo
```
