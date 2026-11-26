import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/** Adapter used by the tests and by local runs. */
class InMemoryOrderRepository implements OrderRepository {
    private final ConcurrentHashMap<String, Order> byKey = new ConcurrentHashMap<>();

    public Optional<Order> find(String key) { return Optional.ofNullable(byKey.get(key)); }
    public void save(String key, Order order) { byKey.put(key, order); }
    public Order saveIfAbsent(String key, Order order) {
        Order previous = byKey.putIfAbsent(key, order);
        return previous != null ? previous : order;
    }
    int size() { return byKey.size(); }
}
