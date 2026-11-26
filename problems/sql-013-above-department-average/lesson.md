# Correlated subqueries

A subquery can refer to the row of the outer query. That lets you compare each row with a value computed from its own group, such as the average of its department.

```sql
SELECT p.name
FROM players p
WHERE p.score > (
  SELECT AVG(q.score) FROM players q WHERE q.team = p.team
);
```

Give the inner and outer tables different aliases.
