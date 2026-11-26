# CASE in ORDER BY

`CASE` is not only for `SELECT`. Inside `ORDER BY` it turns a value into a rank, so you can sort by a custom rule that the column alone cannot express.

```sql
SELECT name, level
FROM alerts
ORDER BY CASE level
  WHEN 'critical' THEN 1
  WHEN 'warning' THEN 2
  ELSE 3
END;
```

Use `ELSE` for every value you did not list.
