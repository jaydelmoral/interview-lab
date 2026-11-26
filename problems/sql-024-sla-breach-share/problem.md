# SLA Breach Share

The SLA says a ticket must be closed within 24 hours. For every priority, what share of the closed tickets took longer than that?

**Return:**

- `priority` and `breach_pct`: percentage of closed tickets with `resolution_hours > 24`, rounded to 1 decimal.
- Highest percentage first; on a tie, by `priority`.
