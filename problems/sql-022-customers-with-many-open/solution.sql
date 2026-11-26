SELECT c.name, COUNT(*) AS open_tickets FROM customers c JOIN tickets t ON t.customer_id = c.id WHERE t.status = 'open' GROUP BY c.id, c.name HAVING COUNT(*) >= 2 ORDER BY open_tickets DESC, c.name;
