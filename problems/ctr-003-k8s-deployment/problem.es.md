# Deja listo para producción un Deployment de Kubernetes

Este Deployment funciona en una laptop, pero no sobreviviría en producción. Edita el manifiesto para que siga las buenas prácticas.

**Qué corregir:**

- Corre **al menos dos réplicas**.
- Usa una **etiqueta de imagen fija**, nunca `latest`.
- Agrega una **readinessProbe y una livenessProbe**.
- Declara **requests y limits** de cpu y memoria.
- Prohíbe **root y la escalada de privilegios** (`securityContext`).
- Lee la contraseña de la base de datos de un **Secret** (`secretKeyRef`), no de un `value` literal.

No se aplica nada a un clúster: el manifiesto solo se lee.
