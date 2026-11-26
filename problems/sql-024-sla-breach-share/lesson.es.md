# Agregación condicional

`SUM(CASE WHEN condición THEN 1 ELSE 0 END)` cuenta solo las filas que cumplen la condición, dentro de un `GROUP BY` normal. Multiplica por `100.0` para evitar la división entera.

```sql
SELECT team,
  ROUND(100.0 * SUM(CASE WHEN late = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM deliveries
GROUP BY team;
```

`100 * a / b` con enteros trunca; `100.0 * a / b` no.
