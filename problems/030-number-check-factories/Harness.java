import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** The check that a method returns. A null means there is no lambda yet (the template returns null), and the message says so. */
    static NumberCheck check(String method, NumberCheck c) {
        Check.ok(c != null, method + "() " + Check.t("devolvió null: ¿falta devolver la lambda?", "returned null: is the lambda missing?"));
        return c;
    }

    static void ask(String method, NumberCheck c, int number, boolean expected) {
        Check.eq(expected, c.check(number), method + "().check(" + number + ")");
    }

    static void askAll(String method, NumberCheck c, boolean expected, int... numbers) {
        for (int n : numbers) ask(method, c, n, expected);
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                NumberCheck even = check("isEven", Solution.isEven());
                NumberCheck square = check("isPerfectSquare", Solution.isPerfectSquare());
                NumberCheck distinct = check("hasDistinctDigits", Solution.hasDistinctDigits());
                askAll("isEven", even, true, 8, 100);
                askAll("isEven", even, false, 7, 9);
                askAll("isPerfectSquare", square, true, 49, 144);
                askAll("isPerfectSquare", square, false, 50, 145);
                askAll("hasDistinctDigits", distinct, true, 9876, 5);
                askAll("hasDistinctDigits", distinct, false, 1231, 4455);
                Check.eq(List.of("ODD", "SQUARE", "REPEATED", "NOT SQUARE", "DISTINCT"),
                        Solution.runChecks(new int[][]{{1, 7}, {2, 49}, {3, 1231}, {2, 50}, {3, 9876}}), "runChecks of the first example");
                Check.eq(List.of("EVEN", "SQUARE", "NOT SQUARE"), Solution.runChecks(new int[][]{{1, -4}, {2, 0}, {2, -4}}), "runChecks of the second example");
                Check.eq(List.of("DISTINCT"), Solution.runChecks(new int[][]{{3, -102}}), "runChecks of the third example");
                return;
            }
            case "big_square": {
                NumberCheck square = check("isPerfectSquare", Solution.isPerfectSquare());
                int top = 46_340 * 46_340;                                                      // 46340 squared: the largest square that fits in an int
                askAll("isPerfectSquare", square, true, 1, 4, 9, 100, 65_536, 1_000_000, top);
                askAll("isPerfectSquare", square, false, 2, 3, 5, 99, 101, 65_535, 65_537, 999_999, 1_000_001, top - 1, top + 1, Integer.MAX_VALUE - 1, Integer.MAX_VALUE);
                Check.eq(List.of("SQUARE", "NOT SQUARE", "NOT SQUARE", "NOT SQUARE"),
                        Solution.runChecks(new int[][]{{2, top}, {2, top - 1}, {2, top + 1}, {2, Integer.MAX_VALUE}}), "runChecks near Integer.MAX_VALUE");
                // 92,680 queries: every square up to 46340², and the number after each square from 1² to 46339² (never a square)
                List<int[]> queries = new ArrayList<>();
                List<String> expected = new ArrayList<>();
                for (int i = 0; i <= 46_340; i++) {
                    queries.add(new int[]{2, i * i});
                    expected.add("SQUARE");
                    if (i >= 1 && i < 46_340) {
                        queries.add(new int[]{2, i * i + 1});
                        expected.add("NOT SQUARE");
                    }
                }
                Check.eq(expected, Solution.runChecks(queries.toArray(new int[0][])), "runChecks over " + queries.size() + " queries");
                return;
            }
            case "negatives": {
                NumberCheck even = check("isEven", Solution.isEven());
                NumberCheck square = check("isPerfectSquare", Solution.isPerfectSquare());
                NumberCheck distinct = check("hasDistinctDigits", Solution.hasDistinctDigits());
                askAll("isEven", even, true, -4, -2, -100, Integer.MIN_VALUE);
                askAll("isEven", even, false, -1, -3, -101, Integer.MIN_VALUE + 1);                           // in Java, -3 % 2 is -1, not 1
                askAll("isPerfectSquare", square, false, -1, -4, -9, -16, -100, Integer.MIN_VALUE);            // a negative number is never a square
                askAll("hasDistinctDigits", distinct, true, -102, -1, -10, -9876);                              // the sign is not a digit
                askAll("hasDistinctDigits", distinct, false, -112, -11, -1231, Integer.MIN_VALUE);
                Check.eq(List.of("EVEN", "NOT SQUARE", "DISTINCT", "REPEATED", "ODD"),
                        Solution.runChecks(new int[][]{{1, -4}, {2, -4}, {3, -102}, {3, -112}, {1, -3}}), "runChecks with negative numbers");
                return;
            }
            case "zero": {
                NumberCheck even = check("isEven", Solution.isEven());
                NumberCheck square = check("isPerfectSquare", Solution.isPerfectSquare());
                NumberCheck distinct = check("hasDistinctDigits", Solution.hasDistinctDigits());
                ask("isEven", even, 0, true);
                ask("isPerfectSquare", square, 0, true);                                                       // 0 = 0 * 0
                ask("hasDistinctDigits", distinct, 0, true);
                askAll("hasDistinctDigits", distinct, true, 1, 2, 3, 4, 5, 6, 7, 8, 9);                         // one digit never repeats
                Check.eq(List.of("EVEN", "SQUARE", "DISTINCT"), Solution.runChecks(new int[][]{{1, 0}, {2, 0}, {3, 0}}), "runChecks of 0");
                Check.eq(List.of(), Solution.runChecks(new int[0][]), "no queries");
                return;
            }
            case "unknown_type": {
                Check.raises(IllegalArgumentException.class, () -> Solution.runChecks(new int[][]{{4, 10}}), "type 4");
                Check.raises(IllegalArgumentException.class, () -> Solution.runChecks(new int[][]{{1, 2}, {2, 4}, {0, 5}}), "type 0 after valid queries");
                Check.raises(IllegalArgumentException.class, () -> Solution.runChecks(new int[][]{{-1, 5}}), "type -1");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
