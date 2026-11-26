# Conditions in ON versus WHERE

With a `LEFT JOIN`, a condition on the right table belongs in `ON`. If you put it in `WHERE`, the rows without a match are filtered out and the join silently becomes an inner join.

```sql
SELECT a.name, COUNT(l.id) AS big_lines
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id AND l.qty > 10
GROUP BY a.id, a.name;
```

This is one of the most common SQL mistakes in interviews.
