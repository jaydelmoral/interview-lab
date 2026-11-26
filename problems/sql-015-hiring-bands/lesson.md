# CASE to build categories

`CASE WHEN ... THEN ... END` turns a value into a label. Compute the label in a subquery, then group by it.

```sql
SELECT size, COUNT(*) AS n FROM (
  SELECT CASE WHEN pop < 1000 THEN 'small'
              WHEN pop < 100000 THEN 'medium'
              ELSE 'large' END AS size
  FROM towns
) t
GROUP BY size;
```

`SUBSTR(date, 1, 4)` gives the year of a date written as `YYYY-MM-DD`; four-digit years compare correctly as text.
