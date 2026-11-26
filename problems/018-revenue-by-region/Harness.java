import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                List<Sale> sales = List.of(new Sale("north", 1000), new Sale("south", 250), new Sale("north", 500), new Sale("east", 75));
                Check.eq(Map.of("north", 1500L, "south", 250L, "east", 75L), Solution.revenueByRegion(sales), "totals");
                return;
            }
            case "refunds": {
                List<Sale> sales = List.of(new Sale("west", 900), new Sale("west", -900), new Sale("north", 400), new Sale("north", -150), new Sale("south", -50));
                Map<String, Long> r = Solution.revenueByRegion(sales);
                Check.eq(Map.of("north", 250L, "south", -50L), r, "refunds are included, west (total 0) is left out");
                Check.eq(Map.of(), Solution.revenueByRegion(List.of()), "no sales");
                return;
            }
            case "order": {
                List<Sale> sales = List.of(new Sale("west", 1), new Sale("alpha", 2), new Sale("mid", 3), new Sale("beta", 4), new Sale("west", 5));
                Check.eq(List.of("alpha", "beta", "mid", "west"), new ArrayList<>(Solution.revenueByRegion(sales).keySet()), "keys in alphabetical order");
                return;
            }
            case "large": {
                int n = 500_000;
                List<Sale> sales = new ArrayList<>(n);
                Random rnd = new Random(3);
                long[] expected = new long[50];
                for (int i = 0; i < n; i++) { int r = rnd.nextInt(50); long v = rnd.nextInt(1500) + (long) -500; sales.add(new Sale(String.format("r%02d", r), v)); expected[r] += v; }
                Map<String, Long> got = Solution.revenueByRegion(sales);
                for (int r = 0; r < 50; r++) {
                    if (expected[r] != 0) Check.eq(expected[r], got.get(String.format("r%02d", r)), "total of region " + r);
                }
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
