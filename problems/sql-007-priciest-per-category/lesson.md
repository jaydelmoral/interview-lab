# Window functions: ROW_NUMBER

A window function computes a value per row looking at a group of related rows without collapsing them. `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` numbers the rows of each group.

```sql
SELECT team, name FROM (
  SELECT team, name,
    ROW_NUMBER() OVER (PARTITION BY team ORDER BY score DESC) AS rn
  FROM players
) t
WHERE rn = 1;
```

Filter on the number in an outer query: a window result cannot go in `WHERE` directly.
