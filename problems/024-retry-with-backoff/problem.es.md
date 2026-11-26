# Reintentos con espera creciente

Un servicio llama a la API inestable de un socio. En lugar de fallar al primer error, debe reintentar algunas veces, esperando **más tras cada fallo** para que el socio se recupere.

**Especificaciones:**

- `retry(action, maxAttempts, baseDelayMs, sleeper)` ejecuta `action` hasta `maxAttempts` veces y devuelve el valor del primer éxito (un valor `null` es un éxito).
- Tras un intento fallido que **no es el último**, espera `baseDelayMs`, luego el doble, luego el doble otra vez... (`base`, `2*base`, `4*base`...) pero **nunca más de 30,000 ms**. La espera se hace con `sleeper.accept(ms)` (inyectado, así las pruebas no esperan de verdad). No hay espera después del último intento.
- Si todos los intentos fallan, lanza **la última** excepción.
- Solo se reintenta `RuntimeException`; un `Error` escapa de inmediato.
- `maxAttempts < 1` lanza `IllegalArgumentException` antes de ejecutar nada.

Implementa `static <T> T retry(Supplier<T> action, int maxAttempts, long baseDelayMs, LongConsumer sleeper)` en la clase `Solution`.

**Ejemplo:**

```java
// la acción falla dos veces y luego funciona
retry(action, 5, 100, sleeper)   // espera 100 ms, luego 200 ms, devuelve el valor de la tercera llamada
```
