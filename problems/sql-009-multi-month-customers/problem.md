# Customers Who Come Back

Retention wants the customers who ordered in at least two different months, ignoring cancelled orders.

**Return:**

- `name` and `months`, the number of different months (first 7 characters of `order_date`) with a non-cancelled order.
- Most months first; on a tie, by `name`.
