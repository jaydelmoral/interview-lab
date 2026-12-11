# Historial de comandos con !n

Una terminal guarda el historial de comandos de una sesión. Cada elemento es un comando real (`"cp"`, `"ls"` o `"mv"`) o una repetición con la forma `"!n"`, que vuelve a ejecutar el comando de la posición `n` del historial (contando desde 1). La posición `n` también puede ser una repetición, así que hay que seguir la cadena hasta llegar al comando real. Devuelve cuántas veces se ejecutó cada comando, en el orden `[cp, ls, mv]`.

Implementa `int[] countCommands(String[] history)` en la clase `Solution`. Complejidad objetivo: O(n).

```java
countCommands(new String[]{"ls", "mv", "cp", "!1", "!4", "mv", "!5"})  // [1, 4, 2]
countCommands(new String[]{"cp", "!1", "!2"})                          // [3, 0, 0]
```
