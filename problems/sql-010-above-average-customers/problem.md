# Above-Average Customers

Sales calls the customers whose paid spending is above the average of the customers that have paid orders. Build the totals once with a `WITH` clause and reuse them.

**Return:**

- `name` and `total` (paid spending, `price * quantity` summed, 2 decimals) for customers above that average.
- Biggest first; on a tie, by `name`.
