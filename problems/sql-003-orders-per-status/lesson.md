# GROUP BY and COUNT

`GROUP BY` folds the rows that share a value into one row, and aggregate functions such as `COUNT(*)` summarize each group.

```sql
SELECT city, COUNT(*) AS people
FROM residents
GROUP BY city;
```

Every column in `SELECT` must be in `GROUP BY` or inside an aggregate.
