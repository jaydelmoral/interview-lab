import java.util.*;

@FunctionalInterface
interface Operation {
    int apply(int a, int b);
}

class Solution {

    static Map<Character, Operation> operations() {
        return Map.of(
                '+', (a, b) -> a + b,
                '-', (a, b) -> a - b,
                '*', (a, b) -> a * b,
                '/', (a, b) -> a / b);
    }

    static int[] evaluate(int[] a, char[] ops, int[] b) {
        Map<Character, Operation> table = operations();
        int[] results = new int[a.length];
        for (int i = 0; i < a.length; i++) {
            Operation operation = table.get(ops[i]);
            if (operation == null) throw new IllegalArgumentException("Unknown operator: " + ops[i]);
            results[i] = operation.apply(a[i], b[i]);
        }
        return results;
    }
}
