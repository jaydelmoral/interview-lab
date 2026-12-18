import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** The table that operations() returns. A null means there is no map yet (the template returns null), and the message says so. */
    static Map<Character, Operation> table() {
        Map<Character, Operation> table = Solution.operations();
        Check.ok(table != null, "operations() " + Check.t("devolvió null: ¿falta devolver el mapa?", "returned null: is the map missing?"));
        return table;
    }

    static int[] evaluate(int[] a, char[] ops, int[] b) {
        int[] result = Solution.evaluate(a, ops, b);
        Check.ok(result != null, "evaluate() " + Check.t("devolvió null", "returned null"));
        return result;
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Map<Character, Operation> table = table();
                Check.eq(Set.of('+', '-', '*', '/'), table.keySet(), "the operators of the table");
                Check.eq(5, table.get('+').apply(2, 3), "'+' applied to 2 and 3");
                Check.eq(-1, table.get('-').apply(2, 3), "'-' applied to 2 and 3");
                Check.eq(6, table.get('*').apply(2, 3), "'*' applied to 2 and 3");
                Check.eq(3, table.get('/').apply(7, 2), "'/' applied to 7 and 2");
                Check.eq(new int[]{10, -4, 42, 3}, evaluate(new int[]{8, 5, 6, 7}, new char[]{'+', '-', '*', '/'}, new int[]{2, 9, 7, 2}), "evaluate of the example");
                return;
            }
            case "bulk": {
                int n = 100_000;
                Random random = new Random(31);
                int[] a = new int[n], b = new int[n], expected = new int[n];
                char[] ops = new char[n];
                for (int i = 0; i < n; i++) {
                    a[i] = random.nextInt(-1000, 1001);
                    b[i] = random.nextInt(-1000, 1001);
                    int kind = random.nextInt(4);
                    if (kind == 3 && b[i] == 0) b[i] = 1 + random.nextInt(1000);                 // the statement promises b[i] != 0 for '/'
                    ops[i] = "+-*/".charAt(kind);
                    if (kind == 0) expected[i] = a[i] + b[i];
                    else if (kind == 1) expected[i] = a[i] - b[i];
                    else if (kind == 2) expected[i] = a[i] * b[i];
                    else expected[i] = a[i] / b[i];
                }
                int[] got = evaluate(a, ops, b);
                Check.eq(n, got.length, "length of the result");
                for (int i = 0; i < n; i++) {
                    if (expected[i] != got[i]) Check.eq(expected[i], got[i], "position " + i + ": " + a[i] + " " + ops[i] + " " + b[i]);
                }
                return;
            }
            case "empty": {
                Check.eq(new int[0], evaluate(new int[0], new char[0], new int[0]), "empty arrays");
                return;
            }
            case "negative_division": {
                Check.eq(new int[]{-3, -3, 3, -4, 0}, evaluate(new int[]{-7, 7, -7, -8, 1}, new char[]{'/', '/', '/', '/', '/'}, new int[]{2, -2, -2, 2, 5}), "integer division with negative operands");
                Check.eq(new int[]{-7, 1, 12}, evaluate(new int[]{-3, -3, -3}, new char[]{'+', '-', '*'}, new int[]{-4, -4, -4}), "the other operators with negative operands");
                return;
            }
            case "unknown_operator": {
                Check.ok(!table().containsKey('%'), "'%' is not one of the four operators of the table");
                Check.raises(IllegalArgumentException.class, () -> Solution.evaluate(new int[]{1}, new char[]{'%'}, new int[]{1}), "operator '%'");
                Check.raises(IllegalArgumentException.class, () -> Solution.evaluate(new int[]{1, 2, 3}, new char[]{'+', '*', 'x'}, new int[]{1, 1, 1}), "an unknown operator in the last position");
                Check.raises(IllegalArgumentException.class, () -> Solution.evaluate(new int[]{1, 2, 3}, new char[]{'^', '+', '+'}, new int[]{1, 1, 1}), "an unknown operator in the first position");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
