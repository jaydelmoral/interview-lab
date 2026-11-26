# Harden a Dockerfile

A team ships its Java service with this Dockerfile. It builds, but a security review found several problems. Fix the file so that it follows good practice.

**What to fix:**

- The base image must have a **fixed tag** (never `latest`).
- The container must **not run as root**.
- Use `COPY`, not `ADD`, for local files.
- Define a **`HEALTHCHECK`** and keep `EXPOSE 8080`.
- `CMD` must use the **exec form** (JSON array).
- No **secret** may be written in the image: the password is provided when the container starts.

Edit the Dockerfile on the right and submit. Each rule you fix earns points; nothing is built or run, the file is only read.
