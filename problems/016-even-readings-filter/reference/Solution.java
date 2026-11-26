import java.util.*;
import java.util.stream.*;

class Solution {

    static List<Integer> evenReadings(List<Integer> readings) {
        return readings.stream()
                .filter(r -> r % 2 == 0)
                .collect(Collectors.toList());
    }
}
