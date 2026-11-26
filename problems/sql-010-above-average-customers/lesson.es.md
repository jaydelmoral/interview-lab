# CTE con WITH

Una expresión de tabla común (`WITH nombre AS (...)`) da nombre a una subconsulta para leerla y reutilizarla como una tabla. Hace legibles las consultas largas.

```sql
WITH totals AS (
  SELECT team, SUM(points) AS pts FROM games GROUP BY team
)
SELECT team, pts
FROM totals
WHERE pts > (SELECT AVG(pts) FROM totals);
```

Una CTE puede usarse varias veces en la misma consulta.
