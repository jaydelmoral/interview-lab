import java.util.*;
import java.util.stream.*;

class Solution {

    static List<Integer> startingWithOne(List<Integer> numbers) {
        return numbers.stream()
                .filter(n -> Integer.toString(n).replace("-", "").startsWith("1"))
                .collect(Collectors.toList());
    }
}
