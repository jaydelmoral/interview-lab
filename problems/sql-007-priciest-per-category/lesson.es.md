# Funciones de ventana: ROW_NUMBER

Una función de ventana calcula un valor por fila mirando un grupo de filas relacionadas sin colapsarlas. `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` numera las filas de cada grupo.

```sql
SELECT team, name FROM (
  SELECT team, name,
    ROW_NUMBER() OVER (PARTITION BY team ORDER BY score DESC) AS rn
  FROM players
) t
WHERE rn = 1;
```

Filtra por el número en una consulta externa: un resultado de ventana no puede ir directo en `WHERE`.
