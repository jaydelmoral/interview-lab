import java.util.*;

class Solution {

    public int brightestPoint(int[][] lamps) {
        TreeMap<Integer, Integer> events = new TreeMap<>();
        for (int[] l : lamps) {
            events.merge(l[0] - l[1], 1, Integer::sum);       // the light starts
            events.merge(l[0] + l[1] + 1, -1, Integer::sum);  // it stops counting at the next point
        }
        int current = 0, max = 0, best = 0;
        for (Map.Entry<Integer, Integer> e : events.entrySet()) {
            current += e.getValue();
            if (current > max) {
                max = current;
                best = e.getKey();
            }
        }
        return best;
    }
}
