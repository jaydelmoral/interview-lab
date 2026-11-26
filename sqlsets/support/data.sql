INSERT INTO agents (id, name, team) VALUES
  (1, 'Lía Ortiz', 'billing'),
  (2, 'Marco Peña', 'tech'),
  (3, 'Nadia Cruz', 'tech'),
  (4, 'Omar Luna', 'billing');
INSERT INTO customers (id, name, plan) VALUES
  (1, 'Panadería Sol', 'free'),
  (2, 'Taller Norte', 'pro'),
  (3, 'Clínica Brisa', 'enterprise'),
  (4, 'Estudio Delta', 'pro'),
  (5, 'Ferretería Roca', 'free'),
  (6, 'Colegio Mirador', 'enterprise');
INSERT INTO tickets (id, customer_id, agent_id, priority, status, opened_at, resolution_hours) VALUES
  (1, 1, 1, 'low', 'closed', '2025-03-01', 5),
  (2, 1, 2, 'high', 'closed', '2025-03-04', 30),
  (3, 2, 2, 'urgent', 'open', '2025-03-05', NULL),
  (4, 2, 3, 'normal', 'closed', '2025-03-07', 12),
  (5, 3, 3, 'urgent', 'open', '2025-03-08', NULL),
  (6, 3, 1, 'low', 'closed', '2025-03-09', 48),
  (7, 4, 2, 'high', 'open', '2025-03-10', NULL),
  (8, 4, 2, 'high', 'closed', '2025-03-12', 20),
  (9, 5, 3, 'normal', 'open', '2025-03-13', NULL),
  (10, 5, 1, 'normal', 'closed', '2025-03-15', 26),
  (11, 6, 2, 'urgent', 'closed', '2025-03-16', 6),
  (12, 6, 3, 'high', 'open', '2025-03-18', NULL),
  (13, 1, 2, 'urgent', 'open', '2025-03-19', NULL),
  (14, 2, 3, 'normal', 'closed', '2025-03-20', 18),
  (15, 3, 1, 'high', 'open', '2025-03-21', NULL),
  (16, 4, 3, 'normal', 'closed', '2025-03-22', 72);
