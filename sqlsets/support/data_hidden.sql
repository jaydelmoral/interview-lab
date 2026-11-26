INSERT INTO agents (id, name, team) VALUES
  (1, 'Pilar Vidal', 'billing'),
  (2, 'Quirino Báez', 'tech'),
  (3, 'Regina Sanz', 'billing'),
  (4, 'Saúl Ponce', 'tech'),
  (5, 'Tere Nieto', 'tech');
INSERT INTO customers (id, name, plan) VALUES
  (1, 'Librería Aurora', 'pro'),
  (2, 'Gimnasio Cima', 'free'),
  (3, 'Hotel Playa', 'enterprise'),
  (4, 'Imprenta Faro', 'free'),
  (5, 'Joyería Luz', 'pro'),
  (6, 'Kinder Arcoíris', 'free'),
  (7, 'Lavandería Ola', 'pro');
INSERT INTO tickets (id, customer_id, agent_id, priority, status, opened_at, resolution_hours) VALUES
  (1, 1, 1, 'normal', 'closed', '2025-04-01', 8),
  (2, 1, 4, 'urgent', 'closed', '2025-04-02', 30),
  (3, 2, 2, 'low', 'open', '2025-04-03', NULL),
  (4, 2, 2, 'low', 'closed', '2025-04-03', 90),
  (5, 3, 3, 'high', 'closed', '2025-04-05', 25),
  (6, 3, 4, 'urgent', 'open', '2025-04-06', NULL),
  (7, 4, 5, 'normal', 'open', '2025-04-07', NULL),
  (8, 4, 5, 'normal', 'closed', '2025-04-09', 24),
  (9, 5, 1, 'high', 'closed', '2025-04-10', 10),
  (10, 5, 2, 'urgent', 'open', '2025-04-11', NULL),
  (11, 6, 4, 'normal', 'closed', '2025-04-12', 40),
  (12, 6, 3, 'high', 'open', '2025-04-13', NULL),
  (13, 1, 2, 'high', 'open', '2025-04-14', NULL),
  (14, 3, 5, 'urgent', 'closed', '2025-04-15', 36),
  (15, 2, 1, 'low', 'closed', '2025-04-16', 12),
  (16, 5, 4, 'normal', 'open', '2025-04-17', NULL),
  (17, 4, 2, 'urgent', 'closed', '2025-04-18', 4),
  (18, 6, 5, 'low', 'open', '2025-04-19', NULL);
