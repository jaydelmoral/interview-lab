# Conditional aggregation

`SUM(CASE WHEN condition THEN 1 ELSE 0 END)` counts only the rows that meet the condition, inside a normal `GROUP BY`. Multiply by `100.0` to avoid integer division.

```sql
SELECT team,
  ROUND(100.0 * SUM(CASE WHEN late = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM deliveries
GROUP BY team;
```

`100 * a / b` with integers truncates; `100.0 * a / b` does not.
