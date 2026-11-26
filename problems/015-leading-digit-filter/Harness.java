import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                List<Integer> in = Arrays.asList(120, 35, 1, -17, 902, 1999, 21, -250);
                Check.eq(List.of(120, 1, -17, 1999), Solution.startingWithOne(in), "startingWithOne(" + in + ")");
                Check.eq(List.of(10, 15, 19), Solution.startingWithOne(Arrays.asList(10, 15, 8, 49, 25, 98, 19, 32)), "second example");
                return;
            }
            case "edges": {
                List<Integer> in = Arrays.asList(0, 1, 10, 100_000, 1_000_000_000, -1, -1999, -2, -10, 2, 9, 19, Integer.MAX_VALUE, Integer.MIN_VALUE, 1_999_999_999, -100);
                Check.eq(List.of(1, 10, 100_000, 1_000_000_000, -1, -1999, -10, 19, 1_999_999_999, -100), Solution.startingWithOne(in), "edges");
                return;
            }
            case "contract": {
                List<Integer> frozen = List.of(11, 22, 13);
                List<Integer> out = Solution.startingWithOne(frozen);
                Check.eq(List.of(11, 13), out, "frozen input");
                Check.eq(List.of(11, 22, 13), frozen, "the input must not change");
                List<Integer> none = Solution.startingWithOne(List.of());
                Check.ok(none != null && none.isEmpty(), "an empty input must give an empty list, not null");
                List<Integer> noHit = Solution.startingWithOne(List.of(2, 3, 4));
                Check.ok(noHit != null && noHit.isEmpty(), "no code starts with 1: empty list");
                return;
            }
            case "large": {
                int n = 1_000_000;
                List<Integer> in = new ArrayList<>(n);
                Random rnd = new Random(7);
                int expected = 0;
                for (int i = 0; i < n; i++) { int v = rnd.nextInt(2_000_000) - 1_000_000; in.add(v); if (String.valueOf(Math.abs(v)).charAt(0) == '1') expected++; }
                Check.eq(expected, Solution.startingWithOne(in).size(), "number of codes starting with 1");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
