# Running totals with SUM OVER

`SUM(x) OVER (ORDER BY y)` adds up `x` row by row following `y`: every row shows the total so far. Aggregate first in a subquery, then add the window on top.

```sql
SELECT day, sales, SUM(sales) OVER (ORDER BY day) AS so_far
FROM (
  SELECT day, SUM(amount) AS sales FROM takings GROUP BY day
) t;
```

`SUBSTR(date, 1, 7)` gives the year and month of a date written as `YYYY-MM-DD`.
