SELECT m.name AS manager, COUNT(*) AS reports FROM employees e JOIN employees m ON m.id = e.manager_id GROUP BY m.id, m.name ORDER BY reports DESC, m.name;
