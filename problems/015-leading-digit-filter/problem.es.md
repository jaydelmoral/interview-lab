# Códigos de rastreo que empiezan con 1

Una empresa de paquetería guarda sus códigos de rastreo como enteros. Soporte necesita todos los códigos cuyo **primer dígito es 1**.

**Especificaciones:**

- El primer dígito se toma del valor absoluto: el signo menos no es un dígito, así que `-17` empieza con 1 y `-250` no. `0` no empieza con 1.
- Usa **funciones de Stream**. Devuelve una lista **nueva** conservando el orden original; la entrada nunca es `null`, puede estar vacía y no debe modificarse.
- Se ejecuta con hasta un millón de códigos.

Implementa `static List<Integer> startingWithOne(List<Integer> numbers)` en la clase `Solution`.

**Ejemplo:**

```java
startingWithOne(Arrays.asList(120, 35, 1, -17, 902, 1999, 21, -250))  // [120, 1, -17, 1999]
```
