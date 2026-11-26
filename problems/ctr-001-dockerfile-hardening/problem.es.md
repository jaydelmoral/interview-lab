# Endurece un Dockerfile

Un equipo entrega su servicio Java con este Dockerfile. Se construye, pero una revisión de seguridad encontró varios problemas. Corrige el archivo para que siga las buenas prácticas.

**Qué corregir:**

- La imagen base debe tener una **etiqueta fija** (nunca `latest`).
- El contenedor **no debe correr como root**.
- Usa `COPY`, no `ADD`, para archivos locales.
- Define un **`HEALTHCHECK`** y conserva `EXPOSE 8080`.
- `CMD` debe usar la **forma exec** (arreglo JSON).
- Ningún **secreto** debe estar escrito en la imagen: la contraseña se entrega cuando arranca el contenedor.

Edita el Dockerfile de la derecha y envíalo. Cada regla que corrijas da puntos; no se construye ni se ejecuta nada, solo se lee el archivo.
