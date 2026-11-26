# Build multi-etapa para un servicio Java

Este Dockerfile compila el servicio **y** lo entrega en la misma imagen, así que la imagen final lleva Maven, el código fuente y cientos de megabytes que producción nunca usa.

**Qué hacer:**

- Divide el build en **dos etapas**: una que compila (`FROM ... AS build`) y una final que ejecuta, que recibe solo el jar con `COPY --from=build`.
- La etapa final debe usar una imagen de **ejecución** (un JRE), no Maven ni un JDK.
- Mantén **fijas** todas las imágenes base, corre con un usuario **no root** y deja `CMD` en forma exec.

No se construye ni se ejecuta nada: solo se lee el archivo.
