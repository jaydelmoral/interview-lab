# Validate Arithmetic Results

A billing system records additions and subtractions in four parallel arrays of the same length: `a` and `c` are the operands, `op` is the operator (`'+'` or `'-'`) and `d` is the result someone entered. For each position `i`, tell whether `a[i] op[i] c[i]` equals `d[i]`.

Implement `boolean[] checkResults(int[] a, char[] op, int[] c, long[] d)` in class `Solution`. Target complexity: O(n).

```java
checkResults(new int[]{2, 5, 10}, new char[]{'+', '-', '-'}, new int[]{3, 1, 4}, new long[]{5, 4, 7})  // [true, true, false]
checkResults(new int[]{-3}, new char[]{'-'}, new int[]{-3}, new long[]{0})                            // [true]
```
