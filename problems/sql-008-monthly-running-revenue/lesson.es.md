# Acumulados con SUM OVER

`SUM(x) OVER (ORDER BY y)` suma `x` fila por fila siguiendo `y`: cada fila muestra el total hasta ahí. Agrega primero en una subconsulta y pon la ventana encima.

```sql
SELECT day, sales, SUM(sales) OVER (ORDER BY day) AS so_far
FROM (
  SELECT day, SUM(amount) AS sales FROM takings GROUP BY day
) t;
```

`SUBSTR(fecha, 1, 7)` da el año y el mes de una fecha escrita como `AAAA-MM-DD`.
