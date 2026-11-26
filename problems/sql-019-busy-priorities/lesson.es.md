# Filtrar grupos con HAVING

`HAVING` es el `WHERE` de los grupos: conserva solo los grupos cuyo agregado cumple una condición, como `COUNT(*) > 2`.

```sql
SELECT city, COUNT(*) AS n
FROM stores
GROUP BY city
HAVING COUNT(*) > 2;
```

`HAVING` se ejecuta después de `GROUP BY`; `WHERE` antes.
