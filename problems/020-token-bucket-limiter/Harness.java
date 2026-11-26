import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }
    static final long SEC = 1_000_000_000L;

    static void t(String id) throws Throwable {
        long[] now = {0};
        switch (id) {
            case "burst": {
                RateLimiter r = new RateLimiter(3, 1, () -> now[0]);
                for (int i = 1; i <= 3; i++) Check.ok(r.tryAcquire(), "request " + i + " of the initial burst must be allowed");
                Check.ok(!r.tryAcquire(), "the 4th request must be denied: the bucket is empty");
                Check.ok(!r.tryAcquire(), "and still denied: no time has passed");
                return;
            }
            case "refill": {
                RateLimiter r = new RateLimiter(3, 1, () -> now[0]);
                for (int i = 0; i < 3; i++) r.tryAcquire();
                now[0] = SEC / 2;
                Check.ok(!r.tryAcquire(), "after half a second at 1 token/s there is still no token");
                now[0] = SEC;
                Check.ok(r.tryAcquire(), "after one second a token is back (the earlier half second counts)");
                Check.ok(!r.tryAcquire(), "only one token came back");
                now[0] = 3 * SEC;
                Check.ok(r.tryAcquire() && r.tryAcquire() && !r.tryAcquire(), "two more seconds: exactly two tokens");
                long[] t2 = {0};
                RateLimiter fast = new RateLimiter(2, 2, () -> t2[0]);
                fast.tryAcquire(); fast.tryAcquire();
                t2[0] = SEC / 2;
                Check.ok(fast.tryAcquire() && !fast.tryAcquire(), "2 tokens/s: half a second gives exactly one token");
                return;
            }
            case "cap": {
                RateLimiter r = new RateLimiter(3, 1, () -> now[0]);
                for (int i = 0; i < 3; i++) r.tryAcquire();
                now[0] = 100 * SEC;
                int allowed = 0;
                for (int i = 0; i < 10; i++) if (r.tryAcquire()) allowed++;
                Check.eq(3, allowed, "requests allowed after 100 idle seconds (capacity 3)");
                return;
            }
            case "clock": {
                now[0] = 10 * SEC;
                RateLimiter r = new RateLimiter(2, 1, () -> now[0]);
                Check.ok(r.tryAcquire() && r.tryAcquire() && !r.tryAcquire(), "initial burst");
                now[0] = 5 * SEC;
                Check.ok(!r.tryAcquire(), "the clock moved back: no tokens appear");
                now[0] = 11 * SEC;
                Check.ok(r.tryAcquire(), "time moves forward again: a token returns");
                return;
            }
            case "args": {
                Check.raises(IllegalArgumentException.class, () -> new RateLimiter(0, 1, () -> 0), "capacity 0");
                Check.raises(IllegalArgumentException.class, () -> new RateLimiter(1, 0, () -> 0), "refill 0");
                Check.raises(IllegalArgumentException.class, () -> new RateLimiter(-1, 1, () -> 0), "negative capacity");
                Check.raises(IllegalArgumentException.class, () -> new RateLimiter(1, 1, null), "null clock");
                return;
            }
            case "threads": {
                RateLimiter r = new RateLimiter(500, 1, () -> 0);
                AtomicInteger allowed = new AtomicInteger();
                ExecutorService pool = Executors.newFixedThreadPool(8);
                CountDownLatch go = new CountDownLatch(1);
                List<Future<?>> fs = new ArrayList<>();
                for (int i = 0; i < 8; i++) fs.add(pool.submit(() -> { go.await(); for (int k = 0; k < 1000; k++) if (r.tryAcquire()) allowed.incrementAndGet(); return null; }));
                go.countDown();
                for (Future<?> f : fs) f.get(10, TimeUnit.SECONDS);
                pool.shutdownNow();
                Check.eq(500, allowed.get(), "permits granted by 8 threads with a frozen clock and capacity 500");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
