# Separar lecturas de sensores

Una planta recibe lecturas de temperatura y necesita separarlas en válidas (dentro del rango `[min, max]`, con ambos extremos incluidos) e inválidas, conservando el orden original en cada grupo.

**Especificaciones:**

- Devuelve un mapa con la clave `true` para las lecturas válidas y `false` para las inválidas.
- **Las dos claves deben existir siempre**, aunque su lista esté vacía.
- Cada lista conserva el orden original de las lecturas, y los valores repetidos siguen repetidos.
- El arreglo tiene de 0 a 1 000 000 de lecturas, y `min <= max`.

Implementa `static Map<Boolean, List<Integer>> splitReadings(int[] readings, int min, int max)` en la clase `Solution`.

**Ejemplo:**

```java
splitReadings(new int[]{12, 45, -3, 30, 99, 30}, 0, 50)   // {false=[-3, 99], true=[12, 45, 30, 30]}
splitReadings(new int[]{0, 50}, 0, 50)                     // {false=[], true=[0, 50]}  (los extremos del rango son válidos)
splitReadings(new int[]{}, 0, 10)                          // {false=[], true=[]}       (las dos claves existen aunque no haya lecturas)
```
