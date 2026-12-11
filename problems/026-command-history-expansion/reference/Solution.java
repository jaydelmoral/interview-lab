import java.util.*;

class Solution {

    public int[] countCommands(String[] history) {
        String[] real = new String[history.length];
        int cp = 0, ls = 0, mv = 0;
        for (int i = 0; i < history.length; i++) {
            String s = history[i];
            real[i] = s.startsWith("!")
                    ? real[Integer.parseInt(s.substring(1)) - 1]   // already resolved: it points backwards
                    : s;
            switch (real[i]) {
                case "cp": cp++; break;
                case "ls": ls++; break;
                case "mv": mv++; break;
                default: break;
            }
        }
        return new int[]{cp, ls, mv};
    }
}
