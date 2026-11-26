# WHERE and HAVING together

Use `WHERE` to choose the rows to count (open tickets) and `HAVING` to keep the groups whose count passes a threshold.

```sql
SELECT a.name, COUNT(*) AS n
FROM accounts a
JOIN lines l ON l.account_id = a.id
WHERE l.paid = 0
GROUP BY a.id, a.name
HAVING COUNT(*) >= 2;
```

Order of work: `WHERE`, then `GROUP BY`, then `HAVING`.
