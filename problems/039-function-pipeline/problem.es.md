# Tubería de funciones

Un motor de reglas de precios aplica una secuencia de pasos a un valor inicial. Cada paso es un texto:

- `ADD n` suma `n`.
- `SUB n` resta `n`.
- `MUL n` multiplica por `n`.
- `SQUARE` eleva al cuadrado.
- `NEG` cambia el signo.

**Especificaciones:**

- `toFunction(String step)` convierte un paso en un `Function<Integer, Integer>`.
- `runPipeline(start, steps)` combina todos los pasos **en una sola función**, en el orden dado, y la aplica a `start`.
- Si no hay pasos, devuelve `start`.
- Un paso desconocido lanza `IllegalArgumentException`.
- Hay de 0 a 1000 pasos, y todos los valores intermedios caben en un `int`.

Implementa `static Function<Integer, Integer> toFunction(String step)` y `static int runPipeline(int start, List<String> steps)` en la clase `Solution`.

**Ejemplo:**

```java
runPipeline(3, List.of("ADD 2", "MUL 3", "SQUARE", "NEG"))   // -225   (3 -> 5 -> 15 -> 225 -> -225)
runPipeline(5, List.of("MUL 2", "ADD 1"))                     // 11     (5 * 2 = 10, y luego + 1)
runPipeline(5, List.of("ADD 1", "MUL 2"))                     // 12     (el orden importa: (5 + 1) * 2)
runPipeline(7, List.of())                                     // 7      (sin pasos el valor no cambia)
```
