import java.util.*;
import java.util.stream.*;

record Transaction(int id, String customer, int amount, String status) { }

class Solution {

    static String topCustomer(List<Transaction> txs) {
        Map<String, Integer> totals = txs.stream()
                .filter(t -> "SUCCESS".equals(t.status()))
                .collect(Collectors.groupingBy(Transaction::customer, Collectors.summingInt(Transaction::amount)));

        Comparator<Map.Entry<String, Integer>> order =
                Map.Entry.<String, Integer>comparingByValue().reversed()
                        .thenComparing(Map.Entry.comparingByKey());

        return totals.entrySet().stream()
                .min(order)
                .map(Map.Entry::getKey)
                .orElse(null);
    }
}
