SELECT e.name, d.name AS department, MAX(e.salary) OVER (PARTITION BY e.department_id) - e.salary AS gap FROM employees e JOIN departments d ON d.id = e.department_id ORDER BY gap DESC, e.name;
