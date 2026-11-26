import java.util.concurrent.atomic.*;
import java.util.function.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static Supplier<String> down(AtomicInteger calls) { return () -> { calls.incrementAndGet(); throw new IllegalStateException("down"); }; }
    static Supplier<String> up(AtomicInteger calls) { return () -> { calls.incrementAndGet(); return "ok"; }; }

    static void fails(CircuitBreaker b, Supplier<String> s) {
        Check.raises(IllegalStateException.class, () -> b.call(s), "a failing call must rethrow the action's own exception");
    }

    static void t(String id) throws Throwable {
        long[] now = {0};
        TimeSource clock = () -> now[0];
        AtomicInteger calls = new AtomicInteger();
        switch (id) {
            case "closed": {
                CircuitBreaker b = new CircuitBreaker(3, 1000, clock);
                Check.eq("ok", b.call(up(calls)), "result of a successful call");
                fails(b, down(calls));
                fails(b, down(calls));
                Check.eq("CLOSED", b.state(), "two failures with a threshold of 3");
                Check.eq(3, calls.get(), "every call reached the action");
                return;
            }
            case "opens": {
                CircuitBreaker b = new CircuitBreaker(3, 1000, clock);
                for (int i = 0; i < 3; i++) fails(b, down(calls));
                Check.eq("OPEN", b.state(), "after 3 consecutive failures");
                Check.raises(CircuitOpenException.class, () -> b.call(up(calls)), "a call while open");
                Check.eq(3, calls.get(), "the action must not be called while the circuit is open");
                return;
            }
            case "reset": {
                CircuitBreaker b = new CircuitBreaker(3, 1000, clock);
                fails(b, down(calls)); fails(b, down(calls));
                Check.eq("ok", b.call(up(calls)), "a success in the middle");
                fails(b, down(calls)); fails(b, down(calls));
                Check.eq("CLOSED", b.state(), "two + two failures separated by a success are not 3 consecutive");
                fails(b, down(calls));
                Check.eq("OPEN", b.state(), "three consecutive failures now");
                return;
            }
            case "halfopen_success": {
                CircuitBreaker b = new CircuitBreaker(2, 1000, clock);
                fails(b, down(calls)); fails(b, down(calls));
                now[0] = 999;
                Check.eq("OPEN", b.state(), "1 ms before the wait ends");
                Check.raises(CircuitOpenException.class, () -> b.call(up(calls)), "still waiting");
                now[0] = 1000;
                Check.eq("HALF_OPEN", b.state(), "the wait is over");
                Check.eq("ok", b.call(up(calls)), "the trial call");
                Check.eq("CLOSED", b.state(), "after a successful trial");
                fails(b, down(calls));
                Check.eq("CLOSED", b.state(), "the failure count starts again from 0 (threshold 2)");
                return;
            }
            case "halfopen_failure": {
                CircuitBreaker b = new CircuitBreaker(2, 1000, clock);
                fails(b, down(calls)); fails(b, down(calls));
                now[0] = 1000;
                fails(b, down(calls));
                Check.eq("OPEN", b.state(), "after a failed trial");
                now[0] = 1999;
                Check.raises(CircuitOpenException.class, () -> b.call(up(calls)), "the wait restarted at the failed trial");
                now[0] = 2000;
                Check.eq("HALF_OPEN", b.state(), "a full wait after the failed trial");
                return;
            }
            case "args": {
                Check.raises(IllegalArgumentException.class, () -> new CircuitBreaker(0, 10, clock), "threshold 0");
                Check.raises(IllegalArgumentException.class, () -> new CircuitBreaker(1, -1, clock), "negative wait");
                Check.raises(IllegalArgumentException.class, () -> new CircuitBreaker(1, 10, null), "null clock");
                Check.raises(IllegalArgumentException.class, () -> new CircuitBreaker(1, 10, clock).call(null), "null action");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
