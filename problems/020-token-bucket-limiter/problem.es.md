# Limitador de ritmo con cubo de tokens

Una API pública debe protegerse de clientes que mandan demasiadas solicitudes. El equipo eligió un **cubo de tokens**: el cubo guarda como máximo `capacity` tokens y empieza **lleno**; cada solicitud toma un token; los tokens regresan a `refillPerSecond` por segundo, de forma **continua** (medio segundo a 2 tokens/s gana un token), y el cubo nunca guarda más de `capacity`.

**Especificaciones:**

- `tryAcquire()` devuelve `true` y toma un token si hay uno disponible; si no, devuelve `false` y no cambia nada.
- El tiempo viene del `nanoClock` inyectado (nanosegundos), nunca del reloj real, así las pruebas son exactas. Si el reloj retrocede, no pasa tiempo.
- Los argumentos inválidos (`capacity <= 0`, `refillPerSecond <= 0`, reloj `null`) lanzan `IllegalArgumentException`.
- Muchos hilos comparten un limitador: nunca debe conceder más permisos de los que existen.

Implementa la clase `RateLimiter`.

**Ejemplo:**

```java
RateLimiter r = new RateLimiter(3, 1, clock);   // 3 tokens, +1 por segundo
r.tryAcquire(); r.tryAcquire(); r.tryAcquire();  // true, true, true
r.tryAcquire();                                  // false (vacío)
// un segundo después en el reloj:
r.tryAcquire();                                  // true
```
