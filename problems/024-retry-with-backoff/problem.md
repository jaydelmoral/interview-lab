# Retry with Exponential Backoff

A service calls a flaky partner API. Instead of failing at the first error, it should retry a few times, waiting **longer after each failure** so the partner can recover.

**Specifications:**

- `retry(action, maxAttempts, baseDelayMs, sleeper)` runs `action` up to `maxAttempts` times and returns the value of the first success (a `null` value is a success).
- After a failed attempt that is **not the last one**, it waits `baseDelayMs`, then double, then double again... (`base`, `2*base`, `4*base`...) but **never more than 30,000 ms**. The wait is made with `sleeper.accept(ms)` (injected, so tests do not really wait). There is no wait after the last attempt.
- If every attempt fails, it throws **the last** exception.
- Only `RuntimeException` is retried; an `Error` escapes immediately.
- `maxAttempts < 1` throws `IllegalArgumentException` before running anything.

Implement `static <T> T retry(Supplier<T> action, int maxAttempts, long baseDelayMs, LongConsumer sleeper)` in class `Solution`.

**Example:**

```java
// the action fails twice and then works
retry(action, 5, 100, sleeper)   // waits 100 ms, then 200 ms, returns the value of the third call
```
