# GROUP BY y COUNT

`GROUP BY` junta en una fila las filas que comparten un valor, y las funciones de agregación como `COUNT(*)` resumen cada grupo.

```sql
SELECT city, COUNT(*) AS people
FROM residents
GROUP BY city;
```

Toda columna del `SELECT` debe estar en `GROUP BY` o dentro de un agregado.
