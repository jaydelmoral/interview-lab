# Validar resultados de operaciones

Un sistema de facturación registra operaciones de suma y resta en cuatro arreglos paralelos del mismo largo: `a` y `c` son los operandos, `op` es el operador (`'+'` o `'-'`) y `d` es el resultado que alguien capturó. Para cada posición `i`, indica si `a[i] op[i] c[i]` es igual a `d[i]`.

Implementa `boolean[] checkResults(int[] a, char[] op, int[] c, long[] d)` en la clase `Solution`. Complejidad objetivo: O(n).

```java
checkResults(new int[]{2, 5, 10}, new char[]{'+', '-', '-'}, new int[]{3, 1, 4}, new long[]{5, 4, 7})  // [true, true, false]
checkResults(new int[]{-3}, new char[]{'-'}, new int[]{-3}, new long[]{0})                            // [true]
```
