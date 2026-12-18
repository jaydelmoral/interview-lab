# Function Pipeline

A pricing rules engine applies a sequence of steps to a starting value. Each step is a text:

- `ADD n` adds `n`.
- `SUB n` subtracts `n`.
- `MUL n` multiplies by `n`.
- `SQUARE` raises to the square.
- `NEG` changes the sign.

**Specifications:**

- `toFunction(String step)` turns one step into a `Function<Integer, Integer>`.
- `runPipeline(start, steps)` combines all the steps **into a single function**, in the given order, and applies it to `start`.
- With no steps, it returns `start`.
- An unknown step throws `IllegalArgumentException`.
- There are from 0 to 1000 steps, and every intermediate value fits in an `int`.

Implement `static Function<Integer, Integer> toFunction(String step)` and `static int runPipeline(int start, List<String> steps)` in class `Solution`.

**Example:**

```java
runPipeline(3, List.of("ADD 2", "MUL 3", "SQUARE", "NEG"))   // -225   (3 -> 5 -> 15 -> 225 -> -225)
runPipeline(5, List.of("MUL 2", "ADD 1"))                     // 11     (5 * 2 = 10, then + 1)
runPipeline(5, List.of("ADD 1", "MUL 2"))                     // 12     (the order matters: (5 + 1) * 2)
runPipeline(7, List.of())                                     // 7      (with no steps the value does not change)
```
