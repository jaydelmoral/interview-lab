import java.util.Optional;

/** Port: where orders are stored, indexed by the idempotency key of the request that created them. */
interface OrderRepository {
    Optional<Order> find(String idempotencyKey);

    /** Plain store: overwrites whatever the key had. */
    void save(String idempotencyKey, Order order);

    /** Atomic: stores the order only if the key is free and returns the order that ends up stored under it. */
    Order saveIfAbsent(String idempotencyKey, Order order);
}
