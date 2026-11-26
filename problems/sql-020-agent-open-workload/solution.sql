SELECT a.name AS agent, COUNT(t.id) AS open_tickets FROM agents a LEFT JOIN tickets t ON t.agent_id = a.id AND t.status = 'open' GROUP BY a.id, a.name ORDER BY open_tickets DESC, a.name;
