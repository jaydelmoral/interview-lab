# First row per group

A classic pattern: number the rows of each group with `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` and keep the rows numbered 1 in an outer query.

```sql
SELECT name, day FROM (
  SELECT p.name, v.day,
    ROW_NUMBER() OVER (PARTITION BY p.id ORDER BY v.day, v.id) AS rn
  FROM people p JOIN visits v ON v.person_id = p.id
) t
WHERE rn = 1;
```

Include a unique column in the `ORDER BY` so ties are broken the same way every time.
