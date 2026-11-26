# Ordenar y LIMIT

`ORDER BY` ordena; agrega `DESC` para descendente. `LIMIT n` conserva las primeras n filas del resultado ordenado.

```sql
SELECT name, score
FROM players
ORDER BY score DESC, name
LIMIT 5;
```

Una segunda columna en `ORDER BY` desempata la primera.
