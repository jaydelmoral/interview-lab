# Fix a Docker Compose Stack

A small shop runs a web service and a PostgreSQL database with this `docker-compose.yml`. It starts, but it has several problems for anything beyond a demo. Edit the file.

**What to fix:**

- **Pin** the image versions.
- The database must **not publish a port** to the host.
- No **password** written in the file: take it from the environment (`${DB_PASSWORD}`).
- The web service must **wait for a healthy database**: add a `healthcheck` to the database and use `depends_on` with `condition: service_healthy`.
- Give every service a **restart policy**.

Nothing is started: the file is only read.
