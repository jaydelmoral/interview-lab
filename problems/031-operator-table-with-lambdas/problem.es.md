# Tabla de operadores con lambdas

Una calculadora de facturación recibe tres arreglos paralelos: los operandos izquierdos `a`, los operadores `ops` y los operandos derechos `b`. En lugar de un `switch`, guarda cada operación como una lambda en un mapa y la busca por su símbolo. La interfaz funcional ya viene en la plantilla:

```java
@FunctionalInterface
interface Operation {
    int apply(int a, int b);
}
```

**Especificaciones:**

- `operations()` devuelve un `Map<Character, Operation>` con exactamente cuatro entradas: `'+'`, `'-'`, `'*'` y `'/'` (la división entera de Java, que trunca hacia cero).
- `evaluate(a, ops, b)` devuelve un arreglo con el resultado de cada posición, `a[i] ops[i] b[i]`, usando ese mapa.
- Un operador que no está en el mapa lanza `IllegalArgumentException`.
- Los tres arreglos tienen el mismo largo, de 0 a 100 000. Para `'/'`, `b[i]` nunca es 0. Todos los resultados caben en un `int`.

Implementa `static Map<Character, Operation> operations()` y `static int[] evaluate(int[] a, char[] ops, int[] b)` en la clase `Solution` (la interfaz `Operation` ya viene en la plantilla).

**Ejemplo:**

```java
evaluate(new int[]{8, 5, 6, 7}, new char[]{'+', '-', '*', '/'}, new int[]{2, 9, 7, 2})  // [10, -4, 42, 3]
evaluate(new int[]{-7}, new char[]{'/'}, new int[]{2})                                    // [-3]
evaluate(new int[]{1}, new char[]{'%'}, new int[]{1})                                     // lanza IllegalArgumentException
```
