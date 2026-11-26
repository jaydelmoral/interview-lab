# RANK and DENSE_RANK

`DENSE_RANK() OVER (PARTITION BY g ORDER BY x DESC)` gives rank 1 to the highest value of each group, rank 2 to the next different value, with no gaps; tied rows share a rank.

```sql
SELECT team, score FROM (
  SELECT team, score,
    DENSE_RANK() OVER (PARTITION BY team ORDER BY score DESC) AS rk
  FROM results
) t
WHERE rk = 2;
```

Several rows can share rank 2: collapse them with `GROUP BY` or `DISTINCT`.
