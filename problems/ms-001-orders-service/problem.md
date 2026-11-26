# Orders Service with Idempotency

An online shop receives order requests from a mobile app on flaky networks, so the app retries. The **orders service** must never create two orders for one purchase: every request carries an **idempotency key**.

**Specifications:**

- `place(key, customerId, lines)` validates the request, and returns the new order, or the order an earlier request with the **same key** already created (without storing anything or consuming an id).
- Invalid requests throw `IllegalArgumentException` and change nothing: a blank key or customer, no lines, a line with quantity `<= 0`, a negative price or a blank `sku`.
- The order total is the sum of `quantity * unitPriceCents` over its lines. The order keeps an immutable copy of the lines.
- Many requests with the same key may arrive **at the same moment**: they must all get the same single order.

The project is already half built: the files on the left are given (read-only) and the ports show what you can rely on. Complete `OrderService.java`.

**Example:**

```java
service.place("k-1", "cust-9", List.of(new OrderLine("pen", 3, 250)));   // Order[id=ord-1, ..., totalCents=750]
service.place("k-1", "cust-9", List.of(new OrderLine("pen", 3, 250)));   // the same Order, nothing new created
```
