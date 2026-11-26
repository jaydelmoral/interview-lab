import java.util.function.*;

class Solution {
    private static final long MAX_DELAY_MS = 30_000L;

    static <T> T retry(Supplier<T> action, int maxAttempts, long baseDelayMs, LongConsumer sleeper) {
        if (maxAttempts < 1) throw new IllegalArgumentException("maxAttempts must be at least 1");
        RuntimeException last = null;
        for (int attempt = 1; attempt <= maxAttempts; attempt++) {
            try {
                return action.get();
            } catch (RuntimeException e) {
                last = e;
                if (attempt < maxAttempts) sleeper.accept(delay(baseDelayMs, attempt));
            }
        }
        throw last;
    }

    private static long delay(long base, int attempt) {
        long d = base;
        for (int i = 1; i < attempt && d < MAX_DELAY_MS; i++) d *= 2;
        return Math.min(d, MAX_DELAY_MS);
    }
}
