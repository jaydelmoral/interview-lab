# Punto más iluminado de la calle

Una calle recta se modela como la recta numérica. Cada lámpara se da como `[posición, radio]` e ilumina todos los puntos enteros `x` con `posición − radio ≤ x ≤ posición + radio` (ambos extremos incluidos). El brillo de un punto es cuántas lámparas lo iluminan. Devuelve el punto con mayor brillo; si hay empate, el más pequeño.

Implementa `int brightestPoint(int[][] lamps)` en la clase `Solution`. Complejidad objetivo: O(n log n), con n = número de lámparas (no depende del tamaño de los radios).

```java
brightestPoint(new int[][]{{-2, 3}, {2, 2}, {5, 3}})  // 0
brightestPoint(new int[][]{{0, 1}, {2, 1}})            // 1
```
