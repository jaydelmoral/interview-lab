# Combinar condiciones

`AND` exige las dos condiciones, `OR` al menos una. Los valores de texto van entre comillas simples y se comparan exactamente.

```sql
SELECT id, title
FROM tasks
WHERE state = 'open' AND owner = 'ana'
ORDER BY due_date;
```

¿Mezclas `AND` y `OR`? Agrega paréntesis para dejar clara la intención.
