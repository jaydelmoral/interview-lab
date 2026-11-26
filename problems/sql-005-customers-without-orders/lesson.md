# LEFT JOIN keeps unmatched rows

`LEFT JOIN` keeps every row of the left table; where there is no match, the right-side columns are `NULL`. Filtering `IS NULL` finds the rows with no match.

```sql
SELECT a.name
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id
WHERE l.id IS NULL;
```

`NOT EXISTS` and `NOT IN` can answer the same question.
