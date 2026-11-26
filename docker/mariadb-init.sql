-- Runs once when the MariaDB container is created (docker compose --profile mariadb up -d).
-- The SQL exercises of Interview Lab run the student's query as this user: it has NO privileges of its own; the app grants it
-- SELECT on a throw-away database for each run and drops that database afterwards.
CREATE USER IF NOT EXISTS 'ilab_ro'@'localhost' IDENTIFIED BY '';
CREATE USER IF NOT EXISTS 'ilab_ro'@'%' IDENTIFIED BY '';
