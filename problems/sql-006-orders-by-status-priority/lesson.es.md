# CASE dentro de ORDER BY

`CASE` no es solo para `SELECT`. Dentro de `ORDER BY` convierte un valor en un rango, así puedes ordenar con una regla propia que la columna por sí sola no expresa.

```sql
SELECT name, level
FROM alerts
ORDER BY CASE level
  WHEN 'critical' THEN 1
  WHEN 'warning' THEN 2
  ELSE 3
END;
```

Usa `ELSE` para todo valor que no listaste.
