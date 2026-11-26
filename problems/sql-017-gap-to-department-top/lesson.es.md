# Agregados como funciones de ventana

Pon `OVER (PARTITION BY ...)` después de un agregado como `MAX(x)` y se calcula por grupo pero se devuelve en cada fila, así puedes combinarlo con los valores propios de la fila.

```sql
SELECT name, MAX(score) OVER (PARTITION BY team) - score AS behind
FROM players;
```

Sin `OVER`, `MAX` colapsaría en una sola las filas de cada grupo.
