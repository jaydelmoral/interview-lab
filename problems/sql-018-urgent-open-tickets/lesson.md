# Combining conditions

`AND` requires both conditions, `OR` requires at least one. Text values go in single quotes and are compared exactly.

```sql
SELECT id, title
FROM tasks
WHERE state = 'open' AND owner = 'ana'
ORDER BY due_date;
```

Mixing `AND` and `OR`? Add parentheses to make the intent explicit.
