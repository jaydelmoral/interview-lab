# Reglas para boletos de rifa

Una rifa comunitaria clasifica sus boletos con pequeñas **reglas**. Una regla es un trozo de comportamiento que responde una pregunta de sí o no sobre el número de un boleto. La interfaz que la describe ya viene en la plantilla:

```java
@FunctionalInterface
interface TicketRule {
    boolean accepts(int number);
}
```

**Especificaciones:**

- Cada uno de los tres métodos **devuelve** una regla, y cada regla debe escribirse como una **expresión lambda** (una referencia a un método también cuenta).
- `oddRule()` acepta los números impares; `primeRule()` acepta los números primos; `palindromeRule()` acepta los números cuyos dígitos se leen igual de izquierda a derecha y de derecha a izquierda.
- Una regla debe funcionar con **cualquier** `int`: el `0` y los pares negativos son pares, `-3` es impar; ningún número menor que `2` es primo; ningún número negativo es palíndromo.
- Una regla no guarda estado: si le haces dos veces la misma pregunta, responde lo mismo.
- Los boletos llegan hasta `Integer.MAX_VALUE`, y una regla debe responder casi al instante incluso ahí.

Implementa `static TicketRule oddRule()`, `static TicketRule primeRule()` y `static TicketRule palindromeRule()` en la clase `Solution` (la interfaz `TicketRule` ya viene en la plantilla).

**Ejemplo:**

```java
Solution.oddRule().accepts(7)            // true
Solution.oddRule().accepts(-4)           // false
Solution.primeRule().accepts(13)         // true
Solution.primeRule().accepts(91)         // false  (7 × 13)
Solution.palindromeRule().accepts(1221)  // true
Solution.palindromeRule().accepts(120)   // false
```
