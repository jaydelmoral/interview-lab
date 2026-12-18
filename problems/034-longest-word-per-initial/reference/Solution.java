import java.util.*;
import java.util.stream.*;

class Solution {

    static Map<Character, String> longestByInitial(String[] words) {
        return Arrays.stream(words)
                .filter(w -> !w.isEmpty())
                .collect(Collectors.groupingBy(
                        w -> Character.toLowerCase(w.charAt(0)),
                        TreeMap::new,
                        Collectors.collectingAndThen(
                                Collectors.maxBy(Comparator.comparingInt(String::length)),
                                Optional::get)));
    }
}
