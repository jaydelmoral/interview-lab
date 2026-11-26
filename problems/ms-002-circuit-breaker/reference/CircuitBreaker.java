import java.util.function.Supplier;

class CircuitBreaker {
    private final int failureThreshold;
    private final long openMillis;
    private final TimeSource clock;
    private int failures;
    private boolean open;
    private long openedAt;
    private boolean trialInFlight;

    CircuitBreaker(int failureThreshold, long openMillis, TimeSource clock) {
        if (failureThreshold < 1 || openMillis < 0 || clock == null) throw new IllegalArgumentException("invalid arguments");
        this.failureThreshold = failureThreshold;
        this.openMillis = openMillis;
        this.clock = clock;
    }

    <T> T call(Supplier<T> action) {
        if (action == null) throw new IllegalArgumentException("action is required");
        boolean trial = false;
        synchronized (this) {
            if (open) {
                if (clock.millis() - openedAt < openMillis || trialInFlight) throw new CircuitOpenException();
                trialInFlight = true;                       // half-open: exactly one call goes through
                trial = true;
            }
        }
        try {
            T result = action.get();
            synchronized (this) {
                open = false;
                failures = 0;
                trialInFlight = false;
            }
            return result;
        } catch (RuntimeException e) {
            synchronized (this) {
                trialInFlight = false;
                failures++;
                if (trial || failures >= failureThreshold) {
                    open = true;
                    openedAt = clock.millis();
                }
            }
            throw e;
        }
    }

    synchronized String state() {
        if (!open) return "CLOSED";
        return clock.millis() - openedAt >= openMillis ? "HALF_OPEN" : "OPEN";
    }
}
