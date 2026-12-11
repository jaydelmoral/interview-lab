import java.util.*;

public class Harness {
    public static void main(String[] a) {
        Runner.run(a[0], Harness::t);
    }

    static void t(String id) throws Throwable {
        Solution s = new Solution();
        switch (id) {
            case "basic": {
                Check.eq(new boolean[]{true, true, false}, s.checkResults(new int[]{2, 5, 10}, new char[]{'+', '-', '-'}, new int[]{3, 1, 4}, new long[]{5, 4, 7}), Check.t("ejemplo 1", "example 1"));
                Check.eq(new boolean[]{true}, s.checkResults(new int[]{-3}, new char[]{'-'}, new int[]{-3}, new long[]{0}), Check.t("ejemplo 2", "example 2"));
                Check.eq(new boolean[]{false, true, false, true}, s.checkResults(new int[]{7, 0, 9, 100}, new char[]{'+', '-', '+', '-'}, new int[]{1, 0, 9, 1}, new long[]{9, 0, 17, 99}),
                        Check.t("mezcla de aciertos y errores", "a mix of right and wrong results"));
                return;
            }
            case "large": {
                int n = 100_000;
                Random rnd = new Random(7);
                int[] a = new int[n], c = new int[n];
                char[] op = new char[n];
                long[] d = new long[n];
                boolean[] want = new boolean[n];
                for (int i = 0; i < n; i++) {
                    a[i] = rnd.nextInt(2_000_001) - 1_000_000;
                    c[i] = rnd.nextInt(2_000_001) - 1_000_000;
                    op[i] = rnd.nextBoolean() ? '+' : '-';
                    long right = op[i] == '+' ? (long) a[i] + c[i] : (long) a[i] - c[i];
                    want[i] = i % 3 != 0;
                    d[i] = want[i] ? right : right + 1;
                }
                boolean[] got = s.checkResults(a, op, c, d);
                Check.ok(got != null && got.length == n, Check.t("debe devolver un arreglo del mismo largo que los datos", "it must return an array as long as the data"));
                for (int i = 0; i < n; i++) Check.ok(got[i] == want[i], Check.t("posición ", "position ") + i + Check.t(": esperaba ", ": expected ") + want[i]);
                return;
            }
            case "empty": {
                boolean[] r = s.checkResults(new int[0], new char[0], new int[0], new long[0]);
                Check.ok(r != null, Check.t("devolvió null: debe devolver un arreglo vacío", "it returned null: it must return an empty array"));
                Check.ok(r.length == 0, Check.t("sin operaciones debe devolver un arreglo vacío", "with no operations it must return an empty array"));
                return;
            }
            case "negatives": {
                Check.eq(new boolean[]{true, true, true, false}, s.checkResults(new int[]{-5, -5, 5, -1}, new char[]{'+', '-', '-', '+'}, new int[]{-7, -7, -7, -1}, new long[]{-12, 2, 12, 2}),
                        Check.t("operandos negativos", "negative operands"));
                return;
            }
            case "overflow": {
                int big = 2_000_000_000;
                Check.eq(new boolean[]{true, true, true}, s.checkResults(new int[]{big, -big, big}, new char[]{'+', '+', '-'}, new int[]{big, -big, -big}, new long[]{4_000_000_000L, -4_000_000_000L, 4_000_000_000L}),
                        Check.t("la suma de dos int grandes debe hacerse como long", "the sum of two large ints must be done as long"));
                long wrapped = big + big;   // what an int addition gives after wrapping around
                Check.eq(new boolean[]{false}, s.checkResults(new int[]{big}, new char[]{'+'}, new int[]{big}, new long[]{wrapped}),
                        Check.t("2·10⁹ + 2·10⁹ no es ", "2·10⁹ + 2·10⁹ is not ") + wrapped);
                return;
            }
            default: throw new AssertionError(Check.t("prueba desconocida", "unknown test"));
        }
    }
}
