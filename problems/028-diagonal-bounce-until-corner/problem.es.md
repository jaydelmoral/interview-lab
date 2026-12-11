# Rebotes en diagonal hasta una esquina

Un sensor láser recorre una sala modelada como una matriz de `rows × cols` celdas. Parte de la celda `(r, c)` y en cada paso avanza una celda en diagonal, en la dirección `dir`: `"UL"`, `"UR"`, `"DL"` o `"DR"` (U = arriba, D = abajo, L = izquierda, R = derecha). Si el siguiente paso lo sacaría de la matriz por arriba o por abajo, invierte su componente vertical; si lo sacaría por un lado, invierte la horizontal. Cada paso en que invierte algo cuenta como un rebote, y en ese mismo paso avanza ya con la dirección nueva. El recorrido termina al llegar a cualquiera de las 4 esquinas.

Devuelve cuántos rebotes hubo antes de llegar a una esquina, o -1 si nunca llega a ninguna.

Implementa `int bouncesUntilCorner(int rows, int cols, int r, int c, String dir)` en la clase `Solution`. Complejidad objetivo: O(rows × cols).

```java
bouncesUntilCorner(3, 4, 1, 1, "DR")  // 3
bouncesUntilCorner(3, 3, 1, 0, "UR")  // -1
```
