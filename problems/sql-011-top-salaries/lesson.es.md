# ORDER BY con LIMIT

Para obtener 'los mejores n', ordena las filas de forma que los mejores queden primero y conserva solo n con `LIMIT`.

```sql
SELECT name, points
FROM scores
ORDER BY points DESC, name
LIMIT 3;
```

Agrega siempre una columna de desempate para que la respuesta sea estable.
