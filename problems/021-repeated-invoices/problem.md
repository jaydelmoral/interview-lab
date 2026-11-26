# Repeated Invoice Numbers

The accounting team receives a stream of invoice numbers and must flag any number that was **issued more than once**.

**Specifications:**

- Return every invoice number that appears more than once, **each one a single time**.
- Order them by the moment the repetition is detected, that is, by the position of the number's **second** occurrence.
- Numbers are exact text: `F-1` and `f-1` are different. The input is never `null`, may be empty and must not be modified.
- Up to 300,000 invoice numbers per batch.

Implement `static List<String> repeatedInvoices(List<String> invoiceIds)` in class `Solution`.

**Example:**

```java
repeatedInvoices(List.of("F-10", "F-11", "F-10", "F-12", "F-11", "F-10"))  // ["F-10", "F-11"]
```
