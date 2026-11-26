# LEFT JOIN conserva las filas sin pareja

`LEFT JOIN` conserva todas las filas de la tabla izquierda; donde no hay pareja, las columnas de la derecha son `NULL`. Filtrar `IS NULL` encuentra las filas sin pareja.

```sql
SELECT a.name
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id
WHERE l.id IS NULL;
```

`NOT EXISTS` y `NOT IN` pueden responder la misma pregunta.
