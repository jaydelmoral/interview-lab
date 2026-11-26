import java.util.*;

class OrderService {

    OrderService(OrderRepository repository, IdGenerator ids) {
        // TODO
    }

    /** Places an order, or returns the one an earlier request with the same key already created. */
    Order place(String idempotencyKey, String customerId, List<OrderLine> lines) {
        // TODO
        return null;
    }
}
