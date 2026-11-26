import java.util.*;

class OrderService {
    private final OrderRepository repository;
    private final IdGenerator ids;

    OrderService(OrderRepository repository, IdGenerator ids) {
        this.repository = repository;
        this.ids = ids;
    }

    Order place(String idempotencyKey, String customerId, List<OrderLine> lines) {
        if (blank(idempotencyKey) || blank(customerId)) throw new IllegalArgumentException("idempotency key and customer id are required");
        if (lines == null || lines.isEmpty()) throw new IllegalArgumentException("an order needs at least one line");
        long total = 0;
        for (OrderLine l : lines) {
            if (l == null || blank(l.sku()) || l.quantity() <= 0 || l.unitPriceCents() < 0) throw new IllegalArgumentException("invalid line: " + l);
            total += l.quantity() * l.unitPriceCents();
        }
        Optional<Order> existing = repository.find(idempotencyKey);
        if (existing.isPresent()) return existing.get();                       // a repeated request creates nothing and burns no id
        Order created = new Order(ids.next(), customerId, List.copyOf(lines), total);
        return repository.saveIfAbsent(idempotencyKey, created);              // two requests racing: both get the stored one
    }

    private static boolean blank(String s) {
        return s == null || s.isBlank();
    }
}
