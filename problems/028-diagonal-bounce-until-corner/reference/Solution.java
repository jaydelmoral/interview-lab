import java.util.*;

class Solution {

    public int bouncesUntilCorner(int rows, int cols, int r, int c, String dir) {
        int dr = dir.charAt(0) == 'U' ? -1 : 1;
        int dc = dir.charAt(1) == 'L' ? -1 : 1;
        boolean[] seen = new boolean[rows * cols * 4];       // a state is a cell plus a direction
        int bounces = 0;
        while (true) {
            if ((r == 0 || r == rows - 1) && (c == 0 || c == cols - 1)) return bounces;   // reached a corner
            int state = ((r * cols + c) << 2) | (dr < 0 ? 0 : 2) | (dc < 0 ? 0 : 1);
            if (seen[state]) return -1;                      // a repeated state: it will loop forever
            seen[state] = true;
            boolean bounced = false;
            if (r + dr < 0 || r + dr >= rows) { dr = -dr; bounced = true; }
            if (c + dc < 0 || c + dc >= cols) { dc = -dc; bounced = true; }
            if (bounced) bounces++;
            r += dr;
            c += dc;
        }
    }
}
