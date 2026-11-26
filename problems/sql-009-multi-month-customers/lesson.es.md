# HAVING filtra grupos

`WHERE` filtra filas antes de agrupar; `HAVING` filtra los grupos una vez calculados los agregados. `COUNT(DISTINCT x)` cuenta valores distintos.

```sql
SELECT city, COUNT(DISTINCT year) AS years
FROM events
GROUP BY city
HAVING COUNT(DISTINCT year) >= 2;
```

No puedes usar un agregado en `WHERE`.
