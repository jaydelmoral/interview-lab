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
                Check.eq(List.of("N31=460", "N20=425", "N45=410"), Solution.spendRanking(txs), "ranking of the example");
                Check.eq(List.of("N5=90", "N8=90"), Solution.spendRanking(List.of(tx(1, "N8", 90, "SUCCESS"), tx(2, "N5", 90, "SUCCESS"), tx(3, "N6", 300, "FAILED"))),
                        "a tie is ordered by ID, and N6 (only failed) does not appear");
                return;
            }
            case "large": {
                int n = 120_000, customers = 50_000;
                Random random = new Random(33);
                List<Transaction> txs = new ArrayList<>(n);
                long[] total = new long[customers];
                boolean[] seen = new boolean[customers];
                for (int i = 0; i < n; i++) {
                    int customer = random.nextInt(customers);
                    int amount = 1 + random.nextInt(60);
                    boolean success = random.nextInt(4) != 0;
                    txs.add(tx(i + 1, "U" + customer, amount, success ? "SUCCESS" : "FAILED"));
                    if (success) { total[customer] += amount; seen[customer] = true; }
                }
                List<Integer> order = new ArrayList<>();                              // the expected ranking, with plain loops and one hand-made comparison
                for (int c = 0; c < customers; c++) if (seen[c]) order.add(c);
                order.sort((x, y) -> total[x] != total[y] ? Long.compare(total[y], total[x]) : ("U" + x).compareTo("U" + y));
                List<String> expected = new ArrayList<>(order.size());
                for (int c : order) expected.add("U" + c + "=" + total[c]);
                List<String> got = Solution.spendRanking(txs);
                Check.ok(got != null, "spendRanking() " + Check.t("devolvió null", "returned null"));
                Check.eq(expected.size(), got.size(), "number of customers in the ranking");
                for (int i = 0; i < expected.size(); i++) {
                    if (!expected.get(i).equals(got.get(i))) Check.eq(expected.get(i), got.get(i), "position " + (i + 1) + " of the ranking");
                }
                return;
            }
            case "ties": {
                Check.eq(List.of("N10=70", "N100=70", "N9=70"), Solution.spendRanking(List.of(tx(1, "N9", 70, "SUCCESS"), tx(2, "N10", 70, "SUCCESS"), tx(3, "N100", 70, "SUCCESS"))),
                        "customers that tie come out in text order (N10, N100, N9)");
                Check.eq(List.of("b=300", "a=250", "c=250", "d=250"), Solution.spendRanking(List.of(tx(1, "d", 250, "SUCCESS"), tx(2, "b", 100, "SUCCESS"), tx(3, "c", 250, "SUCCESS"),
                        tx(4, "b", 200, "SUCCESS"), tx(5, "a", 250, "SUCCESS"))), "a group that ties below the leader");
                return;
            }
            case "failed_only": {
                Check.eq(List.of("A=100", "C=5"), Solution.spendRanking(List.of(tx(1, "A", 100, "SUCCESS"), tx(2, "B", 700, "FAILED"), tx(3, "A", 25, "FAILED"), tx(4, "C", 5, "SUCCESS"))),
                        "B has only failed transactions and A's failed 25 does not count");
                // statuses that are not literals of the program: texts are compared with equals, never with ==
                Check.eq(List.of("A=100"), Solution.spendRanking(List.of(tx(1, "A", 100, new String("SUCCESS")), tx(2, "B", 700, new String("FAILED")))), "statuses built at run time");
                return;
            }
            case "empty": {
                Check.eq(List.of(), Solution.spendRanking(List.of()), "no transactions");
                Check.eq(List.of(), Solution.spendRanking(List.of(tx(1, "A", 10, "FAILED"), tx(2, "B", 20, "FAILED"))), "only failed transactions");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
