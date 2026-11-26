# Money as a Value Object

A payments service passes amounts around as plain `long` values and keeps mixing currencies by mistake. The team asks for a small **value object**.

**Specifications:**

- `Money.of(currency, cents)` builds an amount. The currency must be **three upper-case letters** (`USD`, `MXN`); otherwise `IllegalArgumentException`.
- Two `Money` with the same currency and cents are **equal** (`equals`/`hashCode`), also inside hash-based collections.
- `add(other)` returns a **new** `Money`; adding different currencies throws `IllegalArgumentException`. The originals never change.
- `Money` is `Comparable`: it sorts by amount and refuses to compare different currencies (`IllegalArgumentException`).
- `toString()` prints the currency and the amount with two decimals: `USD 12.50`, `EUR 0.05`, `USD -3.07`.
- The class must be **immutable**.

Implement class `Money`.

**Example:**

```java
Money a = Money.of("MXN", 1000);
Money b = a.add(Money.of("MXN", 255));   // MXN 12.55
a                                        // still MXN 10.00
```
