# RANK y DENSE_RANK

`DENSE_RANK() OVER (PARTITION BY g ORDER BY x DESC)` da la posición 1 al valor más alto de cada grupo, la 2 al siguiente valor distinto, sin huecos; las filas empatadas comparten posición.

```sql
SELECT team, score FROM (
  SELECT team, score,
    DENSE_RANK() OVER (PARTITION BY team ORDER BY score DESC) AS rk
  FROM results
) t
WHERE rk = 2;
```

Varias filas pueden compartir la posición 2: júntalas con `GROUP BY` o `DISTINCT`.
