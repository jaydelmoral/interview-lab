# Sorting and LIMIT

`ORDER BY` sorts; add `DESC` for descending. `LIMIT n` keeps the first n rows of the sorted result.

```sql
SELECT name, score
FROM players
ORDER BY score DESC, name
LIMIT 5;
```

A second column in `ORDER BY` breaks the ties of the first one.
