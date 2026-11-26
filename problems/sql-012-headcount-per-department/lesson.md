# COUNT over a LEFT JOIN

`COUNT(*)` counts rows, but `COUNT(column)` skips `NULL`s. After a `LEFT JOIN`, counting a column of the right table gives 0 for the rows without a match.

```sql
SELECT a.name, COUNT(l.id) AS lines
FROM accounts a
LEFT JOIN lines l ON l.account_id = a.id
GROUP BY a.id, a.name;
```

`COUNT(*)` would give 1 for an empty group: count a column of the right table instead.
