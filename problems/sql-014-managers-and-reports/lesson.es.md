# Autojoins

Una tabla puede unirse consigo misma cuando sus filas apuntan a otras filas de la misma tabla (un empleado y su jefe). Usa dos alias distintos para los dos papeles.

```sql
SELECT boss.name, COUNT(*) AS team_size
FROM staff worker
JOIN staff boss ON boss.id = worker.boss_id
GROUP BY boss.id, boss.name;
```

Quien no tiene jefe tiene `NULL` en `manager_id` y se descarta en un join interno.
