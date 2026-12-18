import java.util.*;

@FunctionalInterface
interface NumberCheck {
    boolean check(int n);
}

class Solution {

    static NumberCheck isEven() {
        // TODO: a lambda that accepts the even numbers
        return null;
    }

    static NumberCheck isPerfectSquare() {
        // TODO: a lambda that accepts the perfect squares
        return null;
    }

    static NumberCheck hasDistinctDigits() {
        // TODO: a lambda that accepts the numbers in which no digit repeats
        return null;
    }

    static List<String> runChecks(int[][] queries) {
        // TODO: one label per query [type, number]
        return new ArrayList<>();
    }
}
