# Customer Spend Ranking

Take the transactions of the payment gateway (the same `Transaction` record, already in the template) and build the complete ranking of customers by successful spend.

```java
record Transaction(int id, String customer, int amount, String status) { }
```

**Specifications:**

- Each element of the result has the format `CUSTOMER=TOTAL`, where the total is the sum of the amounts of that customer's `SUCCESS` transactions.
- Sort by total from highest to lowest and, on a tie, by customer ID in alphabetical order (the usual `String` order).
- A customer whose transactions all failed does not appear. With no transactions the result is an empty list.
- The list has from 0 to 100,000 transactions, and the total of one customer fits in an `int`.

Implement `static List<String> spendRanking(List<Transaction> txs)` in class `Solution` (the `Transaction` record is already in the template).

**Example:**

```java
List<Transaction> txs = List.of(
        new Transaction(1, "N20", 250, "SUCCESS"), new Transaction(2, "N31", 400, "SUCCESS"),
        new Transaction(3, "N20", 175, "SUCCESS"), new Transaction(4, "N45", 800, "FAILED"),
        new Transaction(5, "N45", 410, "SUCCESS"), new Transaction(6, "N31", 60, "SUCCESS"));
spendRanking(txs)   // ["N31=460", "N20=425", "N45=410"]

spendRanking(List.of(new Transaction(1, "N8", 90, "SUCCESS"), new Transaction(2, "N5", 90, "SUCCESS"),
                     new Transaction(3, "N6", 300, "FAILED")))   // ["N5=90", "N8=90"]  (a tie is ordered by ID; N6 does not appear)
```
