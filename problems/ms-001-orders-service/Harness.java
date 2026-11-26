import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static final class Counter implements IdGenerator {
        final AtomicInteger n = new AtomicInteger();
        public String next() { return "ord-" + n.incrementAndGet(); }
    }

    /** A repository that is slow to answer, so that two requests really overlap. */
    static final class Slow implements OrderRepository {
        final InMemoryOrderRepository inner = new InMemoryOrderRepository();
        public Optional<Order> find(String k) { pause(); return inner.find(k); }
        public void save(String k, Order o) { pause(); inner.save(k, o); }
        public Order saveIfAbsent(String k, Order o) { pause(); return inner.saveIfAbsent(k, o); }
        static void pause() { try { Thread.sleep(15); } catch (InterruptedException e) { Thread.currentThread().interrupt(); } }
    }

    static List<OrderLine> lines() { return List.of(new OrderLine("pen", 3, 250), new OrderLine("ink", 1, 1_900)); }

    static void t(String id) throws Throwable {
        Counter ids = new Counter();
        InMemoryOrderRepository repo = new InMemoryOrderRepository();
        OrderService svc = new OrderService(repo, ids);
        switch (id) {
            case "total": {
                Order o = svc.place("k-1", "cust-9", lines());
                Check.ok(o != null, "place returned null");
                Check.eq("ord-1", o.id(), "order id");
                Check.eq("cust-9", o.customerId(), "customer");
                Check.eq(2_650L, o.totalCents(), "total (3 x 250 + 1 x 1900)");
                Check.eq(lines(), o.lines(), "lines");
                Check.eq(1, repo.size(), "orders stored");
                return;
            }
            case "validation": {
                Check.raises(IllegalArgumentException.class, () -> svc.place(null, "c", lines()), "null key");
                Check.raises(IllegalArgumentException.class, () -> svc.place("  ", "c", lines()), "blank key");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "", lines()), "blank customer");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "c", null), "null lines");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "c", List.of()), "no lines");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "c", List.of(new OrderLine("pen", 0, 100))), "zero quantity");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "c", List.of(new OrderLine("pen", 1, -1))), "negative price");
                Check.raises(IllegalArgumentException.class, () -> svc.place("k", "c", List.of(new OrderLine(" ", 1, 100))), "blank sku");
                Check.eq(0, repo.size(), "nothing may be stored for invalid requests");
                Check.eq(0, ids.n.get(), "no id may be consumed for invalid requests");
                return;
            }
            case "idempotent": {
                Order first = svc.place("k-7", "cust-1", lines());
                Order again = svc.place("k-7", "cust-1", lines());
                Check.eq(first, again, "second call with the same key");
                Check.eq(1, ids.n.get(), "ids consumed by two requests with the same key");
                Check.eq(1, repo.size(), "orders stored");
                return;
            }
            case "distinct": {
                Order a = svc.place("k-a", "c", lines()), b = svc.place("k-b", "c", lines());
                Check.ok(!a.id().equals(b.id()), "different keys must give different orders");
                Check.eq(2, repo.size(), "orders stored");
                return;
            }
            case "copy": {
                List<OrderLine> mine = new ArrayList<>(lines());
                Order o = svc.place("k-c", "c", mine);
                mine.add(new OrderLine("extra", 5, 5));
                Check.eq(2, o.lines().size(), "the stored order must not follow later changes of the caller's list");
                return;
            }
            case "concurrent": {
                Slow slow = new Slow();
                OrderService s = new OrderService(slow, ids);
                int n = 16;
                CyclicBarrier gate = new CyclicBarrier(n);
                ExecutorService pool = Executors.newFixedThreadPool(n);
                List<Future<Order>> fs = new ArrayList<>();
                for (int i = 0; i < n; i++) fs.add(pool.submit(() -> { gate.await(); return s.place("same-key", "c", lines()); }));
                Set<String> seen = new HashSet<>();
                for (Future<Order> f : fs) seen.add(f.get(10, TimeUnit.SECONDS).id());
                pool.shutdownNow();
                Check.eq(1, seen.size(), "distinct orders returned to 16 simultaneous requests with the same key");
                Check.eq(1, slow.inner.size(), "orders stored");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
