import java.util.*;
import java.util.concurrent.*;
import java.util.function.Consumer;

class EventBus {

    private static final class Subscription {
        final Consumer<String> handler;
        Subscription(Consumer<String> handler) { this.handler = handler; }
    }

    private final Map<String, CopyOnWriteArrayList<Subscription>> topics = new ConcurrentHashMap<>();

    Runnable subscribe(String topic, Consumer<String> handler) {
        if (topic == null || handler == null) throw new IllegalArgumentException("topic and handler are required");
        Subscription s = new Subscription(handler);
        topics.computeIfAbsent(topic, k -> new CopyOnWriteArrayList<>()).add(s);
        return () -> {
            List<Subscription> list = topics.get(topic);
            if (list != null) list.remove(s);
        };
    }

    int publish(String topic, String payload) {
        List<Subscription> list = topic == null ? null : topics.get(topic);
        if (list == null) return 0;
        int delivered = 0;
        for (Subscription s : list) {            // iterating a CopyOnWriteArrayList walks a snapshot
            try {
                s.handler.accept(payload);
                delivered++;
            } catch (RuntimeException e) {
                // a faulty subscriber must not affect the others
            }
        }
        return delivered;
    }
}
