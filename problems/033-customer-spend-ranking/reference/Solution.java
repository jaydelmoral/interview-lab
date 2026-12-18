import java.util.*;
import java.util.stream.*;

record Transaction(int id, String customer, int amount, String status) { }

class Solution {

    static List<String> spendRanking(List<Transaction> txs) {
        Map<String, Integer> totals = txs.stream()
                .filter(t -> "SUCCESS".equals(t.status()))
                .collect(Collectors.groupingBy(Transaction::customer, Collectors.summingInt(Transaction::amount)));

        return totals.entrySet().stream()
                .sorted(Map.Entry.<String, Integer>comparingByValue().reversed()
                        .thenComparing(Map.Entry.comparingByKey()))
                .map(e -> e.getKey() + "=" + e.getValue())
                .toList();
    }
}
