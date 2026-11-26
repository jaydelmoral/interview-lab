SELECT a.team, ROUND(AVG(t.resolution_hours), 1) AS avg_hours FROM tickets t JOIN agents a ON a.id = t.agent_id WHERE t.status = 'closed' GROUP BY a.team ORDER BY avg_hours DESC, a.team;
