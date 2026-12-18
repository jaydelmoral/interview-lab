import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Solution {

    static List<Character> topKChars(String s, int k) {
        Map<Character, Long> frequency = s.chars()
                .filter(c -> c != ' ')
                .mapToObj(c -> (char) c)
                .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));

        return frequency.entrySet().stream()
                .sorted(Map.Entry.<Character, Long>comparingByValue().reversed()
                        .thenComparing(Map.Entry.comparingByKey()))
                .limit(k)
                .map(Map.Entry::getKey)
                .toList();
    }
}
