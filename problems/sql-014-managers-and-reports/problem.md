# Managers and Their Direct Reports

Every employee row points to its manager through `manager_id`. HR wants the number of direct reports per manager.

**Return:**

- `manager` (the manager's name) and `reports`, only for people with at least one direct report.
- Most reports first; on a tie, by `manager`.
