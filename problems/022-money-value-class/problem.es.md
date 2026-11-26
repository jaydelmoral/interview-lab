# Dinero como objeto de valor

Un servicio de pagos pasa los montos como simples `long` y mezcla monedas por error. El equipo pide un pequeño **objeto de valor**.

**Especificaciones:**

- `Money.of(currency, cents)` construye un monto. La moneda debe ser de **tres letras mayúsculas** (`USD`, `MXN`); si no, `IllegalArgumentException`.
- Dos `Money` con la misma moneda y centavos son **iguales** (`equals`/`hashCode`), también dentro de colecciones con hash.
- `add(other)` devuelve un `Money` **nuevo**; sumar monedas distintas lanza `IllegalArgumentException`. Los originales nunca cambian.
- `Money` es `Comparable`: ordena por monto y se niega a comparar monedas distintas (`IllegalArgumentException`).
- `toString()` imprime la moneda y el monto con dos decimales: `USD 12.50`, `EUR 0.05`, `USD -3.07`.
- La clase debe ser **inmutable**.

Implementa la clase `Money`.

**Ejemplo:**

```java
Money a = Money.of("MXN", 1000);
Money b = a.add(Money.of("MXN", 255));   // MXN 12.55
a                                        // sigue siendo MXN 10.00
```
