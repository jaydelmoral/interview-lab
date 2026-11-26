import java.util.*;
import java.util.function.Consumer;

class EventBus {

    Runnable subscribe(String topic, Consumer<String> handler) {
        // TODO
        return () -> { };
    }

    int publish(String topic, String payload) {
        // TODO
        return 0;
    }
}
