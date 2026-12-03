import java.util.*;

interface Body {
    void run(String id) throws Throwable;
}

/** Ejecuta una prueba, captura el resultado e imprime las líneas RESULT y MEM que lee el calificador.
 *  Veredictos: PASS, FAIL (una aserción no se cumplió) y ERROR (el código lanzó otra excepción).
 *  Un salto de línea antes de RESULT evita que el texto sin salto de línea del propio programa se pegue a nuestra línea. */
final class Runner {
    static void run(String id, Body body) {
        long t0 = System.nanoTime();
        String res;
        try {
            body.run(id);
            res = "PASS";
        } catch (AssertionError e) {
            res = "FAIL " + e.getMessage();
        } catch (Throwable t) {
            res = "ERROR " + t.getClass().getSimpleName() + (t.getMessage() == null ? "" : ": " + t.getMessage()) + where(t);
        }
        System.out.print("\nRESULT " + id + " " + ((System.nanoTime() - t0) / 1_000_000) + " " + res.replace('\n', ' ') + "\nMEM " + peakHeapKb() + "\n");
        System.out.flush();
    }

    /** « (at Archivo.java:12)»: el primer marco de la traza que es código del estudiante (no del JDK ni de nuestros ayudantes). Vacío si no hay. */
    static String where(Throwable t) {
        for (StackTraceElement f : t.getStackTrace()) {
            String c = f.getClassName();
            if (c.startsWith("java.") || c.startsWith("jdk.") || c.startsWith("sun.") || c.equals("Runner") || c.startsWith("Runner$") || c.equals("Harness")
                    || c.startsWith("Harness$") || c.equals("Check") || c.equals("Playground") || f.getLineNumber() <= 0 || f.getFileName() == null) continue;
            return " (at " + f.getFileName() + ":" + f.getLineNumber() + ")";
        }
        return "";
    }

    /** Pico de memoria de heap de esta JVM, en KB (la suma de los picos de sus regiones: una cota, no una medida exacta). -1 si no se puede leer. */
    static long peakHeapKb() {
        try {
            long sum = 0;
            for (java.lang.management.MemoryPoolMXBean p : java.lang.management.ManagementFactory.getMemoryPoolMXBeans()) {
                if (p.getType() == java.lang.management.MemoryType.HEAP && p.getPeakUsage() != null) sum += p.getPeakUsage().getUsed();
            }
            return sum / 1024;
        } catch (Throwable t) {
            return -1;
        }
    }
}

/** Minimal assertions with clear messages in Spanish or English (-Dilab.lang=es|en). */
final class Check {
    static final boolean EN = "en".equals(System.getProperty("ilab.lang"));

    static String t(String es, String en) {
        return EN ? en : es;
    }

    static void ok(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    static void eq(Object expected, Object actual, String ctx) {
        if (!Objects.deepEquals(expected, actual)) {
            throw new AssertionError(ctx + ": " + t("esperado ", "expected ") + show(expected) + t(" pero obtuve ", " but got ") + show(actual));
        }
    }

    static void raises(Class<? extends Throwable> type, Runnable r, String ctx) {
        try {
            r.run();
        } catch (Throwable t) {
            if (type.isInstance(t)) return;
            throw new AssertionError(ctx + ": " + t("esperaba ", "expected ") + type.getSimpleName() + t(" y fue ", " but got ") + t.getClass().getSimpleName());
        }
        throw new AssertionError(ctx + ": " + t("esperaba ", "expected ") + type.getSimpleName() + t(" y no lanzó nada", " but nothing was thrown"));
    }

    static String show(Object o) {
        if (o == null) return "null";
        if (o instanceof int[] a) return Arrays.toString(a);
        if (o instanceof Object[] a) return Arrays.deepToString(a);
        return String.valueOf(o);
    }
}
