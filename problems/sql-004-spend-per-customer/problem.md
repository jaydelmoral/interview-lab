# Spend per Customer

Finance wants the total each customer paid, counting only orders with status `paid`. An order line is worth `price * quantity`.

**Return:**

- `name` and `total` (the sum, rounded to 2 decimals), only for customers with at least one paid order.
- Biggest spender first; on a tie, by `name`.
