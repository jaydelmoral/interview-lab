# Circuit Breaker for a Flaky Dependency

A service calls a partner API that sometimes goes down. Hammering it makes things worse, so the team wraps the calls in a **circuit breaker** with three states: `CLOSED` (calls go through), `OPEN` (calls are refused at once) and `HALF_OPEN` (one trial call is allowed).

**Specifications:**

- `CLOSED`: `call` runs the action and returns its result. A failing action (a `RuntimeException`) is rethrown as it is and counted; after `failureThreshold` **consecutive** failures the circuit opens. A success resets the count.
- `OPEN`: for `openMillis` milliseconds `call` throws `CircuitOpenException` **without running the action**. After that, `state()` reports `HALF_OPEN`.
- `HALF_OPEN`: exactly one call goes through. If it succeeds the circuit closes (count back to 0); if it fails the circuit opens again and the wait starts over.
- Time comes only from the injected `TimeSource`. Invalid arguments (`failureThreshold < 1`, `openMillis < 0`, `null` clock or action) throw `IllegalArgumentException`.

The given files show the ports and the exception. Complete `CircuitBreaker.java`.

**Example:**

```java
CircuitBreaker b = new CircuitBreaker(2, 1000, clock);   // opens after 2 consecutive failures, waits 1000 ms
// two failing calls...        b.state() -> "OPEN"
// 1000 ms later on the clock: b.state() -> "HALF_OPEN", and one call is allowed
```
