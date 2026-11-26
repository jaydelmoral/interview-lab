# CASE para crear categorías

`CASE WHEN ... THEN ... END` convierte un valor en una etiqueta. Calcula la etiqueta en una subconsulta y agrupa por ella.

```sql
SELECT size, COUNT(*) AS n FROM (
  SELECT CASE WHEN pop < 1000 THEN 'small'
              WHEN pop < 100000 THEN 'medium'
              ELSE 'large' END AS size
  FROM towns
) t
GROUP BY size;
```

`SUBSTR(fecha, 1, 4)` da el año de una fecha escrita como `AAAA-MM-DD`; los años de cuatro dígitos se comparan bien como texto.
