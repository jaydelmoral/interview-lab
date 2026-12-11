# Brightest Point on the Street

A straight street is modelled as the number line. Each lamp is given as `[position, radius]` and lights every integer point `x` with `position − radius ≤ x ≤ position + radius` (both ends included). The brightness of a point is how many lamps light it. Return the point with the highest brightness; on a tie, the smallest one.

Implement `int brightestPoint(int[][] lamps)` in class `Solution`. Target complexity: O(n log n), with n = number of lamps (it does not depend on the size of the radii).

```java
brightestPoint(new int[][]{{-2, 3}, {2, 2}, {5, 3}})  // 0
brightestPoint(new int[][]{{0, 1}, {2, 1}})            // 1
```
