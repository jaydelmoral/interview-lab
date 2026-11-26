# Bus de eventos en memoria

Varios módulos de una aplicación necesitan avisarse que pasaron cosas (se hizo un pedido, falló un pago) sin conocerse entre sí. El equipo construye un pequeño **bus de eventos** (el patrón Observer).

**Especificaciones:**

- `subscribe(topic, handler)` registra un manejador para un tema y devuelve un `Runnable` que cancela **esa** suscripción (llamarlo otra vez no hace nada).
- `publish(topic, payload)` llama a los manejadores del tema **en el orden de suscripción** y devuelve cuántos terminaron **sin lanzar excepción**. Un tema sin suscriptores devuelve `0`.
- Un manejador que lanza una excepción no debe detener a los demás ni llegar a quien publica.
- Los manejadores pueden suscribirse o cancelar **mientras se entrega un mensaje**: la entrega en curso no se altera y un nuevo suscriptor empieza con el siguiente mensaje.
- Un `topic` o `handler` `null` se rechaza con `IllegalArgumentException`; un `payload` `null` se entrega tal cual.

Implementa la clase `EventBus`.

**Ejemplo:**

```java
EventBus bus = new EventBus();
Runnable cancel = bus.subscribe("orders", p -> System.out.println("recibí " + p));
bus.publish("orders", "o-1");   // imprime: recibí o-1, devuelve 1
cancel.run();
bus.publish("orders", "o-2");   // devuelve 0
```
