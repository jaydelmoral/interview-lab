# Split Sensor Readings

A plant receives temperature readings and needs to separate them into valid ones (inside the range `[min, max]`, both ends included) and invalid ones, keeping the original order in each group.

**Specifications:**

- Return a map with the key `true` for the valid readings and `false` for the invalid ones.
- **Both keys must always exist**, even if their list is empty.
- Each list keeps the original order of the readings, and repeated values stay repeated.
- The array has from 0 to 1,000,000 readings, and `min <= max`.

Implement `static Map<Boolean, List<Integer>> splitReadings(int[] readings, int min, int max)` in class `Solution`.

**Example:**

```java
splitReadings(new int[]{12, 45, -3, 30, 99, 30}, 0, 50)   // {false=[-3, 99], true=[12, 45, 30, 30]}
splitReadings(new int[]{0, 50}, 0, 50)                     // {false=[], true=[0, 50]}  (the ends of the range are valid)
splitReadings(new int[]{}, 0, 10)                          // {false=[], true=[]}       (both keys exist even with no readings)
```
