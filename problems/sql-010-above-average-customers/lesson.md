# CTEs with WITH

A common table expression (`WITH name AS (...)`) names a subquery so you can read and reuse it like a table. It makes long queries readable.

```sql
WITH totals AS (
  SELECT team, SUM(points) AS pts FROM games GROUP BY team
)
SELECT team, pts
FROM totals
WHERE pts > (SELECT AVG(pts) FROM totals);
```

A CTE can be used several times in the same query.
