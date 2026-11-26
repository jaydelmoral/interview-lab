# One Printer for the Whole Application

An office application sends all its text to a single shared printer. Creating two printers would interleave their output, so the program must guarantee that **there is only one**.

**Specifications:**

- Class `Printer` is a **Singleton**: `getInstance()` always returns the same object, even when many threads ask at the same moment, and nobody outside the class can create another one.
- `print(String message)` writes the message followed by a line break to the standard output. A `null` message is rejected with `IllegalArgumentException`.

Implement class `Printer`.

**Example:**

```java
Printer a = Printer.getInstance();
Printer b = Printer.getInstance();
a == b                 // true
a.print("Report ready"); // writes: Report ready
```
