import java.util.*;
import java.util.stream.*;

record Sale(String region, long amountCents) { }

class Solution {

    static Map<String, Long> revenueByRegion(List<Sale> sales) {
        return sales.stream()
                .collect(Collectors.groupingBy(Sale::region, TreeMap::new, Collectors.summingLong(Sale::amountCents)))
                .entrySet().stream()
                .filter(e -> e.getValue() != 0)
                .collect(Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue, (a, b) -> a, TreeMap::new));
    }
}
