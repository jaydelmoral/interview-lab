# WHERE y HAVING juntos

Usa `WHERE` para elegir las filas que se cuentan (tickets abiertos) y `HAVING` para conservar los grupos cuyo conteo supera un umbral.

```sql
SELECT a.name, COUNT(*) AS n
FROM accounts a
JOIN lines l ON l.account_id = a.id
WHERE l.paid = 0
GROUP BY a.id, a.name
HAVING COUNT(*) >= 2;
```

Orden de trabajo: `WHERE`, luego `GROUP BY`, luego `HAVING`.
