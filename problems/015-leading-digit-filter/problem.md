# Tracking Codes Starting With 1

A parcel service stores its tracking codes as integers. Support needs every code whose **first digit is 1**.

**Specifications:**

- The first digit is taken from the absolute value: the minus sign is not a digit, so `-17` starts with 1 and `-250` does not. `0` does not start with 1.
- Use **Stream functions**. Return a **new** list keeping the original order; the input is never `null`, may be empty and must not be modified.
- It runs on up to one million codes.

Implement `static List<Integer> startingWithOne(List<Integer> numbers)` in class `Solution`.

**Example:**

```java
startingWithOne(Arrays.asList(120, 35, 1, -17, 902, 1999, 21, -250))  // [120, 1, -17, 1999]
```
