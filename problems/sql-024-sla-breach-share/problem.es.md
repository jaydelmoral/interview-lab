# Porcentaje de incumplimiento del SLA

El SLA dice que un ticket debe cerrarse en 24 horas. Para cada prioridad, ¿qué porcentaje de los tickets cerrados tardó más?

**Devuelve:**

- `priority` y `breach_pct`: porcentaje de tickets cerrados con `resolution_hours > 24`, redondeado a 1 decimal.
- Primero el porcentaje más alto; en empate, por `priority`.
