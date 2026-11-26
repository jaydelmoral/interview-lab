# Multi-stage Build for a Java Service

This Dockerfile compiles the service **and** ships it in the same image, so the final image carries Maven, the sources and hundreds of megabytes that production never uses.

**What to do:**

- Split the build into **two stages**: one that compiles (`FROM ... AS build`) and a final one that runs, receiving only the jar with `COPY --from=build`.
- The final stage must use a **runtime** image (a JRE), not Maven or a JDK.
- Keep every base image **pinned**, run as a **non-root** user and keep `CMD` in exec form.

Nothing is built or run: the file is only read.
