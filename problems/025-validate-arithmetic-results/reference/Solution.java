import java.util.*;

class Solution {

    public boolean[] checkResults(int[] a, char[] op, int[] c, long[] d) {
        boolean[] res = new boolean[a.length];
        for (int i = 0; i < a.length; i++) {
            long r = (op[i] == '+') ? (long) a[i] + c[i] : (long) a[i] - c[i];
            res[i] = (r == d[i]);
        }
        return res;
    }
}
