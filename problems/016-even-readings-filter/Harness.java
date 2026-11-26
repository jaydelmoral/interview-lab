import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(List.of(12, -4, 0, 30), Solution.evenReadings(Arrays.asList(7, 12, -4, 0, 9, 30, 15)), "example");
                Check.eq(List.of(2, 4, 6), Solution.evenReadings(Arrays.asList(1, 2, 3, 4, 5, 6)), "1..6");
                return;
            }
            case "negatives": {
                Check.eq(List.of(-8, -2, 0, 2), Solution.evenReadings(Arrays.asList(-9, -8, -3, -2, -1, 0, 1, 2, 3)), "negatives and zero");
                Check.eq(List.of(Integer.MIN_VALUE, Integer.MAX_VALUE - 1), Solution.evenReadings(Arrays.asList(Integer.MIN_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE - 1)), "int limits");
                return;
            }
            case "contract": {
                List<Integer> frozen = List.of(2, 3, 4);
                Check.eq(List.of(2, 4), Solution.evenReadings(frozen), "frozen input");
                Check.eq(List.of(2, 3, 4), frozen, "the input must not change");
                List<Integer> none = Solution.evenReadings(List.of());
                Check.ok(none != null && none.isEmpty(), "empty input: empty list, not null");
                List<Integer> odd = Solution.evenReadings(List.of(1, 3, 5));
                Check.ok(odd != null && odd.isEmpty(), "only odd readings: empty list");
                return;
            }
            case "large": {
                int n = 1_000_000;
                List<Integer> in = new ArrayList<>(n);
                for (int i = 0; i < n; i++) in.add(i - 400_000);
                List<Integer> out = Solution.evenReadings(in);
                Check.eq(500_000, out.size(), "size");
                Check.eq(-400_000, out.get(0), "first");
                Check.eq(599_998, out.get(out.size() - 1), "last");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
