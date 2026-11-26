# JOIN connects tables

`JOIN ... ON` pairs rows of two tables through a shared key. Chain several joins to walk from a customer to the products it bought.

```sql
SELECT a.name, SUM(l.qty * l.price) AS total
FROM accounts a
JOIN lines l ON l.account_id = a.id
GROUP BY a.id, a.name;
```

An inner join drops the rows that have no match on the other side.
