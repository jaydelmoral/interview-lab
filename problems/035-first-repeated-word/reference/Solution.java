import java.util.*;

class Solution {

    static String firstRepeatedWord(String text) {
        if (text == null || text.isBlank()) return "";
        Set<String> seen = new HashSet<>();
        return Arrays.stream(text.trim().toLowerCase().split("\\s+"))
                .filter(w -> !seen.add(w))
                .findFirst()
                .orElse("");
    }
}
