# Filtrar filas con WHERE

`WHERE` deja solo las filas que cumplen una condición, antes de ordenar o mostrar nada.

```sql
SELECT name, city
FROM cities
WHERE population > 1000000
ORDER BY name;
```

Las condiciones se combinan con `AND` y `OR`; usa paréntesis cuando las mezcles.
