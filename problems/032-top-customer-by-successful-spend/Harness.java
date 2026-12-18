import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static Transaction tx(int id, String customer, int amount, String status) {
        return new Transaction(id, customer, amount, status);
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                List<Transaction> txs = List.of(tx(1, "N20", 250, "SUCCESS"), tx(2, "N31", 400, "SUCCESS"), tx(3, "N20", 175, "SUCCESS"),
                        tx(4, "N45", 800, "FAILED"), tx(5, "N45", 410, "SUCCESS"), tx(6, "N31", 60, "SUCCESS"));
                Check.eq("N31", Solution.topCustomer(txs), "customer with the highest successful total (N20 = 425, N31 = 460, N45 = 410)");
                return;
            }
            case "ignores_failed": {
                Check.eq("A", Solution.topCustomer(List.of(tx(1, "A", 100, "SUCCESS"), tx(2, "B", 700, "FAILED"), tx(3, "B", 50, "SUCCESS"))), "the failed 700 of B must not count");
                Check.eq("Y", Solution.topCustomer(List.of(tx(1, "X", 5_000, "FAILED"), tx(2, "Y", 1, "SUCCESS"))), "a customer with only failed transactions never wins");
                // statuses that are not literals of the program: texts are compared with equals, never with ==
                Check.eq("A", Solution.topCustomer(List.of(tx(1, "A", 100, new String("SUCCESS")), tx(2, "B", 700, new String("FAILED")), tx(3, "B", 50, new String("SUCCESS")))),
                        "statuses built at run time");
                return;
            }
            case "large": {
                int n = 100_000, customers = 30_000;
                Random random = new Random(32);
                List<Transaction> txs = new ArrayList<>(n);
                long[] total = new long[customers];
                boolean[] seen = new boolean[customers];
                for (int i = 0; i < n; i++) {
                    int customer = random.nextInt(customers);
                    int amount = 1 + random.nextInt(1000);
                    boolean success = random.nextInt(5) != 0;
                    txs.add(tx(i + 1, "K" + customer, amount, success ? "SUCCESS" : "FAILED"));
                    if (success) { total[customer] += amount; seen[customer] = true; }
                }
                String best = null;                                                  // the winner, found with plain loops: the highest total, the smaller text on a tie
                long bestTotal = -1;
                for (int c = 0; c < customers; c++) {
                    if (!seen[c]) continue;
                    String name = "K" + c;
                    if (total[c] > bestTotal || (total[c] == bestTotal && name.compareTo(best) < 0)) { best = name; bestTotal = total[c]; }
                }
                Check.eq(best, Solution.topCustomer(txs), "winner among " + n + " transactions");
                return;
            }
            case "tie": {
                Check.eq("N10", Solution.topCustomer(List.of(tx(1, "N9", 120, "SUCCESS"), tx(2, "N10", 120, "SUCCESS"))), "N10 comes before N9 as text");
                Check.eq("N10", Solution.topCustomer(List.of(tx(1, "N10", 120, "SUCCESS"), tx(2, "N9", 120, "SUCCESS"))), "the same tie, in the other order");
                Check.eq("a", Solution.topCustomer(List.of(tx(1, "b", 50, "SUCCESS"), tx(2, "a", 50, "SUCCESS"), tx(3, "c", 50, "SUCCESS"))), "a three-way tie");
                Check.eq("L", Solution.topCustomer(List.of(tx(1, "M", 60, "SUCCESS"), tx(2, "L", 100, "SUCCESS"), tx(3, "M", 40, "SUCCESS"))), "a tie reached by adding two transactions");
                return;
            }
            case "none": {
                Check.eq(null, Solution.topCustomer(List.of()), "no transactions");
                Check.eq(null, Solution.topCustomer(List.of(tx(1, "R7", 640, "FAILED"), tx(2, "R2", 35, "FAILED"))), "only failed transactions");
                Check.eq("Q", Solution.topCustomer(List.of(tx(1, "Q", 5, "SUCCESS"))), "a single successful transaction");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
