# Lecturas pares de sensores

Una pasarela recibe lecturas enteras de sensores de campo. El tablero solo grafica las lecturas **pares**.

**Especificaciones:**

- El cero y los pares negativos cuentan como pares; `-3` es impar.
- Usa **funciones de Stream**. Devuelve una lista **nueva** conservando el orden original; la entrada nunca es `null`, puede estar vacía y no debe modificarse.
- Se ejecuta con hasta un millón de lecturas.

Implementa `static List<Integer> evenReadings(List<Integer> readings)` en la clase `Solution`.

**Ejemplo:**

```java
evenReadings(Arrays.asList(7, 12, -4, 0, 9, 30, 15))  // [12, -4, 0, 30]
```
