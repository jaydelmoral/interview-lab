# HAVING filters groups

`WHERE` filters rows before grouping; `HAVING` filters the groups after the aggregates are computed. `COUNT(DISTINCT x)` counts different values.

```sql
SELECT city, COUNT(DISTINCT year) AS years
FROM events
GROUP BY city
HAVING COUNT(DISTINCT year) >= 2;
```

You cannot use an aggregate in `WHERE`.
