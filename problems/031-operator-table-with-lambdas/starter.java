import java.util.*;

@FunctionalInterface
interface Operation {
    int apply(int a, int b);
}

class Solution {

    static Map<Character, Operation> operations() {
        // TODO: a map from each operator ('+', '-', '*', '/') to a lambda
        return null;
    }

    static int[] evaluate(int[] a, char[] ops, int[] b) {
        // TODO: for each position, look the operator up in the map and apply it to a[i] and b[i]
        return null;
    }
}
