SELECT id, opened_at FROM tickets WHERE status = 'open' AND priority = 'urgent' ORDER BY opened_at, id;
