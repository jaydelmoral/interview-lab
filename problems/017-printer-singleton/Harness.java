import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "same_instance": {
                Printer a = Printer.getInstance(), b = Printer.getInstance();
                Check.ok(a != null, "getInstance() returned null");
                Check.ok(a == b, "two calls to getInstance() returned different objects");
                return;
            }
            case "prints": {
                PrintStream original = System.out;
                ByteArrayOutputStream buf = new ByteArrayOutputStream();
                System.setOut(new PrintStream(buf, true));
                try {
                    Printer p = Printer.getInstance();
                    p.print("hello");
                    p.print("second line");
                } finally {
                    System.setOut(original);
                }
                String nl = System.lineSeparator();
                Check.eq("hello" + nl + "second line" + nl, buf.toString(), "what print wrote to System.out");
                return;
            }
            case "null_arg": {
                Printer p = Printer.getInstance();
                Check.raises(IllegalArgumentException.class, () -> p.print(null), "print(null)");
                return;
            }
            case "threads": {
                int n = 64;
                CyclicBarrier gate = new CyclicBarrier(n);
                Set<Printer> seen = Collections.newSetFromMap(new ConcurrentHashMap<>());
                ExecutorService pool = Executors.newFixedThreadPool(n);
                List<Future<?>> fs = new ArrayList<>();
                for (int i = 0; i < n; i++) {
                    fs.add(pool.submit(() -> { gate.await(); seen.add(Printer.getInstance()); return null; }));
                }
                for (Future<?> f : fs) f.get(5, TimeUnit.SECONDS);
                pool.shutdownNow();
                Check.eq(1, seen.size(), "distinct instances created by 64 simultaneous callers");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
