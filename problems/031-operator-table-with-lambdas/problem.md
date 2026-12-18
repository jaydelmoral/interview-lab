# Operator Table with Lambdas

A billing calculator receives three parallel arrays: the left operands `a`, the operators `ops` and the right operands `b`. Instead of a `switch`, it keeps each operation as a lambda in a map and looks it up by its symbol. The functional interface is already in the template:

```java
@FunctionalInterface
interface Operation {
    int apply(int a, int b);
}
```

**Specifications:**

- `operations()` returns a `Map<Character, Operation>` with exactly four entries: `'+'`, `'-'`, `'*'` and `'/'` (Java's integer division, which truncates toward zero).
- `evaluate(a, ops, b)` returns an array with the result of each position, `a[i] ops[i] b[i]`, using that map.
- An operator that is not in the map throws `IllegalArgumentException`.
- The three arrays have the same length, from 0 to 100,000. For `'/'`, `b[i]` is never 0. Every result fits in an `int`.

Implement `static Map<Character, Operation> operations()` and `static int[] evaluate(int[] a, char[] ops, int[] b)` in class `Solution` (the `Operation` interface is already in the template).

**Example:**

```java
evaluate(new int[]{8, 5, 6, 7}, new char[]{'+', '-', '*', '/'}, new int[]{2, 9, 7, 2})  // [10, -4, 42, 3]
evaluate(new int[]{-7}, new char[]{'/'}, new int[]{2})                                    // [-3]
evaluate(new int[]{1}, new char[]{'%'}, new int[]{1})                                     // throws IllegalArgumentException
```
