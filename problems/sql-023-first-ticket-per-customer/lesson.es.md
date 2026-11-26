# Primera fila de cada grupo

Un patrón clásico: numera las filas de cada grupo con `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` y conserva las numeradas con 1 en una consulta externa.

```sql
SELECT name, day FROM (
  SELECT p.name, v.day,
    ROW_NUMBER() OVER (PARTITION BY p.id ORDER BY v.day, v.id) AS rn
  FROM people p JOIN visits v ON v.person_id = p.id
) t
WHERE rn = 1;
```

Incluye una columna única en el `ORDER BY` para que los empates se resuelvan igual siempre.
