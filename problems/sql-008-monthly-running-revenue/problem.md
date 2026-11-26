# Monthly Revenue with Running Total

Finance tracks revenue per month, counting orders with status `paid` or `shipped`, and wants the running total.

**Return:**

- `month` (the first 7 characters of `order_date`, like `2025-03`), `revenue` (sum of `price * quantity`, 2 decimals) and `running_total` (2 decimals).
- Chronological by `month`.
