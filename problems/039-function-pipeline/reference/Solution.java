import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Solution {

    static Function<Integer, Integer> toFunction(String step) {
        String[] parts = step.split(" ");
        return switch (parts[0]) {
            case "ADD" -> x -> x + Integer.parseInt(parts[1]);
            case "SUB" -> x -> x - Integer.parseInt(parts[1]);
            case "MUL" -> x -> x * Integer.parseInt(parts[1]);
            case "SQUARE" -> x -> x * x;
            case "NEG" -> x -> -x;
            default -> throw new IllegalArgumentException("Unknown step: " + step);
        };
    }

    static int runPipeline(int start, List<String> steps) {
        Function<Integer, Integer> pipeline = steps.stream()
                .map(Solution::toFunction)
                .reduce(Function.identity(), Function::andThen);
        return pipeline.apply(start);
    }
}
