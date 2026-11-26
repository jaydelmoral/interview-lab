# Arregla un stack de Docker Compose

Una pequeña tienda corre un servicio web y una base de datos PostgreSQL con este `docker-compose.yml`. Arranca, pero tiene varios problemas para cualquier cosa más allá de una demo. Edita el archivo.

**Qué corregir:**

- **Fija** las versiones de las imágenes.
- La base de datos **no debe publicar un puerto** en el equipo.
- Ninguna **contraseña** escrita en el archivo: tómala del entorno (`${DB_PASSWORD}`).
- El servicio web debe **esperar a una base sana**: agrega un `healthcheck` a la base y usa `depends_on` con `condition: service_healthy`.
- Dale a cada servicio una **política de reinicio**.

No se arranca nada: el archivo solo se lee.
