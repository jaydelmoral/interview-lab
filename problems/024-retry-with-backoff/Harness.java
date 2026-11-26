import java.util.*;
import java.util.function.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** An action that fails `failures` times (with "boom N") and then returns "ok". */
    static Supplier<String> flaky(int failures, int[] calls) {
        return () -> { calls[0]++; if (calls[0] <= failures) throw new IllegalStateException("boom " + calls[0]); return "ok"; };
    }

    static void t(String id) throws Throwable {
        List<Long> waits = new ArrayList<>();
        int[] calls = {0};
        switch (id) {
            case "success": {
                String r = Solution.retry(flaky(0, calls), 5, 100, waits::add);
                Check.eq("ok", r, "result");
                Check.eq(1, calls[0], "calls");
                Check.eq(List.of(), waits, "waits");
                Check.eq(null, Solution.retry(() -> null, 3, 100, waits::add), "a null result is a success too");
                return;
            }
            case "recovers": {
                String r = Solution.retry(flaky(2, calls), 5, 100, waits::add);
                Check.eq("ok", r, "result");
                Check.eq(3, calls[0], "calls");
                Check.eq(List.of(100L, 200L), waits, "waits between attempts");
                return;
            }
            case "exhausted": {
                try {
                    Solution.retry(flaky(99, calls), 3, 100, waits::add);
                    throw new AssertionError("it must throw after the last failed attempt");
                } catch (IllegalStateException e) {
                    Check.eq("boom 3", e.getMessage(), "the LAST exception must be rethrown");
                }
                Check.eq(3, calls[0], "calls");
                Check.eq(List.of(100L, 200L), waits, "no wait after the last attempt");
                waits.clear();
                calls[0] = 0;
                try { Solution.retry(flaky(99, calls), 1, 100, waits::add); } catch (IllegalStateException e) { /* expected */ }
                Check.eq(1, calls[0], "maxAttempts = 1: one call");
                Check.eq(List.of(), waits, "maxAttempts = 1: no waits");
                return;
            }
            case "cap": {
                try { Solution.retry(flaky(99, calls), 8, 1000, waits::add); } catch (IllegalStateException e) { /* expected */ }
                Check.eq(List.of(1000L, 2000L, 4000L, 8000L, 16000L, 30000L, 30000L), waits, "waits capped at 30000 ms");
                waits.clear();
                calls[0] = 0;
                try { Solution.retry(flaky(99, calls), 70, 1000, waits::add); } catch (IllegalStateException e) { /* expected */ }
                Check.eq(69, waits.size(), "69 waits for 70 attempts");
                Check.ok(waits.stream().allMatch(w -> w > 0 && w <= 30000), "no wait may overflow or exceed the cap");
                return;
            }
            case "invalid": {
                Check.raises(IllegalArgumentException.class, () -> Solution.retry(flaky(0, calls), 0, 100, waits::add), "maxAttempts = 0");
                Check.raises(IllegalArgumentException.class, () -> Solution.retry(flaky(0, calls), -3, 100, waits::add), "negative maxAttempts");
                Check.eq(0, calls[0], "the action must not run");
                return;
            }
            case "errors": {
                Supplier<String> bad = () -> { calls[0]++; throw new AssertionError("fatal"); };
                Check.raises(AssertionError.class, () -> Solution.retry(bad, 5, 100, waits::add), "an Error");
                Check.eq(1, calls[0], "no retries for an Error");
                Check.eq(List.of(), waits, "no waits for an Error");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
