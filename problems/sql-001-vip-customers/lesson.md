# WHERE filters rows

`WHERE` keeps only the rows that meet a condition, before anything is sorted or shown.

```sql
SELECT name, city
FROM cities
WHERE population > 1000000
ORDER BY name;
```

Conditions combine with `AND` and `OR`; use parentheses when you mix them.
