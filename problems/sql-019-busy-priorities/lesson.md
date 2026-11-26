# Filtering groups with HAVING

`HAVING` is the `WHERE` of groups: it keeps only the groups whose aggregate meets a condition, such as `COUNT(*) > 2`.

```sql
SELECT city, COUNT(*) AS n
FROM stores
GROUP BY city
HAVING COUNT(*) > 2;
```

`HAVING` runs after `GROUP BY`; `WHERE` runs before it.
