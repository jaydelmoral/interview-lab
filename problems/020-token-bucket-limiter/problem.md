# Token Bucket Rate Limiter

A public API must protect itself from clients that send too many requests. The team chose a **token bucket**: the bucket holds at most `capacity` tokens and starts **full**; every request takes one token; tokens come back at `refillPerSecond` per second, **continuously** (half a second at 2 tokens/s earns one token), and the bucket never holds more than `capacity`.

**Specifications:**

- `tryAcquire()` returns `true` and takes a token if one is available; otherwise it returns `false` and changes nothing.
- Time comes from the injected `nanoClock` (nanoseconds), never from the real clock, so tests are exact. If the clock goes backwards, no time passes.
- Invalid arguments (`capacity <= 0`, `refillPerSecond <= 0`, a `null` clock) throw `IllegalArgumentException`.
- Many threads share one limiter: it must never grant more permits than exist.

Implement class `RateLimiter`.

**Example:**

```java
RateLimiter r = new RateLimiter(3, 1, clock);   // 3 tokens, +1 per second
r.tryAcquire(); r.tryAcquire(); r.tryAcquire();  // true, true, true
r.tryAcquire();                                  // false (empty)
// one second later on the clock:
r.tryAcquire();                                  // true
```
