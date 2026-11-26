# Write the Unit Tests for PricingService

The pricing code of a shop is correct today, but nobody dares to touch it because it has **no tests**. Your job is to write them. `PricingService.total(unitCents, quantity, coupon)` is described in its comment (volume discount, coupon, tax, rounding, invalid input).

**How it is graded:** your tests must **pass** on the correct code, and they must **fail** on seven deliberately broken versions of `PricingService` (wrong boundary, wrong rate, wrong rounding...). Every broken version you catch earns points. Tests that check nothing pass the correct code but catch nothing.

**Specifications:**

- Write your checks inside `PricingServiceTest.run()`. Use `Check.eq(expected, actual, "message")` and `Check.raises(SomeException.class, () -> ..., "message")`; a failed check throws an `AssertionError`.
- Work out the expected values by hand from the comment of `total(...)`. Think about **boundaries** (just below and exactly at each threshold), **exact values**, **invalid inputs** and **rounding**.
- You cannot edit `PricingService.java`.

**Example:**

```java
Check.eq(116L, service.total(100, 1, null), "one unit: 16 % tax");
```
