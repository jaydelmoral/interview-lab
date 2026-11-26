import java.util.*;
import java.util.stream.*;

class Solution {

    static List<String> topWords(String text, int k) {
        Map<String, Integer> counts = new HashMap<>();
        for (String word : text.toLowerCase().split("[^a-z]+")) {
            if (!word.isEmpty()) counts.merge(word, 1, Integer::sum);
        }
        return counts.entrySet().stream()
                .sorted(Map.Entry.<String, Integer>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()))
                .limit(Math.max(0, k))
                .map(Map.Entry::getKey)
                .collect(Collectors.toList());
    }
}
