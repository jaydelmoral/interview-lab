# In-Process Event Bus

Several modules of an application need to tell each other that things happened (an order was placed, a payment failed) without knowing each other. The team builds a tiny **event bus** (the Observer pattern).

**Specifications:**

- `subscribe(topic, handler)` registers a handler for a topic and returns a `Runnable` that cancels **that** subscription (calling it again does nothing).
- `publish(topic, payload)` calls the handlers of the topic **in subscription order** and returns how many of them finished **without throwing**. A topic with no subscribers returns `0`.
- A handler that throws must not stop the others or reach the publisher.
- Handlers may subscribe or cancel **while a message is being delivered**: the delivery in progress is not affected, and a new subscriber starts with the next message.
- A `null` topic or handler is rejected with `IllegalArgumentException`; a `null` payload is delivered as it is.

Implement class `EventBus`.

**Example:**

```java
EventBus bus = new EventBus();
Runnable cancel = bus.subscribe("orders", p -> System.out.println("got " + p));
bus.publish("orders", "o-1");   // prints: got o-1, returns 1
cancel.run();
bus.publish("orders", "o-2");   // returns 0
```
