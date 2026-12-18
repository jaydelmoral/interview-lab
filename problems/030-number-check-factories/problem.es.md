# Fábricas de verificaciones numéricas

Un servicio de validación aplica distintas verificaciones a números de folio. Cada verificación se describe con una interfaz funcional que ya viene en la plantilla:

```java
@FunctionalInterface
interface NumberCheck {
    boolean check(int n);
}
```

**Especificaciones:**

- Escribe tres métodos que **devuelvan una lambda** (no un `boolean`): el método no recibe el número, fabrica la verificación.
- `isEven()` acepta los números pares; `isPerfectSquare()` acepta los cuadrados perfectos (0, 1, 4, 9, …) y un número negativo nunca lo es; `hasDistinctDigits()` acepta los números en los que ningún dígito se repite, y el signo no cuenta como dígito.
- Después implementa `runChecks`, que recibe consultas `[tipo, número]` y devuelve una etiqueta por consulta, en el mismo orden: el tipo `1` da `EVEN` u `ODD`, el tipo `2` da `SQUARE` o `NOT SQUARE`, el tipo `3` da `DISTINCT` o `REPEATED`.
- Un tipo distinto de 1, 2 o 3 lanza `IllegalArgumentException`.
- Hay hasta 100 000 consultas, y cada número es cualquier `int`, incluidos los negativos.

Implementa `static NumberCheck isEven()`, `static NumberCheck isPerfectSquare()`, `static NumberCheck hasDistinctDigits()` y `static List<String> runChecks(int[][] queries)` en la clase `Solution` (la interfaz `NumberCheck` ya viene en la plantilla).

**Ejemplo:**

```java
runChecks(new int[][]{{1, 7}, {2, 49}, {3, 1231}, {2, 50}, {3, 9876}})  // [ODD, SQUARE, REPEATED, NOT SQUARE, DISTINCT]
runChecks(new int[][]{{1, -4}, {2, 0}, {2, -4}})                        // [EVEN, SQUARE, NOT SQUARE]
runChecks(new int[][]{{3, -102}})                                        // [DISTINCT]
```
