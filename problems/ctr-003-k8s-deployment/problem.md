# Make a Kubernetes Deployment Production-Ready

This Deployment works on a laptop, but it would not survive production. Edit the manifest so that it follows good practice.

**What to fix:**

- Run **at least two replicas**.
- Use a **pinned image tag**, never `latest`.
- Add a **readinessProbe and a livenessProbe**.
- Declare cpu and memory **requests and limits**.
- Forbid **root and privilege escalation** (`securityContext`).
- Read the database password from a **Secret** (`secretKeyRef`), not from a literal `value`.

Nothing is applied to a cluster: the manifest is only read.
