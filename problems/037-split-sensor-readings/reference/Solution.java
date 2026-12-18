import java.util.*;
import java.util.stream.*;

class Solution {

    static Map<Boolean, List<Integer>> splitReadings(int[] readings, int min, int max) {
        return Arrays.stream(readings)
                .boxed()
                .collect(Collectors.partitioningBy(r -> r >= min && r <= max));
    }
}
