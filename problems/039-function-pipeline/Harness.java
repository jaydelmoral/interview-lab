import java.util.*;
import java.util.function.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** The function that toFunction returns. A null means there is no lambda yet (the template returns null), and the message says so. */
    static Function<Integer, Integer> step(String step) {
        Function<Integer, Integer> f = Solution.toFunction(step);
        Check.ok(f != null, "toFunction(\"" + step + "\") " + Check.t("devolvió null: ¿falta devolver la lambda?", "returned null: is the lambda missing?"));
        return f;
    }

    static void run(int expected, int start, String... steps) {
        Check.eq(expected, Solution.runPipeline(start, List.of(steps)), "runPipeline(" + start + ", " + List.of(steps) + ")");
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(7, step("ADD 4").apply(3), "ADD 4 applied to 3");
                Check.eq(-1, step("SUB 4").apply(3), "SUB 4 applied to 3");
                Check.eq(12, step("MUL 4").apply(3), "MUL 4 applied to 3");
                Check.eq(9, step("SQUARE").apply(3), "SQUARE applied to 3");
                Check.eq(-3, step("NEG").apply(3), "NEG applied to 3");
                run(-225, 3, "ADD 2", "MUL 3", "SQUARE", "NEG");          // 3 -> 5 -> 15 -> 225 -> -225
                run(11, 5, "MUL 2", "ADD 1");
                run(12, 5, "ADD 1", "MUL 2");
                run(7, 7);
                return;
            }
            case "order": {
                run(11, 5, "MUL 2", "ADD 1");
                run(12, 5, "ADD 1", "MUL 2");
                run(24, 2, "ADD 3", "SQUARE", "SUB 1");                  // the same steps in the reverse order give 4
                run(4, 2, "SUB 1", "SQUARE", "ADD 3");
                run(-119, 4, "MUL 5", "SUB 6", "NEG", "ADD 3", "SQUARE", "SUB 2", "NEG");  // 4 -> 20 -> 14 -> -14 -> -11 -> 121 -> 119 -> -119 (a long chain: every step in its place)
                return;
            }
            case "empty": {
                run(7, 7);
                run(-9, -9);
                run(0, 0);
                run(Integer.MAX_VALUE, Integer.MAX_VALUE);
                return;
            }
            case "negatives": {
                run(25, 10, "SUB 15", "SQUARE");
                run(-5, 10, "SUB 15");
                run(5, 10, "SUB 15", "NEG");
                run(16, -4, "SQUARE");
                run(4, -4, "NEG");
                run(-12, -4, "MUL 3");
                run(0, -7, "ADD 7");
                return;
            }
            case "unknown_step": {
                Check.raises(IllegalArgumentException.class, () -> Solution.toFunction("DIV 2"), "toFunction of an unknown step");
                Check.raises(IllegalArgumentException.class, () -> Solution.runPipeline(1, List.of("ADD 1", "BOGUS")), "an unknown step after a valid one");
                Check.raises(IllegalArgumentException.class, () -> Solution.runPipeline(1, List.of("BOGUS")), "an unknown step alone");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
