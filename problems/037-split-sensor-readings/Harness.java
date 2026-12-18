import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static Map<Boolean, List<Integer>> split(int[] readings, int min, int max) {
        Map<Boolean, List<Integer>> result = Solution.splitReadings(readings, min, max);
        Check.ok(result != null, "splitReadings() " + Check.t("devolvió null", "returned null"));
        return result;
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(Map.of(true, List.of(12, 45, 30, 30), false, List.of(-3, 99)), split(new int[]{12, 45, -3, 30, 99, 30}, 0, 50), "the first example (order and repeated values are kept)");
                Check.eq(Map.of(true, List.of(0, 50), false, List.of()), split(new int[]{0, 50}, 0, 50), "the second example (the limits are valid)");
                return;
            }
            case "large": {
                int n = 1_000_000;
                Random random = new Random(37);
                int[] readings = new int[n];
                List<Integer> valid = new ArrayList<>(), invalid = new ArrayList<>();
                for (int i = 0; i < n; i++) {
                    readings[i] = random.nextInt(-100, 201);                               // from -100 to 200, and the valid range is 0 to 100
                    if (readings[i] >= 0 && readings[i] <= 100) valid.add(readings[i]); else invalid.add(readings[i]);
                }
                Map<Boolean, List<Integer>> got = split(readings, 0, 100);
                Check.ok(got.containsKey(true) && got.containsKey(false), "both keys, true and false, must be in the map");
                for (boolean key : new boolean[]{true, false}) {
                    List<Integer> expected = key ? valid : invalid, actual = got.get(key);
                    Check.eq(expected.size(), actual.size(), "number of " + (key ? "valid" : "invalid") + " readings");
                    for (int i = 0; i < expected.size(); i++) {
                        if (!expected.get(i).equals(actual.get(i))) Check.eq(expected.get(i), actual.get(i), (key ? "valid" : "invalid") + " reading number " + (i + 1));
                    }
                }
                return;
            }
            case "bounds": {
                Check.eq(Map.of(true, List.of(0, 50), false, List.of(-1, 51)), split(new int[]{-1, 0, 50, 51}, 0, 50), "the limits are valid and the values next to them are not");
                Check.eq(Map.of(true, List.of(5, 5), false, List.of(4, 6)), split(new int[]{5, 4, 5, 6}, 5, 5), "a range of a single value (min equals max)");
                Check.eq(Map.of(true, List.of(-10, -7, -5), false, List.of(-11, -4, 0)), split(new int[]{-11, -10, -7, -5, -4, 0}, -10, -5), "a range of negative values");
                return;
            }
            case "empty": {
                Map<Boolean, List<Integer>> result = split(new int[0], 0, 10);
                Check.ok(result.containsKey(true) && result.containsKey(false), "with no readings the map must still have the keys true and false");
                Check.eq(Map.of(true, List.of(), false, List.of()), result, "no readings");
                return;
            }
            case "all_valid": {
                Map<Boolean, List<Integer>> result = split(new int[]{1, 2, 3}, 0, 10);
                Check.ok(result.containsKey(false), "when every reading is valid the key false must still be in the map");
                Check.eq(Map.of(true, List.of(1, 2, 3), false, List.of()), result, "every reading is valid");
                Check.eq(Map.of(true, List.of(), false, List.of(1, 2, 3)), split(new int[]{1, 2, 3}, 5, 10), "every reading is invalid");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
