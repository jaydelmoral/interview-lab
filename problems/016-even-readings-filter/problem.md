# Even Sensor Readings

A gateway collects integer readings from field sensors. The dashboard only plots the **even** readings.

**Specifications:**

- Zero and negative even numbers count as even; `-3` is odd.
- Use **Stream functions**. Return a **new** list keeping the original order; the input is never `null`, may be empty and must not be modified.
- It runs on up to one million readings.

Implement `static List<Integer> evenReadings(List<Integer> readings)` in class `Solution`.

**Example:**

```java
evenReadings(Arrays.asList(7, 12, -4, 0, 9, 30, 15))  // [12, -4, 0, 30]
```
