import java.util.function.LongSupplier;

class RateLimiter {
    private static final long SECOND = 1_000_000_000L;
    private final long capacity;
    private final long refillPerSecond;
    private final LongSupplier clock;
    private long tokens;
    private long last;
    private long carry;                  // fraction of a token already earned, in token-nanoseconds

    RateLimiter(int capacity, int refillPerSecond, LongSupplier nanoClock) {
        if (capacity <= 0 || refillPerSecond <= 0 || nanoClock == null) throw new IllegalArgumentException("invalid arguments");
        this.capacity = capacity;
        this.refillPerSecond = refillPerSecond;
        this.clock = nanoClock;
        this.tokens = capacity;
        this.last = nanoClock.getAsLong();
    }

    synchronized boolean tryAcquire() {
        long now = clock.getAsLong();
        long elapsed = Math.max(0, now - last);
        last = Math.max(last, now);
        long useful = capacity * SECOND / refillPerSecond + SECOND;      // more idle time than this cannot add anything
        long units = Math.min(elapsed, useful) * refillPerSecond + carry;
        tokens = Math.min(capacity, tokens + units / SECOND);
        carry = tokens == capacity ? 0 : units % SECOND;
        if (tokens > 0) {
            tokens--;
            return true;
        }
        return false;
    }
}
