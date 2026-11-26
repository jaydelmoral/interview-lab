# COUNT sobre un LEFT JOIN

`COUNT(*)` cuenta filas, pero `COUNT(columna)` ignora los `NULL`. Tras un `LEFT JOIN`, contar una columna de la tabla derecha da 0 para las filas sin pareja.

```sql
SELECT a.name, COUNT(l.id) AS lines
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id
GROUP BY a.id, a.name;
```

`COUNT(*)` daría 1 para un grupo vacío: cuenta mejor una columna de la tabla derecha.
