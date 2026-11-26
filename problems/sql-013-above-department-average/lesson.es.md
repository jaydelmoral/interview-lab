# Subconsultas correlacionadas

Una subconsulta puede referirse a la fila de la consulta externa. Así comparas cada fila con un valor calculado de su propio grupo, como el promedio de su departamento.

```sql
SELECT p.name
FROM players p
WHERE p.score > (
  SELECT AVG(q.score) FROM players q WHERE q.team = p.team
);
```

Dale alias distintos a la tabla interna y a la externa.
