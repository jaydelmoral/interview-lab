import java.util.*;

@FunctionalInterface
interface NumberCheck {
    boolean check(int n);
}

class Solution {

    static NumberCheck isEven() {
        return n -> n % 2 == 0;
    }

    static NumberCheck isPerfectSquare() {
        return n -> {
            if (n < 0) return false;
            long root = (long) Math.sqrt(n);
            return root * root == n || (root + 1) * (root + 1) == n;
        };
    }

    static NumberCheck hasDistinctDigits() {
        return n -> {
            String digits = String.valueOf(Math.abs((long) n));
            return digits.chars().distinct().count() == digits.length();
        };
    }

    static List<String> runChecks(int[][] queries) {
        List<String> labels = new ArrayList<>();
        for (int[] query : queries) {
            int number = query[1];
            String label = switch (query[0]) {
                case 1 -> isEven().check(number) ? "EVEN" : "ODD";
                case 2 -> isPerfectSquare().check(number) ? "SQUARE" : "NOT SQUARE";
                case 3 -> hasDistinctDigits().check(number) ? "DISTINCT" : "REPEATED";
                default -> throw new IllegalArgumentException("Unknown check type: " + query[0]);
            };
            labels.add(label);
        }
        return labels;
    }
}
