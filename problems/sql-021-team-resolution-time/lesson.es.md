# AVG, ROUND y NULL

`AVG(x)` ignora los valores `NULL`. `ROUND(x, 1)` conserva un decimal. Filtra las filas que importan (`WHERE status = 'closed'`) antes de agrupar.

```sql
SELECT region, ROUND(AVG(minutes), 1) AS avg_minutes
FROM calls
WHERE finished = 1
GROUP BY region;
```

Haz el join por el agente para llegar al equipo.
