# Orders in Working Order

Support works the orders in a fixed order of status, which is not alphabetical: `pending`, then `paid`, then `shipped`, then `cancelled`.

**Return:**

- `id` and `status` of every order.
- By that status order; inside a status, oldest `order_date` first, then `id`.
