import java.util.List;

record OrderLine(String sku, int quantity, long unitPriceCents) { }

record Order(String id, String customerId, List<OrderLine> lines, long totalCents) { }
