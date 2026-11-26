# Revenue by Region

A retail chain records every sale as a region and an amount in cents. Refunds are recorded as **negative** amounts. Finance wants the net revenue of each region.

**Specifications:**

- Return a map from region to the sum of its amounts, refunds included.
- Regions whose net total is exactly `0` are **left out**.
- The map must iterate its regions in **alphabetical order**.
- Up to half a million sales; use **Stream collectors**.

Implement `static Map<String, Long> revenueByRegion(List<Sale> sales)` in class `Solution` (the `Sale` record is already in the template).

**Example:**

```java
List<Sale> sales = List.of(new Sale("north", 1000), new Sale("south", 250), new Sale("north", 500), new Sale("east", 75));
revenueByRegion(sales)  // {east=75, north=1500, south=250}
```
