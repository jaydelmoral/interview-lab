# ORDER BY with LIMIT

To get 'the top n', sort the rows in the order that puts the best first and keep only n of them with `LIMIT`.

```sql
SELECT name, points
FROM scores
ORDER BY points DESC, name
LIMIT 3;
```

Always add a tie-breaking column so the answer is stable.
