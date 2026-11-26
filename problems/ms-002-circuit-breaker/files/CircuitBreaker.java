import java.util.function.Supplier;

class CircuitBreaker {

    CircuitBreaker(int failureThreshold, long openMillis, TimeSource clock) {
        // TODO
    }

    <T> T call(Supplier<T> action) {
        // TODO
        return action.get();
    }

    /** "CLOSED", "OPEN" (waiting) or "HALF_OPEN" (the wait is over: one trial call is allowed). */
    String state() {
        // TODO
        return "CLOSED";
    }
}
