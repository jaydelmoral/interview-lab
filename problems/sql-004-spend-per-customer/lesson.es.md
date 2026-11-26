# JOIN conecta tablas

`JOIN ... ON` empareja filas de dos tablas por una clave común. Encadena varios joins para ir de un cliente a los productos que compró.

```sql
SELECT a.name, SUM(l.qty * l.price) AS total
FROM accounts a
JOIN lines l ON l.account_id = a.id
GROUP BY a.id, a.name;
```

Un join interno descarta las filas que no tienen pareja del otro lado.
