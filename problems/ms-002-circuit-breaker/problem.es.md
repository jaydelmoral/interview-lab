# Circuit breaker para una dependencia inestable

Un servicio llama a la API de un socio que a veces se cae. Insistir empeora las cosas, así que el equipo envuelve las llamadas en un **circuit breaker** con tres estados: `CLOSED` (las llamadas pasan), `OPEN` (se rechazan de inmediato) y `HALF_OPEN` (se permite una llamada de prueba).

**Especificaciones:**

- `CLOSED`: `call` ejecuta la acción y devuelve su resultado. Una acción que falla (una `RuntimeException`) se relanza tal cual y se cuenta; tras `failureThreshold` fallos **consecutivos** el circuito se abre. Un éxito reinicia el conteo.
- `OPEN`: durante `openMillis` milisegundos `call` lanza `CircuitOpenException` **sin ejecutar la acción**. Pasado ese tiempo, `state()` informa `HALF_OPEN`.
- `HALF_OPEN`: pasa exactamente una llamada. Si funciona, el circuito se cierra (conteo en 0); si falla, el circuito se abre otra vez y la espera empieza de nuevo.
- El tiempo sale solo del `TimeSource` inyectado. Los argumentos inválidos (`failureThreshold < 1`, `openMillis < 0`, reloj o acción `null`) lanzan `IllegalArgumentException`.

Los archivos dados muestran los puertos y la excepción. Completa `CircuitBreaker.java`.

**Ejemplo:**

```java
CircuitBreaker b = new CircuitBreaker(2, 1000, clock);   // se abre tras 2 fallos consecutivos, espera 1000 ms
// dos llamadas que fallan...   b.state() -> "OPEN"
// 1000 ms después en el reloj:  b.state() -> "HALF_OPEN", y se permite una llamada
```
