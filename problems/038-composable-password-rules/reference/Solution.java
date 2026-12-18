import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Solution {

    static Predicate<String> toPredicate(String rule) {
        if (rule.startsWith("MIN_LEN:")) {
            int minimum = Integer.parseInt(rule.substring("MIN_LEN:".length()));
            return s -> s.length() >= minimum;
        }
        return switch (rule) {
            case "HAS_DIGIT" -> s -> s.chars().anyMatch(Character::isDigit);
            case "HAS_UPPER" -> s -> s.chars().anyMatch(Character::isUpperCase);
            case "NO_SPACES" -> s -> s.chars().noneMatch(c -> c == ' ');
            default -> throw new IllegalArgumentException("Unknown rule: " + rule);
        };
    }

    static List<String> validPasswords(List<String> candidates, List<String> rules) {
        Predicate<String> all = rules.stream()
                .map(Solution::toPredicate)
                .reduce(s -> true, Predicate::and);
        return candidates.stream().filter(all).toList();
    }
}
