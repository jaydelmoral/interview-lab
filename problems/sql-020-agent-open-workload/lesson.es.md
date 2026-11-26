# Condiciones en ON frente a WHERE

Con un `LEFT JOIN`, una condición sobre la tabla derecha va en `ON`. Si la pones en `WHERE`, las filas sin pareja se filtran y el join se vuelve interno sin avisar.

```sql
SELECT a.name, COUNT(l.id) AS big_lines
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id AND l.qty > 10
GROUP BY a.id, a.name;
```

Es uno de los errores de SQL más comunes en entrevistas.
