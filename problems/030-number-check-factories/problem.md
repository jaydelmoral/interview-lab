# Number Check Factories

A validation service runs different checks on folio numbers. Each check is described by a functional interface that is already in the template:

```java
@FunctionalInterface
interface NumberCheck {
    boolean check(int n);
}
```

**Specifications:**

- Write three methods that **return a lambda** (not a `boolean`): the method does not receive the number, it builds the check.
- `isEven()` accepts the even numbers; `isPerfectSquare()` accepts the perfect squares (0, 1, 4, 9, …) and a negative number never is one; `hasDistinctDigits()` accepts the numbers in which no digit repeats, and the sign does not count as a digit.
- Then implement `runChecks`, which receives queries `[type, number]` and returns one label per query, in the same order: type `1` gives `EVEN` or `ODD`, type `2` gives `SQUARE` or `NOT SQUARE`, type `3` gives `DISTINCT` or `REPEATED`.
- A type other than 1, 2 or 3 throws `IllegalArgumentException`.
- There are up to 100,000 queries, and each number is any `int`, negatives included.

Implement `static NumberCheck isEven()`, `static NumberCheck isPerfectSquare()`, `static NumberCheck hasDistinctDigits()` and `static List<String> runChecks(int[][] queries)` in class `Solution` (the `NumberCheck` interface is already in the template).

**Example:**

```java
runChecks(new int[][]{{1, 7}, {2, 49}, {3, 1231}, {2, 50}, {3, 9876}})  // [ODD, SQUARE, REPEATED, NOT SQUARE, DISTINCT]
runChecks(new int[][]{{1, -4}, {2, 0}, {2, -4}})                        // [EVEN, SQUARE, NOT SQUARE]
runChecks(new int[][]{{3, -102}})                                        // [DISTINCT]
```
