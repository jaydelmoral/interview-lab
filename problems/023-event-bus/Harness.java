import java.util.*;
import java.util.function.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "delivery": {
                EventBus bus = new EventBus();
                List<String> log = new ArrayList<>();
                bus.subscribe("orders", p -> log.add("A:" + p));
                bus.subscribe("orders", p -> log.add("B:" + p));
                Check.eq(2, bus.publish("orders", "o-1"), "handlers reached");
                Check.eq(List.of("A:o-1", "B:o-1"), log, "delivery order");
                bus.publish("orders", "o-2");
                Check.eq(List.of("A:o-1", "B:o-1", "A:o-2", "B:o-2"), log, "second message");
                return;
            }
            case "topics": {
                EventBus bus = new EventBus();
                List<String> log = new ArrayList<>();
                bus.subscribe("a", p -> log.add("a:" + p));
                bus.subscribe("b", p -> log.add("b:" + p));
                Check.eq(1, bus.publish("a", "x"), "only topic a");
                Check.eq(List.of("a:x"), log, "topic b must not receive it");
                Check.eq(0, bus.publish("nobody", "x"), "no subscribers");
                return;
            }
            case "unsubscribe": {
                EventBus bus = new EventBus();
                List<String> log = new ArrayList<>();
                Runnable cancelA = bus.subscribe("t", p -> log.add("A:" + p));
                bus.subscribe("t", p -> log.add("B:" + p));
                cancelA.run();
                cancelA.run();
                Check.eq(1, bus.publish("t", "1"), "handlers after cancelling A (twice)");
                Check.eq(List.of("B:1"), log, "only B remains");
                Consumer<String> same = p -> log.add("S:" + p);
                Runnable first = bus.subscribe("u", same);
                bus.subscribe("u", same);
                first.run();
                first.run();
                Check.eq(1, bus.publish("u", "2"), "the same handler subscribed twice: cancelling one subscription removes one");
                return;
            }
            case "isolation": {
                EventBus bus = new EventBus();
                List<String> log = new ArrayList<>();
                bus.subscribe("t", p -> log.add("A"));
                bus.subscribe("t", p -> { throw new IllegalStateException("boom"); });
                bus.subscribe("t", p -> log.add("C"));
                int ok = bus.publish("t", "x");
                Check.eq(List.of("A", "C"), log, "handlers that ran");
                Check.eq(2, ok, "publish returns the handlers that finished without error");
                return;
            }
            case "reentrancy": {
                EventBus bus = new EventBus();
                List<String> log = new ArrayList<>();
                Runnable[] self = new Runnable[1];
                self[0] = bus.subscribe("t", p -> {
                    log.add("first:" + p);
                    self[0].run();                                         // unsubscribes itself while being delivered
                    bus.subscribe("t", q -> log.add("late:" + q));         // subscribes a new handler while being delivered
                });
                bus.subscribe("t", p -> log.add("second:" + p));
                bus.publish("t", "1");
                Check.eq(List.of("first:1", "second:1"), log, "the late subscriber must not receive the message being delivered");
                log.clear();
                bus.publish("t", "2");
                Check.eq(List.of("second:2", "late:2"), log, "next message: the first handler is gone and the late one is in");
                return;
            }
            case "args": {
                EventBus bus = new EventBus();
                Check.raises(IllegalArgumentException.class, () -> bus.subscribe(null, p -> { }), "null topic");
                Check.raises(IllegalArgumentException.class, () -> bus.subscribe("t", null), "null handler");
                List<String> got = new ArrayList<>();
                bus.subscribe("t", got::add);
                bus.publish("t", null);
                Check.eq(Arrays.asList((String) null), got, "a null payload is delivered as null");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
