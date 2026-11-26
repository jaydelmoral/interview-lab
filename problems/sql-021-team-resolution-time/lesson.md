# AVG, ROUND and NULL

`AVG(x)` ignores `NULL` values. `ROUND(x, 1)` keeps one decimal. Filter the rows that matter (`WHERE status = 'closed'`) before grouping.

```sql
SELECT region, ROUND(AVG(minutes), 1) AS avg_minutes
FROM calls
WHERE finished = 1
GROUP BY region;
```

Join through the agent to reach the team.
