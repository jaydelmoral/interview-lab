# Aggregates as window functions

Put `OVER (PARTITION BY ...)` after an aggregate such as `MAX(x)` and it is computed per group but returned on every row, so you can mix it with the row's own values.

```sql
SELECT name, MAX(score) OVER (PARTITION BY team) - score AS behind
FROM players;
```

Without `OVER`, `MAX` would collapse the rows of each group into one.
