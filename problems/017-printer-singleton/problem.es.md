# Una sola impresora para toda la aplicación

Una aplicación de oficina manda todo su texto a una única impresora compartida. Crear dos impresoras mezclaría su salida, así que el programa debe garantizar que **solo exista una**.

**Especificaciones:**

- La clase `Printer` es un **Singleton**: `getInstance()` siempre devuelve el mismo objeto, incluso cuando muchos hilos lo piden al mismo tiempo, y nadie fuera de la clase puede crear otro.
- `print(String message)` escribe el mensaje seguido de un salto de línea en la salida estándar. Un mensaje `null` se rechaza con `IllegalArgumentException`.

Implementa la clase `Printer`.

**Ejemplo:**

```java
Printer a = Printer.getInstance();
Printer b = Printer.getInstance();
a == b                 // true
a.print("Reporte listo"); // escribe: Reporte listo
```
