# Top Customer by Successful Spend

A payment gateway records transactions whose status is `SUCCESS` or `FAILED`. The record that describes one is already in the template:

```java
record Transaction(int id, String customer, int amount, String status) { }
```

**Specifications:**

- Return the customer whose **sum of successful amounts** is the highest. The `FAILED` transactions do not count.
- On a tie, return the customer ID that comes first in alphabetical order (the usual `String` order: `"N10"` comes before `"N9"`).
- If there is no successful transaction at all (the list is empty, or every transaction failed), return `null`.
- The list has from 0 to 100,000 transactions, and the total of one customer fits in an `int`.

Implement `static String topCustomer(List<Transaction> txs)` in class `Solution` (the `Transaction` record is already in the template).

**Example:**

```java
List<Transaction> txs = List.of(
        new Transaction(1, "N20", 250, "SUCCESS"), new Transaction(2, "N31", 400, "SUCCESS"),
        new Transaction(3, "N20", 175, "SUCCESS"), new Transaction(4, "N45", 800, "FAILED"),
        new Transaction(5, "N45", 410, "SUCCESS"), new Transaction(6, "N31", 60, "SUCCESS"));
topCustomer(txs)   // "N31"  (N20 = 425, N31 = 460, N45 = 410: the 800 that failed does not count)
```
