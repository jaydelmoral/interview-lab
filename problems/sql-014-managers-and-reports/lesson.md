# Self joins

A table can be joined with itself when its rows point to other rows of the same table (an employee and its manager). Use two different aliases for the two roles.

```sql
SELECT boss.name, COUNT(*) AS team_size
FROM staff worker
JOIN staff boss ON boss.id = worker.boss_id
GROUP BY boss.id, boss.name;
```

People without a manager have `NULL` in `manager_id` and drop out of an inner join.
